"""ANSI true-color helpers used by the terminal renderer."""

from __future__ import annotations

from collections.abc import Sequence
from typing import cast

RGB = tuple[int, int, int]
RESET = "\x1b[0m"

ROSE: RGB = (255, 74, 129)
PINK: RGB = (255, 120, 190)
VIOLET: RGB = (190, 110, 255)
GOLD: RGB = (255, 220, 135)
WHITE: RGB = (255, 245, 250)


def foreground(color: RGB) -> str:
    red, green, blue = color
    return f"\x1b[38;2;{red};{green};{blue}m"


def blend(start: RGB, end: RGB, amount: float) -> RGB:
    amount = min(1.0, max(0.0, amount))
    return cast(
        RGB,
        tuple(round(first + (last - first) * amount) for first, last in zip(start, end)),
    )


def gradient_colors(text: str, palette: Sequence[RGB]) -> list[RGB]:
    if not text:
        return []
    if len(palette) == 1 or len(text) == 1:
        return [palette[0]] * len(text)

    colors: list[RGB] = []
    for index in range(len(text)):
        position = index / (len(text) - 1) * (len(palette) - 1)
        segment = min(int(position), len(palette) - 2)
        colors.append(blend(palette[segment], palette[segment + 1], position - segment))
    return colors


def fade(color: RGB, amount: float) -> RGB:
    return blend((34, 12, 38), color, amount)
