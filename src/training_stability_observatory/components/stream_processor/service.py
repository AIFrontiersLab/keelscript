"""Stream Processor service.

Role: ``enrich``. Annotates candidates with structural features and collapses exact duplicates.

Responsibility (from the architecture specification):
    Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.

The service specialises :class:`EnrichStage` and wraps it with this
component's contract checks, metrics, and per-run report.
"""

from __future__ import annotations

from training_stability_observatory.components.stream_processor.config import CONFIG, StreamProcessorConfig
from training_stability_observatory.components.stream_processor.models import StreamProcessorInput, StreamProcessorReport
from training_stability_observatory.components.stream_processor.validators import validate_input, validate_output
from training_stability_observatory.stages.enrich import EnrichStage

METRIC_PREFIX = "component_stream_processor"
RUNS = f"{METRIC_PREFIX}_runs_total"
CANDIDATES_OUT = f"{METRIC_PREFIX}_candidates_out"
REMOVED = f"{METRIC_PREFIX}_removed_total"


def record_metrics(metrics, report: StreamProcessorReport) -> None:
    if metrics is None:
        return
    metrics.inc(RUNS)
    metrics.observe(CANDIDATES_OUT, report.candidates_out)
    if report.removed:
        metrics.inc(REMOVED, len(report.removed))


class StreamProcessorService(EnrichStage):
    def __init__(self, services, config: StreamProcessorConfig = CONFIG) -> None:
        super().__init__(config.name, services, description=config.responsibility)
        self.config = config

    def process(self, ctx) -> None:
        validate_input(ctx, self.config)
        before = StreamProcessorInput.from_context(ctx)
        super().process(ctx)
        if ctx.halted and not ctx.candidates:
            report = StreamProcessorReport.diff(self.name, before, [], halted=True)
        else:
            validate_output(ctx, before, self.config)
            report = StreamProcessorReport.diff(self.name, before, [c.doc_id for c in ctx.candidates])
        ctx.metadata.setdefault("reports", {})[self.name] = report.to_dict()
        record_metrics(self.services.metrics, report)

    def describe(self) -> dict:
        info = super().describe()
        info.update({"display_name": self.config.display_name, "interface": self.config.interface})
        return info
