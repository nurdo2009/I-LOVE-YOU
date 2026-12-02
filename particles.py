"""Small bounded particle systems for rain, sparkle, and the final heart."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from colors import GOLD, PINK, ROSE, VIOLET, WHITE, RGB, blend
from effects import FrameBuffer
from hearts import heart_points


@dataclass(slots=True)
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    char: str
    color: RGB
    life: float


class ParticleSystem:
    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        self.random = random.Random(seed)
        self.width = width
        self.height = height
        self.particles: list[Particle] = []
        self.stars = [
            (self.random.randrange(max(1, width)), self.random.randrange(max(1, height)))
            for _ in range(min(55, max(12, width * height // 90)))
        ]
        self.clock = 0.0

    def resize(self, width: int, height: int) -> None:
        if (width, height) == (self.width, self.height):
            return
        self.width = width
        self.height = height
        self.stars = [
            (self.random.randrange(max(1, width)), self.random.randrange(max(1, height)))
            for _ in range(min(55, max(12, width * height // 90)))
        ]
        self.particles.clear()

    def update(self, frame: FrameBuffer, dt: float, intensity: float = 1.0) -> None:
        self.clock += dt
        frame_width, frame_height = frame.width, frame.height
        if self.width != frame_width or self.height != frame_height:
            self.resize(frame_width, frame_height)

        for index, (x, y) in enumerate(self.stars):
            twinkle = (math.sin(self.clock * 2.3 + index * 1.7) + 1.0) / 2.0
            if twinkle > 0.64:
                frame.put(x, y, "." if twinkle < 0.88 else "*", blend(VIOLET, WHITE, twinkle))

        spawn_count = min(6, int(intensity * dt * 13 + self.random.random()))
        for _ in range(spawn_count):
            if len(self.particles) >= 180:
                break
            x = self.random.randrange(max(1, frame_width))
            self.particles.append(
                Particle(
                    x=float(x),
                    y=-1.0,
                    vx=self.random.uniform(-0.18, 0.18),
                    vy=self.random.uniform(4.0, 10.0),
                    char=self.random.choice(("♥", "♡", "*", "·")),
                    color=self.random.choice((ROSE, PINK, VIOLET, GOLD)),
                    life=self.random.uniform(1.8, 4.0),
                )
            )

        alive: list[Particle] = []
        for particle in self.particles:
            particle.x += particle.vx * dt
            particle.y += particle.vy * dt
            particle.life -= dt
            if particle.life <= 0 or particle.y >= frame_height:
                continue
            if 0 <= particle.x < frame_width:
                frame.put(round(particle.x), round(particle.y), particle.char, particle.color)
                alive.append(particle)
        self.particles = alive


@dataclass(slots=True)
class SwarmHeart:
    x: float
    y: float
    target_x: float
    target_y: float
    delay: float
    progress: float = 0.0


class FinalSwarm:
    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        self.random = random.Random(seed)
        self.width = width
        self.height = height
        self.elapsed = 0.0
        self.hearts: list[SwarmHeart] = []
        self.resize(width, height, reset=True)

    def resize(self, width: int, height: int, reset: bool = False) -> None:
        if not reset and (width, height) == (self.width, self.height):
            return
        self.width = width
        self.height = height
        self.hearts.clear()
        heart_height = max(7, min(height - 6, int(height * 0.68)))
        heart_width = max(15, min(width - 4, heart_height * 2))
        left = (width - heart_width) // 2
        top = max(1, (height - heart_height) // 2 - 1)
        points = heart_points(heart_width, heart_height)
        count = min(240, len(points))
        if len(points) > count:
            points = self.random.sample(points, count)
        for index, (column, row) in enumerate(points):
            target_x = left + column
            target_y = top + row
            self.hearts.append(
                SwarmHeart(
                    x=self.random.uniform(0, max(1, width - 1)),
                    y=self.random.uniform(0, max(1, height - 1)),
                    target_x=float(target_x),
                    target_y=float(target_y),
                    delay=(index % 36) * 0.035,
                )
            )

    def update(self, frame: FrameBuffer, dt: float) -> None:
        if (frame.width, frame.height) != (self.width, self.height):
            self.resize(frame.width, frame.height)
        self.elapsed += dt
        for index, heart in enumerate(self.hearts):
            heart.progress = min(1.0, max(heart.progress, (self.elapsed - heart.delay) / 2.8))
            eased = heart.progress * heart.progress * (3 - 2 * heart.progress)
            x = heart.x + (heart.target_x - heart.x) * eased
            y = heart.y + (heart.target_y - heart.y) * eased
            shimmer = (math.sin(self.elapsed * 3.0 + index * 0.37) + 1) / 2
            color = blend(ROSE, GOLD if index % 7 == 0 else PINK, shimmer * 0.72)
            char = "♥" if index % 3 else "♡"
            frame.put(round(x), round(y), char, color)
