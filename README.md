# Equity Valuation Studio

### Scenario-Driven DCF, Trading Comparables & Financial Analysis

An interactive equity research workspace built using Python, Streamlit, Pandas, Plotly and SQLite.

The project brings together discounted cash flow valuation, WACC calculations, scenario analysis, trading comparables and historical financial analysis for Netflix, Inc. (NASDAQ: NFLX).

---

## Project Overview

Equity Valuation Studio is designed to replicate a fundamental equity research workflow:

1. Analyse historical financial performance.
2. Estimate the Weighted Average Cost of Capital (WACC).
3. Forecast free cash flow under Bear, Base and Bull scenarios.
4. Calculate intrinsic value using a Discounted Cash Flow model.
5. Compare intrinsic valuation against peer trading multiples.
6. Perform sensitivity analysis across WACC and terminal growth assumptions.

The application combines financial modelling with an interactive research dashboard.

## Key Features

### 1. Discounted Cash Flow Valuation
- Five-year explicit financial projections.
- Free cash flow margin methodology.
- Gordon Growth terminal value.
- Mid-year discounting convention.
- Enterprise-to-equity value bridge.
- Implied value per share.

### 2. Scenario Analysis
- Bear, Base and Bull operating cases.
- Adjustable revenue growth assumptions.
- Adjustable FCF margins.
- Interactive WACC and terminal growth controls.
- Dynamic valuation recalculation.

### 3. Cost of Capital
- CAPM cost of equity.
- After-tax cost of debt.
- Market-value capital structure weights.
- Weighted Average Cost of Capital calculation.

### 4. Trading Comparables
- EV / Sales
- EV / EBITDA
- EV / EBIT
- Price / Earnings
- Peer median multiples.
- Implied valuation cross-check.

### 5. Financial Statement Analysis
- Historical revenue trends.
- Operating income.
- Net income.
- Operating cash flow.
- Free cash flow.
- Operating and FCF margin analysis.

### 6. Valuation Sensitivity
- WACC sensitivity matrix.
- Terminal growth sensitivity.
- Interactive valuation heatmap.
- Scenario-based intrinsic value comparisons.

---

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core valuation calculations |
| Streamlit | Interactive research dashboard |
| Pandas & NumPy | Financial data analysis |
| Plotly | Interactive visualisations |
| SQLite | Financial database |
| PyYAML | Valuation assumptions |
| OpenPyXL | Excel financial modelling |

---

## Preview

<img width="1440" height="862" alt="image" src="https://github.com/user-attachments/assets/2da59277-bc50-478e-8709-d2a08782bd5c" />

<img width="1440" height="864" alt="image" src="https://github.com/user-attachments/assets/07deb1f4-c81c-4d14-96ac-71ab4d30dbcc" />

<img width="1440" height="857" alt="image" src="https://github.com/user-attachments/assets/6747d346-2ffb-4f09-b2f7-fedb8f04b2d0" />

<img width="1440" height="866" alt="image" src="https://github.com/user-attachments/assets/e8242800-704a-4b7f-9e41-1e648ceb5d09" />

<img width="1440" height="855" alt="image" src="https://github.com/user-attachments/assets/3220cf80-2f88-46d6-a765-84fd0c7c5e28" />

---

## Repository Structure

```text
Equity-Valuation-Studio/
│
├── dashboard/
│   └── app.py
│
├── src/
│   ├── dcf.py
│   ├── wacc.py
│   ├── comps.py
│   ├── valuation.py
│   └── data_loader.py
│
├── config/
│   └── netflix.yaml
│
├── data/
│   ├── schema.sql
│   ├── seed_netflix.sql
│   └── build_db.py
│
├── sql/
│   └── analysis_queries.sql
│
├── outputs/
│   ├── NFLX_DCF_Model.xlsx
│   └── NFLX_Investment_Pitch.pptx
│
├── docs/
│   ├── INVESTMENT_MEMO.md
│   └── ROADMAP.md
│
├── assets/
├── build_excel_model.py
├── run_valuation.py
└── requirements.txt
```

---

## Installation & Setup

### Requirements
- Python 3.10+
- Git
- macOS, Windows or Linux

### 1. Clone the repository

```bash
git clone https://github.com/tanmayy20/equity-valuation-studio.git
cd equity-valuation-studio
```



### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Build the database

```bash
python data/build_db.py
```

### 5. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

Open `http://localhost:8501` in your browser.

---

## Financial Methodology

### Cost of Equity — CAPM

Ke = Risk-Free Rate + Beta × Equity Risk Premium

### WACC

WACC = Ke × We + Kd × (1 − Tax Rate) × Wd

### Free Cash Flow

FCF = Revenue × FCF Margin

### Terminal Value

TV = FCF × (1 + g) / (WACC − g)

### Enterprise Value

EV = PV of Forecast Cash Flows + PV of Terminal Value

### Equity Value

Equity Value = Enterprise Value − Net Debt

The model uses a mid-year discounting convention. Terminal growth must remain below WACC.

---

## Data & Model Limitations

- The included market-price and beta snapshot is dated 20 January 2026 and is not live market data.
- The seed database describes Netflix FY2022–FY2025 financials as actuals; verify against public filings before relying on them.
- Peer-company financial and market inputs are illustrative rounded placeholders.
- Revenue growth, FCF margins, WACC and terminal growth are model assumptions.
- Valuation outputs are sensitive to changes in assumptions.

All figures should be independently verified before being used in investment research.

---

## Future Enhancements

- Multi-company valuation support.
- Live financial data integration.
- Precedent transaction analysis.
- Segment-level revenue modelling.
- Monte Carlo valuation simulation.
- Dividend discount modelling.
- Historical valuation backtesting.

---

## Disclaimer

This project is intended for educational and investment research purposes only. It does not constitute financial advice or a recommendation to buy or sell any security.

---

## Author

**Tanmay Singh**

GitHub: [@tanmayy20](https://github.com/tanmayy20)

*Built to demonstrate applied financial modelling, equity valuation, scenario analysis and financial data visualisation.*
