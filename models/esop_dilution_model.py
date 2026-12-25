"""
Nazara Technologies ESOP Scheme Valuation & Treasury Stock Method Dilution Model.
Fair value on the grant date as in Ind AS 102 / US GAAP ASC 718: employees who leave before vesting change
the number of options expected to vest, not the value of each option.
Integrates Hull-White Binomial Lattice to calculate option fair value and evaluates
diluted share count impact on per-share DCF equity value.
"""

import math
from typing import Dict, Any
from scipy.stats import norm


def aligned_steps(S: float, T: float, vesting_years: float, sigma: float, barrier: float, min_steps: int = 300) -> int:
    """
    A number of steps for which a tree price lands on the exercise level and a step ends close to the
    vesting date. Otherwise the rule acts at the next higher tree price and the value comes out too high.
    """
    if barrier <= S:
        return min_steps
    distance = math.log(barrier / S)
    fewest_moves = math.ceil(distance / sigma * math.sqrt(min_steps / T))
    best_miss, best_steps = math.inf, min_steps
    for moves in range(fewest_moves, fewest_moves + 4):
        steps = math.floor((moves * sigma / distance) ** 2 * T)
        if steps > 4 * min_steps:
            break
        dt = T / steps
        late = math.ceil(vesting_years / dt - 1e-9) * dt - vesting_years
        above = moves * sigma * math.sqrt(dt) - distance
        if late + 3.0 * above < best_miss:
            best_miss, best_steps = late + 3.0 * above, steps
    return best_steps


def value_nazara_esop_pool(
    spot_price: float = 414.30,          # Current Nazara share price (INR)
    strike_price: float = 320.00,        # Assumed average exercise price (INR)
    options_outstanding: float = 1.45,   # Assumed number of options in Crores (~3.5% of equity)
    contractual_term: float = 6.0,       # Expiration term in years
    vesting_years: float = 2.5,          # Assumed average vesting period
    risk_free_rate: float = 0.0705,      # 10Y Indian G-Sec yield
    volatility: float = 0.38,            # Assumed annualized volatility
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
    barrier = early_exercise_multiple * strike_price
    steps = aligned_steps(spot_price, contractual_term, vesting_years, volatility, barrier)
    dt = contractual_term / steps
    u = math.exp(volatility * math.sqrt(dt))
    d = 1.0 / u
    p = (math.exp((risk_free_rate - dividend_yield) * dt) - d) / (u - d)
    df = math.exp(-risk_free_rate * dt)
    vesting_step = int(math.ceil(vesting_years / dt - 1e-9))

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
                new_values.append(cont)  # no exercise yet
            else:
                if s_node >= barrier * (1.0 - 1e-12):
                    new_values.append(intrinsic)
                else:
                    new_values.append(max(intrinsic, cont))
        values = new_values

    lattice_fair_value = values[0]

    # 3. Expected cost of the pool: fair value x options expected to vest (in INR Cr)
    vesting_probability = math.exp(-pre_vesting_forfeiture * vesting_years)
    total_esop_expense_lattice = lattice_fair_value * options_outstanding * vesting_probability
    total_esop_expense_bsm = bsm_fair_value * options_outstanding * vesting_probability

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
        "vesting_probability_pct": round(vesting_probability * 100, 1),
        "expected_cost_per_option_granted": round(lattice_fair_value * vesting_probability, 2),
        "total_esop_expense_lattice_cr": round(total_esop_expense_lattice, 2),
        "total_esop_expense_bsm_cr": round(total_esop_expense_bsm, 2),
        "net_dilutive_shares_cr": round(net_dilutive_shares, 3),
        "dilution_percentage": round((net_dilutive_shares / 40.86) * 100, 2)
    }
