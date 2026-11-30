"""test for app.py 
runs the app.py like a user would: type, choose, click, then read the screen
"""
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src import analysis, strategy
from src.models import Holding, Portfolio

APP = str(Path(__file__).resolve().parent.parent/"app.py")
TIMEOUT = 30

def fake_suggest_portfolio(profile, stats, amount):
    """A fixed, valid portfolio: 4 stocks, 3 sectors, weights add up to 1."""
    weights = {"AAPL": 0.40, "JNJ": 0.30, "XOM": 0.20, "MSFT": 0.10}
    by_ticker = {s.ticker: s for s in stats}
    returns = {t: by_ticker[t].hist_return for t in weights}
    dollars = analysis.allocate_dollars(weights, amount)
    port_return = analysis.portfolio_return(weights, returns)
    holdings = tuple(
        Holding(t, by_ticker[t].name, by_ticker[t].sector, w, dollars[t], returns[t])
        for t, w in weights.items()
    )
    return Portfolio(
        profile = profile,
        amount = amount,
        holdings = holdings,
        portfolio_return = port_return,
        final_value = analysis.final_value(amount, port_return),
        why_selected = "Test: why these stocks.",
        profile_effect = "Test: how the profile changed this.",
    )
    
def run_app(amount: str, profile: str | None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout = TIMEOUT).run()
    at.text_input[0].input(amount)
    if profile is not None:
        at.selectbox[0].select(profile)
    at.button[0].click().run()
    return at
    
@pytest.mark.negative
def test_blank_amount_shows_the_blank_message():
    at = run_app("", "Growth")
    assert[e.value for e in at.error] == ["Please enter an investment amount."]
    assert len(at.dataframe) == 0
    
@pytest.mark.negative
def test_text_amount_and_no_profile_show_both_messages():
    at = run_app("abc", None)
    assert [e.value for e in at.error] == ["Please enter a number, like 1000 or 1,000.50.",
    "Please choose Conservative, Balanced, or Growth.",]
    assert len(at.dataframe) == 0

@pytest.mark.acceptance
def test_valid_input_shows_four_stocks_and_every_section(monkeypatch):
    monkeypatch.setattr(strategy, "suggest_portfolio", fake_suggest_portfolio)
    at = run_app("$10,000", "Balanced")
    assert len(at.error) == 0
    assert len(at.exception) == 0
    assert len(at.dataframe[1].value) == 4
    assert len(at.dataframe[0].value) == 15
    headers = [h.value for h in at.subheader]
    assert "Why these stocks" in headers
    assert "If all 4 stocks fall 10%" in headers
    remaining = [m.value for m in at.metric if m.label == "Remaining value"]
    assert remaining == ["$9,000.00"]
@pytest.mark.unit
def test_profile_options_come_from_validation():
    
    at = AppTest.from_file(APP, default_timeout = TIMEOUT).run()
    assert tuple(at.selectbox[0].options) == ("Conservative", "Balanced", "Growth")

@pytest.mark.negative
def test_data_error_shows_a_message_and_no_portfolio(monkeypatch):
    def broken_data(*args, **kwargs):
        raise analysis.DataError("Missing data file: data/prices.csv")

    st.cache_data.clear()  # otherwise the data cached by an earlier test hides the error
    monkeypatch.setattr(analysis, "load_stock_stats", broken_data)
    at = run_app("10000", "Growth")
    assert len(at.error) == 1
    assert "Missing data file" in at.error[0].value
    assert len(at.dataframe) == 0
    assert len(at.exception) == 0


@pytest.mark.negative
def test_strategy_value_error_shows_a_message_and_no_portfolio(monkeypatch):
    def broken_strategy(profile, stats, amount):
        raise ValueError("fewer than 3 sectors in the data")

    monkeypatch.setattr(strategy, "suggest_portfolio", broken_strategy)
    at = run_app("10000", "Growth")
    assert len(at.error) == 1
    assert "fewer than 3 sectors" in at.error[0].value
    assert len(at.dataframe) == 0
    assert len(at.exception) == 0
