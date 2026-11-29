"""Logic layer: risk-profile strategies, using the Strategy design pattern (owner: Chelsea).

Each risk profile is one class with the same two methods (select and explain),
so suggest_portfolio can use any profile without a chain of if/else.
See the src/strategy.py section of CONTRACT.md and Decisions D7, D8, D12, and D20.

The rules in one place (D7 and D8):
- Every profile ranks all the stocks by its own score; a tie goes to the ticker
  that comes first A-Z.
  Conservative: lowest volatility first (the calmest stocks).
  Balanced: highest return per unit of risk first (historical return / volatility).
  Growth: highest historical return first.
- Picking the 4 stocks is the same for every profile: take the best-ranked stock
  of each sector, keep the 3 best of those (so 3 different sectors), then add the
  best-ranked stock that is left, from any sector.
- Weights (here, the percent of the money given to one stock) go by rank:
  Conservative 30/25/25/20 (almost even), Balanced 35/25/20/20, Growth 40/30/20/10
  (the more risk a profile accepts, the more money its top stock gets).
"""

from abc import ABC, abstractmethod
from collections.abc import Callable

from src import analysis  # suggest_portfolio uses allocate_dollars, portfolio_return, final_value
from src.models import Holding, Portfolio, StockStats

WEIGHT_TOLERANCE = 1e-6  # the weights must add up to 1 within this (CONTRACT.md)
MIN_SECTORS = 3  # hard rule: at least 3 sectors


class ProfileStrategy(ABC):
    """The interface every risk profile follows."""

    name: str  # "Conservative", "Balanced", or "Growth"

    @abstractmethod
    def select(self, stats: list[StockStats]) -> dict[str, float]:
        """Return {ticker: weight} for exactly 4 tickers; the weights add up to 1."""

    @abstractmethod
    def explain(self, stats: list[StockStats], weights: dict[str, float]) -> tuple[str, str]:
        """Return (why_selected, profile_effect) as short plain-English texts."""


# ---------- shared helpers: the steps every profile uses ----------


def return_per_risk(stock: StockStats) -> float:
    """Balanced's score: historical return / volatility (more return for each unit of risk).

    Raises ValueError if volatility is 0 or less, because we cannot divide by it.
    """
    if stock.volatility <= 0:
        raise ValueError(f"{stock.ticker} has a volatility of {stock.volatility}; it must be more than 0")
    return stock.hist_return / stock.volatility


def pick_four(ranked: list[StockStats]) -> list[StockStats]:
    """Pick 4 different stocks from at least 3 sectors, keeping the ranked order.

    ranked must already be sorted best first. Step 1: the best stock of each
    sector, and keep the 3 best of those. Step 2: the best stock that is left,
    from any sector. Raises ValueError if there are fewer than 4 stocks or
    fewer than 3 sectors.
    """
    if len({stock.ticker for stock in ranked}) < 4:
        raise ValueError("At least 4 different stocks are needed to build a portfolio.")

    leaders: list[StockStats] = []
    for stock in ranked:
        if stock.sector not in {leader.sector for leader in leaders}:
            leaders.append(stock)
    if len(leaders) < MIN_SECTORS:
        raise ValueError(f"At least {MIN_SECTORS} sectors are needed, but the data has {len(leaders)}.")

    chosen = leaders[:MIN_SECTORS]
    chosen_tickers = {stock.ticker for stock in chosen}
    chosen.append(next(stock for stock in ranked if stock.ticker not in chosen_tickers))

    position = {stock.ticker: index for index, stock in enumerate(ranked)}
    return sorted(chosen, key=lambda stock: position[stock.ticker])


def weights_by_rank(chosen: list[StockStats], rank_weights: tuple[float, ...]) -> dict[str, float]:
    """Give the first stock the first weight, the second stock the second weight, and so on."""
    return {stock.ticker: weight for stock, weight in zip(chosen, rank_weights)}


def describe(stocks: list[StockStats], number: Callable[[StockStats], str]) -> str:
    """Write 'AAA (1.00%), BBB (2.00%), and CCC (3.00%)' for the texts in explain()."""
    parts = [f"{stock.ticker} ({number(stock)})" for stock in stocks]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + ", and " + parts[-1]


def percents(rank_weights: tuple[float, ...]) -> str:
    """Write (0.4, 0.3, 0.2, 0.1) as '40%, 30%, 20%, and 10%'."""
    parts = [f"{weight:.0%}" for weight in rank_weights]
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def chosen_in_rank_order(
    stats: list[StockStats],
    weights: dict[str, float],
    ranked: Callable[[list[StockStats]], list[StockStats]],
) -> list[StockStats]:
    """The stocks in weights, in the order the profile ranked them."""
    return [stock for stock in ranked(stats) if stock.ticker in weights]


# ---------- the 3 risk profiles (D7, D8, D12) ----------


class ConservativeStrategy(ProfileStrategy):
    """Conservative: smaller price swings matter more than a high return."""

    name = "Conservative"
    rank_weights = (0.30, 0.25, 0.25, 0.20)

    @staticmethod
    def ranked(stats: list[StockStats]) -> list[StockStats]:
        """Lowest volatility first; a tie goes to the ticker A-Z."""
        return sorted(stats, key=lambda stock: (stock.volatility, stock.ticker))

    def select(self, stats: list[StockStats]) -> dict[str, float]:
        return weights_by_rank(pick_four(self.ranked(stats)), self.rank_weights)

    def explain(self, stats: list[StockStats], weights: dict[str, float]) -> tuple[str, str]:
        chosen = chosen_in_rank_order(stats, weights, self.ranked)
        why = (
            f"We ranked all {len(stats)} stocks by volatility (how much the price moved up and down "
            f"in the year). We took the calmest stock from 3 different sectors, then the next calmest "
            f"stock left: {describe(chosen, lambda stock: f'{stock.volatility:.2%} volatility')}."
        )
        effect = (
            "Conservative means smaller swings matter more than a high return, so we chose by low "
            f"volatility and spread the money almost evenly: {percents(self.rank_weights)}, "
            "from the calmest stock down."
        )
        return why, effect


class BalancedStrategy(ProfileStrategy):
    """Balanced: a good return without too much risk."""

    name = "Balanced"
    rank_weights = (0.35, 0.25, 0.20, 0.20)

    @staticmethod
    def ranked(stats: list[StockStats]) -> list[StockStats]:
        """Highest return per unit of risk first; a tie goes to the ticker A-Z."""
        return sorted(stats, key=lambda stock: (-return_per_risk(stock), stock.ticker))

    def select(self, stats: list[StockStats]) -> dict[str, float]:
        return weights_by_rank(pick_four(self.ranked(stats)), self.rank_weights)

    def explain(self, stats: list[StockStats], weights: dict[str, float]) -> tuple[str, str]:
        chosen = chosen_in_rank_order(stats, weights, self.ranked)
        why = (
            f"We ranked all {len(stats)} stocks by return per unit of risk (historical return "
            f"divided by volatility). We took the best stock from 3 different sectors, then the "
            f"next best stock left: {describe(chosen, lambda stock: f'score {return_per_risk(stock):.2f}')}."
        )
        effect = (
            "Balanced means a good return without too much risk, so it looks at return and "
            f"volatility together. The best-scoring stock gets the most: {percents(self.rank_weights)}."
        )
        return why, effect


class GrowthStrategy(ProfileStrategy):
    """Growth: bigger price swings are fine for a chance at a higher return."""

    name = "Growth"
    rank_weights = (0.40, 0.30, 0.20, 0.10)

    @staticmethod
    def ranked(stats: list[StockStats]) -> list[StockStats]:
        """Highest historical return first; a tie goes to the ticker A-Z."""
        return sorted(stats, key=lambda stock: (-stock.hist_return, stock.ticker))

    def select(self, stats: list[StockStats]) -> dict[str, float]:
        return weights_by_rank(pick_four(self.ranked(stats)), self.rank_weights)

    def explain(self, stats: list[StockStats], weights: dict[str, float]) -> tuple[str, str]:
        chosen = chosen_in_rank_order(stats, weights, self.ranked)
        why = (
            f"We ranked all {len(stats)} stocks by historical return. We took the top stock from "
            f"3 different sectors, then the next highest return left: "
            f"{describe(chosen, lambda stock: f'{stock.hist_return:.2%} return')}."
        )
        effect = (
            "Growth means bigger price swings are fine for a chance at a higher return, so we chose "
            f"by return only and put the most money in the top stock: {percents(self.rank_weights)}."
        )
        return why, effect


# Every subclass above defines both methods, so Python lets us create them here.
STRATEGIES: dict[str, ProfileStrategy] = {
    "Conservative": ConservativeStrategy(),
    "Balanced": BalancedStrategy(),
    "Growth": GrowthStrategy(),
}


def register_strategy(name: str, strategy: ProfileStrategy) -> None:
    """Add a new risk profile without changing any other code (D20, proposed).

    To add a profile: write one new ProfileStrategy class, then call
    register_strategy("MyProfile", MyProfileStrategy()) once, below STRATEGIES.
    Raises TypeError if strategy is not a ProfileStrategy, and ValueError if the
    name is taken or does not match strategy.name.
    """
    if not isinstance(strategy, ProfileStrategy):
        raise TypeError(f"{strategy!r} is not a ProfileStrategy")
    if name != strategy.name:
        raise ValueError(f"The name {name!r} must match the strategy's own name {strategy.name!r}.")
    if name in STRATEGIES:
        raise ValueError(f"A strategy named {name!r} already exists.")
    STRATEGIES[name] = strategy


def suggest_portfolio(profile: str, stats: list[StockStats], amount: float) -> Portfolio:
    """Build the suggested Portfolio for one risk profile and amount.

    Steps: pick STRATEGIES[profile], get the weights with select(), then use
    analysis.allocate_dollars, analysis.portfolio_return, analysis.final_value,
    and explain() to fill in the Portfolio.
    The holdings are listed from the biggest weight to the smallest; equal weights
    keep the order select() gave them (the profile's ranking), so the table matches
    the explain() text and the same input always gives the same order.

    Raises ValueError if profile is not one of the keys in STRATEGIES, or if the
    finished portfolio breaks a hard rule (check_rules runs last).
    """
    if profile not in STRATEGIES:
        raise ValueError(f"Unknown risk profile {profile!r}; use one of {', '.join(STRATEGIES)}")
    strategy = STRATEGIES[profile]

    weights = strategy.select(stats)
    by_ticker = {stock.ticker: stock for stock in stats}
    returns = {ticker: by_ticker[ticker].hist_return for ticker in weights}

    dollars = analysis.allocate_dollars(weights, amount)
    port_return = analysis.portfolio_return(weights, returns)
    why_selected, profile_effect = strategy.explain(stats, weights)

    order = sorted(weights, key=lambda ticker: -weights[ticker])  # sorted() keeps ties in place
    holdings = tuple(
        Holding(
            ticker=ticker,
            name=by_ticker[ticker].name,
            sector=by_ticker[ticker].sector,
            weight=weights[ticker],
            dollars=dollars[ticker],
            hist_return=by_ticker[ticker].hist_return,
        )
        for ticker in order
    )
    portfolio = Portfolio(
        profile=strategy.name,
        amount=amount,
        holdings=holdings,
        portfolio_return=port_return,
        final_value=analysis.final_value(amount, port_return),
        why_selected=why_selected,
        profile_effect=profile_effect,
    )

    # The last check before the app shows anything: a portfolio that breaks a hard
    # rule (for example from a new strategy added with register_strategy) never leaves here.
    broken = check_rules(portfolio)
    if broken:
        raise ValueError(f"The {strategy.name} portfolio breaks a rule: " + " ".join(broken))
    return portfolio


def check_rules(portfolio: Portfolio) -> list[str]:
    """Return a list of the hard rules (CONTRACT.md) that portfolio breaks.

    An empty list means every rule passes. This checks the rules that one
    portfolio can break on its own: 4 different tickers, at least 3 sectors,
    every weight above 0, weights that add up to 1, and dollars that add up to
    the amount exactly. The rules that compare several portfolios (the same input
    gives the same output, the 3 profiles differ, at least 2 profiles use unequal
    weights) are checked in tests/test_strategy.py.
    """
    broken = []
    holdings = portfolio.holdings

    if len(holdings) != 4:
        broken.append(f"A portfolio needs exactly 4 stocks, but this one has {len(holdings)}.")

    tickers = [holding.ticker for holding in holdings]
    if len(set(tickers)) != len(tickers):
        broken.append("The same stock appears more than once; all 4 stocks must be different.")

    sectors = {holding.sector for holding in holdings}
    if len(sectors) < 3:
        broken.append(f"A portfolio needs at least 3 sectors, but this one has {len(sectors)}.")

    for holding in holdings:
        if not holding.weight > 0:
            broken.append(f"Every weight must be more than 0, but {holding.ticker} has {holding.weight}.")

    total_weight = sum(holding.weight for holding in holdings)
    if abs(total_weight - 1) > WEIGHT_TOLERANCE:
        broken.append(f"The weights must add up to 1, but they add up to {total_weight:.6f}.")

    # Compare whole cents, so float noise such as 0.1 + 0.2 never counts as a broken rule.
    total_cents = round(sum(holding.dollars for holding in holdings) * 100)
    if total_cents != round(portfolio.amount * 100):
        broken.append(
            f"The dollars must add up to the amount exactly (${portfolio.amount:,.2f}), "
            f"but they add up to ${total_cents / 100:,.2f}."
        )

    return broken
