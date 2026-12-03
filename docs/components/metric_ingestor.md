# Metric Ingestor

A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.

| Property | Value |
|---|---|
| Stage | `metric_ingestor` |
| Role | `ingest` |
| Interface | `Pushes JSON payloads to a local buffer, then flushes to Kafka/Redis Stream every N steps.` |
| Critical | yes |
| Source | `src/training_stability_observatory/components/metric_ingestor/` |
| Tests | `tests/unit/components/test_component_metric_ingestor.py` |

## Behaviour

Validates, normalises, de-duplicates, and bounds the incoming candidate set.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- May introduce new candidate ids.
- Ordering is preserved or intentionally changed per role.

## On failure

Run fails; the request never reaches retrieval.

## Metrics

- `component_metric_ingestor_runs_total`
- `component_metric_ingestor_candidates_out` (histogram)
- `component_metric_ingestor_removed_total`
