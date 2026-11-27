# Tool reference

All 22 tools exposed by the Index One MCP server at `https://api.indexone.io/mcp`.

Every tool is scoped to the calling team. Read tools also reach public indices. Required parameters are **bold**.

## Index data

Read-only. Times are ISO datetimes. Snapshot tools return the state at-or-before the requested time, defaulting to the latest.

| Tool | Parameters | Description |
|---|---|---|
| `get_index` | **index_id** | Index metadata: name, description, stage/status, calendar settings, value series, and an operation summary. |
| `get_index_values` | **index_id**, start_time, end_time, limit | Historical EOD value series with every value column (e.g. price return, total return). Long series are evenly downsampled to the point cap, always keeping the latest point. |
| `get_index_holdings` | **index_id**, time, limit | The book the index holds — constituents with shares, weights and divisor, weights priced at `time` (default now: live quotes; a past date: its closes). `limit` returns the top N by weight. |
| `get_index_weightings` | **index_id**, time | Rebalance target weights; corporate actions never change them. |
| `get_index_universe` | **index_id**, time | Universe snapshot — the securities eligible for selection. |
| `get_index_stats` | **index_id**, start_time, end_time, series | Risk/return summary: cumulative and annualized return, annualized volatility, max drawdown. `series` picks a value column. |

## Backtesting

| Tool | Parameters | Description |
|---|---|---|
| `run_backtest` | **index_parameters**, start_time, end_time, verify | Simulate a workflow over history. Validates first (structured issues — no separate `validate_workflow` call needed), launches the run, and immediately returns a `backtest_id` — poll `get_backtest` until the status is `completed` or `failed`. Never creates a live index. |
| `get_backtest` | **backtest_id**, include_series, max_points | Fetch a stored backtest: performance summary and, with `include_series=true`, the value series downsampled to `max_points` (default 500). Waits briefly server-side when the run is still in flight, so polling back-to-back is fine. After `deploy_index`, also reports the deployed live index id. |

## Discovery

Read-only. These exist so an agent never has to guess an operation name, dataset id, column or filter value.

| Tool | Parameters | Description |
|---|---|---|
| `list_operations` | category | Available workflow operations (id, name, description, category). No args lists everything plus the category list. |
| `get_operations` | **operation_ids** | Full parameter schema and output shape for specific operations. Fetch before using an operation. |
| `list_examples` | search | Production-tested example workflows, with optional substring search. |
| `get_example` | example_ids, example_id | Fetch one or more example workflows to copy correct wiring from. Passing several ids in `example_ids` is one call instead of many. |
| `list_workflows` | scope, search, limit | Live workflows. `scope` is `team`, `public` or `all`. |
| `get_workflow` | **workflow_id** | One workflow by id, including the full `index_parameters` definition. |
| `list_datasets` | — | The team's datasets (id, name, description). |
| `inspect_dataset` | **dataset_id**, view, column, limit, sample_rows | A dataset's real data. `view` is `schema`, `sample`, `shape`, `unique` (distinct values of `column`) or `stats`. |

## Preview

Preview runs execute against real data but persist nothing. Outputs are cached for two hours so the inspection tools can work across calls.

| Tool | Parameters | Description |
|---|---|---|
| `run_workflow` | operations, time | Run a single operation, sub-workflow or full workflow in preview mode. Returns per-operation state and an output summary (columns, shape, sample). `time` is `YYYY-MM-DD` (through that day's end, UTC) or `YYYY-MM-DD HH:MM:SS`; defaults to the canvas index's last close before today (no canvas: yesterday's end, UTC). |
| `inspect_run` | op_id, view, column, limit, sample_rows, run_id | Introspect a cached run output — `schema`, `sample`, `shape`, `unique` or `stats`. Defaults to the most recent run. |
| `get_column_values` | **column**, dataset_id, op_id, run_id, limit | Distinct values of a column, from a dataset or a cached run. The canonical way to find real filter values (sectors, countries, ratings). |

## Persistence

> `verify` defaults to true on `run_backtest`, `save_workflow` and `deploy_index`:
> the workflow is run once in preview first, and runtime problems come back as
> actionable issues before any work is done. Set it false only to skip that
> deliberately.

| Tool | Parameters | Description |
|---|---|---|
| `validate_workflow` | **index_parameters** | Validate a candidate workflow against the manifest. Returns structured issues. Not needed before `run_backtest`/`deploy_index`/`save_workflow` — those validate automatically. |
| `save_workflow` | **index_parameters**, workflow_id, name, verify | Without `workflow_id`, creates a draft. With one, updates an owned workflow in place (a live workflow's changed operations trigger a reload). Always validated first; never changes stage. |
| `deploy_index` | workflow_id, index_parameters, start_time, end_time, **confirm**, verify | Create a live index: runs a full backtest, persists its history, and registers the index for continuous scheduled calculation. Requires `confirm=true`. Returns the pending `index_id` + `backtest_id` immediately — poll `get_index(index_id)` or `get_backtest(backtest_id)` until it lands on `live` or `failed`. |

There is no delete tool. Deletion stays in the Index One console.
