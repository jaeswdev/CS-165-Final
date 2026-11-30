"""presentation layer: the streamlit screens
runs with: streamlit run app.py
should be the only file that imports streamlit
only demonstrates every check and every numbers that comes from 
the src modules below.
"""

import pandas as pd
import streamlit as st

from src import analysis, comparison, strategy, validation
NOTICE = (
    "Educational only: this is not financial advice, it makes no trades, "
    "and past returns do not guarantee future results."
)

def pct(fraction: float) -> str:
    """0.1234 ->"12.34%" (CONTRACT.md format)."""
    return f"{fraction * 100:.2f}%"

def money(dollars: float) -> str:
    """1234.5 -> "$1,234.50"; a negative amount -> "1,234.50"."""
    sign = "-" if dollars < 0 else ""
    return f"{sign}${abs(dollars):,.2f}"

@st.cache_data
def get_stock_stats():
    """Load the save data once, not on every click."""
    return analysis.load_stock_stats()

st.set_page_config(page_title="Stock Portfolio Suggestion Engine")
st.title("Stock Portfolio Suggestion Engine")
st.write("Type an amount and pick a risk profile. The app looks at one year of the past "
         "prices and suggests 4 stocks, so you can see how return, risk, and "
         "diversification fit together. "
    )
st.info(NOTICE)
amount_text = st.text_input("How much would you invest? (US dollars)", placeholder="for example 10,000")
profile_choice = st.selectbox(
    "Risk profile",
    options=validation.PROFILES,
    index=None,
    placeholder="Choose a risk profile",
)

if st.button("Suggest my portfolio", type="primary"):
    amount, amount_error = validation.parse_amount(amount_text)
    profile, profile_error = validation.validate_profile(profile_choice)
    if amount_error:
        st.error(amount_error)
    if profile_error:
        st.error(profile_error)
    if amount_error or profile_error:
        st.stop()
    try:
        stats = get_stock_stats()
    except analysis.DataError as error:
        st.error(f"Sorry, the stock data could not be loaded: {error}")
        st.stop()

    try:
        portfolio = strategy.suggest_portfolio(profile, stats, amount)
    except ValueError as error:
        st.error(f"Sorry, a portfolio could not be built from our data: {error}")
        st.stop()
    chosen = {holding.ticker for holding in portfolio.holdings}
    st.subheader("Stock analysis: all stocks, past year")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    
                    "Chosen": "✓" if s.ticker in chosen else "",
                    "Ticker": s.ticker,
                    "Company": s.name,
                    "Sector": s.sector,
                    "Historical return": pct(s.hist_return),
                }
                for s in stats
            ]
        ),
        hide_index=True,
        key="stock_table",
    )
    st.subheader(f"Your suggested portfolio ({profile})")
    rows = [
        {
            "Ticker": h.ticker,
            "Company": h.name,
            "Sector": h.sector,
            "Weight": pct(h.weight),
            "Dollars": money(h.dollars),
            "Historical return": pct(h.hist_return),
        }
        for h in portfolio.holdings
    ]
    st.dataframe(pd.DataFrame(rows), hide_index = True, key = "suggestion_table")
    st.write(
        f"**Total:** {pct(sum(h.weight for h in portfolio.holdings))} · "
        f"{money(sum(h.dollars for h in portfolio.holdings))}"
    )
    col1, col2 = st.columns(2)
    col1.metric("Portfolio return (past year)", pct(portfolio.portfolio_return))
    col2.metric("Estimated value after one year", money(portfolio.final_value))
    
    st.subheader("Why these stocks")
    st.write(portfolio.why_selected)
    st.subheader("How your risk profile changed this")
    st.write(portfolio.profile_effect)
    
    result = comparison.compare_equal_weight(portfolio)
    st.subheader("Compared with an equal split (25% each)")
    st.dataframe(
        pd.DataFrame(
            [
                {"Portfolio": "Our suggestion", "Return": pct(result.suggested_return),
                "Estimated final value": money(result.suggested_final_value)},
                {"Portfolio": "Equal weight (25% each)", "Return": pct(result.equal_return),
                "Estimated final value": money(result.equal_final_value)},
            ]
        ),
        hide_index=True,
        key="comparison_table",
    )
    st.write(f"Difference in final value: **{money(result.difference)}**")
    
    scenario = comparison.decline_scenario(portfolio, 0.10)
    st.subheader("If all 4 stocks fall 10%")
    col3, col4 = st.columns(2)
    col3.metric("Estimated loss", money(scenario.loss))
    col4.metric("Remaining value", money(scenario.remaining_value))
    st.caption(
        "When every stock falls by the same amount, the weights do not matter: the "
        "whole portfolio falls 10%. Diversification helps when stocks move differently."
    )
    
    st.caption(
        f"Data: Yahoo Finance through yfinance, adjusted closing prices, "
        f"{stats[0].start_date} to {stats[0].end_date}, {len(stats)} stocks. See data/README.md"
    )