# Alert Router & Action Engine

Routes alerts to Slack/Email. For 'Critical' divergence signals, it can trigger a pre-defined action (e.g., 'Save Checkpoint' or 'Reduce LR') via the training orchestrator API.

| Property | Value |
|---|---|
| Stage | `alert_router_action_engine` |
| Role | `score` |
| Interface | `Webhooks and internal RPC calls.` |
| Critical | no |
| Source | `src/training_stability_observatory/components/alert_router_action_engine/` |
| Tests | `tests/unit/components/test_component_alert_router_action_engine.py` |

## Behaviour

Blends upstream prior scores with query-aware relevance and reorders candidates.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- Never introduces candidate ids that were not in its input.
- Output is sorted by descending score.

## On failure

Run degrades; fallback restores upstream prior order.

## Metrics

- `component_alert_router_action_engine_runs_total`
- `component_alert_router_action_engine_candidates_out` (histogram)
- `component_alert_router_action_engine_removed_total`
