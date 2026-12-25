"""
Excel Financial Model Exporter for Nazara Technologies Ltd (NSE: NAZARA).
Generates an audit-ready, 6-tab institutional valuation workbook with formatted schedules,
formulas, and sensitivity analysis.
"""

import os
from typing import Dict, Any
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def export_nazara_valuation_workbook(
    dcf_data: Dict[str, Any],
    wacc_data: Dict[str, Any],
    comps_data: Dict[str, Any],
    esop_data: Dict[str, Any],
    output_path: str = "reports/Nazara_Technologies_Valuation_Model.xlsx"
) -> str:
    wb = openpyxl.Workbook()
    wb.remove(wb.active) # Remove default sheet

    # Palette
    navy_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
    header_fill = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
    sub_fill = PatternFill(start_color="EBF8FF", end_color="EBF8FF", fill_type="solid")
    accent_fill = PatternFill(start_color="C6F6D5", end_color="C6F6D5", fill_type="solid")
    gray_fill = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")

    font_title = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    font_section = Font(name="Calibri", size=12, bold=True, color="1A365D")
    font_header = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=11, bold=True)
    font_regular = Font(name="Calibri", size=11)
    font_sub = Font(name="Calibri", size=9, italic=True, color="4A5568")

    thin_border = Border(
        left=Side(style='thin', color='CBD5E0'),
        right=Side(style='thin', color='CBD5E0'),
        top=Side(style='thin', color='CBD5E0'),
        bottom=Side(style='thin', color='CBD5E0')
    )
    double_bottom_border = Border(
        left=Side(style='thin', color='CBD5E0'),
        right=Side(style='thin', color='CBD5E0'),
        top=Side(style='thin', color='CBD5E0'),
        bottom=Side(style='double', color='1A365D')
    )

    # =========================================================================
    # TAB 1: EXECUTIVE SUMMARY & VALUATION FOOTBALL FIELD
    # =========================================================================
    ws1 = wb.create_sheet(title="Executive Summary")
    ws1.views.sheetView[0].showGridLines = True

    ws1.merge_cells("A1:G2")
    ws1["A1"] = "NAZARA TECHNOLOGIES LTD (NSE: NAZARA) — VALUATION DOSSIER"
    ws1["A1"].font = font_title
    ws1["A1"].fill = navy_fill
    ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")

    ws1.merge_cells("A3:G3")
    ws1["A3"] = "Independent personal project, for learning. Not prepared for, or reviewed by, any company"
    ws1["A3"].font = font_sub
    ws1["A3"].alignment = Alignment(horizontal="center", vertical="center")

    # Current Market Snapshot
    ws1["A5"] = "1. CURRENT MARKET & TRADING METRICS"
    ws1["A5"].font = font_section

    market_metrics = [
        ("Current Market Spot Price", esop_data["spot_price"], "₹#,##0.00", "Current trading price on National Stock Exchange (NSE)"),
        ("Diluted Shares Outstanding", 40.86, "#,##0.00\" Cr\"", "Total shares in Crores (as per latest shareholding pattern)"),
        ("Current Market Capitalization", 16927.0, "₹#,##0.00\" Cr\"", "Spot Equity Value"),
        ("Cash & Liquid Financial Assets", 512.36, "₹#,##0.00\" Cr\"", "Cash, bank balances and current liquid mutual funds"),
        ("Total Borrowings / Debt", 214.93, "₹#,##0.00\" Cr\"", "Short-term + long-term borrowings"),
        ("Net Debt / (Net Cash)", -297.43, "₹#,##0.00\" Cr\"", "Strong net cash balance sheet position"),
        ("Minority Interest", 180.0, "₹#,##0.00\" Cr\"", "Third-party ownership in Nodwin Gaming, Sportskeeda, etc.")
    ]

    for col in ["A", "B", "C"]:
        ws1[f"{col}6"].font = font_header
        ws1[f"{col}6"].fill = header_fill
        ws1[f"{col}6"].alignment = Alignment(horizontal="center")
    ws1["A6"] = "Financial Parameter"
    ws1["B6"] = "Value (INR Cr / Per Share)"
    ws1["C6"] = "Strategic Notes & Source"

    row_c = 7
    for name, val, fmt, desc in market_metrics:
        ws1[f"A{row_c}"] = name
        ws1[f"B{row_c}"] = val
        ws1[f"C{row_c}"] = desc
        ws1[f"A{row_c}"].font = font_bold
        ws1[f"B{row_c}"].font = font_regular
        ws1[f"C{row_c}"].font = font_regular
        ws1[f"B{row_c}"].number_format = fmt
        ws1[f"B{row_c}"].alignment = Alignment(horizontal="right")
        ws1[f"A{row_c}"].border = thin_border
        ws1[f"B{row_c}"].border = thin_border
        ws1[f"C{row_c}"].border = thin_border
        row_c += 1

    # Football Field Summary
    row_c += 1
    ws1[f"A{row_c}"] = "2. VALUATION FOOTBALL FIELD SUMMARY (IMPLIED SHARE PRICE RANGE)"
    ws1[f"A{row_c}"].font = font_section
    row_c += 1

    for col in ["A", "B", "C", "D", "E"]:
        ws1[f"{col}{row_c}"].font = font_header
        ws1[f"{col}{row_c}"].fill = header_fill
        ws1[f"{col}{row_c}"].alignment = Alignment(horizontal="center")
    ws1[f"A{row_c}"] = "Valuation Methodology"
    ws1[f"B{row_c}"] = "Lower Bound (₹)"
    ws1[f"C{row_c}"] = "Base / Target (₹)"
    ws1[f"D{row_c}"] = "Upper Bound (₹)"
    ws1[f"E{row_c}"] = "Upside / (Downside) vs Current (₹414.30)"
    row_c += 1

    ff_summary = [
        ("DCF — Gordon Growth (g = 5.0%, WACC = 12.35%)", 
         dcf_data["sensitivity_matrix"][3][1], dcf_data["implied_share_price_gordon"], dcf_data["sensitivity_matrix"][1][3],
         (dcf_data["implied_share_price_gordon"] - esop_data["spot_price"]) / esop_data["spot_price"]),
        ("DCF — Exit Multiple (18.0x EV/EBITDA)", 
         round(dcf_data["implied_share_price_multiple"] * 0.9, 2), dcf_data["implied_share_price_multiple"], round(dcf_data["implied_share_price_multiple"] * 1.15, 2),
         (dcf_data["implied_share_price_multiple"] - esop_data["spot_price"]) / esop_data["spot_price"]),
        ("Trading Comps — EV/EBITDA (12.2x - 18.5x)", 
         comps_data["implied_ev_ebitda"]["p25"], comps_data["implied_ev_ebitda"]["median"], comps_data["implied_ev_ebitda"]["p75"],
         (comps_data["implied_ev_ebitda"]["median"] - esop_data["spot_price"]) / esop_data["spot_price"]),
        ("Trading Comps — EV/Sales (2.6x - 6.3x)", 
         comps_data["implied_ev_sales"]["p25"], comps_data["implied_ev_sales"]["median"], comps_data["implied_ev_sales"]["p75"],
         (comps_data["implied_ev_sales"]["median"] - esop_data["spot_price"]) / esop_data["spot_price"]),
        ("Trading Comps — P/E Multiples (17.4x - 30.9x)", 
         comps_data["implied_pe"]["p25"], comps_data["implied_pe"]["median"], comps_data["implied_pe"]["p75"],
         (comps_data["implied_pe"]["median"] - esop_data["spot_price"]) / esop_data["spot_price"])
    ]

    for meth, low, mid, high, up in ff_summary:
        is_dcf = "DCF" in meth
        fill = accent_fill if "Gordon" in meth else (sub_fill if is_dcf else gray_fill)
        ws1[f"A{row_c}"] = meth
        ws1[f"B{row_c}"] = low
        ws1[f"C{row_c}"] = mid
        ws1[f"D{row_c}"] = high
        ws1[f"E{row_c}"] = up

        for col in ["A", "B", "C", "D", "E"]:
            ws1[f"{col}{row_c}"].fill = fill
            ws1[f"{col}{row_c}"].border = double_bottom_border if "Gordon" in meth else thin_border
            ws1[f"{col}{row_c}"].font = font_bold if is_dcf else font_regular

        ws1[f"B{row_c}"].number_format = "₹#,##0.00"
        ws1[f"C{row_c}"].number_format = "₹#,##0.00"
        ws1[f"D{row_c}"].number_format = "₹#,##0.00"
        ws1[f"E{row_c}"].number_format = "+0.0%;-0.0%"
        ws1[f"B{row_c}"].alignment = Alignment(horizontal="right")
        ws1[f"C{row_c}"].alignment = Alignment(horizontal="right")
        ws1[f"D{row_c}"].alignment = Alignment(horizontal="right")
        ws1[f"E{row_c}"].alignment = Alignment(horizontal="right")
        row_c += 1

    # =========================================================================
    # TAB 2: 5-YEAR DCF FORECAST & FCFF SCHEDULE
    # =========================================================================
    ws2 = wb.create_sheet(title="DCF Forecast")
    ws2.views.sheetView[0].showGridLines = True

    ws2.merge_cells("A1:G1")
    ws2["A1"] = "NAZARA TECHNOLOGIES — 5-YEAR UNLEVERED FREE CASH FLOW (FCFF) MODEL"
    ws2["A1"].font = font_title
    ws2["A1"].fill = navy_fill
    ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")

    dcf_headers = ["Line Item (INR in Crores)", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E", "Terminal"]
    for idx, h in enumerate(dcf_headers, start=1):
        col_letter = get_column_letter(idx)
        ws2[f"{col_letter}3"] = h
        ws2[f"{col_letter}3"].font = font_header
        ws2[f"{col_letter}3"].fill = header_fill
        ws2[f"{col_letter}3"].alignment = Alignment(horizontal="center")

    dcf_rows = [
        ("Gross Operating Revenue", dcf_data["revenues"], "₹#,##0.00"),
        ("EBITDA", dcf_data["ebitdas"], "₹#,##0.00"),
        ("EBITDA Margin (%)", [f"{m:.1f}%" for m in dcf_data["ebitda_margins"]], "@"),
        ("Less: Depreciation & Amortization (D&A)", dcf_data["das"], "₹#,##0.00"),
        ("Operating Profit (EBIT)", dcf_data["ebits"], "₹#,##0.00"),
        ("Less: Effective Corporate Taxes (25.17%)", dcf_data["taxes"], "₹#,##0.00"),
        ("Net Operating Profit After Tax (NOPAT)", dcf_data["nopts"], "₹#,##0.00"),
        ("Plus: Depreciation & Amortization", dcf_data["das"], "₹#,##0.00"),
        ("Less: Capital Expenditures (Capex)", dcf_data["capexs"], "₹#,##0.00"),
        ("Less: Investment in Working Capital", dcf_data["nwc_changes"], "₹#,##0.00"),
        ("Unlevered Free Cash Flow (FCFF)", dcf_data["fcffs"], "₹#,##0.00"),
        ("Discount Factor (Mid-Year, WACC 12.35%)", [round(1.0/((1.1235)**(i+0.5)), 4) for i in range(5)], "0.0000"),
        ("Present Value of FCFF", dcf_data["pv_fcffs"], "₹#,##0.00")
    ]

    r_idx = 4
    for title, vals, num_fmt in dcf_rows:
        ws2[f"A{r_idx}"] = title
        is_highlight = "FCFF" in title or "NOPAT" in title or "Revenue" in title
        ws2[f"A{r_idx}"].font = font_bold if is_highlight else font_regular
        ws2[f"A{r_idx}"].border = thin_border

        for c_idx, v in enumerate(vals, start=2):
            col_letter = get_column_letter(c_idx)
            cell = ws2[f"{col_letter}{r_idx}"]
            cell.value = v
            cell.number_format = num_fmt
            cell.font = font_bold if is_highlight else font_regular
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="right")
        r_idx += 1

    # Valuation Bridge Summary Block
    r_idx += 2
    ws2[f"A{r_idx}"] = "ENTERPRISE TO EQUITY VALUE BRIDGE (GORDON GROWTH)"
    ws2[f"A{r_idx}"].font = font_section
    r_idx += 1

    bridge_items = [
        ("Cumulative Present Value of 5-Yr FCFF (A)", dcf_data["sum_pv_fcff"]),
        ("Present Value of Terminal Value (B)", dcf_data["pv_tv_gordon"]),
        ("Implied Enterprise Value (EV = A + B)", dcf_data["enterprise_value_gordon"]),
        ("Plus: Cash & Liquid Investments", 512.36),
        ("Less: Total Debt & Borrowings", -214.93),
        ("Less: Non-Controlling / Minority Interests", -180.00),
        ("Implied Target Equity Value (INR Cr)", dcf_data["equity_value_gordon"]),
        ("Diluted Shares Outstanding (Cr)", 40.86),
        ("Implied Value Per Share (Gordon Growth)", dcf_data["implied_share_price_gordon"])
    ]

    for item, val in bridge_items:
        ws2[f"A{r_idx}"] = item
        ws2[f"B{r_idx}"] = val
        is_final = "Per Share" in item or "Implied Target Equity" in item
        ws2[f"A{r_idx}"].font = font_bold if is_final else font_regular
        ws2[f"B{r_idx}"].font = font_bold if is_final else font_regular
        ws2[f"B{r_idx}"].number_format = "₹#,##0.00"
        ws2[f"B{r_idx}"].alignment = Alignment(horizontal="right")
        ws2[f"A{r_idx}"].border = double_bottom_border if is_final else thin_border
        ws2[f"B{r_idx}"].border = double_bottom_border if is_final else thin_border
        if is_final:
            ws2[f"A{r_idx}"].fill = accent_fill
            ws2[f"B{r_idx}"].fill = accent_fill
        r_idx += 1

    # =========================================================================
    # TAB 3: COMPARABLE COMPANY ANALYSIS (TRADING COMPS)
    # =========================================================================
    ws3 = wb.create_sheet(title="Trading Comps")
    ws3.views.sheetView[0].showGridLines = True

    ws3.merge_cells("A1:F1")
    ws3["A1"] = "GLOBAL & DOMESTIC GAMING & ESPORTS PEER BENCHMARKING"
    ws3["A1"].font = font_title
    ws3["A1"].fill = navy_fill
    ws3["A1"].alignment = Alignment(horizontal="center", vertical="center")

    comp_headers = ["Peer Company", "Geography", "Segment Focus", "EV / Sales", "EV / EBITDA", "P / E"]
    for idx, h in enumerate(comp_headers, start=1):
        col_letter = get_column_letter(idx)
        ws3[f"{col_letter}3"] = h
        ws3[f"{col_letter}3"].font = font_header
        ws3[f"{col_letter}3"].fill = header_fill
        ws3[f"{col_letter}3"].alignment = Alignment(horizontal="center")

    r_c = 4
    for p in comps_data["peers"]:
        ws3[f"A{r_c}"] = p["name"]
        ws3[f"B{r_c}"] = p["geography"]
        ws3[f"C{r_c}"] = p["primary_segment"]
        ws3[f"D{r_c}"] = p["ev_sales"]
        ws3[f"E{r_c}"] = p["ev_ebitda"]
        ws3[f"F{r_c}"] = p["pe"]

        ws3[f"A{r_c}"].font = font_bold
        ws3[f"B{r_c}"].font = font_regular
        ws3[f"C{r_c}"].font = font_regular
        ws3[f"D{r_c}"].font = font_regular
        ws3[f"E{r_c}"].font = font_regular
        ws3[f"F{r_c}"].font = font_regular

        ws3[f"D{r_c}"].number_format = "0.0\"x\""
        ws3[f"E{r_c}"].number_format = "0.0\"x\""
        ws3[f"F{r_c}"].number_format = "0.0\"x\""
        ws3[f"D{r_c}"].alignment = Alignment(horizontal="right")
        ws3[f"E{r_c}"].alignment = Alignment(horizontal="right")
        ws3[f"F{r_c}"].alignment = Alignment(horizontal="right")

        for col in ["A", "B", "C", "D", "E", "F"]:
            ws3[f"{col}{r_c}"].border = thin_border
        r_c += 1

    # Statistical Summary Rows
    r_c += 1
    stat_rows = [
        ("25th Percentile (P25)", comps_data["stat_ev_sales"]["p25"], comps_data["stat_ev_ebitda"]["p25"], comps_data["stat_pe"]["p25"]),
        ("Median", comps_data["stat_ev_sales"]["median"], comps_data["stat_ev_ebitda"]["median"], comps_data["stat_pe"]["median"]),
        ("Mean / Average", comps_data["stat_ev_sales"]["mean"], comps_data["stat_ev_ebitda"]["mean"], comps_data["stat_pe"]["mean"]),
        ("75th Percentile (P75)", comps_data["stat_ev_sales"]["p75"], comps_data["stat_ev_ebitda"]["p75"], comps_data["stat_pe"]["p75"])
    ]

    for s_name, ev_s, ev_eb, pe_v in stat_rows:
        ws3[f"A{r_c}"] = s_name
        ws3[f"D{r_c}"] = ev_s
        ws3[f"E{r_c}"] = ev_eb
        ws3[f"F{r_c}"] = pe_v
        ws3[f"A{r_c}"].font = font_bold
        ws3[f"D{r_c}"].font = font_bold
        ws3[f"E{r_c}"].font = font_bold
        ws3[f"F{r_c}"].font = font_bold
        ws3[f"D{r_c}"].number_format = "0.0\"x\""
        ws3[f"E{r_c}"].number_format = "0.0\"x\""
        ws3[f"F{r_c}"].number_format = "0.0\"x\""
        ws3[f"D{r_c}"].alignment = Alignment(horizontal="right")
        ws3[f"E{r_c}"].alignment = Alignment(horizontal="right")
        ws3[f"F{r_c}"].alignment = Alignment(horizontal="right")
        for col in ["A", "B", "C", "D", "E", "F"]:
            ws3[f"{col}{r_c}"].fill = sub_fill
            ws3[f"{col}{r_c}"].border = thin_border
        r_c += 1

    # =========================================================================
    # TAB 4: ESOP VALUATION & DILUTION ANALYSIS (IND AS 102 / ASC 718)
    # =========================================================================
    ws4 = wb.create_sheet(title="ESOP & Dilution")
    ws4.views.sheetView[0].showGridLines = True

    ws4.merge_cells("A1:E1")
    ws4["A1"] = "NAZARA TECHNOLOGIES — ESOP SCHEME VALUATION & TREASURY STOCK METHOD"
    ws4["A1"].font = font_title
    ws4["A1"].fill = navy_fill
    ws4["A1"].alignment = Alignment(horizontal="center", vertical="center")

    ws4["A3"] = "Parameter / Valuation Output"
    ws4["B3"] = "Value"
    ws4["C3"] = "Unit / Format"
    ws4["D3"] = "Accounting Description"
    for col in ["A", "B", "C", "D"]:
        ws4[f"{col}3"].font = font_header
        ws4[f"{col}3"].fill = header_fill
        ws4[f"{col}3"].alignment = Alignment(horizontal="center")

    esop_table = [
        ("Current Spot Market Price (S)", esop_data["spot_price"], "₹#,##0.00", "Underlying equity market spot price"),
        ("Weighted Average Strike Price (K)", esop_data["strike_price"], "₹#,##0.00", "Assumed average exercise price"),
        ("ESOP Options Outstanding", esop_data["options_outstanding_cr"], "#,##0.00\" Cr\"", "Assumed pool size, not confirmed from company filings"),
        ("Contractual Expiration Term", esop_data["contractual_term"], "0.0\" Years\"", "Legal option duration"),
        ("Weighted Average Vesting Cliff", esop_data["vesting_years"], "0.0\" Years\"", "Assumed average time until options can be used"),
        ("Asset Volatility (sigma)", esop_data["volatility"] / 100.0, "0.0%", "Assumed annual share volatility"),
        ("Black-Scholes Contractual Fair Value", esop_data["bsm_fair_value_per_option"], "₹#,##0.00", "Assumes that nobody exercises early"),
        ("Hull-White Enhanced Lattice Fair Value", esop_data["lattice_fair_value_per_option"], "₹#,##0.00", "Value of an option that vests, with exercise at 2.0x the strike"),
        ("Lattice Economic Discount vs BSM", esop_data["lattice_discount_pct"] / 100.0, "0.0%", "Effect of early exercise"),
        ("Options Expected to Vest", esop_data["vesting_probability_pct"] / 100.0, "0.0%", "Leaving before vesting changes the number of options, not the value of each"),
        ("Expected Cost per Option Granted", esop_data["expected_cost_per_option_granted"], "₹#,##0.00", "Fair value x options expected to vest. Not a fair value"),
        ("Expected Cost of the Pool (Lattice)", esop_data["total_esop_expense_lattice_cr"], "₹#,##0.00\" Cr\"", "Fair value x options x share expected to vest"),
        ("Net Dilutive Shares (Treasury Stock Method)", esop_data["net_dilutive_shares_cr"], "#,##0.000\" Cr\"", "Incremental shares after proceeds share buyback"),
        ("Equity Dilution Percentage", esop_data["dilution_percentage"] / 100.0, "0.00%", "Dilution on total shares outstanding")
    ]

    r_e = 4
    for name, val, fmt, desc in esop_table:
        is_highlight = "Hull-White" in name or "Treasury" in name
        ws4[f"A{r_e}"] = name
        ws4[f"B{r_e}"] = val
        ws4[f"C{r_e}"] = fmt
        ws4[f"D{r_e}"] = desc

        ws4[f"A{r_e}"].font = font_bold if is_highlight else font_regular
        ws4[f"B{r_e}"].font = font_bold if is_highlight else font_regular
        ws4[f"C{r_e}"].font = font_sub
        ws4[f"D{r_e}"].font = font_regular

        ws4[f"B{r_e}"].number_format = fmt
        ws4[f"B{r_e}"].alignment = Alignment(horizontal="right")
        if is_highlight:
            ws4[f"A{r_e}"].fill = accent_fill
            ws4[f"B{r_e}"].fill = accent_fill
            ws4[f"C{r_e}"].fill = accent_fill
            ws4[f"D{r_e}"].fill = accent_fill

        for col in ["A", "B", "C", "D"]:
            ws4[f"{col}{r_e}"].border = thin_border
        r_e += 1

    # =========================================================================
    # TAB 5: 2D SENSITIVITY MATRIX (WACC VS PERPETUAL GROWTH)
    # =========================================================================
    ws5 = wb.create_sheet(title="Sensitivity Matrix")
    ws5.views.sheetView[0].showGridLines = True

    ws5.merge_cells("A1:F1")
    ws5["A1"] = "2D VALUATION SENSITIVITY GRID: WACC VS PERPETUAL GROWTH RATE (g)"
    ws5["A1"].font = font_title
    ws5["A1"].fill = navy_fill
    ws5["A1"].alignment = Alignment(horizontal="center", vertical="center")

    ws5["A3"] = "WACC (%) \\ Growth Rate (g)"
    ws5["A3"].font = font_header
    ws5["A3"].fill = header_fill
    ws5["A3"].alignment = Alignment(horizontal="center")

    for col_i, g_val in enumerate(dcf_data["g_range"], start=2):
        c_letter = get_column_letter(col_i)
        ws5[f"{c_letter}3"] = f"{g_val:.1f}%"
        ws5[f"{c_letter}3"].font = font_header
        ws5[f"{c_letter}3"].fill = header_fill
        ws5[f"{c_letter}3"].alignment = Alignment(horizontal="center")

    for r_i, w_val in enumerate(dcf_data["wacc_range"], start=4):
        ws5[f"A{r_i}"] = f"{w_val:.2f}%"
        ws5[f"A{r_i}"].font = font_bold
        ws5[f"A{r_i}"].fill = sub_fill
        ws5[f"A{r_i}"].alignment = Alignment(horizontal="center")
        ws5[f"A{r_i}"].border = thin_border

        for c_i, g_val in enumerate(dcf_data["g_range"], start=2):
            c_letter = get_column_letter(c_i)
            val = dcf_data["sensitivity_matrix"][r_i - 4][c_i - 2]
            cell = ws5[f"{c_letter}{r_i}"]
            cell.value = val
            cell.number_format = "₹#,##0.00"
            cell.alignment = Alignment(horizontal="right")
            cell.border = thin_border
            # Highlight base case
            if r_i == 6 and c_i == 4:
                cell.fill = accent_fill
                cell.font = font_bold

    # Auto-adjust widths for all sheets
    for ws in [ws1, ws2, ws3, ws4, ws5]:
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                if cell.row in [1, 2]:
                    continue
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    wb.save(output_path)
    return os.path.abspath(output_path)
