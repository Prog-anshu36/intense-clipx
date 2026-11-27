"""Deterministic, configurable ranking score for evidence-based assessments."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ViralWeights:
    hook: float = 0.20
    emotion: float = 0.15
    story: float = 0.15
    information: float = 0.15
    curiosity: float = 0.15
    context: float = 0.10
    conclusion: float = 0.10

    def __post_init__(self) -> None:
        if round(sum(self.__dict__.values()), 6) != 1:
            raise ValueError("Viral scoring weights must total 1.0.")


class ViralScorer:
    def __init__(self, weights: ViralWeights | None = None) -> None:
        self.weights = weights or ViralWeights()

    def score(self, values: dict[str, float]) -> float:
        weighted = sum(max(0, min(100, values.get(name, 0))) * weight for name, weight in self.weights.__dict__.items())
        return round(weighted, 2)
