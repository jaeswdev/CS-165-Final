"""Tests for src/strategy.py (task C2): the 3 risk profiles, suggest_portfolio, check_rules,
and register_strategy.

Unit tests: suggest_portfolio uses analysis.allocate_dollars, analysis.portfolio_return,
and analysis.final_value (Henry, H4). So the unit tests do not depend on H4, a fixture
swaps in small stand-ins that follow the formulas in CONTRACT.md.
Integration tests: these use Henry's real analysis functions on our saved data. They
skip themselves until H3 and H4 are merged, then run on their own.
Every test has exactly one marker from pytest.ini (D21).
"""

import math

import pytest

from src import analysis, strategy
from src.models import Holding, Portfolio, StockStats
from src.strategy import (
    STRATEGIES,
    ProfileStrategy,
    check_rules,
    pick_four,
    register_strategy,
    suggest_portfolio,
)

PROFILES = ("Conservative", "Balanced", "Growth")


# ---------- stand-ins for analysis.py (H4), written straight from CONTRACT.md ----------


def contract_portfolio_return(weights, returns):
    if abs(sum(weights.values()) - 1) > 1e-6:
        raise ValueError("weights must add up to 1")
    return sum(weight * returns[ticker] for ticker, weight in weights.items())


def contract_final_value(amount, port_return):
    return round(amount * (1 + port_return), 2)


def contract_allocate_dollars(weights, amount):
    total_cents = round(amount * 100)
    cents = {ticker: math.floor(weight * total_cents) for ticker, weight in weights.items()}
    biggest = sorted(weights, key=lambda ticker: (-weights[ticker], ticker))[0]
    cents[biggest] += total_cents - sum(cents.values())
    return {ticker: c / 100 for ticker, c in cents.items()}


@pytest.fixture(autouse=True)
def use_contract_math(request, monkeypatch):
    """Unit and negative tests use the stand-ins; integration tests use the real analysis.py."""
    if request.node.get_closest_marker("integration"):
        return
    monkeypatch.setattr(analysis, "portfolio_return", contract_portfolio_return)
    monkeypatch.setattr(analysis, "final_value", contract_final_value)
    monkeypatch.setattr(analysis, "allocate_dollars", contract_allocate_dollars)


# ---------- test data ----------


def make_stats(ticker, sector, hist_return, volatility):
    return StockStats(
        ticker=ticker,
        name=f"{ticker} Inc.",
        sector=sector,
        start_date="2025-11-18",
        end_date="2026-11-18",
        start_price=100.0,
        end_price=100.0 * (1 + hist_return),
        hist_return=hist_return,
        volatility=volatility,
    )


# Our 15 stocks, with the return and volatility from data/prices.csv rounded to 4 decimals.
# The unit tests below use these numbers, so the expected picks can be checked by hand.
OUR_NUMBERS = [
    make_stats("AAPL", "Technology", 0.3225, 0.2488),
    make_stats("MSFT", "Technology", 0.0378, 0.3394),
    make_stats("NVDA", "Technology", -0.1656, 0.3880),
    make_stats("ORCL", "Technology", -0.4766, 0.6004),
    make_stats("CSCO", "Technology", 0.2793, 0.3714),
    make_stats("JNJ", "Healthcare", 0.3942, 0.2125),
    make_stats("UNH", "Healthcare", 0.1456, 0.3620),
    make_stats("PFE", "Healthcare", 0.1764, 0.2114),
    make_stats("MRK", "Healthcare", 0.4708, 0.3000),
    make_stats("ABBV", "Healthcare", 0.2595, 0.2533),
    make_stats("XOM", "Energy", 0.3848, 0.2741),
    make_stats("CVX", "Energy", 0.3891, 0.2489),
    make_stats("COP", "Energy", 0.5418, 0.3164),
    make_stats("SLB", "Energy", 0.3761, 0.3685),
    make_stats("EOG", "Energy", 0.4096, 0.3058),
]


def tickers(portfolio):
    return [holding.ticker for holding in portfolio.holdings]


def weights(portfolio):
    return [holding.weight for holding in portfolio.holdings]


# ---------- unit: each profile picks the stocks and weights in D7 and D8 ----------


@pytest.mark.unit
def test_conservative_picks_the_calmest_stocks():
    # Lowest volatility: PFE 21.14%, JNJ 21.25%, AAPL 24.88%, CVX 24.89%.
    # Sector leaders: PFE (Healthcare), AAPL (Technology), CVX (Energy); then JNJ is the calmest left.
    portfolio = suggest_portfolio("Conservative", OUR_NUMBERS, 10_000.00)
    assert tickers(portfolio) == ["PFE", "JNJ", "AAPL", "CVX"]
    assert weights(portfolio) == [0.30, 0.25, 0.25, 0.20]


@pytest.mark.unit
def test_balanced_picks_the_best_return_per_risk():
    # Return / volatility: JNJ 1.86, COP 1.71, MRK 1.57, ...; the best Technology stock is AAPL at 1.30.
    portfolio = suggest_portfolio("Balanced", OUR_NUMBERS, 10_000.00)
    assert tickers(portfolio) == ["JNJ", "COP", "MRK", "AAPL"]
    assert weights(portfolio) == [0.35, 0.25, 0.20, 0.20]


@pytest.mark.unit
def test_growth_picks_the_highest_returns():
    # Highest return: COP 54.18%, MRK 47.08%, EOG 40.96%; the best Technology stock is AAPL at 32.25%.
    portfolio = suggest_portfolio("Growth", OUR_NUMBERS, 10_000.00)
    assert tickers(portfolio) == ["COP", "MRK", "EOG", "AAPL"]
    assert weights(portfolio) == [0.40, 0.30, 0.20, 0.10]


@pytest.mark.unit
def test_growth_return_and_dollars_by_hand():
    # 0.40 x 0.5418 + 0.30 x 0.4708 + 0.20 x 0.4096 + 0.10 x 0.3225 = 0.47213
    portfolio = suggest_portfolio("Growth", OUR_NUMBERS, 10_000.00)
    assert portfolio.portfolio_return == pytest.approx(0.47213)
    assert portfolio.final_value == 14_721.30
    assert [holding.dollars for holding in portfolio.holdings] == [4_000.00, 3_000.00, 2_000.00, 1_000.00]


@pytest.mark.unit
@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("amount", [1.00, 1_000.00, 999_999.99])
def test_every_profile_passes_every_hard_rule(profile, amount):
    # 4 different stocks, at least 3 sectors, every weight > 0, weights add up to 1,
    # and the dollars add up to the amount exactly.
    portfolio = suggest_portfolio(profile, OUR_NUMBERS, amount)
    assert check_rules(portfolio) == []
    assert portfolio.profile == profile
    assert portfolio.amount == amount


@pytest.mark.unit
def test_the_3_profiles_give_different_portfolios():
    picks = {profile: frozenset(tickers(suggest_portfolio(profile, OUR_NUMBERS, 1_000.00))) for profile in PROFILES}
    assert len(set(picks.values())) == 3


@pytest.mark.unit
def test_at_least_2_profiles_use_unequal_weights():
    unequal = [profile for profile in PROFILES if len(set(weights(suggest_portfolio(profile, OUR_NUMBERS, 1_000.00)))) > 1]
    assert len(unequal) >= 2


@pytest.mark.unit
def test_a_tie_goes_to_the_ticker_first_a_to_z():
    # AAA and BBB are both Technology with the same volatility, and only one Technology
    # stock gets in. The tie goes to AAA (first A-Z), even though BBB comes first in the list.
    tied = [
        make_stats("BBB", "Technology", 0.10, 0.20),
        make_stats("AAA", "Technology", 0.10, 0.20),
        make_stats("CCC", "Healthcare", 0.10, 0.10),
        make_stats("FFF", "Healthcare", 0.10, 0.12),
        make_stats("DDD", "Energy", 0.10, 0.15),
    ]
    assert tickers(suggest_portfolio("Conservative", tied, 1_000.00)) == ["CCC", "FFF", "DDD", "AAA"]


@pytest.mark.unit
@pytest.mark.parametrize("profile", PROFILES)
def test_a_full_tie_is_ranked_a_to_z_in_every_profile(profile):
    # Every stock has the same return and volatility, so only the tickers decide.
    same = [make_stats(ticker, sector, 0.10, 0.20) for ticker, sector in
            [("EEE", "Energy"), ("CCC", "Healthcare"), ("BBB", "Technology"), ("AAA", "Technology"), ("DDD", "Energy")]]
    # Sector leaders A-Z: AAA (Technology), CCC (Healthcare), DDD (Energy); then BBB is next A-Z.
    assert tickers(suggest_portfolio(profile, same, 1_000.00)) == ["AAA", "BBB", "CCC", "DDD"]


@pytest.mark.unit
def test_pick_four_takes_3_sector_leaders_then_the_best_left():
    ranked = [
        make_stats("T1", "Technology", 0.0, 0.1),
        make_stats("T2", "Technology", 0.0, 0.1),
        make_stats("H1", "Healthcare", 0.0, 0.1),
        make_stats("T3", "Technology", 0.0, 0.1),
        make_stats("E1", "Energy", 0.0, 0.1),
    ]
    # Leaders in rank order: T1, H1, E1. The best stock left is T2. The result keeps the rank order.
    assert [stock.ticker for stock in pick_four(ranked)] == ["T1", "T2", "H1", "E1"]


@pytest.mark.unit
def test_explain_names_the_4_stocks_in_3_sentences_or_fewer():
    for profile in PROFILES:
        portfolio = suggest_portfolio(profile, OUR_NUMBERS, 1_000.00)
        for ticker in tickers(portfolio):
            assert ticker in portfolio.why_selected
        for text in (portfolio.why_selected, portfolio.profile_effect):
            assert text.count(". ") <= 2  # at most 3 sentences (Risk watch)


@pytest.mark.unit
def test_explain_shows_the_numbers_that_mattered():
    conservative = suggest_portfolio("Conservative", OUR_NUMBERS, 1_000.00)
    assert "PFE (21.14% volatility)" in conservative.why_selected
    growth = suggest_portfolio("Growth", OUR_NUMBERS, 1_000.00)
    assert "COP (54.18% return)" in growth.why_selected
    assert "40%, 30%, 20%, and 10%" in growth.profile_effect


# ---------- unit: suggest_portfolio with a made-up profile ----------


class FixedStrategy(ProfileStrategy):
    """A made-up profile that always picks AAPL, JNJ, CVX, XOM at 10/40/20/30."""

    name = "Fixed"

    def select(self, stats):
        return {"AAPL": 0.10, "JNJ": 0.40, "CVX": 0.20, "XOM": 0.30}

    def explain(self, stats, weights):
        return ("Made-up reason.", "Made-up effect.")


@pytest.mark.unit
def test_suggest_portfolio_copies_each_stocks_facts(monkeypatch):
    monkeypatch.setitem(strategy.STRATEGIES, "Fixed", FixedStrategy())
    portfolio = suggest_portfolio("Fixed", OUR_NUMBERS, 10_000.00)
    assert portfolio.holdings[0] == Holding(
        ticker="JNJ", name="JNJ Inc.", sector="Healthcare", weight=0.40, dollars=4_000.00, hist_return=0.3942
    )
    assert portfolio.why_selected == "Made-up reason."
    assert portfolio.profile_effect == "Made-up effect."


@pytest.mark.unit
def test_holdings_go_from_biggest_weight_to_smallest(monkeypatch):
    monkeypatch.setitem(strategy.STRATEGIES, "Fixed", FixedStrategy())
    assert tickers(suggest_portfolio("Fixed", OUR_NUMBERS, 10_000.00)) == ["JNJ", "XOM", "CVX", "AAPL"]


@pytest.mark.unit
def test_dollars_add_up_to_the_amount_exactly_with_leftover_cents():
    # $333.33 does not split evenly by 30/25/25/20, so allocate_dollars has leftover cents to place.
    portfolio = suggest_portfolio("Conservative", OUR_NUMBERS, 333.33)
    assert round(sum(holding.dollars for holding in portfolio.holdings) * 100) == 33_333
    assert check_rules(portfolio) == []


# ---------- unit: register_strategy (D20) ----------


class EqualStrategy(ProfileStrategy):
    """A made-up new profile: the first stocks A-Z that cover 3 sectors, at 25% each."""

    name = "Equal"

    def select(self, stats):
        chosen = pick_four(sorted(stats, key=lambda stock: stock.ticker))
        return {stock.ticker: 0.25 for stock in chosen}

    def explain(self, stats, weights):
        return ("The first stocks A-Z from 3 sectors.", "Every stock gets the same share.")


@pytest.mark.unit
def test_a_registered_strategy_gives_a_valid_portfolio(monkeypatch):
    monkeypatch.setattr(strategy, "STRATEGIES", dict(STRATEGIES))  # keep the real dict unchanged
    register_strategy("Equal", EqualStrategy())
    portfolio = suggest_portfolio("Equal", OUR_NUMBERS, 1_000.00)
    assert portfolio.profile == "Equal"
    assert check_rules(portfolio) == []


# ---------- unit: check_rules on hand-made portfolios ----------


def make_holding(ticker, sector, weight, dollars):
    return Holding(ticker=ticker, name=f"{ticker} Inc.", sector=sector, weight=weight, dollars=dollars, hist_return=0.1)


def make_portfolio(holdings, amount=1_000.00):
    return Portfolio(
        profile="Fixed",
        amount=amount,
        holdings=tuple(holdings),
        portfolio_return=0.1,
        final_value=round(amount * 1.1, 2),
        why_selected="Made-up reason.",
        profile_effect="Made-up effect.",
    )


GOOD_HOLDINGS = [
    make_holding("AAA", "Technology", 0.40, 400.00),
    make_holding("BBB", "Technology", 0.30, 300.00),
    make_holding("CCC", "Healthcare", 0.20, 200.00),
    make_holding("DDD", "Energy", 0.10, 100.00),
]


@pytest.mark.unit
def test_a_good_portfolio_breaks_no_rules():
    assert check_rules(make_portfolio(GOOD_HOLDINGS)) == []


@pytest.mark.unit
def test_tiny_float_noise_is_not_a_broken_rule():
    # 0.1 + 0.2 is 0.30000000000000004 in Python; that must still count as exact.
    holdings = [
        make_holding("AAA", "Technology", 0.1, 0.10),
        make_holding("BBB", "Technology", 0.2, 0.20),
        make_holding("CCC", "Healthcare", 0.3, 0.30),
        make_holding("DDD", "Energy", 0.4, 0.40),
    ]
    assert check_rules(make_portfolio(holdings, amount=1.00)) == []


# ---------- negative: bad input gives a clear error, not a wrong answer ----------


@pytest.mark.negative
def test_three_stocks_is_a_broken_rule():
    broken = check_rules(make_portfolio(GOOD_HOLDINGS[:3], amount=900.00))
    assert any("exactly 4 stocks" in message for message in broken)


@pytest.mark.negative
def test_the_same_stock_twice_is_a_broken_rule():
    holdings = GOOD_HOLDINGS[:3] + [make_holding("AAA", "Energy", 0.10, 100.00)]
    broken = check_rules(make_portfolio(holdings))
    assert any("more than once" in message for message in broken)


@pytest.mark.negative
def test_two_sectors_is_a_broken_rule():
    holdings = GOOD_HOLDINGS[:3] + [make_holding("DDD", "Healthcare", 0.10, 100.00)]
    assert check_rules(make_portfolio(holdings)) == ["A portfolio needs at least 3 sectors, but this one has 2."]


@pytest.mark.negative
def test_a_zero_weight_is_a_broken_rule():
    holdings = [
        make_holding("AAA", "Technology", 0.50, 500.00),
        make_holding("BBB", "Technology", 0.30, 300.00),
        make_holding("CCC", "Healthcare", 0.20, 200.00),
        make_holding("DDD", "Energy", 0.0, 0.00),
    ]
    assert check_rules(make_portfolio(holdings)) == ["Every weight must be more than 0, but DDD has 0.0."]


@pytest.mark.negative
def test_weights_that_do_not_add_up_to_1_are_a_broken_rule():
    holdings = GOOD_HOLDINGS[:3] + [make_holding("DDD", "Energy", 0.20, 100.00)]
    assert check_rules(make_portfolio(holdings)) == ["The weights must add up to 1, but they add up to 1.100000."]


@pytest.mark.negative
def test_dollars_one_cent_off_are_a_broken_rule():
    holdings = GOOD_HOLDINGS[:3] + [make_holding("DDD", "Energy", 0.10, 99.99)]
    assert check_rules(make_portfolio(holdings)) == [
        "The dollars must add up to the amount exactly ($1,000.00), but they add up to $999.99."
    ]


@pytest.mark.negative
def test_an_unknown_profile_gives_a_clear_error():
    with pytest.raises(ValueError, match="Unknown risk profile"):
        suggest_portfolio("Aggressive", OUR_NUMBERS, 1_000.00)


@pytest.mark.negative
def test_fewer_than_3_sectors_in_the_data_gives_a_clear_error():
    two_sectors = [stock for stock in OUR_NUMBERS if stock.sector != "Energy"]
    with pytest.raises(ValueError, match="At least 3 sectors"):
        suggest_portfolio("Growth", two_sectors, 1_000.00)


@pytest.mark.negative
def test_fewer_than_4_stocks_gives_a_clear_error():
    with pytest.raises(ValueError, match="At least 4 different stocks"):
        suggest_portfolio("Growth", OUR_NUMBERS[:3], 1_000.00)


@pytest.mark.negative
def test_balanced_refuses_a_volatility_of_zero():
    flat = OUR_NUMBERS[:-1] + [make_stats("EOG", "Energy", 0.10, 0.0)]
    with pytest.raises(ValueError, match="volatility"):
        suggest_portfolio("Balanced", flat, 1_000.00)


@pytest.mark.negative
def test_register_strategy_refuses_bad_input(monkeypatch):
    monkeypatch.setattr(strategy, "STRATEGIES", dict(STRATEGIES))
    with pytest.raises(ValueError, match="already exists"):
        register_strategy("Growth", strategy.GrowthStrategy())
    with pytest.raises(ValueError, match="must match"):
        register_strategy("Other", EqualStrategy())
    with pytest.raises(TypeError):
        register_strategy("Equal", "not a strategy")


class TwoSectorStrategy(ProfileStrategy):
    """A made-up broken profile: 4 stocks from only 2 sectors."""

    name = "TwoSector"

    def select(self, stats):
        return {"AAPL": 0.25, "MSFT": 0.25, "JNJ": 0.25, "PFE": 0.25}

    def explain(self, stats, weights):
        return ("Made-up reason.", "Made-up effect.")


@pytest.mark.negative
def test_a_portfolio_that_breaks_a_rule_never_leaves_suggest_portfolio(monkeypatch):
    # check_rules is the last step, so a broken strategy gives a clear error, not a bad result.
    monkeypatch.setattr(strategy, "STRATEGIES", dict(STRATEGIES))
    register_strategy("TwoSector", TwoSectorStrategy())
    with pytest.raises(ValueError, match="breaks a rule: A portfolio needs at least 3 sectors"):
        suggest_portfolio("TwoSector", OUR_NUMBERS, 1_000.00)


# ---------- regression: a result that must not change ----------


@pytest.mark.regression
@pytest.mark.parametrize("profile", PROFILES)
def test_same_input_gives_the_same_portfolio_in_any_order(profile):
    # The order of the input list must not matter, and every run must match.
    first = suggest_portfolio(profile, OUR_NUMBERS, 2_500.00)
    assert suggest_portfolio(profile, OUR_NUMBERS, 2_500.00) == first
    assert suggest_portfolio(profile, list(reversed(OUR_NUMBERS)), 2_500.00) == first


# ---------- integration: our saved data and Henry's real analysis.py ----------


def real_portfolio(profile, amount):
    """Build a portfolio from data/ with the real analysis.py; skip until H3 and H4 are merged."""
    try:
        return suggest_portfolio(profile, analysis.load_stock_stats(), amount)
    except NotImplementedError:
        pytest.skip("waits for H3 (data_loader.py) and H4 (analysis.py) to be merged")


@pytest.mark.integration
@pytest.mark.parametrize("profile", PROFILES)
def test_real_data_passes_every_hard_rule(profile):
    for amount in (1.00, 1_000.00, 999_999.99):
        assert check_rules(real_portfolio(profile, amount)) == []


@pytest.mark.integration
def test_real_data_gives_3_different_portfolios():
    picks = {frozenset(tickers(real_portfolio(profile, 1_000.00))) for profile in PROFILES}
    assert len(picks) == 3


@pytest.mark.integration
def test_real_data_picks_match_d7_and_d8():
    assert tickers(real_portfolio("Conservative", 1_000.00)) == ["PFE", "JNJ", "AAPL", "CVX"]
    assert tickers(real_portfolio("Balanced", 1_000.00)) == ["JNJ", "COP", "MRK", "AAPL"]
    assert tickers(real_portfolio("Growth", 1_000.00)) == ["COP", "MRK", "EOG", "AAPL"]
