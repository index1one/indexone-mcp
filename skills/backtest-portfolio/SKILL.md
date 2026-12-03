---
name: backtest-portfolio
description: Backtest a portfolio of tickers and weights, such as "40% AAPL, 30% MSFT, 30% GOOGL" or "SPY 60 / AGG 40", on Index One by starting from its personal_portfolio example, then report, share and compare the result. Use when the user asks how a set of stocks or ETFs would have performed, or wants to track such a portfolio.
---

# Backtest a portfolio

A list of tickers and weights is a small Index One workflow, and the `personal_portfolio` example is that workflow. Copy it, swap its rows for the user's positions, and backtest it. Backtests need an Index One account; the user is asked to sign in if they haven't.

Rules, screens or a top-N selection are not a fixed list of tickers: use the build-index skill instead.

## Build and run it

1. Call `get_example` with `personal_portfolio`. Its description says what to change for another list, another rebalance schedule or equal weights.
2. Replace the example's rows with the user's positions: one row per ticker with its weight, symbols written in the style the example uses. ETFs work the same way. The weights need not sum to 1, so 40/30/30 and 0.4/0.3/0.3 are the same portfolio.
3. Call `run_backtest` with the workflow. Set `start_time` (and `end_time`), as `YYYY-MM-DD`, when the user names a period ("over 10 years"). It validates and previews the workflow first; if it returns issues, fix the cause and call it again. It returns a `backtest_id` at once.
4. Poll `get_backtest` with that id until the status is `completed` or `failed`.

## Read the result

- A completed result carries the `start` and `end` points (date and value), `cumulative_return` as a fraction (0.627 is 62.7%), a `share_url`, a `disclosure` and the account's `usage`.
- For annualized return, volatility and maximum drawdown, call `get_index_stats` with the `backtest_id`. Use its figures rather than computing your own.
- To chart it, call `get_backtest` with `include_series=true`, which returns the value series.

## Report it

- Name the start and end dates. Every figure comes from a tool result.
- Always include the `disclosure` text: the result is a hypothetical backtest, not investment advice.
- Give the `share_url`. It opens the result in Index One's data viewer for anyone with the link, unless the team has turned link sharing off.
- If `run_backtest` returned `data_warnings`, say what they report.
- If a call is refused because of the account's plan (code `billing_required`), say so in one sentence with the `pricing_url` it returns, and don't retry.

## Compare it with a benchmark

Backtest the benchmark the same way: the `personal_portfolio` example with one row (SPY when the user names none), over the same start and end dates. Read both with `get_index_stats` on their `backtest_id`s, and set cumulative and annualized return, volatility and maximum drawdown side by side, with each result's link. To compare with an existing index instead, see the read-index-data skill.

## Keep or track it

- `save_workflow` with the workflow keeps the portfolio as a draft.
- `deploy_index` with the workflow and `confirm=true` makes it a live index, calculated every day. Do this only when the user asks, then poll `get_index` until the stage is `live` or `failed`.
