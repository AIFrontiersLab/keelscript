"""Metric Ingestor service.

Role: ``ingest``. Validates, normalises, de-duplicates, and bounds the incoming candidate set.

Responsibility (from the architecture specification):
    A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.

The service specialises :class:`IngestStage` and wraps it with this
component's contract checks, metrics, and per-run report.
"""

from __future__ import annotations

from training_stability_observatory.components.metric_ingestor.config import CONFIG, MetricIngestorConfig
from training_stability_observatory.components.metric_ingestor.models import MetricIngestorInput, MetricIngestorReport
from training_stability_observatory.components.metric_ingestor.validators import validate_input, validate_output
from training_stability_observatory.stages.ingest import IngestStage

METRIC_PREFIX = "component_metric_ingestor"
RUNS = f"{METRIC_PREFIX}_runs_total"
CANDIDATES_OUT = f"{METRIC_PREFIX}_candidates_out"
REMOVED = f"{METRIC_PREFIX}_removed_total"


def record_metrics(metrics, report: MetricIngestorReport) -> None:
    if metrics is None:
        return
    metrics.inc(RUNS)
    metrics.observe(CANDIDATES_OUT, report.candidates_out)
    if report.removed:
        metrics.inc(REMOVED, len(report.removed))


class MetricIngestorService(IngestStage):
    def __init__(self, services, config: MetricIngestorConfig = CONFIG) -> None:
        super().__init__(config.name, services, description=config.responsibility)
        self.config = config

    def process(self, ctx) -> None:
        validate_input(ctx, self.config)
        before = MetricIngestorInput.from_context(ctx)
        super().process(ctx)
        if ctx.halted and not ctx.candidates:
            report = MetricIngestorReport.diff(self.name, before, [], halted=True)
        else:
            validate_output(ctx, before, self.config)
            report = MetricIngestorReport.diff(self.name, before, [c.doc_id for c in ctx.candidates])
        ctx.metadata.setdefault("reports", {})[self.name] = report.to_dict()
        record_metrics(self.services.metrics, report)

    def describe(self) -> dict:
        info = super().describe()
        info.update({"display_name": self.config.display_name, "interface": self.config.interface})
        return info
