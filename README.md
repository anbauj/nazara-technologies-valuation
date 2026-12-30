# Nazara Technologies Ltd (NSE: NAZARA) — Institutional Equity & Financial Instrument Valuation Suite

> **Independent personal project.** Built on my own initiative as a student. It was not commissioned by, done for, affiliated with or endorsed by any company or organisation named here. Company data is from public sources or is synthetic.
> Independent student valuation project (not investment advice).  
> Follows the methodology of **Ind AS 102 / US GAAP ASC 718** (Share-Based Payments) & ICAI Valuation Standards.

---

## Executive Summary
This project provides an institutional-grade, multi-methodology equity valuation of **Nazara Technologies Ltd (NSE: NAZARA / BSE: 543280)**, India's only listed pure-play gaming, esports, and digital sports media conglomerate.

The valuation incorporates:
1. **5-Year Discounted Cash Flow (DCF)**: Unlevered Free Cash Flow (FCFF) forecast, CAPM-derived WACC (12.60%), Terminal Value via Gordon Growth ($g=5.0\%$) and Exit Multiples (18.0x EV/EBITDA).
2. **Comparable Company Analysis (CCA / Trading Comps)**: Benchmarked against Krafton, Sea Limited, Modern Times Group, Delta Corp, and Affle India.
3. **Financial Instrument & ESOP Valuation**: Hull-White (2004) Binomial Lattice vs. Black-Scholes for an **assumed** employee option pool (the inputs are not confirmed from company filings): fair value ₹208.12 per option, 11.5% below Black-Scholes, plus Treasury Stock Method (TSM) dilution. *Corrected in December 2026: the earlier ₹192.20 wrongly included employees who leave before vesting.*
4. **Reverse DCF & Scarcity Premium Analysis**: Quantifies the mathematical growth and M&A hurdle rates (~32% EBITDA CAGR) implied by the market price (₹414.30 vs intrinsic DCF ₹112.12).
5. **Dynamic Audit-Ready Excel Financial Model**: 5 formatted tabs with dynamic schedules and 2D sensitivity grids.

---

## Key Valuation Findings

```
+-------------------------------------------------------------------------------------------------+
|                                 VALUATION FOOTBALL FIELD (INR)                                  |
+-------------------------------------------------------------------------------------------------+
Trading Comps (EV/Sales)   : [==== Rs. 125 ===== Rs. 151 ===== Rs. 306 ====]
Trading Comps (EV/EBITDA)  : [=== Rs. 84 === Rs. 100 === Rs. 127 ===]
DCF (Exit Multiple 18x)    : [====== Rs. 172 ===== Rs. 191 ===== Rs. 219 ======]
DCF (Gordon Growth 5%)     : [=== Rs. 98 === Rs. 112 === Rs. 132 ===]
52-Week Market Range       : [==================== Rs. 216 ===== Rs. 414 [Current] == Rs. 427 =]
+-------------------------------------------------------------------------------------------------+
```

---

## Visual Valuation Charts

### 1. Valuation Football Field (DCF vs. Trading Comps vs. Market Price)
![Valuation Football Field](reports/nazara_football_field.png)

### 2. 2D WACC & Terminal Growth DCF Sensitivity Grid
![DCF Sensitivity Grid](reports/nazara_dcf_sensitivity_grid.png)

### 3. Explicit Revenue Forecast by Segment (FY27E–FY31E)
![Revenue Segments Forecast](reports/nazara_revenue_segments.png)

---

## Quickstart & CLI Execution

### 1. Requirements
```bash
pip install numpy scipy pandas openpyxl matplotlib yfinance
```

### 2. Run Valuation Suite
```bash
python cli.py
```
This automatically computes all models, renders ASCII summary tables, exports `Nazara_Technologies_Valuation_Model.xlsx`, and generates the football field chart.

### 3. Run the Tests
```bash
pip install pytest
pytest
```

---

## Repository Structure
```
nazara-technologies-valuation/
│
├── models/
│   ├── dcf_model.py            # 5-Yr FCFF, CAPM WACC, Gordon Growth & Exit Multiple DCF
│   ├── comps_model.py          # Trading Comps (EV/Sales, EV/EBITDA, P/E) across 5 peers
│   └── esop_dilution_model.py  # Hull-White lattice & Treasury Stock Method dilution
│
├── utils/
│   ├── excel_exporter.py       # OpenPyXL 5-tab formatted institutional model (.xlsx)
│   └── charting.py             # Football Field chart & 2D sensitivity heatmaps
│
├── reports/
│   ├── Nazara_Technologies_Valuation_Model.xlsx
│   ├── nazara_football_field.png
│   ├── nazara_dcf_sensitivity_grid.png
│   └── nazara_revenue_segments.png
│
├── docs/
│   └── NAZARA_TECHNOLOGIES_VALUATION_REPORT.md  # Complete 10-page research report
│
├── tests/
│   ├── test_esop_model.py      # Option model against known values
│   └── test_published_numbers.py  # Report, workbook and website against the model
│
├── cli.py                      # Main pipeline execution runner
└── README.md
```

---

## Author
**Daksh Jain**  
B.Tech Biomedical Engineering | Thapar Institute of Engineering & Technology (TIET)  
*Focus*: Corporate Valuation (DCF, Comps, ESOPs), Quantitative Modeling & Financial Automation
