"""Terminal frame drawing, text, and ANSI output helpers."""

from __future__ import annotations

import sys
from typing import TextIO

from colors import RESET, RGB, WHITE, gradient_colors


class FrameBuffer:
    def __init__(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)
        self.chars = [[" "] * self.width for _ in range(self.height)]
        self.colors: list[list[RGB | None]] = [
            [None] * self.width for _ in range(self.height)
        ]

    def put(self, x: int, y: int, char: str, color: RGB | None = None) -> None:
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        self.chars[y][x] = char[:1] or " "
        self.colors[y][x] = color

    def text(
        self,
        x: int,
        y: int,
        value: str,
        palette: tuple[RGB, ...] = (WHITE,),
    ) -> None:
        if not 0 <= y < self.height:
            return
        colors = gradient_colors(value, palette)
        for offset, (char, color) in enumerate(zip(value, colors)):
            self.put(x + offset, y, char, color)

    def centered_text(
        self,
        y: int,
        value: str,
        palette: tuple[RGB, ...] = (WHITE,),
    ) -> None:
        self.text((self.width - len(value)) // 2, y, value, palette)

    def render(self, output: TextIO = sys.stdout) -> None:
        pieces = ["\x1b[H"]
        for row in range(self.height):
            active: RGB | None = None
            for column, char in enumerate(self.chars[row]):
                color = self.colors[row][column]
                if color != active:
                    pieces.append(RESET if active is not None else "")
                    if color is not None:
                        pieces.append(f"\x1b[38;2;{color[0]};{color[1]};{color[2]}m")
                    active = color
                pieces.append(char)
            if active is not None:
                pieces.append(RESET)
            if row < self.height - 1:
                pieces.append("\r\n")
        output.write("".join(pieces))
        output.flush()


def write_status(frame: FrameBuffer, message: str) -> None:
    if frame.height:
        frame.centered_text(frame.height - 1, message, (WHITE,))
