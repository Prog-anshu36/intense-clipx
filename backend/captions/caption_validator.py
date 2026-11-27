"""Validate caption timing and protect against empty subtitle output."""

from backend.captions.caption_segmenter import CaptionGroup


class CaptionValidator:
    def validate_groups(self, groups: list[CaptionGroup]) -> bool:
        previous_end = 0.0
        for group in groups:
            if not group.words or group.start_seconds < previous_end or group.end_seconds <= group.start_seconds:
                return False
            previous_end = group.end_seconds
        return bool(groups)
