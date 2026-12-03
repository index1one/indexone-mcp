# Index One MCP Server

Remote [MCP](https://modelcontextprotocol.io) server for [Index One](https://indexone.io): backtest a portfolio, build and deploy rules-based indices, and read index values, holdings and statistics from any MCP client.

| | |
|---|---|
| **Endpoint** | `https://api.indexone.io/mcp` |
| **Transport** | Streamable HTTP (stateless, POST only) |
| **Sign-in** | OAuth 2.1 with your Index One account, in every client below. A team API key in `x-api-key` also works |
| **Tools** | 22 |
| **Registry** | [`io.indexone/mcp`](https://registry.modelcontextprotocol.io/v0/servers?search=io.indexone) |
| **Docs** | https://indexone.io/docs/mcp |

[![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=indexone&config=eyJ1cmwiOiJodHRwczovL2FwaS5pbmRleG9uZS5pby9tY3AifQ%3D%3D)
[![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Index_One-0098FF?logo=visualstudiocode&logoColor=white)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522indexone%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fapi.indexone.io%252Fmcp%2522%257D)

This repository holds the server's registry manifest, tool reference and client examples, and a plugin that adds the server and three skills, in the formats Claude Code, Claude, ChatGPT, Codex, Cursor and Gemini CLI read. Index One hosts the server: there is nothing to install or run locally, and the server's code is not open source.

## What it does

- **Backtest a portfolio.** Give tickers and weights, such as `40% AAPL, 30% MSFT, 30% GOOGL` or `SPY 60 / AGG 40`. The agent copies the `personal_portfolio` example with your rows, backtests it, and reports the return, volatility and maximum drawdown with a link to share the result.
- **Build and deploy an index.** Describe an index or paste a methodology. The agent finds operations and examples, previews each step on real market data, backtests the workflow, saves it as a draft, and deploys it as a live index calculated every day.
- **Read index data.** Values, holdings, target weights, universes and risk statistics for your team's indices and public ones.

Every completed backtest result carries a `disclosure` (a hypothetical backtest is not investment advice), a `share_url` that opens it in Index One's data viewer, and the account's `usage` against its plan; `get_index_stats` gives its risk and return figures. The server is a tool surface, not a chatbot: your client's model does the reasoning.

## Install

Every client signs in with OAuth: you log in with your Index One email and password in a browser window, and no key goes in a config file.

### Claude Code

```bash
claude mcp add --transport http indexone https://api.indexone.io/mcp
```

Then run `/mcp` in a session and sign in. To get the server together with the skills, install the plugin instead:

```text
/plugin marketplace add index1one/indexone-mcp
/plugin install index-one@indexone
```

### Claude (web and Desktop)

**Settings → Connectors → Add custom connector**, paste `https://api.indexone.io/mcp`, leave the advanced OAuth fields empty, and sign in.

### ChatGPT

At [chatgpt.com/plugins](https://chatgpt.com/plugins), select the plus button, then **Add custom MCP server**. Paste `https://api.indexone.io/mcp` and sign in.

### Cursor

Use the **Add to Cursor** button above, or add the server to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "indexone": { "url": "https://api.indexone.io/mcp" }
  }
}
```

The button opens this install link: `cursor://anysphere.cursor-deeplink/mcp/install?name=indexone&config=eyJ1cmwiOiJodHRwczovL2FwaS5pbmRleG9uZS5pby9tY3AifQ%3D%3D`

### VS Code

Use the **Install in VS Code** button above, or add the server to `.vscode/mcp.json`:

```json
{
  "servers": {
    "indexone": { "type": "http", "url": "https://api.indexone.io/mcp" }
  }
}
```

### Gemini CLI

```bash
gemini extensions install https://github.com/index1one/indexone-mcp
```

The extension adds the server, the three skills and a short context file. To add only the server, run `gemini mcp add --transport http indexone https://api.indexone.io/mcp`. Sign in with `/mcp auth indexone`.

### Skills for any agent

```bash
npx skills add https://indexone.io
```

This installs the three skills (below) into Claude Code, Codex, Cursor and other agents that read Agent Skills. Add the server as well; the skills use its tools.

### Any other client

Point it at `https://api.indexone.io/mcp`. The server publishes OAuth discovery documents, accepts Client ID Metadata Documents and dynamic client registration, and accepts loopback redirects on any port. A client that cannot do OAuth sends a team API key in the `x-api-key` header; create keys in the Index One console under **Team → API keys**. [`examples/`](examples/) has a raw JSON-RPC call over curl and a Python client on the official MCP SDK, both with an API key.

## Without signing in

Some tools answer without an account: `list_operations`, `get_operations`, `list_examples`, `get_example`, `validate_workflow`, and the six `get_index*` tools on public indices. Any other call, or a private index, asks for sign-in. For now the `initialize` handshake also asks for sign-in, so most clients sign in when they connect; clients on protocol revision 2026-07-28, which skip the handshake, can call these tools signed out.

Calls are rate-limited to 60 a minute per team, and 30 a minute per IP address when signed out. `run_backtest`, `save_workflow` and `deploy_index` also share a limit of 10 a minute. Over a limit you get `429` with `Retry-After`.

## Plans

The free Explore plan includes the API and this MCP server: 1 seat, 5 backtests a month over full point-in-time history, 10 AI messages a month, 1 API key, and 1 live index. The live index is calculated at the end of each day and is private to your account. Paid plans are at [indexone.io/pricing](https://indexone.io/pricing). When a call goes past the plan, the error says so with a link to that page.

## Tools

Full reference with every description and parameter: [**TOOLS.md**](TOOLS.md).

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

```text
list_operations     what operations exist
get_example         copy the wiring of the closest example
get_operations      exact parameter schemas
inspect_dataset     real columns and values (get_column_values after a preview run)
run_workflow        preview the whole workflow on real data; nothing is saved
run_backtest        validate and simulate; returns a backtest_id at once, poll get_backtest
save_workflow       keep it as a draft
deploy_index        make it a live index (confirm=true)
```

The server's instructions and the `build-index` skill carry the full working order.

## The plugin

The repository root is a plugin in the formats each client reads:

| File | Read by |
|---|---|
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.mcp.json` | Claude Code and the Claude plugin directory |
| `plugin.json`, `mcp.json` ([Agent Plugins](https://agent-plugins.org)) | ChatGPT and Codex |
| `.cursor-plugin/plugin.json` | Cursor |
| `gemini-extension.json`, `GEMINI.md` | Gemini CLI |
| `skills/` | All of them |

The skills are instructions only:

- `build-index` builds, backtests and deploys an index from a description or methodology.
- `backtest-portfolio` backtests tickers and weights, reports and shares the result, and compares it with a benchmark.
- `read-index-data` finds indices and reads their values, holdings, weights and statistics.

The plugin runs nothing on your machine. It adds one remote MCP server, `https://api.indexone.io/mcp`; tool calls send their arguments there, and sign-in goes through Index One's OAuth.

## Notes

- Stateless streamable HTTP: every request is self-contained and `POST` only (`GET` and `DELETE` return `405`). Responses are JSON, with no SSE stream needed.
- Preview runs cache their outputs for two hours, so `inspect_run` and `get_column_values` work across calls.
- `run_backtest` and `deploy_index` never hold the connection open. They validate, then return a `backtest_id` (and, for a deploy, the pending `index_id`) at once. `get_backtest` waits briefly on the server, so polling back to back is fine.

## Support

Questions, higher rate limits, or anything odd: support@indexone.io
