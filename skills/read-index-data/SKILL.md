---
name: read-index-data
description: Find Index One indices, your team's or public ones, and read their values, holdings, target weights, universe and risk and return statistics, or compare an index or backtest with a benchmark. Use when the user asks about an existing index's performance, constituents or methodology rather than building a new one.
---

# Read index data

## Find the index

- An id goes straight to the read tools: `idx_...` for a live index, `bkt_...` for a backtest.
- To find one by name, call `list_workflows` with `scope` set to `team` (the default when signed in), `public` (the default signed out) or `all`, and `search` holding every fragment the name might carry, in one call. The plain listing is cut at `limit`, so search rather than page through it.
- Without signing in, the `get_index*` tools read public indices by id. Finding indices by name and reading your team's indices need sign-in.

## Read it

| To answer | Call |
|---|---|
| What the index is, its stage and status, why it failed | `get_index` |
| Its value over time | `get_index_values`, with `start_time` and `end_time`. Long series are downsampled, always keeping the latest point |
| Return, volatility and maximum drawdown | `get_index_stats`. Use its figures rather than recomputing them. `series` picks another value series, such as total return; `get_index` lists them |
| What it holds now, or held at a past date | `get_index_holdings`, with `limit` for the top N by weight |
| The target weights set at its rebalance | `get_index_weightings` |
| What was eligible at the rebalance | `get_index_universe`. Names in the universe but not in the weightings were eligible and not selected |
| How its methodology works | `get_workflow`, then `get_operations` for what each operation does |

Times are `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`, in UTC.

## Answer

- Every figure comes from a tool result, or from arithmetic on one that you show. Don't estimate or fill gaps. When a tool returns a downsampled series or a capped list, say what it covers.
- A return over a period ("this year", "the past 30 days") runs from the last close on or before the period's start to the latest close in the data. Name both dates.
- For anything beyond simple arithmetic, such as a correlation or a comparison across many series, compute it: `run_workflow` a preview that reads the data through the platform's operations and ends in its free-form code operation (find it with `list_operations`), and return the small table that answers the question.
- Pass on the `console_url` a result carries.
- Change an index only when the user asks for a change (build-index skill).

## Compare with a benchmark

1. Get the benchmark over the subject's dates. For a ticker (SPY when the user names none), backtest it from the `personal_portfolio` example with that one row, over the same start and end dates (backtest-portfolio skill); this needs sign-in. For another index, find its id as above.
2. Read both with `get_index_stats` over the same start and end dates.
3. Set cumulative and annualized return, volatility and maximum drawdown side by side, with each one's link.
