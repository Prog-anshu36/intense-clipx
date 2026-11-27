"""FFmpeg loudness normalization filter for rendered clips."""


class AudioEnhancer:
    def filter_expression(self) -> str:
        return "loudnorm=I=-16:LRA=11:TP=-1.5"
