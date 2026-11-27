"""Restrained zoom policy; factors are capped to protect output sharpness."""


class ZoomEngine:
    maximum_zoom = 1.12

    def factor(self, requested: float) -> float:
        return min(max(requested, 1.0), self.maximum_zoom)
