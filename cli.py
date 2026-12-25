"""
Nazara Technologies (NSE: NAZARA) Valuation Engine — Command Line Interface.
Executes DCF, WACC, Comparable Company Analysis, ESOP Hull-White Valuation,
Excel workbook generation, and visual chart rendering.
"""

import os
import argparse
from models.dcf_model import calculate_wacc, run_nazara_dcf
from models.comps_model import run_peer_comps
from models.esop_dilution_model import value_nazara_esop_pool
from utils.excel_exporter import export_nazara_valuation_workbook
from utils.charting import generate_nazara_visuals


def run_full_nazara_valuation(output_dir: str = "reports"):
    print("=" * 80)
    print("      NAZARA TECHNOLOGIES LTD (NSE: NAZARA) — INSTITUTIONAL VALUATION ENGINE")
    print("     Independent personal project, for learning. Not done for any company.")
    print("=" * 80)

    # 1. WACC Calculation
    print("\n[+] Computing Capital Structure & CAPM WACC for Indian Market...")
    wacc_data = calculate_wacc(
        risk_free_rate=0.0705,      # 10Y Indian G-Sec
        equity_risk_premium=0.0625, # India ERP
        beta=0.90,                  # Digital Gaming/Media beta
        pre_tax_cost_of_debt=0.085,
        tax_rate=0.2517,
        market_cap=16927.0,
        total_debt=214.93
    )
    print(f"  * 10-Yr Indian G-Sec Yield (Rf):  {wacc_data['risk_free_rate']*100:.2f}%")
    print(f"  * India Equity Risk Premium (ERP): {wacc_data['equity_risk_premium']*100:.2f}%")
    print(f"  * Sector Levered Beta (Beta):      {wacc_data['beta']:.2f}")
    print(f"  * Cost of Equity (Ke via CAPM):    {wacc_data['cost_of_equity']*100:.2f}%")
    print(f"  * After-Tax Cost of Debt (Kd):     {wacc_data['after_tax_cost_of_debt']*100:.2f}%")
    print(f"  * Resulting WACC:                  {wacc_data['wacc']*100:.2f}%")

    # 2. 5-Year DCF Engine
    print("\n[+] Running 5-Year Unlevered Free Cash Flow (FCFF) DCF Projections...")
    dcf_data = run_nazara_dcf(
        base_revenue_fy26=1950.0,
        growth_rates=[0.18, 0.16, 0.14, 0.12, 0.10],
        ebitda_margins=[0.140, 0.150, 0.160, 0.168, 0.175],
        wacc=wacc_data["wacc"],
        perpetual_growth_rate=0.050,
        exit_multiple_ebitda=18.0,
        total_cash=512.36,
        total_debt=214.93,
        minority_interest=180.0,
        shares_outstanding=40.86
    )

    # 3. Peer Comps
    print("\n[+] Benchmarking Against Global & Domestic Peers (CCA)...")
    comps_data = run_peer_comps(
        target_sales_fy26=1950.0,
        target_ebitda_fy26=273.0,
        target_pat_fy26=145.0,
        total_cash=512.36,
        total_debt=214.93,
        minority_interest=180.0,
        shares_outstanding=40.86
    )

    # 4. ESOP Scheme Valuation & Treasury Stock Dilution
    print("\n[+] Evaluating Nazara ESOP Scheme (Hull-White Lattice & Dilution)...")
    esop_data = value_nazara_esop_pool(
        spot_price=414.30,
        strike_price=320.00,
        options_outstanding=1.45,
        contractual_term=6.0,
        vesting_years=2.5,
        risk_free_rate=0.0705,
        volatility=0.38,
        dividend_yield=0.002,
        early_exercise_multiple=2.0,
        pre_vesting_forfeiture=0.035
    )

    # 5. Output Summary Table
    spot = esop_data["spot_price"]
    print("\n" + "=" * 80)
    print("                    VALUATION FOOTBALL FIELD SUMMARY                         ")
    print("=" * 80)
    print(f"{'Methodology':<36} | {'Target (INR)':<12} | {'Upside / Downside':<20}")
    print("-" * 80)

    gordon_price = dcf_data["implied_share_price_gordon"]
    mult_price = dcf_data["implied_share_price_multiple"]
    comps_ebitda = comps_data["implied_ev_ebitda"]["median"]
    comps_sales = comps_data["implied_ev_sales"]["median"]
    comps_pe = comps_data["implied_pe"]["median"]

    print(f"{'1. DCF - Gordon Growth (g = 5.0%)':<36} | INR {gordon_price:>8.2f} | {((gordon_price - spot)/spot)*100:>+18.1f}%")
    print(f"{'2. DCF - Exit Multiple (18.0x)':<36} | INR {mult_price:>8.2f} | {((mult_price - spot)/spot)*100:>+18.1f}%")
    print(f"{'3. Comps - EV/EBITDA (14.5x)':<36} | INR {comps_ebitda:>8.2f} | {((comps_ebitda - spot)/spot)*100:>+18.1f}%")
    print(f"{'4. Comps - EV/Sales (3.1x)':<36} | INR {comps_sales:>8.2f} | {((comps_sales - spot)/spot)*100:>+18.1f}%")
    print(f"{'5. Comps - P/E Multiple (21.0x)':<36} | INR {comps_pe:>8.2f} | {((comps_pe - spot)/spot)*100:>+18.1f}%")
    print(f"{'Current Spot Market Price (NSE)':<36} | INR {spot:>8.2f} | {'Reference (0.0%)':>19}")
    print("=" * 80)

    print("\n[+] ESOP & Share Dilution Findings:")
    print(f"  * Black-Scholes Contractual Fair Value: INR {esop_data['bsm_fair_value_per_option']:.2f}")
    print(f"  * Hull-White Lattice Fair Value:        INR {esop_data['lattice_fair_value_per_option']:.2f} ({esop_data['lattice_discount_pct']}% vs Black-Scholes)")
    print(f"  * Expected Cost per Option Granted:     INR {esop_data['expected_cost_per_option_granted']:.2f} ({esop_data['vesting_probability_pct']}% expected to vest)")
    print(f"  * Net Dilutive Shares (TSM Method):     {esop_data['net_dilutive_shares_cr']:.3f} Cr Shares ({esop_data['dilution_percentage']}% dilution)")

    # 6. Generate Excel Model
    os.makedirs(output_dir, exist_ok=True)
    excel_file = os.path.join(output_dir, "Nazara_Technologies_Valuation_Model.xlsx")
    saved_path = export_nazara_valuation_workbook(
        dcf_data=dcf_data,
        wacc_data=wacc_data,
        comps_data=comps_data,
        esop_data=esop_data,
        output_path=excel_file
    )
    print(f"\n[OK] Excel Valuation Model successfully written:")
    print(f"     -> {saved_path}")

    # 7. Generate Visual Charts
    chart_paths = generate_nazara_visuals(
        dcf_data=dcf_data,
        comps_data=comps_data,
        esop_data=esop_data,
        output_dir=output_dir
    )
    print(f"[OK] Visual Analytics saved to {output_dir}:")
    for k, v in chart_paths.items():
        print(f"     -> [{k}]: {v}")

    print("\nNazara Technologies Valuation execution completed successfully.\n")


def main():
    parser = argparse.ArgumentParser(description="Nazara Technologies Valuation Suite")
    parser.add_argument("--out", type=str, default="reports", help="Output directory (default: reports)")
    args = parser.parse_args()

    run_full_nazara_valuation(output_dir=args.out)


if __name__ == "__main__":
    main()
