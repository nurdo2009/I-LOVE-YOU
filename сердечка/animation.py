"""Real-time terminal scene director."""

from __future__ import annotations

import math
import os
import shutil
import sys
import time
from contextlib import contextmanager
from typing import Iterator

from colors import GOLD, PINK, ROSE, VIOLET, WHITE, fade
from effects import FrameBuffer, write_status
from hearts import draw_heart, draw_paired_hearts
from particles import FinalSwarm, ParticleSystem

MESSAGES = (
    "I LOVE YOU, AIDINAI",
    "АЙДИНАЙ, ТЫ ОСОБЕННАЯ",
    "YOU ARE MY HAPPINESS",
    "MY HEART BEATS FOR YOU",
    "AIDINAI FOREVER",
    "ТЫ В МОЁМ СЕРДЦЕ",
)
SCENE_LENGTH = 3.8
INTRO_LENGTH = 3.0
PAIR_LENGTH = 6.0
FRAME_INTERVAL = 1 / 30


@contextmanager
def escape_input() -> Iterator[None]:
    if os.name == "nt":
        yield
        return

    if not sys.stdin.isatty():
        yield
        return

    import termios
    import tty

    descriptor = sys.stdin.fileno()
    previous = termios.tcgetattr(descriptor)
    try:
        tty.setcbreak(descriptor)
        yield
    finally:
        termios.tcsetattr(descriptor, termios.TCSADRAIN, previous)


def escape_pressed() -> bool:
    if os.name == "nt":
        import msvcrt

        while msvcrt.kbhit():
            key = msvcrt.getwch()
            if key == "\x1b":
                return True
            if key in ("\x00", "\xe0") and msvcrt.kbhit():
                msvcrt.getwch()
        return False

    import select

    readable, _, _ = select.select([sys.stdin], [], [], 0)
    return bool(readable and sys.stdin.read(1) == "\x1b")


class Animation:
    def __init__(self, console: object) -> None:
        self.console = console
        self.particles: ParticleSystem | None = None
        self.swarm: FinalSwarm | None = None

    def _terminal_size(self) -> tuple[int, int]:
        try:
            size = self.console.size
            width, height = size.width, size.height
        except (AttributeError, OSError, ValueError):
            terminal = shutil.get_terminal_size((80, 24))
            width, height = terminal.columns, terminal.lines
        return max(1, width), max(1, height)

    def run(self) -> None:
        print("\x1b[2J\x1b[?25l", end="", flush=True)
        started = time.perf_counter()
        previous = started
        old_size: tuple[int, int] | None = None
        try:
            with escape_input():
                while True:
                    if escape_pressed():
                        break
                    now = time.perf_counter()
                    elapsed = now - started
                    dt = min(0.08, now - previous)
                    previous = now
                    width, height = self._terminal_size()
                    if old_size != (width, height):
                        print("\x1b[2J", end="", flush=True)
                        old_size = (width, height)
                        self.particles = ParticleSystem(width, height)
                        self.swarm = FinalSwarm(width, height)

                    frame = FrameBuffer(width, height)
                    self._draw(frame, elapsed, dt)
                    frame.render()
                    time.sleep(max(0.0, FRAME_INTERVAL - (time.perf_counter() - now)))
        finally:
            print("\x1b[0m\x1b[?25h\x1b[2J\x1b[H", end="", flush=True)

    def _draw(self, frame: FrameBuffer, elapsed: float, dt: float) -> None:
        if self.particles is None or self.swarm is None:
            return

        self.particles.update(frame, dt, intensity=1.15)
        center_x = frame.width // 2
        center_y = max(2, frame.height // 2 - 1)
        phase = elapsed * math.tau / 1.25
        pulse = (math.sin(phase) + 1) / 2
        heart_width = max(14, min(frame.width - 6, int(frame.width * (0.60 + pulse * 0.035))))
        heart_height = max(7, min(frame.height - 5, int(frame.height * (0.60 + pulse * 0.035))))
        pair_start = INTRO_LENGTH + len(MESSAGES) * SCENE_LENGTH
        finale_start = pair_start + PAIR_LENGTH

        if elapsed < pair_start:
            draw_heart(frame, center_x, center_y, heart_width, heart_height, pulse)
            if elapsed >= INTRO_LENGTH:
                scene_position = (elapsed - INTRO_LENGTH) / SCENE_LENGTH
                scene_index = min(len(MESSAGES) - 1, int(scene_position))
                local_time = scene_position - scene_index
                message = MESSAGES[scene_index]
                typed_length = min(len(message), int(local_time * 24))
                visible = message[:typed_length]
                if visible:
                    message_y = max(1, center_y)
                    opacity = min(1.0, local_time / 0.16, (1.0 - local_time) / 0.16)
                    palette = tuple(fade(color, opacity) for color in (PINK, WHITE, GOLD))
                    frame.centered_text(message_y, visible, palette)
                    if local_time < 0.25:
                        line = min(frame.height - 2, message_y + 1)
                        frame.centered_text(line, "✦  ✧  ✦", (VIOLET, PINK))
        else:
            pair_time = elapsed - pair_start
            if pair_time < PAIR_LENGTH:
                draw_paired_hearts(
                    frame,
                    center_x,
                    center_y,
                    max(9, min(frame.width // 3, frame.height)),
                    min(1.0, pair_time / (PAIR_LENGTH * 0.78)),
                    phase,
                )
            else:
                self.swarm.update(frame, dt)
                self._draw_final_message(frame, elapsed - finale_start)

        if frame.height > 1:
            write_status(frame, "ESC — выход  •  LOVE FOR AIDINAI")

    @staticmethod
    def _draw_final_message(frame: FrameBuffer, elapsed: float) -> None:
        rows = (
            "❤️ АЙДИНАЙ ❤️ — I LOVE YOU",
            "— YOU ARE SPECIAL —",
            "FOREVER IN MY HEART",
        )
        start_y = max(1, frame.height // 2 - len(rows) // 2 - 1)
        reveal_speed = 0.42
        for index, row in enumerate(rows):
            delay = index * reveal_speed
            visible_chars = max(0, min(len(row), int((elapsed - delay) * 22)))
            if visible_chars:
                palette = (PINK, WHITE, GOLD) if index == 0 else (VIOLET, PINK, WHITE)
                frame.centered_text(start_y + index, row[:visible_chars], palette)
