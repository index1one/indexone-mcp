---
name: build-index
description: Build, backtest and deploy an Index One index from a plain-language description or a pasted methodology, following the server's working order. Use when the user describes an index or rules-based strategy to create, pastes a methodology or rulebook, or asks to change one of their saved index workflows.
---

# Build an index on Index One

An Index One index is a workflow: a graph of operations (a trigger, then universe, screens, selection and weighting, then stored holdings) in JSON. The set of operations changes, so never write an operation id, parameter, column, dataset id or filter value from memory. Look each one up with the tools.

The server's instructions carry the full rules for structure, wiring and validation. Follow them when your client shows them; this skill is the working order.

## Working order

1. **Classify the request.**
   - A question about an index: answer it and build nothing (read-index-data skill).
   - A change to a saved workflow: fetch it with `get_workflow` and edit it.
   - A description or methodology of a new index: build it, even when it never says "build".
   - A plain list of tickers and weights: start from the `personal_portfolio` example (backtest-portfolio skill).
2. **List the rules.** Before the first tool call, write one numbered item per rule: universe, each screen, selection, weighting, caps, schedule. A long methodology has twenty or more. You check this list off at the end.
3. **Discover what you need, once each, batched.**
   - `get_example` for the closest example or examples, several ids in one call. The examples catalog is in the server's instructions; if you don't have it, call `list_examples` once.
   - `list_operations` for building blocks the examples don't cover, then `get_operations` for the schemas of every operation you add or re-parameterize, in one call.
   - The user's own data, only when the request refers to it: `list_datasets`, `inspect_dataset`, `list_workflows`.
   - Real filter values (sectors, countries, ratings): call `run_workflow` on a workflow of just the operation that outputs the column, and send `get_column_values` or `inspect_run` in the same turn, without a `run_id`.

   Then judge feasibility honestly. If the platform can't express a rule that defines the request, don't build a lookalike: tell the user what is missing and the closest thing you could build. If it can't express a secondary rule, build the closest version and say so.
4. **Construct the whole workflow.**
   - Use the example as a guide to structure and wiring, not as the answer. Implement every rule on your list.
   - Every `$ref` to another operation's output also goes in that operation's `input`.
   - Every flow starts with a trigger and ends by storing a result, and an index stores its holdings.
   - Branded indices such as the S&P 500 are not objects on the platform: build a comparable universe from data filters.
   - A list of names you choose from your own knowledge is a judgment call, not a screen. Say so.
   - Never weaken a stated threshold, count, cap or filter to make rows appear. An empty result means a wrong column, join key or value: find it.
   - Call `run_workflow` on the whole workflow, not a fragment.
5. **Finish with a write call.** Never paste workflow JSON as if it were saved.
   - `run_backtest` simulates it. Poll `get_backtest` until the status is `completed` or `failed`.
   - `save_workflow` keeps it as a draft, or updates a saved workflow when given its `workflow_id`.
   - `deploy_index` with `confirm=true` makes it a live index. Use it only when the user asks for a live index, then poll `get_index` until the stage is `live` or `failed`.

   The write tools validate the workflow and run it once in preview first. If one returns issues, fix the cause and call the same tool again.

## Before you reply

- Check the numbers against the request. A holdings count far below the stated universe, or weights that don't sum near the intended exposure, means a join key, column or formula is wrong.
- Describe the index rule by rule in plain language. Name each choice you made (how many names, the schedule, the start date) and each approximation, so the user can change them. Don't describe your debugging.
- Take every figure from the tool results; `get_index_stats` with the `backtest_id` gives return, volatility and drawdown. Include the backtest's `disclosure`, its `share_url` and any `console_url`.
