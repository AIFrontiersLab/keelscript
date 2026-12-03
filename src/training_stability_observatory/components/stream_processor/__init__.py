"""Stream Processor.

Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.
"""

from training_stability_observatory.components.stream_processor.adapter import ROLE, build
from training_stability_observatory.components.stream_processor.config import CONFIG, StreamProcessorConfig
from training_stability_observatory.components.stream_processor.errors import StreamProcessorError
from training_stability_observatory.components.stream_processor.service import StreamProcessorService

__all__ = ["CONFIG", "ROLE", "build", "StreamProcessorConfig", "StreamProcessorError", "StreamProcessorService"]
