# Tool reference

All 22 tools of the Index One MCP server at `https://api.indexone.io/mcp`, with the descriptions the server serves. Required parameters are **bold**.

Signed in, every tool is scoped to your team, and the read tools also reach public indices. The tools marked **yes** under *Signed out* also answer a caller with no credentials, the index tools for public indices only; any other call, or a private index, answers `401`, which starts sign-in. Signed-out calls are rate-limited per IP address at half the signed-in limit. For now the `initialize` handshake also asks for sign-in, so calling these tools signed out works for clients on protocol revision 2026-07-28, which skip the handshake.

## Index data

Read-only. They take a live index id (`idx_...`) and, except `get_index`, a backtest id (`bkt_...`). Signed out, they read public indices.

| Tool | Signed out | Parameters | Description |
|---|---|---|---|
| `get_index` | yes | **index_id** | Get an index's metadata: name, description, stage/status, calendar settings, value series, and an operation summary. Works for your team's indices and public ones. |
| `get_index_values` | yes | **index_id**, start_time, end_time, limit | Historical index value series (EOD rows with every value series, e.g. PR/TR). Optional ISO start_time/end_time bounds; long series are evenly downsampled to the point cap, always keeping the latest point. |
| `get_index_holdings` | yes | **index_id**, time, limit | The book an index holds (constituents with shares, weights, divisor) at 'time' (default: now), an index's weights priced then: live quotes now, a past date's closes. Pass 'limit' for the top-N by weight. |
| `get_index_weightings` | yes | **index_id**, time | The target weights an index set at its rebalance at or before 'time' (default: the latest), as stored; corporate actions never change them. Use it to see what a methodology chose; get_index_holdings gives what the index holds now. |
| `get_index_universe` | yes | **index_id**, time | The securities an index was eligible to select from at its rebalance at or before 'time' (default: the latest). Use it to check a screen: names in the universe but not the weightings were eligible and not selected. |
| `get_index_stats` | yes | **index_id**, start_time, end_time, series | Risk/return summary from the index's EOD value series: cumulative + annualized return, annualized volatility, max drawdown. 'series' picks a value column (default 'value'). |

## Backtesting

`run_backtest` starts a run and never creates a live index; its launch reply carries the account's `usage`. A completed `get_backtest` result also carries a `disclosure`, a `share_url` (the result in Index One's data viewer) and `usage`. For return, volatility and drawdown, call `get_index_stats` with the `bkt_...` id.

| Tool | Signed out | Parameters | Description |
|---|---|---|---|
| `run_backtest` |  | **index_parameters**, start_time, end_time, verify | Run a historical simulation of a workflow (index_parameters JSON). Validates AND runs the workflow once in preview first (structured issues + runtime errors with hints returned on failure — no separate validate_workflow or run_workflow call needed), then launches the run and immediately returns a backtest_id — poll get_backtest until status is 'completed' or 'failed'. Never creates a live index — use deploy_index. |
| `get_backtest` |  | **backtest_id**, include_series, max_points | Fetch a stored backtest result by backtest_id: performance summary and, with include_series=true, the value series evenly downsampled to max_points (default 500) for charting. Waits briefly server-side when the run is still in flight, so polling back-to-back is fine. After deploy_index, also reports the deployed live index id. |

## Discovery

Read-only. These exist so an agent never has to guess an operation name, dataset id, column or filter value.

| Tool | Signed out | Parameters | Description |
|---|---|---|---|
| `list_operations` | yes | category | Lists the operations a workflow can use, with id, name, description and category. Call it with no arguments to see every operation and the category list, or pass a category to narrow the result. Use it to find building blocks before assembling a workflow. |
| `get_operations` | yes | **operation_ids** | Returns the full parameter schema and output columns of the named operations, which is what setting their parameters correctly takes. |
| `list_examples` | yes | search | Lists production-tested example workflows by id, name and description, with an optional substring search. Use it to find a workflow with similar wiring to start from; get_example returns the full workflow. |
| `get_example` | yes | example_ids, example_id | Returns one or more example workflows to copy structure and wiring from. Each carries 'index_parameters_json', the full workflow as a JSON string. |
| `list_workflows` |  | scope, search, limit, offset | List saved workflows. scope='team' (the user's), 'public' (public/featured), or 'all'. To find a named index, pass search=[<every fragment the name might carry>]: a workflow matching any fragment is returned, tagged with which matched, and fragments that hit nothing are listed back. The plain listing is sorted by name and cut at 'limit', so the one you need may not be in it (the response says when it was cut). |
| `get_workflow` |  | **workflow_id** | Returns one saved workflow by id: id, name, operation ids and 'workflow_json', the full index_parameters (its operations included) as a JSON string. |
| `list_datasets` |  | none | Lists the datasets the user's team has uploaded, with id, name and description. Use it when a request refers to the user's own data: workflows reference a dataset by these ids. |
| `inspect_dataset` |  | **dataset_id**, view, column, limit, sample_rows | Inspect a team dataset's real data. view='schema' (columns+dtypes), 'sample' (rows), 'shape', 'unique' (distinct values of 'column'), or 'stats' (per-column distribution summary). Use before filtering on it. |

## Preview

Preview runs execute against real data and persist nothing. Outputs are cached for two hours so the inspection tools work across calls.

| Tool | Signed out | Parameters | Description |
|---|---|---|---|
| `run_workflow` |  | operations, time | Run a single operation, sub-workflow, or full workflow in PREVIEW mode (nothing is persisted; source data is real). Returns per-operation state and an output SUMMARY (columns, shape, small sample). Use it to test that a step works and to discover the real columns an operation produces, then inspect_run / get_column_values on the result. Omit 'operations' entirely to run the CURRENT CANVAS as-is (the cheap way to inspect the existing workflow's real data). Runs as of the canvas index's last close before today unless 'time' names another. |
| `inspect_run` |  | op_id, view, column, limit, sample_rows, run_id | Describes the output of a run_workflow call: view='schema'\|'sample'\|'shape'\|'unique'\|'stats'. 'unique' lists the distinct values of 'column' (e.g. which sectors exist before filtering); 'stats' gives per-column count, nulls, mean, std, min, quartiles and max, which shows a skewed or dominant factor, score or weight column (pass 'column' for one, omit it for all). Defaults to the most recent run and its one operation, or, given 'column', the operation that outputs it. |
| `get_column_values` |  | **column**, dataset_id, op_id, run_id, limit | Distinct values of a column, from a dataset (dataset_id) or a run (op_id/run_id): the real filter values, such as sectors, countries or ratings, a workflow can match. |

## Persistence

`run_backtest`, `save_workflow` and `deploy_index` validate the workflow and, with `verify` (default true), run it once in preview before doing any work. There is no delete tool; deletion stays in the Index One console.

| Tool | Signed out | Parameters | Description |
|---|---|---|---|
| `validate_workflow` | yes | **index_parameters** | Validate a candidate workflow against the manifest (structure + wiring; nothing is executed). Returns structured issues. Optional early check while drafting — every tool that submits, backtests, saves or deploys a workflow validates automatically and returns the same issues. |
| `save_workflow` |  | **index_parameters**, workflow_id, name, verify | Persist a workflow for the caller's team. Without workflow_id: creates a new DRAFT workflow. With workflow_id: updates an owned workflow in place (a live workflow's changed operations trigger a live reload). Always validated AND preview-verified first (runtime problems bounce with hints; verify=false skips the preview); never changes stage. |
| `deploy_index` |  | workflow_id, index_parameters, start_time, end_time, confirm, verify | Create a LIVE index from a saved workflow_id or inline index_parameters: validates AND preview-verifies the workflow (runtime problems bounce with hints; verify=false skips the preview), then runs a full backtest, persists its history, and registers the index for continuous scheduled calculation. Requires confirm=true. Returns the pending index_id + backtest_id immediately — poll get_index(index_id) or get_backtest(backtest_id) until the index lands on 'live' or 'failed' (deployed_index_id appears in get_backtest when done). |
