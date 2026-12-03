# Metric Ingestor

A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.

| Property | Value |
|---|---|
| Stage name | `metric_ingestor` |
| Role | `ingest` |
| Interface | `Pushes JSON payloads to a local buffer, then flushes to Kafka/Redis Stream every N steps.` |
| Critical | Yes. A failure stops the run. |
| Origin | architecture specification |

## Files

| File | Purpose |
|---|---|
| `config.py` | Frozen configuration dataclass and defaults |
| `service.py` | `MetricIngestorService` (role strategy plus contract checks) and metric recording |
| `validators.py` | Pre/post conditions (bounded input, no duplicate or unknown ids, ordering) |
| `models.py` | Input snapshot and per-run report |
| `errors.py` | Component error types (all `StageError` subclasses) |
| `adapter.py` | Port protocol and the factory registered in the stage registry |

## Behaviour

Validates, normalises, de-duplicates, and bounds the incoming candidate set.

See also [`docs/components/metric_ingestor.md`](../../../../docs/components/metric_ingestor.md).
