# Index One MCP Server

Remote [MCP](https://modelcontextprotocol.io) server for [Index One](https://indexone.io): backtest a portfolio, build and deploy rules-based indices, and read index values, holdings and statistics from any MCP client.

| | |
|---|---|
| **Endpoint** | `https://mcp.indexone.io` |
| **Transport** | Streamable HTTP (stateless, POST only) |
| **Sign-in** | OAuth 2.1 with your Index One account |
| **Tools** | 22 |
| **Registry** | [io.indexone/mcp](https://registry.modelcontextprotocol.io/v0/servers?search=io.indexone) |
| **Docs** | [indexone.io/docs/mcp](https://indexone.io/docs/mcp) |

This repository holds the server's registry manifest and a plugin that adds the server and three skills to Claude, Claude Code, Codex, Cursor and Gemini CLI. Index One hosts the server: nothing runs on your machine, and the server's code is not open source.

## What it does

- **Backtest a portfolio.** Give tickers and weights, such as `40% AAPL, 30% MSFT, 30% GOOGL` or `SPY 60 / AGG 40`. The agent copies the `personal_portfolio` example with your rows, backtests it, and reports the return, volatility and maximum drawdown with a link to share the result.
- **Build and deploy an index.** Describe an index or paste a methodology. The agent finds operations and examples, previews the workflow on real market data, backtests it, saves it as a draft, and deploys it as a live index calculated every day.
- **Read index data.** Values, holdings, target weights, universes and risk statistics for your team's indices and public ones.

Every completed backtest result carries a `disclosure` (a hypothetical backtest is not investment advice), a `share_url` that opens it in Index One's data viewer, and the account's `usage` against its plan; `get_index_stats` gives its risk and return figures. The server is a tool surface, not a chatbot: your client's model does the reasoning.

## Connecting

Add `https://mcp.indexone.io` as a remote MCP server in your client and sign in with your Index One account in the browser window it opens. The [connection guide](https://indexone.io/docs/mcp/connect) has the steps for Claude, Claude Code, ChatGPT, Cursor, VS Code, Gemini CLI and other clients.

## Without signing in

A client can connect without an account and call `list_operations`, `get_operations`, `list_examples`, `get_example`, `validate_workflow`, and `list_workflows` and the six `get_index*` tools on public indices. Any other call, or a private index, asks for sign-in.

Calls are rate-limited to 60 a minute per team, and 30 a minute per IP address when signed out. `run_backtest`, `save_workflow` and `deploy_index` also share a limit of 10 a minute. Over a limit you get `429` with `Retry-After`.

## Plans

The free Explore plan includes this MCP server: 1 seat, 5 backtests a month over full point-in-time history, 10 AI messages a month, and 1 live index. The live index is calculated at the end of each day and is private to your account. Paid plans are at [indexone.io/pricing](https://indexone.io/pricing). When a call goes past the plan, the error says so with a link to that page.

## Tools

Full reference with every description and parameter: [indexone.io/docs/mcp/tools](https://indexone.io/docs/mcp/tools).

| Group | Tools |
|---|---|
| Index data | `get_index`, `get_index_values`, `get_index_holdings`, `get_index_weightings`, `get_index_universe`, `get_index_stats` |
| Backtesting | `run_backtest`, `get_backtest` |
| Discovery | `list_operations`, `get_operations`, `list_examples`, `get_example`, `list_workflows`, `get_workflow`, `list_datasets`, `inspect_dataset` |
| Preview | `run_workflow`, `inspect_run`, `get_column_values` |
| Persistence | `validate_workflow`, `save_workflow`, `deploy_index` |

Writes are narrow. An agent can run backtests, save drafts and deploy an index; `deploy_index` needs `confirm=true` and never deploys an empty index. There is no delete tool.

## Building an index

An index is a workflow: a graph of operations from a trigger that sets the schedule, through selection, filtering and weighting, to a step that stores the holdings. Agents look up operation names, dataset ids, columns and filter values with the tools rather than guessing them. The usual order:

1. `list_operations`: what operations exist.
2. `get_example`: copy the wiring of the closest example.
3. `get_operations`: exact parameter schemas.
4. `inspect_dataset`: real columns and values (`get_column_values` after a preview run).
5. `run_workflow`: preview the whole workflow on real data; nothing is saved.
6. `run_backtest`: validate and simulate; returns a `backtest_id` at once, then poll `get_backtest`.
7. `save_workflow`: keep it as a draft.
8. `deploy_index`: make it a live index (`confirm=true`).

The server's instructions and the `build-index` skill carry the full working order.

## The plugin

The plugin adds one remote MCP server, `https://mcp.indexone.io`, and three skills. The skills are instructions only:

- `build-index` builds, backtests and deploys an index from a description or methodology.
- `backtest-portfolio` backtests tickers and weights, reports and shares the result, and compares it with a benchmark.
- `read-index-data` finds indices and reads their values, holdings, weights and statistics.

The plugin runs nothing on your machine. Tool calls send their arguments to the server, and sign-in goes through Index One's OAuth.

## Notes

- Stateless streamable HTTP: every request is self-contained and `POST` only (`GET` and `DELETE` return `405`). Responses are JSON, with no SSE stream needed.
- Preview runs cache their outputs for two hours, so `inspect_run` and `get_column_values` work across calls.
- `run_backtest` and `deploy_index` never hold the connection open. They validate, then return a `backtest_id` (and, for a deploy, the pending `index_id`) at once. `get_backtest` waits briefly on the server, so polling back to back is fine.

## Support

Questions, higher rate limits, or anything odd: support@indexone.io
