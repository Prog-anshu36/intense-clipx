"""Generate the ASS header and two-line-safe caption dialogue."""

from backend.captions.caption_presets import CaptionPreset


class CaptionStyler:
    def header(self, preset: CaptionPreset) -> str:
        return "\n".join([
            "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
            "[V4+ Styles]",
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
            f"Style: Default,{preset.font_name},{preset.font_size},{preset.primary_colour},{preset.highlight_colour},{preset.outline_colour},&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,80,80,{preset.margin_vertical},1",
            "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text",
        ])
