# Stream Processor

Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.

| Property | Value |
|---|---|
| Stage name | `stream_processor` |
| Role | `enrich` |
| Interface | `Kafka Consumer Group. Outputs enriched events to the Anomaly Detector.` |
| Critical | No. A failure degrades the run and downstream fallback restores a safe ordering. |
| Origin | architecture specification |

## Files

| File | Purpose |
|---|---|
| `config.py` | Frozen configuration dataclass and defaults |
| `service.py` | `StreamProcessorService` (role strategy plus contract checks) and metric recording |
| `validators.py` | Pre/post conditions (bounded input, no duplicate or unknown ids, ordering) |
| `models.py` | Input snapshot and per-run report |
| `errors.py` | Component error types (all `StageError` subclasses) |
| `adapter.py` | Port protocol and the factory registered in the stage registry |

## Behaviour

Annotates candidates with structural features and collapses exact duplicates.

See also [`docs/components/stream_processor.md`](../../../../docs/components/stream_processor.md).
