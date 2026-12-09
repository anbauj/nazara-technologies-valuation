"""
Visual Charting & Presentation Utilities for Nazara Technologies Valuation.
Generates:
1. Valuation Football Field Chart (Floating Bar Ranges + Current Price Reference)
2. 2D Sensitivity Heatmap (WACC vs Perpetual Growth Rate)
3. Revenue by Segment Pie / Donut Breakdown
"""

import os
from typing import Dict, Any
import matplotlib.pyplot as plt
import numpy as np


def generate_nazara_visuals(
    dcf_data: Dict[str, Any],
    comps_data: Dict[str, Any],
    esop_data: Dict[str, Any],
    output_dir: str = "reports"
) -> Dict[str, str]:
    os.makedirs(output_dir, exist_ok=True)
    paths = {}

    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    plt.rcParams.update({'font.sans-serif': 'DejaVu Sans', 'font.size': 10})

    # =========================================================================
    # 1. FOOTBALL FIELD VALUATION CHART
    # =========================================================================
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)

    categories = [
        "Trading Comps (EV/Sales)",
        "Trading Comps (EV/EBITDA)",
        "DCF (Exit Multiple 18x)",
        "DCF (Gordon Growth 5%)",
        "52-Week Trading Range"
    ]

    spot = esop_data["spot_price"]

    # Ranges [low, high]
    ranges = [
        [comps_data["implied_ev_sales"]["p25"], comps_data["implied_ev_sales"]["p75"]],
        [comps_data["implied_ev_ebitda"]["p25"], comps_data["implied_ev_ebitda"]["p75"]],
        [round(dcf_data["implied_share_price_multiple"] * 0.90, 2), round(dcf_data["implied_share_price_multiple"] * 1.15, 2)],
        [dcf_data["sensitivity_matrix"][3][1], dcf_data["sensitivity_matrix"][1][3]],
        [215.70, 426.55] # 52-week trading range
    ]

    medians = [
        comps_data["implied_ev_sales"]["median"],
        comps_data["implied_ev_ebitda"]["median"],
        dcf_data["implied_share_price_multiple"],
        dcf_data["implied_share_price_gordon"],
        (215.70 + 426.55) / 2
    ]

    colors = ["#4A90E2", "#50E3C2", "#F5A623", "#27AE60", "#95A5A6"]

    y_pos = np.arange(len(categories))

    for idx in range(len(categories)):
        low, high = ranges[idx]
        width = high - low
        med = medians[idx]

        # Draw floating bar
        ax.barh(y_pos[idx], width, left=low, height=0.45, color=colors[idx],
                edgecolor="#1A365D", linewidth=1.2, alpha=0.85)

        # Draw median tick
        ax.plot([med, med], [y_pos[idx] - 0.28, y_pos[idx] + 0.28], color="#1A365D", linewidth=2.5)

        # Text labels for bounds
        ax.text(low - 8, y_pos[idx], f"Rs. {low:.0f}", ha='right', va='center', fontsize=9, fontweight='bold', color="#2C3E50")
        ax.text(high + 8, y_pos[idx], f"Rs. {high:.0f}", ha='left', va='center', fontsize=9, fontweight='bold', color="#2C3E50")
        ax.text(med, y_pos[idx] + 0.32, f"Rs. {med:.0f}", ha='center', va='bottom', fontsize=8.5, color="#1A365D", fontweight='bold')

    # Current Price Reference Line
    ax.axvline(x=spot, color="#E74C3C", linestyle="--", linewidth=2, label=f"Current Market Price: Rs. {spot:.2f}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(categories, fontsize=10, fontweight='bold', color="#1A365D")
    ax.set_xlabel("Implied Value Per Share (INR)", fontsize=11, fontweight='bold', color="#1A365D")
    ax.set_title("Nazara Technologies Ltd (NSE: NAZARA) — Valuation Football Field\nImplied Share Price Range Across Methodologies", 
                 fontsize=12, fontweight='bold', pad=15, color="#1A365D")

    ax.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#D9D9D9")
    ax.set_xlim(150, max([r[1] for r in ranges]) + 80)
    plt.tight_layout()

    ff_path = os.path.join(output_dir, "nazara_football_field.png")
    plt.savefig(ff_path)
    plt.close()
    paths["football_field"] = ff_path

    # =========================================================================
    # 2. 2D SENSITIVITY HEATMAP (WACC VS PERPETUAL GROWTH)
    # =========================================================================
    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)
    matrix = np.array(dcf_data["sensitivity_matrix"])
    w_labels = [f"{w:.2f}%" for w in dcf_data["wacc_range"]]
    g_labels = [f"{g:.1f}%" for g in dcf_data["g_range"]]

    cax = ax.matshow(matrix, cmap="YlGnBu")
    fig.colorbar(cax)

    for i in range(len(w_labels)):
        for j in range(len(g_labels)):
            val = matrix[i, j]
            color = "white" if val > np.median(matrix) else "black"
            ax.text(j, i, f"Rs.{val:.0f}", ha="center", va="center", color=color, fontweight='bold', fontsize=9.5)

    ax.set_xticks(range(len(g_labels)))
    ax.set_yticks(range(len(w_labels)))
    ax.set_xticklabels(g_labels, fontsize=10, fontweight='bold')
    ax.set_yticklabels(w_labels, fontsize=10, fontweight='bold')
    ax.set_xlabel("Terminal Perpetual Growth Rate (g)", fontsize=10, fontweight='bold', labelpad=8)
    ax.set_ylabel("Discount Rate (WACC)", fontsize=10, fontweight='bold', labelpad=8)
    ax.set_title("DCF Valuation Sensitivity Grid (Implied Share Price in INR)", fontsize=11, fontweight='bold', pad=15, color="#1A365D")

    plt.tight_layout()
    hm_path = os.path.join(output_dir, "nazara_dcf_sensitivity_grid.png")
    plt.savefig(hm_path)
    plt.close()
    paths["sensitivity_grid"] = hm_path

    # =========================================================================
    # 3. SEGMENT REVENUE BREAKDOWN
    # =========================================================================
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=300)
    segments = [
        "Esports & Gaming Media\n(Nodwin, Sportskeeda, Comic Con)\n54%",
        "Gaming & Freemium\n(Kiddopia, Animal Jam, Fusebox)\n32%",
        "AdTech & Marketing\n(Datawrkz)\n14%"
    ]
    shares = [54, 32, 14]
    pie_colors = ["#2B6CB0", "#48BB78", "#ECC94B"]

    wedges, texts = ax.pie(
        shares, labels=segments, colors=pie_colors, startangle=120,
        textprops=dict(color="#1A365D", fontweight='bold', fontsize=9.5),
        wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2)
    )
    ax.set_title("Nazara Technologies: Business Ecosystem & Revenue Contribution\n(Diversified Digital Media & IP Monetization)", 
                 fontsize=11, fontweight='bold', pad=12, color="#1A365D")

    plt.tight_layout()
    seg_path = os.path.join(output_dir, "nazara_revenue_segments.png")
    plt.savefig(seg_path)
    plt.close()
    paths["segments"] = seg_path

    return paths
