"""
Discounted Cash Flow (DCF) & WACC Valuation Engine for Nazara Technologies Ltd (NSE: NAZARA).
Implements:
- 5-Year Unlevered Free Cash Flow (FCFF) Projections (FY27E - FY31E)
- CAPM-based Weighted Average Cost of Capital (WACC)
- Terminal Value via Gordon Growth Model & EV/EBITDA Exit Multiples
- Enterprise Value to Equity Value Bridge & Per-Share Implied Value
- 2D Sensitivity Tables (WACC vs Perpetual Growth, WACC vs Exit Multiple)
"""

import math
from typing import Dict, Any, List, Tuple


def calculate_wacc(
    risk_free_rate: float = 0.0705,      # 10Y Indian G-Sec Yield (~7.05%)
    equity_risk_premium: float = 0.0625, # India ERP (~6.25%)
    beta: float = 0.90,                  # Levered Beta for Digital Gaming / Media
    pre_tax_cost_of_debt: float = 0.085, # Average borrowing cost
    tax_rate: float = 0.2517,            # Indian corporate tax rate
    market_cap: float = 16927.0,         # Current market equity value (INR Cr)
    total_debt: float = 215.0            # Total debt (INR Cr)
) -> Dict[str, float]:
    """
    Computes Cost of Equity (CAPM), After-Tax Cost of Debt, and WACC.
    """
    cost_of_equity = risk_free_rate + beta * equity_risk_premium
    after_tax_cost_of_debt = pre_tax_cost_of_debt * (1.0 - tax_rate)

    total_capital = market_cap + total_debt
    weight_equity = market_cap / total_capital
    weight_debt = total_debt / total_capital

    wacc = (weight_equity * cost_of_equity) + (weight_debt * after_tax_cost_of_debt)

    return {
        "risk_free_rate": risk_free_rate,
        "equity_risk_premium": equity_risk_premium,
        "beta": beta,
        "cost_of_equity": cost_of_equity,
        "pre_tax_cost_of_debt": pre_tax_cost_of_debt,
        "after_tax_cost_of_debt": after_tax_cost_of_debt,
        "weight_equity": weight_equity,
        "weight_debt": weight_debt,
        "wacc": round(wacc, 4)
    }


def run_nazara_dcf(
    base_revenue_fy26: float = 1950.0,      # FY26E normalized base revenue (INR Cr)
    growth_rates: List[float] = None,       # 5-year revenue growth trajectory
    ebitda_margins: List[float] = None,     # 5-year expanding EBITDA margins
    tax_rate: float = 0.2517,               # Corporate tax rate
    da_pct_revenue: float = 0.045,          # D&A as % of revenue
    capex_pct_revenue: float = 0.025,       # Capital expenditure as % of revenue
    nwc_pct_incremental_rev: float = 0.015, # Change in NWC as % of incremental sales
    wacc: float = 0.1235,                   # Discount rate
    perpetual_growth_rate: float = 0.050,   # Terminal growth rate (g = 5.0%)
    exit_multiple_ebitda: float = 18.0,     # Terminal EV/EBITDA multiple
    total_cash: float = 512.36,             # Cash & Liquid Investments (INR Cr)
    total_debt: float = 214.93,             # Total Debt (INR Cr)
    minority_interest: float = 180.0,       # Minority interest in subsidiaries (INR Cr)
    shares_outstanding: float = 40.86       # Shares in Crores
) -> Dict[str, Any]:
    """
    Executes 5-year Unlevered Free Cash Flow (FCFF) DCF Model for Nazara Technologies.
    """
    if growth_rates is None:
        growth_rates = [0.18, 0.16, 0.14, 0.12, 0.10] # FY27E to FY31E
    if ebitda_margins is None:
        ebitda_margins = [0.140, 0.150, 0.160, 0.168, 0.175] # Margin expansion via IP leverage

    years = ["FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
    n_years = len(years)

    revenues = []
    ebitdas = []
    ebits = []
    taxes = []
    nopts = [] # Net Operating Profit After Tax (NOPAT)
    das = []
    capexs = []
    nwc_changes = []
    fcffs = []
    discount_factors = []
    pv_fcffs = []

    prev_rev = base_revenue_fy26

    for i in range(n_years):
        # Revenue projection
        rev = prev_rev * (1.0 + growth_rates[i])
        revenues.append(round(rev, 2))

        # EBITDA
        ebitda = rev * ebitda_margins[i]
        ebitdas.append(round(ebitda, 2))

        # D&A
        da = rev * da_pct_revenue
        das.append(round(da, 2))

        # EBIT
        ebit = ebitda - da
        ebits.append(round(ebit, 2))

        # Operating Tax
        tax = max(0.0, ebit * tax_rate)
        taxes.append(round(tax, 2))

        # NOPAT
        nopat = ebit - tax
        nopts.append(round(nopat, 2))

        # Capex & Change in Working Capital
        capex = rev * capex_pct_revenue
        capexs.append(round(capex, 2))

        nwc_change = (rev - prev_rev) * nwc_pct_incremental_rev
        nwc_changes.append(round(nwc_change, 2))

        # FCFF = NOPAT + D&A - Capex - Change in NWC
        fcff = nopat + da - capex - nwc_change
        fcffs.append(round(fcff, 2))

        # Mid-year discount factor: (i + 0.5)
        df = 1.0 / ((1.0 + wacc) ** (i + 0.5))
        discount_factors.append(round(df, 4))

        pv_fcff = fcff * df
        pv_fcffs.append(round(pv_fcff, 2))

        prev_rev = rev

    sum_pv_fcff = sum(pv_fcffs)

    # -------------------------------------------------------------
    # Terminal Value: Method 1 - Gordon Growth Model (Perpetual g)
    # -------------------------------------------------------------
    terminal_fcff = fcffs[-1] * (1.0 + perpetual_growth_rate)
    terminal_value_gordon = terminal_fcff / (wacc - perpetual_growth_rate)
    # Discount to present (at year 5)
    pv_tv_gordon = terminal_value_gordon / ((1.0 + wacc) ** n_years)

    enterprise_value_gordon = sum_pv_fcff + pv_tv_gordon
    # Equity Value = EV + Cash - Debt - Minority Interest
    equity_value_gordon = enterprise_value_gordon + total_cash - total_debt - minority_interest
    implied_share_price_gordon = equity_value_gordon / shares_outstanding

    # -------------------------------------------------------------
    # Terminal Value: Method 2 - Exit Multiple (EV/EBITDA)
    # -------------------------------------------------------------
    terminal_ebitda = ebitdas[-1]
    terminal_value_multiple = terminal_ebitda * exit_multiple_ebitda
    pv_tv_multiple = terminal_value_multiple / ((1.0 + wacc) ** n_years)

    enterprise_value_multiple = sum_pv_fcff + pv_tv_multiple
    equity_value_multiple = enterprise_value_multiple + total_cash - total_debt - minority_interest
    implied_share_price_multiple = equity_value_multiple / shares_outstanding

    # -------------------------------------------------------------
    # 2D Sensitivity Matrix: WACC vs Perpetual Growth Rate (g)
    # -------------------------------------------------------------
    wacc_range = [wacc - 0.015, wacc - 0.0075, wacc, wacc + 0.0075, wacc + 0.015]
    g_range = [perpetual_growth_rate - 0.01, perpetual_growth_rate - 0.005, 
               perpetual_growth_rate, perpetual_growth_rate + 0.005, perpetual_growth_rate + 0.01]

    sensitivity_matrix = []
    for r in wacc_range:
        row = []
        for g in g_range:
            # Recompute PV of FCFF at discount rate r
            pv_cf = sum([fcffs[j] / ((1.0 + r) ** (j + 0.5)) for j in range(n_years)])
            tv = (fcffs[-1] * (1.0 + g)) / (r - g)
            pv_tv = tv / ((1.0 + r) ** n_years)
            ev = pv_cf + pv_tv
            eq = ev + total_cash - total_debt - minority_interest
            price = eq / shares_outstanding
            row.append(round(price, 2))
        sensitivity_matrix.append(row)

    return {
        "years": years,
        "revenues": revenues,
        "ebitdas": ebitdas,
        "ebitda_margins": [round(m * 100, 1) for m in ebitda_margins],
        "ebits": ebits,
        "taxes": taxes,
        "nopts": nopts,
        "das": das,
        "capexs": capexs,
        "nwc_changes": nwc_changes,
        "fcffs": fcffs,
        "pv_fcffs": pv_fcffs,
        "sum_pv_fcff": round(sum_pv_fcff, 2),
        "wacc": round(wacc * 100, 2),
        "perpetual_growth_rate": round(perpetual_growth_rate * 100, 2),
        "exit_multiple_ebitda": exit_multiple_ebitda,
        "terminal_value_gordon": round(terminal_value_gordon, 2),
        "pv_tv_gordon": round(pv_tv_gordon, 2),
        "enterprise_value_gordon": round(enterprise_value_gordon, 2),
        "equity_value_gordon": round(equity_value_gordon, 2),
        "implied_share_price_gordon": round(implied_share_price_gordon, 2),
        "terminal_value_multiple": round(terminal_value_multiple, 2),
        "pv_tv_multiple": round(pv_tv_multiple, 2),
        "enterprise_value_multiple": round(enterprise_value_multiple, 2),
        "equity_value_multiple": round(equity_value_multiple, 2),
        "implied_share_price_multiple": round(implied_share_price_multiple, 2),
        "wacc_range": [round(w * 100, 2) for w in wacc_range],
        "g_range": [round(g * 100, 2) for g in g_range],
        "sensitivity_matrix": sensitivity_matrix
    }
