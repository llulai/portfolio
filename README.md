# Portfolio balancer

It has been a while since I haven't manually coded without an LLM, this was fun!

The module tracks the _portfolio_ of an investor for a given _market_.
The market is composed of a set of _stocks_.
The _portfolio_ allows to set up a _target allocation_, which is a desired share of a set of stocks.
The _target allocation_ must add up to 100%.
The _target allocation_ must include only _stocks_ that are in the _market_.
The _portfolio_ allows to register _sell_ and _buy_ transactions of _stocks_.
The _portfolio_ is not concerned with the money required to make the transactions.
For every transaction the _portfolio_ makes the following validations:
- `buy`|`sell`: the bought stock is in the market
- `sell`: the investor has enough stocks to be sold


With these definitions, the module is able to rebalance portfolios that:
- Want to add new stock to the portfolio
- Want to sell stocks from the portfolio
- Just want to rebalance the existing portfolio after price changes
