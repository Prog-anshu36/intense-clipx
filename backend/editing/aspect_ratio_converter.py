"""Build FFmpeg filters for a centered 9:16 vertical master."""


class AspectRatioConverter:
    width = 1080
    height = 1920

    def filter_expression(self) -> str:
        return (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,setsar=1"
        )
