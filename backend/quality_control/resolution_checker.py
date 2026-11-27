"""Validate vertical delivery dimensions."""


class ResolutionChecker:
    def check(self, width: int, height: int) -> bool:
        return (width, height) == (1080, 1920)
