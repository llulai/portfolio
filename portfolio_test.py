import pytest

from portfolio import Portfolio, Stock


@pytest.fixture
def market():
    # symbol, price
    return {
        "APPL": Stock("APPL", 5),
        "META": Stock("META", 15),
        "GOOG": Stock("META", 20),
    }


@pytest.fixture
def portfolio(market):
    portfolio = Portfolio(market)

    # symbol, shares
    portfolio.stock_bought("APPL", 10)
    portfolio.stock_bought("META", 10)

    return portfolio


@pytest.mark.parametrize(
    "target_allocation, expected_transactions",
    [
        ({"APPL": 0.25, "META": 0.75}, set()),
        ({"APPL": 0.5, "META": 0.5}, {("APPL", "buy", 10), ("META", "sell", 10 / 3)}),
        ({"APPL": 0, "META": 1}, {("APPL", "sell", 10), ("META", "buy", 10 / 3)}),
        (
            {"APPL": 0, "META": 0.5, "GOOG": 0.5},
            {("APPL", "sell", 10), ("META", "sell", 10 / 3), ("GOOG", "buy", 5)},
        ),
    ],
)
def test_simple_allocation(portfolio, target_allocation, expected_transactions):

    portfolio.set_target_allocation(target_allocation)
    transactions = portfolio.rebalance()

    assert transactions == expected_transactions

@pytest.mark.parametrize(
    "target_allocation, new_prices, expected_transactions",
    [
        ({"APPL": 0.25, "META": 0.75}, {("APPL", 10 )}, {("APPL", "sell", 3.75), ("META", "buy", 2.5)}),
    ],
)
def test_price_change(market, portfolio, target_allocation, new_prices, expected_transactions):

    for symbol, new_price in new_prices:
        market[symbol].set_price(new_price)

    portfolio.set_target_allocation(target_allocation)
    transactions = portfolio.rebalance()

    assert transactions == expected_transactions



@pytest.mark.parametrize(
    "allocation, error, message",
    [
        ({}, ValueError, "Target allocation must have at least one item"),
        ({"APPL": 0.1}, ValueError, r"Target allocation must add to 100%, it is \d+%"),
        ({"TSLA": 1}, KeyError, r"\w+ stock is not in the market"),
        (
            {"TSLA": 0.5, "CPQ": 0.5},
            KeyError,
            r"\w+(?:,\s*\w+) stocks are not in the market",
        ),
    ],
)
def test_invalid_target(portfolio, allocation, error, message):
    with pytest.raises(error, match=message):
        portfolio.set_target_allocation(allocation)


@pytest.mark.parametrize(
    "symbol, transaction, error, message",
    [
        ("TSLA", "buy", KeyError, r"\w+ is not in the market"),
        ("TSLA", "sell", KeyError, r"\w+ is not in the market"),
        ("GOOG", "sell", KeyError, r"\w+ is not in the portfolio"),
        ("APPL", "sell", ValueError, r"Not enough shares of \w+ in the portfolio"),
    ],
)
def test_invalid_transactions(portfolio, symbol, transaction, error, message):
    with pytest.raises(error, match=message):
        if transaction == "sell":
            portfolio.stock_sold(symbol, 100)
        if transaction == "buy":
            portfolio.stock_bought(symbol, 100)


def test_call_rebalance_without_target_allocation(portfolio):
    with pytest.raises(RuntimeError, match="target_allocation hasn't been set yet"):
        portfolio.rebalance()
