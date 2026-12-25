"""Checks of the employee option model against known values. Run with: pytest"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from models.esop_dilution_model import value_nazara_esop_pool as value


def test_without_early_exercise_the_lattice_matches_black_scholes():
    # Dividends are tiny, so waiting is best and the lattice must give the Black-Scholes value.
    r = value(early_exercise_multiple=50.0)
    assert r["lattice_fair_value_per_option"] == pytest.approx(r["bsm_fair_value_per_option"], abs=0.3)


def test_leaving_before_vesting_changes_the_cost_but_not_the_fair_value():
    none, many = value(pre_vesting_forfeiture=0.0), value(pre_vesting_forfeiture=0.20)
    assert none["lattice_fair_value_per_option"] == many["lattice_fair_value_per_option"]
    assert none["expected_cost_per_option_granted"] == none["lattice_fair_value_per_option"]
    assert many["expected_cost_per_option_granted"] == pytest.approx(many["lattice_fair_value_per_option"] * 0.6065, abs=0.02)


def test_base_case():
    # 208.13: the same option in the separate esop-option-valuation project with 3,852 steps.
    # A simulation of 400,000 paths gave 207.95 +/- 0.29.
    r = value()
    assert r["lattice_fair_value_per_option"] == pytest.approx(208.13, abs=0.05)
    assert r["net_dilutive_shares_cr"] == 0.33
