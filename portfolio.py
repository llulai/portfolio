from collections import defaultdict
from typing import Literal

type Symbol = str
type Price = float


class Stock:
    def __init__(self, symbol: Symbol, price: Price):
        self.symbol = symbol
        self.price = price

    def set_price(self, current_price: float):
        self.price = current_price


type Shares = float
type Proportion = float
type CurrentAllocation = defaultdict[Symbol, Shares]
type TargetAllocation = dict[Symbol, Proportion]
type TransactionType = Literal["buy", "sell"]
type ExpectedTransactions = set[tuple[Symbol, TransactionType, Shares]]
type Market = dict[Symbol, Stock]


class Portfolio:
    def __init__(self, market: Market):

        # represents the stocks in the market
        self.market = market

        # it represents the proportion of stocks
        # that are currently in the portfolio
        # key: stock label
        # value: how many stocks the portfolio has
        self.current_allocation: CurrentAllocation = defaultdict(lambda: 0)

        # it represents the target allocation
        # key: stock label
        # value: how much % of this stock the
        # portfolio aims for
        self.target_allocation: TargetAllocation = {}

    @property
    def total_value(self) -> float:
        return sum(
            self.market[symbol].price * shares
            for (symbol, shares) in self.current_allocation.items()
        )

    def stock_bought(self, symbol: Symbol, bought_shares: float) -> None:
        if symbol not in self.market:
            raise KeyError(f"{symbol} is not in the market")

        self.current_allocation[symbol] += bought_shares

    def stock_sold(self, symbol: Symbol, sold_shares: float) -> None:
        if symbol not in self.market:
            raise KeyError(f"{symbol} is not in the market")

        if symbol not in self.current_allocation:
            raise KeyError(f"{symbol} is not in the portfolio")

        if self.current_allocation[symbol] - sold_shares < 0:
            raise ValueError(f"Not enough shares of {symbol} in the portfolio")

        self.current_allocation[symbol] -= sold_shares

    def set_target_allocation(self, allocation: TargetAllocation) -> None:

        # it must have at least one item
        if len(allocation) == 0:
            raise ValueError("Target allocation must have at least one item")

        # all stocks must be in the market
        not_in_market = set(allocation.keys()).difference(self.market.keys())
        if not_in_market:
            raise KeyError(
                f"{", ".join(not_in_market)} stock{"s are" if len(not_in_market) > 1 else " is"} not in the market"
            )

        # verify target adds to 100%
        target_allocation_value = sum(allocation.values())
        if target_allocation_value != 1:
            raise ValueError(
                f"Target allocation must add to 100%, it is {int( 100 * target_allocation_value)}%"
            )

        self.target_allocation = allocation

    def rebalance(self) -> ExpectedTransactions:
        if not self.target_allocation:
            raise RuntimeError("target_allocation hasn't been set yet")

        total_value = self.total_value
        transactions: ExpectedTransactions = set()

        symbols = set(self.current_allocation.keys()).union(
            set(self.target_allocation.keys())
        )

        for symbol in symbols:
            stock_price = self.market[symbol].price
            current_investment = stock_price * self.current_allocation[symbol]
            target_investment = self.target_allocation.get(symbol, 0) * total_value
            diff_shares = (current_investment - target_investment) / stock_price
            if diff_shares != 0:
                transaction_type = "sell" if diff_shares > 0 else "buy"
                transactions.add((symbol, transaction_type, abs(diff_shares)))

        return transactions
