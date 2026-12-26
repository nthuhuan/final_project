"""Native pixel sprites with the feet anchored at the movement point."""
from functools import lru_cache
import math
from pathlib import Path

import pygame

from .settings import DEFAULT_SPRINT_MULTIPLIER


CHARACTER_DIR = Path(__file__).resolve().parents[1] / "assets" / "characters"
_FRAME_SIZE = {
    "player": (16, 24),
    "sidestep": (20, 24),
    "slide": (24, 24),
    "classroom": (16, 24),
    "dog": (21, 14),
    "dog_spotted": (21, 14),
}
# Clockwise from east in 45 degree steps, matching screen Y growing downwards.
FACINGS = ("right", "down_right", "down", "down_left", "left", "up_left", "up", "up_right")
# The sheets are drawn facing right; the left views mirror them.
_DIRECTION_ROW = {"down": 0, "right": 1, "left": 1, "up": 2,
                  "down_right": 3, "down_left": 3, "up_right": 4, "up_left": 4}


def facing_axis(facing):
    return pygame.Vector2(1, 0).rotate(45 * FACINGS.index(facing))


def turned_facing(facing, movement):
    """The nearest of the eight views, keeping the current one at rest.

    Following a road that runs between two views would otherwise flicker
    between them."""
    movement = pygame.Vector2(movement)
    if not movement or abs((facing_axis(facing).angle_to(movement) + 180) % 360 - 180) <= 30:
        return facing
    return FACINGS[round(math.atan2(movement.y, movement.x) * 4 / math.pi) % 8]


@lru_cache(maxsize=None)
def _sheet(name):
    source = pygame.image.load(str(CHARACTER_DIR / f"{name}.png"))
    # Give indexed PNGs per-pixel alpha for the tinted sidestep trail.
    sheet = pygame.Surface(source.get_size(), pygame.SRCALPHA)
    sheet.blit(source, (0, 0))
    return sheet


@lru_cache(maxsize=160)
def character_frame(name, column=0, row=0, *, flip=False):
    """Shared, read-only frames. Copy before drawing effects onto one."""
    w, h = _FRAME_SIZE[name]
    frame = _sheet(name).subsurface((column * w, row * h, w, h))
    return pygame.transform.flip(frame, True, False) if flip else frame


def npc_sprite(facing="right", variant=0, *, role="student"):
    # Six seated students, then the professor and the player's seated pose.
    index = 6 if role == "teacher" else variant % 6
    return character_frame("classroom", index % 4, index // 4, flip=facing == "left")


class PlayerArt:
    """Animation state is independent of the player's collision geometry."""
    AFTERIMAGE_DURATION = 0.16
    AFTERIMAGE_INTERVAL = 0.055
    MAX_AFTERIMAGES = 4

    def __init__(self):
        self.facing = "down"
        self.frame = 0
        self.elapsed = 0.0
        self.sidestep_elapsed = 0.0
        self.sidestep_duration = 0.0
        self.sidestep_stationary = False
        self._sidestep_step_x = -1
        self._vertical_step_side = -1
        self._afterimage_timer = 0.0
        self.afterimages = []

    @property
    def sidestepping(self):
        return self.sidestep_duration > 0.0 and self.sidestep_elapsed < self.sidestep_duration

    def _capture_afterimage(self, position):
        if position is None:
            return
        sprite = self.render()
        self.afterimages.append([pygame.Vector2(position), sprite, 0.0, self.AFTERIMAGE_DURATION])
        if len(self.afterimages) > self.MAX_AFTERIMAGES:
            self.afterimages = self.afterimages[-self.MAX_AFTERIMAGES:]

    def trigger_sidestep(self, direction, *, stationary=False, position=None, duration=0.24):
        """Start or immediately restart the sidestep animation and spawn a trail ghost."""
        vec = pygame.Vector2(direction)
        if stationary:
            self.facing = "down"
        else:
            self.facing = turned_facing(self.facing, vec)
        if abs(vec.x) > 1e-6:
            self._sidestep_step_x = 1 if vec.x > 0 else -1
        else:
            self._sidestep_step_x = self._vertical_step_side
            self._vertical_step_side = -self._vertical_step_side
        self.sidestep_stationary = bool(stationary)
        self.sidestep_elapsed = 0.0
        self.sidestep_duration = max(0.01, float(duration))
        self._afterimage_timer = 0.0
        self._capture_afterimage(position)

    def cancel_sidestep(self, *, clear_afterimages=True):
        self.sidestep_elapsed = 0.0
        self.sidestep_duration = 0.0
        self.sidestep_stationary = False
        self._afterimage_timer = 0.0
        if clear_afterimages:
            self.afterimages.clear()

    def update(self, direction, dt, moving=True, sprint=False, *, position=None):
        step_dt = max(0.0, min(float(dt), 0.25))
        if self.afterimages:
            alive = []
            for entry in self.afterimages:
                entry[2] += step_dt
                if entry[2] < entry[3]:
                    alive.append(entry)
            self.afterimages = alive
        if self.sidestepping:
            self.sidestep_elapsed += step_dt
            self._afterimage_timer += step_dt
            progress = self.sidestep_elapsed / self.sidestep_duration
            if position is not None and progress < 0.72 and self._afterimage_timer >= self.AFTERIMAGE_INTERVAL:
                self._afterimage_timer -= self.AFTERIMAGE_INTERVAL
                self._capture_afterimage(position)
            if self.sidestep_elapsed >= self.sidestep_duration:
                self.sidestep_elapsed = 0.0
                self.sidestep_duration = 0.0
                self.sidestep_stationary = False
                self.elapsed = 0.0
                self.frame = 0
            return
        direction = pygame.Vector2(direction)
        self.facing = turned_facing(self.facing, direction)
        if moving and direction.length_squared():
            self.elapsed += step_dt * (DEFAULT_SPRINT_MULTIPLIER if sprint else 1)
            self.frame = int(self.elapsed * 8) % 4
        else:
            self.elapsed = 0.0
            self.frame = 0

    def render_afterimages(self):
        """Return (world_pos, tinted_translucent_surface) tuples oldest-to-newest."""
        ghosts = []
        for pos, sprite, age, max_age in self.afterimages:
            fade = max(0.0, 1.0 - age / max_age)
            alpha = max(1, min(140, round(140 * fade * fade)))
            ghost = sprite.copy()
            ghost.fill((195, 225, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
            ghosts.append((pos, ghost))
        return ghosts

    def render(self, *, seated=False, sliding=False, flip=False):
        if sliding:
            return character_frame("slide", flip=flip)
        if seated:
            return character_frame("classroom", 3, 1)
        if self.sidestepping:
            progress = self.sidestep_elapsed / self.sidestep_duration
            phase = 0 if progress < 0.28 else (1 if progress < 0.72 else 2)
            return character_frame("sidestep", phase, _DIRECTION_ROW[self.facing], flip=self._sidestep_step_x < 0)
        return character_frame("player", self.frame, _DIRECTION_ROW[self.facing], flip=self.facing.endswith("left"))

    @property
    def image(self):
        return self.render()
