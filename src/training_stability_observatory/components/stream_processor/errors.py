"""Errors raised by Stream Processor. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from training_stability_observatory.kernel.errors import StageError


class StreamProcessorError(StageError):
    code = "stream_processor_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("stream_processor", message, retryable=retryable, details=details)


class StreamProcessorContractViolation(StreamProcessorError):
    code = "stream_processor_contract_violation"
