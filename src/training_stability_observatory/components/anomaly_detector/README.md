# Anomaly Detector

Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states.

| Property | Value |
|---|---|
| Stage name | `anomaly_detector` |
| Role | `score` |
| Interface | `REST API for rule configuration. Pushes alerts to the Alert Router.` |
| Critical | No. A failure degrades the run and downstream fallback restores a safe ordering. |
| Origin | architecture specification |

## Files

| File | Purpose |
|---|---|
| `config.py` | Frozen configuration dataclass and defaults |
| `service.py` | `AnomalyDetectorService` (role strategy plus contract checks) and metric recording |
| `validators.py` | Pre/post conditions (bounded input, no duplicate or unknown ids, ordering) |
| `models.py` | Input snapshot and per-run report |
| `errors.py` | Component error types (all `StageError` subclasses) |
| `adapter.py` | Port protocol and the factory registered in the stage registry |

## Behaviour

Blends upstream prior scores with query-aware relevance and reorders candidates.

See also [`docs/components/anomaly_detector.md`](../../../../docs/components/anomaly_detector.md).
