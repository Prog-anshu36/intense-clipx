"""Domain exceptions used by API and processing layers."""


class IntensityClipperError(Exception):
    """Base application exception."""


class UploadValidationError(IntensityClipperError):
    """Raised when an upload is unsafe or does not meet input requirements."""


class MediaProbeError(IntensityClipperError):
    """Raised when FFprobe cannot inspect a submitted media file."""


class MediaProcessingError(IntensityClipperError):
    """Raised when a deterministic media-processing command fails."""


class IntelligenceError(IntensityClipperError):
    """Raised when a configured LLM cannot provide valid structured analysis."""
