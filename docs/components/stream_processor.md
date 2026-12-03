# Stream Processor

Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.

| Property | Value |
|---|---|
| Stage | `stream_processor` |
| Role | `enrich` |
| Interface | `Kafka Consumer Group. Outputs enriched events to the Anomaly Detector.` |
| Critical | no |
| Source | `src/training_stability_observatory/components/stream_processor/` |
| Tests | `tests/unit/components/test_component_stream_processor.py` |

## Behaviour

Annotates candidates with structural features and collapses exact duplicates.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- Never introduces candidate ids that were not in its input.
- Ordering is preserved or intentionally changed per role.

## On failure

Run degrades; candidates continue without annotations.

## Metrics

- `component_stream_processor_runs_total`
- `component_stream_processor_candidates_out` (histogram)
- `component_stream_processor_removed_total`
