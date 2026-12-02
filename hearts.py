"""Heart geometry and drawing helpers."""

from __future__ import annotations

import math

from colors import GOLD, PINK, ROSE, RGB, VIOLET, WHITE, blend
from effects import FrameBuffer


def heart_points(width: int, height: int) -> list[tuple[int, int]]:
    """Return grid points inside a heart, fitted to the requested dimensions."""
    if width < 3 or height < 2:
        return []

    points: list[tuple[int, int]] = []
    for row in range(height):
        y = 1.25 - row * 2.65 / max(1, height - 1)
        for column in range(width):
            x = -1.4 + column * 2.8 / max(1, width - 1)
            curve = (x * x + y * y - 1) ** 3 - x * x * y**3
            if curve <= 0:
                points.append((column, row))
    return points


def draw_heart(
    frame: FrameBuffer,
    center_x: int,
    center_y: int,
    width: int,
    height: int,
    pulse: float = 0.0,
    char: str = "*",
) -> list[tuple[int, int]]:
    points = heart_points(width, height)
    left = center_x - width // 2
    top = center_y - height // 2
    pulse = min(1.0, max(0.0, pulse))
    for column, row in points:
        edge = min(column, width - 1 - column, row, height - 1 - row)
        color = blend(ROSE, PINK if edge > 1 else GOLD, pulse * 0.55)
        frame.put(left + column, top + row, char, color)
    return points


def draw_paired_hearts(
    frame: FrameBuffer,
    center_x: int,
    center_y: int,
    size: int,
    progress: float,
    pulse: float,
) -> None:
    """Draw two hearts moving together until they overlap into one."""
    progress = min(1.0, max(0.0, progress))
    heart_width = max(7, size)
    heart_height = max(5, heart_width // 2)
    separation = round((heart_width * 0.48) * (1.0 - progress))
    for offset, base in ((-separation, ROSE), (separation, VIOLET)):
        points = heart_points(heart_width, heart_height)
        left = center_x + offset - heart_width // 2
        top = center_y - heart_height // 2
        shimmer = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(pulse + offset))
        for column, row in points:
            color = blend(base, WHITE, shimmer * 0.45)
            frame.put(left + column, top + row, "♥", color)
