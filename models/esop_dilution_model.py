"""
Nazara Technologies ESOP Scheme Valuation & Treasury Stock Method Dilution Model.
Complies with Ind AS 102 / US GAAP ASC 718 Share-Based Payment standards.
Integrates Hull-White Binomial Lattice to calculate option fair value and evaluates
diluted share count impact on per-share DCF equity value.
"""

import math
from typing import Dict, Any
from scipy.stats import norm


def value_nazara_esop_pool(
    spot_price: float = 414.30,          # Current Nazara share price (INR)
    strike_price: float = 320.00,        # Weighted average exercise price of active ESOP pool (INR)
    options_outstanding: float = 1.45,   # Options in Crores (~3.5% of equity)
    contractual_term: float = 6.0,       # Expiration term in years
    vesting_years: float = 2.5,          # Weighted average vesting period
    risk_free_rate: float = 0.0705,      # 10Y Indian G-Sec yield
    volatility: float = 0.38,            # Annualized volatility of Nazara stock
    dividend_yield: float = 0.002,       # Low dividend payout (tech reinvestment)
    early_exercise_multiple: float = 2.0,# Hull-White employee exercise hurdle (2.0x strike = ₹640)
    pre_vesting_forfeiture: float = 0.035# Annualized attrition pre-vesting
) -> Dict[str, Any]:
    """
    Values Nazara's employee stock option pool using both Black-Scholes and Hull-White Lattice,
    and applies the Treasury Stock Method (TSM) to measure equity dilution.
    """
    # 1. Standard Black-Scholes (Contractual Life)
    d1 = (math.log(spot_price / strike_price) + (risk_free_rate - dividend_yield + 0.5 * volatility**2) * contractual_term) / (volatility * math.sqrt(contractual_term))
    d2 = d1 - volatility * math.sqrt(contractual_term)
    bsm_fair_value = spot_price * math.exp(-dividend_yield * contractual_term) * norm.cdf(d1) - strike_price * math.exp(-risk_free_rate * contractual_term) * norm.cdf(d2)

    # 2. Hull-White Binomial Lattice (Ind AS 102 Benchmark)
    steps = 100
    dt = contractual_term / steps
    u = math.exp(volatility * math.sqrt(dt))
    d = 1.0 / u
    p = (math.exp((risk_free_rate - dividend_yield) * dt) - d) / (u - d)
    df = math.exp(-risk_free_rate * dt)
    p_survive = math.exp(-pre_vesting_forfeiture * dt)
    vesting_step = int(math.ceil(vesting_years / dt))
    barrier = early_exercise_multiple * strike_price

    # Terminal payoffs
    st_prices = [spot_price * (u ** j) * (d ** (steps - j)) for j in range(steps + 1)]
    values = [max(0.0, st - strike_price) for st in st_prices]

    # Backward induction
    for i in range(steps - 1, -1, -1):
        st_prices = [spot_price * (u ** j) * (d ** (i - j)) for j in range(i + 1)]
        new_values = []
        for j in range(i + 1):
            s_node = st_prices[j]
            intrinsic = max(0.0, s_node - strike_price)
            cont = df * (p * values[j + 1] + (1.0 - p) * values[j])
            if i < vesting_step:
                new_values.append(p_survive * cont)
            else:
                if s_node >= barrier:
                    new_values.append(intrinsic)
                else:
                    new_values.append(max(intrinsic, cont))
        values = new_values

    lattice_fair_value = values[0]

    # 3. Total Fair Value of ESOP Liability
    total_esop_expense_lattice = (lattice_fair_value * options_outstanding) # in INR Cr
    total_esop_expense_bsm = (bsm_fair_value * options_outstanding)

    # 4. Treasury Stock Method (TSM) Dilution
    # When options are exercised, company receives proceeds = options * strike
    # Company hypothetically buys back shares at market spot price
    if spot_price > strike_price:
        proceeds = options_outstanding * strike_price # INR Cr
        shares_repurchased = proceeds / spot_price    # Cr shares
        net_dilutive_shares = options_outstanding - shares_repurchased
    else:
        net_dilutive_shares = 0.0

    return {
        "spot_price": spot_price,
        "strike_price": strike_price,
        "options_outstanding_cr": options_outstanding,
        "contractual_term": contractual_term,
        "vesting_years": vesting_years,
        "volatility": volatility * 100,
        "bsm_fair_value_per_option": round(bsm_fair_value, 2),
        "lattice_fair_value_per_option": round(lattice_fair_value, 2),
        "lattice_discount_pct": round(((lattice_fair_value - bsm_fair_value) / bsm_fair_value) * 100, 1),
        "total_esop_expense_lattice_cr": round(total_esop_expense_lattice, 2),
        "total_esop_expense_bsm_cr": round(total_esop_expense_bsm, 2),
        "net_dilutive_shares_cr": round(net_dilutive_shares, 3),
        "dilution_percentage": round((net_dilutive_shares / 40.86) * 100, 2)
    }
