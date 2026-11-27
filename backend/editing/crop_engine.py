"""Stable crop policy used when reliable face tracking is unavailable."""

from backend.editing.aspect_ratio_converter import AspectRatioConverter


class CropEngine:
    def default_filter(self, horizontal_focus: float = 0.5) -> str:
        focus = min(max(horizontal_focus, 0.0), 1.0)
        base = AspectRatioConverter().filter_expression().split(",crop=", maxsplit=1)[0]
        crop_x = f"max(0\\,min(in_w-1080\\,in_w*{focus:.4f}-540))"
        return f"{base},crop=1080:1920:{crop_x}:(in_h-1920)/2,setsar=1"
