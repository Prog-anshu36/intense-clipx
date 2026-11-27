"""Combine transparent technical and content findings without masking failures."""


class QualityScorer:
    def overall(self, technical_passed: bool, content_score: float) -> float:
        if not technical_passed:
            return 0.0
        return round(max(0, min(100, content_score)), 2)
