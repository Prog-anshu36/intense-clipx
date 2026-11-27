"""Shared media timestamp helpers."""


def clamp_seconds(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def format_timestamp(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, remainder = divmod(remainder, 60)
    return f"{int(hours):02d}:{int(minutes):02d}:{remainder:06.3f}"
