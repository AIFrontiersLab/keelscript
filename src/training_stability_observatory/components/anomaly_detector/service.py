"""Anomaly Detector service.

Role: ``score``. Blends upstream prior scores with query-aware relevance and reorders candidates.

Responsibility (from the architecture specification):
    Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states.

The service specialises :class:`ScoreStage` and wraps it with this
component's contract checks, metrics, and per-run report.
"""

from __future__ import annotations

from training_stability_observatory.components.anomaly_detector.config import CONFIG, AnomalyDetectorConfig
from training_stability_observatory.components.anomaly_detector.models import AnomalyDetectorInput, AnomalyDetectorReport
from training_stability_observatory.components.anomaly_detector.validators import validate_input, validate_output
from training_stability_observatory.stages.score import ScoreStage

METRIC_PREFIX = "component_anomaly_detector"
RUNS = f"{METRIC_PREFIX}_runs_total"
CANDIDATES_OUT = f"{METRIC_PREFIX}_candidates_out"
REMOVED = f"{METRIC_PREFIX}_removed_total"


def record_metrics(metrics, report: AnomalyDetectorReport) -> None:
    if metrics is None:
        return
    metrics.inc(RUNS)
    metrics.observe(CANDIDATES_OUT, report.candidates_out)
    if report.removed:
        metrics.inc(REMOVED, len(report.removed))


class AnomalyDetectorService(ScoreStage):
    def __init__(self, services, config: AnomalyDetectorConfig = CONFIG) -> None:
        super().__init__(config.name, services, description=config.responsibility)
        self.config = config

    def process(self, ctx) -> None:
        validate_input(ctx, self.config)
        before = AnomalyDetectorInput.from_context(ctx)
        super().process(ctx)
        if ctx.halted and not ctx.candidates:
            report = AnomalyDetectorReport.diff(self.name, before, [], halted=True)
        else:
            validate_output(ctx, before, self.config)
            report = AnomalyDetectorReport.diff(self.name, before, [c.doc_id for c in ctx.candidates])
        ctx.metadata.setdefault("reports", {})[self.name] = report.to_dict()
        record_metrics(self.services.metrics, report)

    def describe(self) -> dict:
        info = super().describe()
        info.update({"display_name": self.config.display_name, "interface": self.config.interface})
        return info
