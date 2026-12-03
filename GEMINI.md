# Index One

The `indexone` MCP server builds, backtests and runs rules-based investment indices, and reads live and public indices.

- This extension's skills carry the working order: `build-index` for a described index or methodology, `backtest-portfolio` for tickers and weights, `read-index-data` for existing indices.
- Operation ids, parameters, columns, dataset ids and filter values come from the tools (`list_operations`, `get_operations`, `get_example`, `get_column_values`, `inspect_dataset`), never from memory.
- A portfolio of tickers and weights starts from the `personal_portfolio` example: `get_example`, swap its rows for the user's, `run_backtest`, then poll `get_backtest`.
- Report backtest figures from the tool results (`get_index_stats` with the `backtest_id` gives return, volatility and drawdown), with the result's `disclosure`: a hypothetical backtest is not investment advice.
- `deploy_index` creates a live index. Call it with `confirm=true` only when the user asks for one.
- Calls that need an Index One account start sign-in in the browser. If they don't, run `/mcp auth indexone`.
