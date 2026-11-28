"""Equity Valuation Studio — interactive DCF and trading comparables research app.

Run from the repository root:
    streamlit run dashboard/app.py
"""
from __future__ import annotations

import copy
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data.build_db import DB_PATH, build  # noqa: E402
from src.comps import run_comps  # noqa: E402
from src.data_loader import get_history, get_snapshot  # noqa: E402
from src.dcf import run_all_scenarios, run_dcf  # noqa: E402
from src.wacc import compute_wacc  # noqa: E402

# ── Page and visual system ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Equity Valuation Studio | NFLX",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#101B2D"
NAVY_2 = "#182840"
PAPER = "#F4F6F8"
WHITE = "#FFFFFF"
INK = "#172335"
MUTED = "#697789"
TEAL = "#0F8B83"
MINT = "#DDF3EF"
GOLD = "#D9A441"
RED = "#C65D68"
BLUE = "#537DA5"
LINE = "#E3E8EE"

st.markdown(
    f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&display=swap');
      :root {{ --navy:{NAVY}; --teal:{TEAL}; --paper:{PAPER}; }}
      html, body, [class*="css"] {{ font-family:'DM Sans',sans-serif; }}
      .stApp {{ background:{PAPER}; color:{INK}; }}
      [data-testid="stHeader"] {{ background:rgba(244,246,248,.92); }}
      [data-testid="stSidebar"] {{ background:{NAVY}; border-right:1px solid #25364d; }}
      [data-testid="stSidebar"] * {{ color:#E8EEF5 !important; }}
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ color:#AAB8C8 !important; }}
      [data-testid="stSidebar"] .stRadio label {{ color:#E8EEF5 !important; }}
      .block-container {{ padding-top:1.6rem; padding-bottom:3rem; max-width:1440px; }}
      h1,h2,h3 {{ letter-spacing:-.035em; color:{INK}; }}
      h1 {{ font-weight:800; }}
      h2 {{ font-weight:750; }}
      h3 {{ font-weight:700; }}
      .eyebrow {{ color:{TEAL}; text-transform:uppercase; letter-spacing:.16em; font-size:.70rem; font-weight:800; }}
      .hero {{ background:linear-gradient(120deg,{NAVY} 0%,#203B55 72%,#176F70 100%);
               padding:28px 32px; border-radius:18px; color:white; margin-bottom:18px;
               box-shadow:0 12px 28px rgba(16,27,45,.12); }}
      .hero h1 {{ color:white; margin:4px 0 8px 0; font-size:2.1rem; }}
      .hero p {{ color:#D3DEE8; margin:0; font-size:.96rem; }}
      .hero .eyebrow {{ color:#76D4C6; }}
      .hero-tag {{ display:inline-block; border:1px solid rgba(255,255,255,.25); border-radius:30px;
                   padding:5px 10px; font-size:.72rem; color:#E5F2F0; margin-top:16px; }}
      .metric-card {{ background:{WHITE}; border:1px solid {LINE}; border-radius:14px;
                      padding:17px 18px; min-height:116px; box-shadow:0 3px 12px rgba(16,27,45,.035); }}
      .metric-label {{ color:{MUTED}; font-size:.72rem; text-transform:uppercase; letter-spacing:.09em; font-weight:700; }}
      .metric-value {{ color:{INK}; font-size:1.55rem; font-weight:800; margin-top:8px; letter-spacing:-.04em; }}
      .metric-delta {{ color:{TEAL}; font-size:.78rem; font-weight:700; margin-top:2px; }}
      .panel {{ background:{WHITE}; border:1px solid {LINE}; border-radius:14px; padding:18px 20px; }}
      .panel-title {{ color:{INK}; font-weight:800; font-size:1rem; margin-bottom:2px; }}
      .panel-sub {{ color:{MUTED}; font-size:.78rem; margin-bottom:12px; }}
      .section-head {{ display:flex; align-items:center; gap:10px; margin:24px 0 12px; }}
      .section-mark {{ width:5px; height:22px; background:{TEAL}; border-radius:5px; }}
      .section-head span {{ font-size:1.05rem; font-weight:800; color:{INK}; }}
      .note {{ border-left:4px solid {GOLD}; background:#FFF9EA; padding:12px 15px;
               border-radius:0 10px 10px 0; color:#6F5B31; font-size:.82rem; }}
      .good {{ color:{TEAL}; font-weight:800; }}
      .bad {{ color:{RED}; font-weight:800; }}
      .mono {{ font-family:'DM Mono',monospace; }}
      div[data-testid="stTabs"] button {{ font-weight:700; }}
      div[data-testid="stDataFrame"] {{ border:1px solid {LINE}; border-radius:10px; overflow:hidden; }}
      .footer {{ color:{MUTED}; font-size:.75rem; border-top:1px solid {LINE}; padding-top:16px; margin-top:28px; }}
      .stButton>button {{ border-radius:9px; font-weight:700; }}
      @media (max-width: 800px) {{ .hero h1 {{font-size:1.55rem;}} .metric-value {{font-size:1.25rem;}} }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Data access ─────────────────────────────────────────────────────────────
@st.cache_resource
def ensure_database() -> bool:
    if not DB_PATH.exists():
        build()
    return True


@st.cache_data
def get_config() -> dict:
    return yaml.safe_load((ROOT / "config" / "netflix.yaml").read_text())


@st.cache_data
def get_company_snapshot():
    return get_snapshot("NFLX")


@st.cache_data
def get_financial_history() -> pd.DataFrame:
    return get_history("NFLX").sort_values("fiscal_year")


@st.cache_data
def get_operating_kpis() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT fiscal_year, metric, value, unit FROM operating_metrics "
            "WHERE ticker=? ORDER BY fiscal_year, metric", conn, params=("NFLX",)
        )


def money(value: float, currency: str = "$") -> str:
    return f"{currency}{value:,.2f}"


def metric_card(label: str, value: str, delta: str = "", tone: str = TEAL):
    st.markdown(
        f"""<div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-delta" style="color:{tone}">{delta or "&nbsp;"}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def section(title: str):
    st.markdown(
        f'<div class="section-head"><div class="section-mark"></div><span>{title}</span></div>',
        unsafe_allow_html=True,
    )


def plot_layout(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=16, t=28, b=12),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="DM Sans, sans-serif", color=INK, size=11),
        legend=dict(orientation="h", y=1.12, x=0),
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
    )
    fig.update_xaxes(showline=False, gridcolor=LINE, zeroline=False)
    fig.update_yaxes(showline=False, gridcolor=LINE, zeroline=False)
    return fig


def build_live_config(cfg: dict, scenario: str, wacc: float, terminal_growth: float,
                      growth_shift: float, margin_shift: float) -> dict:
    live = copy.deepcopy(cfg)
    selected = live["scenarios"][scenario]
    selected["wacc_override"] = wacc
    selected["terminal_growth_override"] = terminal_growth
    original = cfg["scenarios"][scenario]
    selected["revenue_growth"] = [g + growth_shift for g in original["revenue_growth"]]
    if live["fcf_method"] == "margin":
        selected["fcf_margin"] = [
            min(max(m + margin_shift, 0.0), 0.60) for m in original["fcf_margin"]
        ]
    return live


def sensitivity_values(snap, cfg, scenario, wacc, terminal_growth):
    wacc_grid = [wacc - .02, wacc - .01, wacc, wacc + .01, wacc + .02]
    growth_grid = [
        terminal_growth - .01, terminal_growth - .005, terminal_growth,
        terminal_growth + .005, terminal_growth + .01,
    ]
    values = []
    for rate in wacc_grid:
        row = []
        for growth in growth_grid:
            if growth <= 0 or growth >= rate:
                row.append(np.nan)
                continue
            local = copy.deepcopy(cfg)
            local["scenarios"][scenario]["wacc_override"] = rate
            local["scenarios"][scenario]["terminal_growth_override"] = growth
            try:
                row.append(run_dcf(snap, local, scenario).value_per_share)
            except (ValueError, ZeroDivisionError):
                row.append(np.nan)
        values.append(row)
    return wacc_grid, growth_grid, values


ensure_database()
cfg = get_config()
snap = get_company_snapshot()
history = get_financial_history()
kpis = get_operating_kpis()
wacc_result = compute_wacc(snap, cfg)
scenario_results = run_all_scenarios(snap, cfg)
comps_result = run_comps("NFLX")

# ── Sidebar controls ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="eyebrow">Research terminal</div>', unsafe_allow_html=True)
    st.markdown("## EQUITY<br>VALUATION<br>STUDIO", unsafe_allow_html=True)
    st.caption("Fundamental research · DCF · Trading comps")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Investment brief", "DCF studio", "Trading comparables", "Financial history", "Model audit"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("### Live model inputs")
    scenario = st.selectbox("Operating case", ["bear", "base", "bull"], index=1,
                            format_func=str.title)
    selected_case = cfg["scenarios"][scenario]
    default_wacc = selected_case.get("wacc_override") or wacc_result.wacc
    default_growth = selected_case.get("terminal_growth_override") or cfg["terminal_growth_rate"]
    wacc_pct = st.slider("Discount rate / WACC", 6.0, 16.0, float(default_wacc * 100),
                         0.25, format="%.2f%%")
    growth_pct = st.slider("Terminal growth", 1.0, 5.0, float(default_growth * 100),
                           0.1, format="%.1f%%")
    growth_shift_pct = st.slider("Revenue growth adjustment", -5.0, 5.0, 0.0, 0.5,
                                 format="%+.1f ppt")
    margin_shift_pct = st.slider("FCF margin adjustment", -5.0, 5.0, 0.0, 0.5,
                                 format="%+.1f ppt")
    st.divider()
    st.caption("Changes recalculate the selected DCF case immediately.")
    st.caption("Dataset reference price: 20 Jan 2026 · USD")

live_cfg = build_live_config(
    cfg, scenario, wacc_pct / 100, growth_pct / 100,
    growth_shift_pct / 100, margin_shift_pct / 100,
)
live_result = run_dcf(snap, live_cfg, scenario)
live_scenarios = dict(scenario_results)
live_scenarios[scenario] = live_result

# ── Header ──────────────────────────────────────────────────────────────────
st.markdown(
    """<div class="hero">
      <div class="eyebrow">Fundamental research workspace / 01</div>
      <h1>Equity Valuation Studio</h1>
      <p>From operating performance to intrinsic value — a scenario-led research view of Netflix, Inc.</p>
      <div class="hero-tag">NFLX · NASDAQ · USD reporting currency</div>
      <div class="hero-tag">DCF + Trading Comparables + Financial Analysis</div>
    </div>""",
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="note"><b>Data-quality notice:</b> This repository contains a dated reference-price snapshot '
    'and illustrative peer placeholders. Outputs are a modelling demonstration, not live market valuation. '
    'Refresh and independently verify source data before relying on any result.</div>',
    unsafe_allow_html=True,
)

# ── Workspace pages ─────────────────────────────────────────────────────────
if page == "Investment brief":
    section("Valuation snapshot")
    a, b, c, d = st.columns(4)
    a.metric("Reference share price", money(snap.price), "20 Jan 2026 snapshot")
    b.metric(f"{scenario.title()} intrinsic value", money(live_result.value_per_share),
             f"{live_result.upside_pct:+.1%} implied return")
    c.metric("Base-case DCF", money(scenario_results["base"].value_per_share),
             f"WACC {wacc_result.wacc:.2%}")
    d.metric("Peer-implied average", money(comps_result.implied_mean),
             "Illustrative peer set")
    section("The valuation debate")
    left, right = st.columns([1.2, 1])
    with left:
        labels = ["Bear DCF", "Trading comps", "Base DCF", "Bull DCF"]
        vals = [
            scenario_results["bear"].value_per_share,
            comps_result.implied_mean,
            scenario_results["base"].value_per_share,
            scenario_results["bull"].value_per_share,
        ]
        colors = [RED, GOLD, TEAL, BLUE]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=vals, y=labels, orientation="h", marker_color=colors,
            text=[money(v) for v in vals], textposition="outside",
            hovertemplate="%{y}: $%{x:,.2f}<extra></extra>",
        ))
        fig.add_vline(x=snap.price, line_dash="dash", line_color=INK,
                      annotation_text=f"Reference {money(snap.price)}")
        fig.update_layout(xaxis_title="Implied value per share (USD)", showlegend=False)
        st.plotly_chart(plot_layout(fig, 360), use_container_width=True)
    with right:
        st.markdown('<div class="panel"><div class="panel-title">Investment framing</div>'
                    '<div class="panel-sub">Questions an analyst should resolve before forming a view</div>'
                    '<b>01 · Growth durability</b><br><span style="color:#697789">Can revenue growth and free-cash-flow conversion persist through the forecast horizon?</span><br><br>'
                    '<b>02 · Margin trajectory</b><br><span style="color:#697789">How much operating leverage is embedded in the FCF margin assumptions?</span><br><br>'
                    '<b>03 · Cost of capital</b><br><span style="color:#697789">How sensitive is terminal value to the discount rate and perpetual growth?</span><br><br>'
                    '<b>04 · Relative valuation</b><br><span style="color:#697789">Are the selected peers economically comparable, and are their multiples current?</span></div>',
                    unsafe_allow_html=True)
    section("Model outputs by scenario")
    rows = []
    for key in ("bear", "base", "bull"):
        r = scenario_results[key]
        rows.append({
            "Case": key.title(), "WACC": f"{r.wacc:.2%}",
            "Terminal growth": f"{r.terminal_growth:.2%}",
            "Enterprise value": money(r.enterprise_value),
            "Value / share": money(r.value_per_share),
            "Upside / (downside)": f"{r.upside_pct:+.1%}",
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    st.caption("The live assumptions in the sidebar affect the selected case in the DCF Studio; the table above preserves the configured scenario cases.")

elif page == "DCF studio":
    section("Discounted cash flow model")
    x1, x2, x3, x4 = st.columns(4)
    x1.metric("Selected case", scenario.title())
    x2.metric("WACC", f"{live_result.wacc:.2%}")
    x3.metric("Terminal growth", f"{live_result.terminal_growth:.2%}")
    x4.metric("Terminal value / EV", f"{live_result.terminal_pct_of_ev:.1%}")
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown("#### Explicit forecast")
        p = live_result.projection.copy()
        p["Revenue ($m)"] = p["revenue"].map(lambda v: f"${v:,.0f}")
        p["FCF ($m)"] = p["fcf"].map(lambda v: f"${v:,.0f}")
        p["PV of FCF ($m)"] = p["pv_fcf"].map(lambda v: f"${v:,.0f}")
        p["FCF margin"] = p["fcf"].div(p["revenue"]).map(lambda v: f"{v:.1%}")
        st.dataframe(p[["year", "Revenue ($m)", "FCF ($m)", "FCF margin", "PV of FCF ($m)"]],
                     hide_index=True, use_container_width=True)
        fig = go.Figure()
        fig.add_bar(x=p["year"], y=p["revenue"], name="Revenue", marker_color=BLUE)
        fig.add_scatter(x=p["year"], y=p["fcf"], name="Free cash flow",
                        mode="lines+markers", line=dict(color=TEAL, width=3))
        fig.update_layout(barmode="group", yaxis_title="USD millions")
        st.plotly_chart(plot_layout(fig, 310), use_container_width=True)
    with right:
        st.markdown("#### Enterprise-to-equity bridge")
        bridge = go.Figure(go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "total", "relative", "total"],
            x=["PV explicit<br>FCF", "PV terminal<br>value", "Enterprise<br>value",
               "Net debt", "Equity<br>value"],
            y=[live_result.pv_explicit, live_result.pv_terminal, 0,
               -snap.net_debt, 0],
            text=[f"${live_result.pv_explicit:,.0f}m",
                  f"${live_result.pv_terminal:,.0f}m",
                  f"${live_result.enterprise_value:,.0f}m",
                  f"-${snap.net_debt:,.0f}m",
                  f"${live_result.equity_value:,.0f}m"],
            textposition="outside",
            connector={"line": {"color": LINE}},
            increasing={"marker": {"color": TEAL}},
            decreasing={"marker": {"color": RED}},
            totals={"marker": {"color": NAVY}},
        ))
        bridge.update_layout(yaxis_title="USD millions", showlegend=False)
        st.plotly_chart(plot_layout(bridge, 330), use_container_width=True)
        st.metric("Implied value per share", money(live_result.value_per_share),
                  f"{live_result.upside_pct:+.1%} vs reference price")
        st.metric("PV of terminal value", money(live_result.pv_terminal))
    section("Two-variable sensitivity")
    w_grid, g_grid, matrix = sensitivity_values(
        snap, live_cfg, scenario, live_result.wacc, live_result.terminal_growth
    )
    heat = go.Figure(go.Heatmap(
        z=matrix,
        x=[f"{v:.1%}" for v in g_grid],
        y=[f"{v:.1%}" for v in w_grid],
        colorscale=[[0, "#F3D9D9"], [.5, "#F7F2E8"], [1, "#BFE7DC"]],
        colorbar=dict(title="USD / share"),
        hovertemplate="WACC %{y}<br>Terminal growth %{x}<br>Value $%{z:,.2f}<extra></extra>",
    ))
    heat.update_layout(xaxis_title="Perpetual growth rate →", yaxis_title="WACC ↓")
    st.plotly_chart(plot_layout(heat, 340), use_container_width=True)
    st.caption("Sensitivity recalculates the selected DCF case. Cells where terminal growth is equal to or above WACC are excluded.")

elif page == "Trading comparables":
    section("Peer group valuation")
    st.markdown(
        '<div class="note">Peer financials and market values in the supplied seed database are explicitly '
        'labelled illustrative placeholders. Treat the output as a demonstration of the comps methodology, '
        'not a current trading screen.</div>', unsafe_allow_html=True
    )
    peers = comps_result.peer_table.copy()
    target_metrics = {
        "ev_sales": snap.enterprise_value / snap.revenue,
        "ev_ebitda": snap.enterprise_value / snap.ebitda,
        "ev_ebit": snap.enterprise_value / snap.operating_income,
        "pe": snap.market_cap / snap.net_income if snap.net_income > 0 else np.nan,
    }
    peers.loc["NFLX"] = target_metrics
    peers = peers[["ev_sales", "ev_ebitda", "ev_ebit", "pe"]]
    peers.columns = ["EV / Sales", "EV / EBITDA", "EV / EBIT", "P / E"]
    st.dataframe(peers.style.format("{:.1f}x", na_rep="n/m"),
                 use_container_width=True)
    l, r = st.columns(2)
    with l:
        st.markdown("#### Enterprise value multiples")
        fig = go.Figure()
        for col, color in zip(["EV / Sales", "EV / EBITDA", "EV / EBIT"],
                              [BLUE, TEAL, GOLD]):
            fig.add_bar(x=peers.index, y=peers[col], name=col, marker_color=color)
        fig.update_layout(barmode="group", yaxis_title="Multiple")
        st.plotly_chart(plot_layout(fig, 340), use_container_width=True)
    with r:
        st.markdown("#### Implied value by method")
        implied = comps_result.implied.copy()
        fig = go.Figure(go.Bar(
            x=implied["method"], y=implied["implied_value_per_share"],
            marker_color=[BLUE, TEAL, GOLD, "#8B91A0"],
            text=[money(v) for v in implied["implied_value_per_share"]],
            textposition="outside",
        ))
        fig.add_hline(y=snap.price, line_dash="dash", line_color=INK,
                      annotation_text="Reference price")
        fig.update_layout(yaxis_title="Implied value per share (USD)")
        st.plotly_chart(plot_layout(fig, 340), use_container_width=True)
    st.metric("Average peer-implied value", money(comps_result.implied_mean),
              f"{comps_result.implied_mean / snap.price - 1:+.1%} vs reference")

elif page == "Financial history":
    section("Historical operating performance")
    h = history.copy()
    h["Revenue growth"] = h["revenue"].pct_change()
    h["Operating margin"] = h["operating_income"] / h["revenue"]
    h["FCF margin"] = h["free_cash_flow"] / h["revenue"]
    a, b, c = st.columns(3)
    latest = h.iloc[-1]
    prior = h.iloc[-2]
    a.metric("Latest revenue", f"${latest['revenue']:,.0f}m",
             f"{latest['revenue'] / prior['revenue'] - 1:+.1%} YoY")
    b.metric("Operating margin", f"{latest['Operating margin']:.1%}",
             f"{latest['Operating margin'] - prior['Operating margin']:+.1%} vs prior year")
    c.metric("Free cash flow", f"${latest['free_cash_flow']:,.0f}m",
             f"FCF margin {latest['FCF margin']:.1%}")
    l, r = st.columns(2)
    with l:
        fig = go.Figure()
        fig.add_bar(x=h["fiscal_year"], y=h["revenue"], name="Revenue", marker_color=BLUE)
        fig.add_scatter(x=h["fiscal_year"], y=h["operating_income"],
                        name="Operating income", mode="lines+markers",
                        line=dict(color=TEAL, width=3))
        fig.update_layout(yaxis_title="USD millions")
        st.plotly_chart(plot_layout(fig, 330), use_container_width=True)
    with r:
        fig = go.Figure()
        fig.add_scatter(x=h["fiscal_year"], y=h["Operating margin"],
                        name="Operating margin", mode="lines+markers",
                        line=dict(color=TEAL, width=3))
        fig.add_scatter(x=h["fiscal_year"], y=h["FCF margin"],
                        name="FCF margin", mode="lines+markers",
                        line=dict(color=GOLD, width=3))
        fig.update_layout(yaxis_tickformat=".0%", yaxis_title="Margin")
        st.plotly_chart(plot_layout(fig, 330), use_container_width=True)
    section("Reported financial data")
    show = h[["fiscal_year", "revenue", "gross_profit", "operating_income",
              "net_income", "operating_cash_flow", "capex", "free_cash_flow"]].copy()
    st.dataframe(show.style.format({
        "revenue": "${:,.0f}m", "gross_profit": "${:,.0f}m",
        "operating_income": "${:,.0f}m", "net_income": "${:,.0f}m",
        "operating_cash_flow": "${:,.0f}m", "capex": "${:,.0f}m",
        "free_cash_flow": "${:,.0f}m",
    }), hide_index=True, use_container_width=True)
    if not kpis.empty:
        section("Selected operating indicators")
        pivot = kpis.pivot_table(index="fiscal_year", columns="metric", values="value")
        st.dataframe(pivot, use_container_width=True)

elif page == "Model audit":
    section("Assumptions & model architecture")
    a, b, c = st.columns(3)
    a.metric("Forecast horizon", f"{cfg['projection_years']} years")
    b.metric("FCF methodology", cfg["fcf_method"].upper())
    c.metric("Tax assumption", f"{cfg['tax_rate']:.1%}")
    st.markdown("#### Cost of capital build-up")
    wacc_table = pd.DataFrame([
        ["Risk-free rate", f"{cfg['wacc']['risk_free_rate']:.2%}"],
        ["Equity beta", f"{snap.beta:.2f}"],
        ["Equity risk premium", f"{cfg['wacc']['equity_risk_premium']:.2%}"],
        ["Cost of equity (CAPM)", f"{wacc_result.cost_of_equity:.2%}"],
        ["Pre-tax cost of debt", f"{cfg['wacc']['pre_tax_cost_of_debt']:.2%}"],
        ["After-tax cost of debt", f"{wacc_result.after_tax_cost_of_debt:.2%}"],
        ["Equity weight", f"{wacc_result.equity_weight:.2%}"],
        ["Debt weight", f"{wacc_result.debt_weight:.2%}"],
        ["Weighted average cost of capital", f"{wacc_result.wacc:.2%}"],
    ], columns=["Input / output", "Value"])
    st.dataframe(wacc_table, hide_index=True, use_container_width=True)
    st.markdown("#### Data provenance and limitations")
    st.markdown(
        """
        - **Target company:** Netflix, Inc. (NFLX); reporting currency USD.
        - **Historical financials:** the included SQL seed file labels FY2022–FY2025 target-company data as actuals sourced from public reporting and corroborating providers. Verify against filings before external use.
        - **Market price and beta:** fixed reference snapshot dated 20 January 2026; not a live quote.
        - **Peer group:** DIS, CMCSA, WBD, SPOT and PSKY. The seed file explicitly identifies peer rows as illustrative rounded placeholders.
        - **DCF:** FCF-margin method, five-year explicit forecast, mid-year discounting and Gordon-growth terminal value.
        - **WACC:** CAPM cost of equity plus after-tax cost of debt, weighted using market equity value and non-negative net debt.
        - **Optimisation / forecast uncertainty:** the model is assumption-driven; outputs are not forecasts or recommendations.
        """
    )
    with st.expander("Model notes from configuration"):
        for note in cfg.get("notes", []):
            st.write(f"• {note}")
    st.markdown("#### Files powering the analysis")
    st.code(
        "dashboard/app.py        Streamlit interface\n"
        "src/dcf.py              DCF forecast and valuation engine\n"
        "src/wacc.py             CAPM and WACC calculation\n"
        "src/comps.py            Trading comparable methodology\n"
        "src/data_loader.py      SQLite data access\n"
        "config/netflix.yaml     Forecast and scenario assumptions\n"
        "data/schema.sql         Relational database schema\n"
        "data/seed_netflix.sql   Seed data and provenance notes",
        language="text",
    )

st.markdown(
    '<div class="footer">EQUITY VALUATION STUDIO · Built with Python, Streamlit, Pandas, Plotly and SQLite. '
    'Educational research project only — not investment advice. Refresh market data and peer inputs before use.</div>',
    unsafe_allow_html=True,
)
