# Equity Valuation Studio

### Scenario-driven DCF, trading comparables and financial statement analysis

An interactive equity research workspace built with **Python, Streamlit, Pandas, Plotly and SQLite**. The project brings together a discounted cash flow model, WACC build-up, scenario analysis, trading comparables and historical financial analysis for Netflix, Inc. (NASDAQ: NFLX).

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/Project-Educational%20Research-0F8B83">
</p>

> **Important data note:** This repository is a modelling demonstration, not a live market terminal. The included NFLX market-price/beta snapshot is dated **20 January 2026**. The peer-company data in the seed database is explicitly illustrative. Refresh and verify all inputs before using or citing valuation outputs.

---

## 01 · Project overview

Equity Valuation Studio is designed to mirror a compact fundamental equity research workflow:

1. Review historical operating performance and cash generation.
2. Estimate the weighted average cost of capital (WACC).
3. Forecast free cash flow under Bear, Base and Bull operating cases.
4. Discount forecast cash flows and calculate terminal value.
5. Bridge enterprise value to equity value and implied value per share.
6. Cross-check the DCF against peer trading multiples.
7. Stress-test the valuation through WACC and terminal-growth sensitivity.

The interactive workspace has a redesigned research-terminal interface with a dark navigation rail, editorial-style valuation panels, scenario controls and focused analytical pages.

## 02 · Application modules

| Workspace | What it covers |
|---|---|
| **Investment brief** | Valuation snapshot, DCF scenario range, peer-implied value and investment questions |
| **DCF studio** | Live Bear/Base/Bull selection, WACC and terminal-growth controls, forecast table, enterprise-to-equity bridge and sensitivity heatmap |
| **Trading comparables** | EV/Sales, EV/EBITDA, EV/EBIT and P/E analysis across the illustrative peer group |
| **Financial history** | Revenue, operating income, operating margin, FCF margin and historical financial statements |
| **Model audit** | WACC build-up, assumptions, data provenance, methodology and model limitations |

### Core analytical capabilities

- **DCF valuation:** five-year explicit forecast, mid-year discounting and Gordon Growth terminal value.
- **Scenario analysis:** Bear, Base and Bull operating assumptions.
- **Cost of capital:** CAPM cost of equity and after-tax cost of debt, combined using market-value capital structure weights.
- **Sensitivity analysis:** implied value per share across a matrix of WACC and perpetual growth assumptions.
- **Comparable-company analysis:** peer trading multiples and implied valuation cross-check.
- **Financial analysis:** historical revenue, profitability and cash flow trends.
- **Auditable model layers:** Python calculation modules, YAML assumptions, SQL schema/seed data and an Excel model.

## 03 · Screenshots

Add screenshots after running the application locally:

| Workspace | Screenshot |
|---|---|
| Investment brief | `assets/investment-brief.png` |
| DCF studio | `assets/dcf-studio.png` |
| Trading comparables | `assets/trading-comps.png` |
| Financial history | `assets/financial-history.png` |

Example Markdown once the images have been added:

```md
![Investment brief](assets/investment-brief.png)
![DCF studio](assets/dcf-studio.png)
```

## 04 · Technology stack

| Tool | Role |
|---|---|
| Python | Core application and valuation calculations |
| Streamlit | Interactive research interface |
| Pandas / NumPy | Financial data manipulation and numerical calculations |
| Plotly | Interactive charts and sensitivity visualisation |
| SQLite | Relational financial and peer dataset |
| PyYAML | Centralised valuation assumptions and scenarios |
| OpenPyXL | Excel DCF model generation |

## 05 · Repository structure

```text
Equity-Valuation-Studio/
├── dashboard/
│   └── app.py                   # redesigned Streamlit research interface
├── src/
│   ├── dcf.py                   # DCF forecast and valuation engine
│   ├── wacc.py                  # CAPM and WACC calculation
│   ├── comps.py                 # trading comparables analysis
│   ├── valuation.py             # command-line valuation workflow
│   └── data_loader.py           # SQLite data access layer
├── config/
│   └── netflix.yaml             # forecast assumptions and scenarios
├── data/
│   ├── schema.sql               # relational database schema
│   ├── seed_netflix.sql         # target and illustrative peer seed data
│   └── build_db.py              # creates the local SQLite database
├── sql/
│   └── analysis_queries.sql     # example financial analysis queries
├── outputs/
│   ├── NFLX_DCF_Model.xlsx      # Excel valuation model
│   └── NFLX_Investment_Pitch.pptx
├── docs/
│   ├── INVESTMENT_MEMO.md
│   └── ROADMAP.md
├── notebooks/
│   └── 01_netflix_walkthrough.md
├── assets/                      # add application screenshots here
├── build_excel_model.py
├── run_valuation.py
└── requirements.txt
```

## 06 · Run locally

### Requirements

- Python 3.10 or newer
- Git
- Internet access is not required for the seeded local database and dashboard.

### macOS

Clone the repository:

```bash
git clone https://github.com/tanmayy20/YOUR-REPOSITORY.git
cd equity-valuation-studio
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Build the local SQLite database:

```bash
python data/build_db.py
```

Launch the dashboard:

```bash
streamlit run dashboard/app.py
```

Open `http://localhost:8501` in your browser.

### Windows

Activate the virtual environment with:

```powershell
.venv\Scripts\activate
```

The remaining installation and launch commands are the same.

## 07 · Valuation methodology

### Weighted average cost of capital

Cost of equity is estimated using CAPM:

\[
K_e = R_f + \beta \times ERP
\]

After-tax cost of debt:

\[
K_d^{after-tax} = K_d \times (1-T)
\]

WACC:

\[
WACC = K_e \times W_e + K_d^{after-tax} \times W_d
\]

The model uses market equity value and non-negative net debt to estimate capital structure weights.

### Discounted cash flow

For this Netflix example, free cash flow is projected using an assumed FCF margin:

\[
FCF_t = Revenue_t \times FCF\ Margin_t
\]

The present value of forecast cash flows is combined with a Gordon Growth terminal value:

\[
TV = \frac{FCF_n(1+g)}{WACC-g}
\]

\[
EV = PV(Explicit\ FCF) + PV(Terminal\ Value)
\]

\[
Equity\ Value = Enterprise\ Value - Net\ Debt
\]

\[
Value\ Per\ Share = \frac{Equity\ Value}{Diluted\ Shares}
\]

The model uses a mid-year discounting convention. Terminal growth must remain below WACC.

### Trading comparables

The peer analysis calculates:

- Enterprise Value / Sales
- Enterprise Value / EBITDA
- Enterprise Value / EBIT
- Price / Earnings

Peer median multiples are applied to the target company's financial metrics to produce an indicative implied value per share. The supplied peer inputs are illustrative placeholders and must be replaced with verified, date-aligned market and financial data before external use.

## 08 · Data provenance and limitations

- The SQL seed file describes Netflix FY2022–FY2025 financial history as actuals sourced from public reporting and corroborating providers. Independently reconcile figures to filings before relying on them.
- The reference share price and beta are fixed values dated 20 January 2026, not live market data.
- Peer-company financial and market rows are explicitly labelled as illustrative rounded placeholders in `data/seed_netflix.sql`.
- Forecast growth, FCF margins, risk-free rate, equity risk premium, cost of debt and terminal growth are assumptions stored in `config/netflix.yaml`.
- DCF outputs are highly sensitive to assumptions, especially WACC, terminal growth and FCF margin.
- Historical financial performance does not guarantee future results.

## 09 · Supporting deliverables

- `outputs/NFLX_DCF_Model.xlsx` — Excel DCF workbook.
- `outputs/NFLX_Investment_Pitch.pptx` — investment presentation.
- `docs/INVESTMENT_MEMO.md` — written investment thesis and valuation summary.
- `sql/analysis_queries.sql` — example SQL analysis queries.

## 10 · Potential extensions

- Replace seed inputs with a documented, refreshable financial-data pipeline.
- Add multi-company configuration and company selection.
- Add segment-level revenue and margin drivers.
- Add dividend discount and residual income valuation methods.
- Add precedent transaction analysis.
- Add Monte Carlo simulation and probability-weighted valuation.
- Add historical backtesting of valuation assumptions.

## Disclaimer

This project is for educational, demonstration and investment-research portfolio purposes only. It is not financial advice, a recommendation, an offer or a solicitation to buy or sell any security. The data and assumptions may be incomplete, stale or inaccurate. Independently verify all information and perform your own due diligence.

---

## Author

**Tanmay Singh**  
GitHub: [@tanmayy20](https://github.com/tanmayy20)

*Built to demonstrate applied financial modelling, equity valuation, scenario analysis and financial data visualisation.*
