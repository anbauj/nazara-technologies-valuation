"""
Comparable Company Analysis (CCA / Trading Comps) Engine for Nazara Technologies.
Benchmarks against global & domestic gaming, esports, and ad-tech listed peers:
- Krafton Inc (PubG / BGMI)
- Sea Limited (Garena / Digital Entertainment)
- Modern Times Group (MTG - Mobile Gaming & Esports)
- Delta Corp (Indian Gaming peer)
- Affle India (Indian AdTech / Consumer Intelligence)
"""

from typing import Dict, Any, List
import numpy as np


def run_peer_comps(
    target_sales_fy26: float = 1950.0,  # INR Cr
    target_ebitda_fy26: float = 273.0,   # INR Cr (14.0% margin)
    target_pat_fy26: float = 145.0,      # INR Cr
    total_cash: float = 512.36,          # INR Cr
    total_debt: float = 214.93,          # INR Cr
    minority_interest: float = 180.0,    # INR Cr
    shares_outstanding: float = 40.86    # Shares in Cr
) -> Dict[str, Any]:
    """
    Computes Trading Comps valuation matrix and implied price per share ranges.
    """
    peers = [
        {
            "name": "Krafton Inc (059030.KS)",
            "geography": "South Korea / Global (BGMI)",
            "primary_segment": "Mobile Gaming & IP",
            "ev_sales": 6.2,
            "ev_ebitda": 14.5,
            "pe": 21.0
        },
        {
            "name": "Sea Limited (NYSE: SE)",
            "geography": "Southeast Asia / US",
            "primary_segment": "Digital Entertainment (Garena)",
            "ev_sales": 2.8,
            "ev_ebitda": 18.5,
            "pe": 28.5
        },
        {
            "name": "Modern Times Group (STO: MTG)",
            "geography": "Europe / US",
            "primary_segment": "Mobile Gaming & Esports",
            "ev_sales": 2.4,
            "ev_ebitda": 11.8,
            "pe": 18.2
        },
        {
            "name": "Delta Corp (NSE: DELTACORP)",
            "geography": "India",
            "primary_segment": "Domestic Gaming & Hospitality",
            "ev_sales": 3.1,
            "ev_ebitda": 12.2,
            "pe": 16.5
        },
        {
            "name": "Affle India (NSE: AFFLE)",
            "geography": "India / Global Emerging",
            "primary_segment": "AdTech & Consumer Intelligence",
            "ev_sales": 6.5,
            "ev_ebitda": 25.0,
            "pe": 38.0
        }
    ]

    ev_sales_list = [p["ev_sales"] for p in peers]
    ev_ebitda_list = [p["ev_ebitda"] for p in peers]
    pe_list = [p["pe"] for p in peers]

    def stats(arr):
        return {
            "min": float(np.min(arr)),
            "p25": float(np.percentile(arr, 25)),
            "median": float(np.median(arr)),
            "mean": float(np.mean(arr)),
            "p75": float(np.percentile(arr, 75)),
            "max": float(np.max(arr))
        }

    stat_ev_sales = stats(ev_sales_list)
    stat_ev_ebitda = stats(ev_ebitda_list)
    stat_pe = stats(pe_list)

    # Implied Valuation Bridge for EV Multiples:
    # Equity Value = EV + Cash - Debt - Minority Interest
    net_non_operating = total_cash - total_debt - minority_interest

    def implied_from_ev(multiple, metric):
        ev = multiple * metric
        eq = ev + net_non_operating
        return max(0.0, eq / shares_outstanding)

    def implied_from_pe(pe_val, pat):
        eq = pe_val * pat
        return max(0.0, eq / shares_outstanding)

    implied_ev_sales = {
        "p25": round(implied_from_ev(stat_ev_sales["p25"], target_sales_fy26), 2),
        "median": round(implied_from_ev(stat_ev_sales["median"], target_sales_fy26), 2),
        "p75": round(implied_from_ev(stat_ev_sales["p75"], target_sales_fy26), 2),
    }

    implied_ev_ebitda = {
        "p25": round(implied_from_ev(stat_ev_ebitda["p25"], target_ebitda_fy26), 2),
        "median": round(implied_from_ev(stat_ev_ebitda["median"], target_ebitda_fy26), 2),
        "p75": round(implied_from_ev(stat_ev_ebitda["p75"], target_ebitda_fy26), 2),
    }

    implied_pe = {
        "p25": round(implied_from_pe(stat_pe["p25"], target_pat_fy26), 2),
        "median": round(implied_from_pe(stat_pe["median"], target_pat_fy26), 2),
        "p75": round(implied_from_pe(stat_pe["p75"], target_pat_fy26), 2),
    }

    return {
        "peers": peers,
        "target_sales_fy26": target_sales_fy26,
        "target_ebitda_fy26": target_ebitda_fy26,
        "target_pat_fy26": target_pat_fy26,
        "stat_ev_sales": stat_ev_sales,
        "stat_ev_ebitda": stat_ev_ebitda,
        "stat_pe": stat_pe,
        "implied_ev_sales": implied_ev_sales,
        "implied_ev_ebitda": implied_ev_ebitda,
        "implied_pe": implied_pe
    }
