# Anomaly Detector

Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states.

| Property | Value |
|---|---|
| Stage | `anomaly_detector` |
| Role | `score` |
| Interface | `REST API for rule configuration. Pushes alerts to the Alert Router.` |
| Critical | no |
| Source | `src/training_stability_observatory/components/anomaly_detector/` |
| Tests | `tests/unit/components/test_component_anomaly_detector.py` |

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

- `component_anomaly_detector_runs_total`
- `component_anomaly_detector_candidates_out` (histogram)
- `component_anomaly_detector_removed_total`
