"""Original sixteen-pixel campus adventurer; feet stay on the movement point."""
from functools import lru_cache

import pygame


PALETTE = {
    "ink": "#292b37", "hair": "#40333d", "hair_light": "#70505a",
    "skin": "#e8b18d", "skin_light": "#ffdab1", "skin_dark": "#bb7c70",
    "purple": "#7860a0", "purple_light": "#a18abd", "purple_dark": "#50416e",
    "shirt": "#e4d5b1", "pants": "#354659", "pants_light": "#576278",
    "bag": "#6c8b75", "bag_light": "#a0ae83", "bag_dark": "#435b54",
    "shoe": "#e2d7b9", "shoe_dark": "#a68a72",
}

CLASSMATE_PALETTES = (
    {"hair": "#2f2a30", "hair_light": "#554b54", "purple": "#4d788a", "purple_light": "#75a2b3", "purple_dark": "#355563", "pants": "#38414e", "pants_light": "#556173"},
    {"hair": "#4a332b", "hair_light": "#755346", "purple": "#b5695b", "purple_light": "#d48d7f", "purple_dark": "#85483d", "pants": "#424a56", "pants_light": "#616b7a"},
    {"hair": "#28282f", "hair_light": "#4d4d59", "purple": "#5e856d", "purple_light": "#84ab92", "purple_dark": "#405e4c", "pants": "#3b3f4a", "pants_light": "#595f6e"},
    {"hair": "#543f2d", "hair_light": "#82654b", "purple": "#c29b53", "purple_light": "#dec07e", "purple_dark": "#8f6f35", "pants": "#3d4c5c", "pants_light": "#5b6d80"},
    {"hair": "#362b35", "hair_light": "#635061", "purple": "#6b6f9c", "purple_light": "#9397bf", "purple_dark": "#494c70", "pants": "#343b47", "pants_light": "#515b6b"},
    {"hair": "#3b302a", "hair_light": "#66544a", "purple": "#8f7a68", "purple_light": "#b5a08d", "purple_dark": "#665546", "pants": "#394652", "pants_light": "#586775"},
)

TEACHER_PALETTE = {
    "hair": "#363338", "hair_light": "#6e6973",
    "purple": "#56635a", "purple_light": "#7a8a7f", "purple_dark": "#3a453e",
    "shirt": "#f0ead8", "pants": "#2e363d", "pants_light": "#4c5660",
}


def _resolve_palette(palette_key):
    if palette_key == "player":
        return PALETTE
    if palette_key == "teacher":
        return {**PALETTE, **TEACHER_PALETTE}
    return {**PALETTE, **CLASSMATE_PALETTES[palette_key % len(CLASSMATE_PALETTES)]}


@lru_cache(maxsize=64)
def _character_sprite(facing, frame, palette_key="player", seated=False, has_bag=True):
    colors = _resolve_palette(palette_key)
    image = pygame.Surface((16, 24), pygame.SRCALPHA)

    def block(color, rect):
        pygame.draw.rect(image, colors[color], rect)

    # Alternating planted/raised feet and opposite arms, with an in-between
    # pose for each footfall. Each pose is authored on the same native grid.
    stride = 0 if seated else (0, 1, 0, -1)[frame]
    bob = 2 if seated else int(frame in (1, 3))
    if facing in ("left", "right"):
        # Build the right-facing profile, then mirror the complete pixel grid.
        block("ink", (4, 1+bob, 7, 2))
        block("ink", (3, 3+bob, 10, 6))
        block("hair", (4, 2+bob, 7, 5))
        block("hair_light", (5, 2+bob, 4, 1))
        block("hair_light", (4, 3+bob, 2, 2))
        block("skin", (8, 5+bob, 5, 4))
        block("skin_light", (10, 5+bob, 2, 3))
        block("skin_light", (12, 6+bob, 2, 2))
        block("ink", (11, 5+bob, 1, 2))
        block("skin_dark", (8, 8+bob, 4, 1))
        block("skin", (8, 9+bob, 3, 1))
        block("ink", (5, 10+bob, 7, 7 if seated else 8))
        block("purple", (6, 10+bob, 5, 6 if seated else 7))
        block("purple_light", (7, 10+bob, 3, 2))
        block("shirt", (10, 11+bob, 1, 4 if seated else 5))
        if has_bag:
            # The backpack has a dark seam and a light top flap.
            block("ink", (2, 10+bob, 4, 7))
            block("bag_dark", (3, 10+bob, 3, 6))
            block("bag", (3, 11+bob, 2, 4))
            block("bag_light", (3, 10+bob, 2, 1))
        if seated:
            # Arm resting forward toward the desk and legs tucked in seated pose.
            block("purple_dark", (9, 12+bob, 4, 3))
            block("purple_light", (9, 12+bob, 3, 1))
            block("skin", (12, 13+bob, 2, 2))
            block("ink", (5, 17+bob, 9, 4))
            block("pants", (6, 17+bob, 7, 3))
            block("pants_light", (7, 17+bob, 5, 1))
            block("shoe_dark", (10, 20+bob, 4, 2))
            block("shoe", (11, 20+bob, 3, 1))
        else:
            arm_x = 8+stride
            block("purple_dark", (arm_x, 12+bob, 3, 4))
            block("purple_light", (arm_x, 12+bob, 2, 2))
            block("skin", (arm_x, 16+bob, 2, 2))
            block("ink", (5-stride, 18, 4, 5))
            block("pants", (6-stride, 18, 2, 4))
            block("ink", (8+stride, 18, 4, 5))
            block("pants_light", (9+stride, 18, 2, 3))
            block("shoe_dark", (5-stride, 22, 5, 2))
            block("shoe", (6-stride, 22, 4, 1))
            block("shoe_dark", (9+stride, 22-int(stride != 0), 4, 2))
            block("shoe", (10+stride, 22-int(stride != 0), 3, 1))
        if facing == "left":
            image = pygame.transform.flip(image, True, False)
        return image

    block("ink", (5, 1+bob, 6, 1))
    block("ink", (3, 2+bob, 10, 6))
    block("ink", (4, 8+bob, 8, 2))
    block("hair", (4, 2+bob, 8, 5))
    block("hair_light", (5, 2+bob, 5, 1))
    block("hair_light", (4, 3+bob, 2, 2))
    if facing == "down":
        block("skin", (5, 5+bob, 6, 4))
        block("skin_light", (6, 5+bob, 4, 3))
        block("skin", (4, 6+bob, 1, 2))
        block("skin", (11, 6+bob, 1, 2))
        block("hair", (5, 4+bob, 2, 2))
        block("hair", (8, 4+bob, 3, 1))
        block("ink", (6, 6+bob, 1, 1))
        block("ink", (9, 6+bob, 1, 1))
        block("skin_dark", (7, 8+bob, 2, 1))
    else:
        block("hair", (4, 4+bob, 8, 4))
        block("hair_light", (5, 3+bob, 2, 1))
        block("skin_dark", (6, 8+bob, 4, 1))
    block("skin", (6, 9+bob, 4, 1))
    block("ink", (4, 10+bob, 8, 9-bob))
    block("purple", (5, 10+bob, 6, 7))
    block("purple_light", (5, 10+bob, 5, 2))
    block("purple_dark", (5, 16+bob, 6, 2-bob))
    # Arm silhouettes remain distinct from the jacket, even at overview scale.
    for x, lift in ((2, stride), (11, -stride)):
        block("ink", (x, 11+bob+lift, 3, 6))
        block("purple", (x+1, 11+bob+lift, 2, 4))
        block("purple_light", (x+1, 11+bob+lift, 1, 2))
        block("skin", (x+1, 15+bob+lift, 2, 2))
    if facing == "up" and has_bag:
        block("ink", (5, 11+bob, 6, 7))
        block("bag_dark", (6, 11+bob, 4, 6))
        block("bag", (6, 12+bob, 4, 4))
        block("bag_light", (6, 11+bob, 4, 1))
        block("bag_light", (7, 14+bob, 2, 1))
    elif facing == "down":
        block("shirt", (7, 11+bob, 2, 5))
        if has_bag:
            block("bag_dark", (5, 11+bob, 1, 5))
            block("bag_dark", (10, 11+bob, 1, 5))
        block("purple_light", (6, 12+bob, 1, 3))
    for x, lift in ((5, stride), (9, -stride)):
        block("ink", (x-1, 18, 4, 6-abs(lift)))
        block("pants", (x, 18, 2, 4-abs(lift)))
        block("pants_light", (x, 18, 1, 3-abs(lift)))
        block("shoe_dark", (x-1, 22-abs(lift), 4, 2))
        block("shoe", (x, 22-abs(lift), 3, 1))
    return image


@lru_cache(maxsize=64)
def _sidestep_sprite(facing, step_x, phase, palette_key="player", has_bag=True):
    """20x24 pixel-art sidestep pose (phase 0=launch, 1=wide glide, 2=snap landing)."""
    colors = _resolve_palette(palette_key)
    image = pygame.Surface((20, 24), pygame.SRCALPHA)

    def block(color, rect):
        pygame.draw.rect(image, colors[color], rect)

    step_sign = 1 if step_x >= 0 else -1
    if facing in ("left", "right"):
        # Author right-facing profile sidestep, then mirror for left-facing.
        bob = (1, 2, 0)[phase]
        lean = (1, 2, 0)[phase]
        # Head (centered around x=6..14 with forward lean)
        block("ink", (6 + lean, 1 + bob, 7, 2))
        block("ink", (5 + lean, 3 + bob, 10, 6))
        block("hair", (6 + lean, 2 + bob, 7, 5))
        block("hair_light", (7 + lean, 2 + bob, 4, 1))
        block("hair_light", (6 + lean, 3 + bob, 2, 2))
        block("skin", (10 + lean, 5 + bob, 5, 4))
        block("skin_light", (12 + lean, 5 + bob, 2, 3))
        block("skin_light", (14 + lean, 6 + bob, 2, 2))
        block("ink", (13 + lean, 5 + bob, 1, 2))
        block("skin_dark", (10 + lean, 8 + bob, 4, 1))
        block("skin", (10 + lean, 9 + bob, 3, 1))
        # Torso
        block("ink", (7 + lean, 10 + bob, 7, 8))
        block("purple", (8 + lean, 10 + bob, 5, 7))
        block("purple_light", (9 + lean, 10 + bob, 3, 2))
        block("shirt", (12 + lean, 11 + bob, 1, 5))
        if has_bag:
            bag_shift = -1 if phase == 1 else 0
            block("ink", (4 + lean + bag_shift, 10 + bob, 4, 7))
            block("bag_dark", (5 + lean + bag_shift, 10 + bob, 3, 6))
            block("bag", (5 + lean + bag_shift, 11 + bob, 2, 4))
            block("bag_light", (5 + lean + bag_shift, 10 + bob, 2, 1))
        if phase == 2:
            # Crisp upright snap landing: feet together, arm poised slightly out.
            block("purple_dark", (10, 12, 3, 4))
            block("purple_light", (10, 12, 2, 2))
            block("skin", (11, 16, 2, 2))
            block("ink", (8, 18, 5, 5))
            block("pants", (9, 18, 3, 4))
            block("pants_light", (10, 18, 2, 3))
            block("shoe_dark", (8, 22, 6, 2))
            block("shoe", (9, 22, 5, 1))
        else:
            # Dynamic flare arms (front arm reaching forward, back arm trailing)
            arm_fwd = 13 + lean if phase == 1 else 11 + lean
            block("ink", (arm_fwd - 1, 11 + bob, 4, 4))
            block("purple_dark", (arm_fwd - 1, 12 + bob, 3, 3))
            block("purple_light", (arm_fwd - 1, 12 + bob, 2, 1))
            block("skin", (arm_fwd + 1, 14 + bob, 2, 2))
            # Wide sidestep lunge legs
            spread = 3 if phase == 1 else 2
            back_x = 6 - spread + lean
            front_x = 10 + spread + lean - 1
            block("ink", (back_x, 18, 4, 5))
            block("pants", (back_x + 1, 18, 2, 4))
            block("shoe_dark", (back_x - 1, 21, 5, 2))
            block("shoe", (back_x, 21, 4, 1))
            block("ink", (front_x, 18, 4, 5))
            block("pants_light", (front_x + 1, 18, 2, 4))
            block("shoe_dark", (front_x, 22, 5, 2))
            block("shoe", (front_x + 1, 22, 4, 1))
        if facing == "left":
            image = pygame.transform.flip(image, True, False)
        return image

    # Front ("down") or back ("up") iconic lateral sidestep pose!
    # Author for rightward slide (step_sign == +1), mirror horizontally if moving left.
    bob = (1, 2, 0)[phase]
    shift = (1, 1, 0)[phase]
    cx = 2 + shift  # base offset from original 16px layout into 20px canvas
    # Head
    block("ink", (cx + 5, 1 + bob, 6, 1))
    block("ink", (cx + 3, 2 + bob, 10, 6))
    block("ink", (cx + 4, 8 + bob, 8, 2))
    block("hair", (cx + 4, 2 + bob, 8, 5))
    block("hair_light", (cx + 5, 2 + bob, 5, 1))
    block("hair_light", (cx + 4, 3 + bob, 2, 2))
    if facing == "down":
        block("skin", (cx + 5, 5 + bob, 6, 4))
        block("skin_light", (cx + 6, 5 + bob, 4, 3))
        block("skin", (cx + 4, 6 + bob, 1, 2))
        block("skin", (cx + 11, 6 + bob, 1, 2))
        block("hair", (cx + 5, 4 + bob, 2, 2))
        block("hair", (cx + 8, 4 + bob, 3, 1))
        block("ink", (cx + 6, 6 + bob, 1, 1))
        block("ink", (cx + 9, 6 + bob, 1, 1))
        block("skin_dark", (cx + 7, 8 + bob, 2, 1))
    else:
        block("hair", (cx + 4, 4 + bob, 8, 4))
        block("hair_light", (cx + 5, 3 + bob, 2, 1))
        block("skin_dark", (cx + 6, 8 + bob, 4, 1))
    block("skin", (cx + 6, 9 + bob, 4, 1))
    # Torso
    block("ink", (cx + 4, 10 + bob, 8, 9 - bob))
    block("purple", (cx + 5, 10 + bob, 6, 7))
    block("purple_light", (cx + 5, 10 + bob, 5, 2))
    block("purple_dark", (cx + 5, 16 + bob, 6, max(1, 2 - bob)))
    if facing == "up" and has_bag:
        block("ink", (cx + 5, 11 + bob, 6, 7))
        block("bag_dark", (cx + 6, 11 + bob, 4, 6))
        block("bag", (cx + 6, 12 + bob, 4, 4))
        block("bag_light", (cx + 6, 11 + bob, 4, 1))
        block("bag_light", (cx + 7, 14 + bob, 2, 1))
    elif facing == "down":
        block("shirt", (cx + 7, 11 + bob, 2, 5))
        if has_bag:
            block("bag_dark", (cx + 5, 11 + bob, 1, 5))
            block("bag_dark", (cx + 10, 11 + bob, 1, 5))
        block("purple_light", (cx + 6, 12 + bob, 1, 3))

    if phase == 2:
        # Snap landing: arms poised slightly away from hips, feet clicked cleanly together!
        for arm_x, hand_dx in ((cx + 1, 0), (cx + 12, 1)):
            block("ink", (arm_x, 11, 3, 6))
            block("purple", (arm_x + 1, 11, 2, 4))
            block("purple_light", (arm_x + 1, 11, 1, 2))
            block("skin", (arm_x + hand_dx, 15, 2, 2))
        # Feet snapped together at center
        block("ink", (cx + 5, 18, 6, 6))
        block("pants", (cx + 6, 18, 2, 4))
        block("pants_light", (cx + 8, 18, 2, 4))
        block("shoe_dark", (cx + 5, 22, 6, 2))
        block("shoe", (cx + 6, 22, 4, 1))
    else:
        # Iconic meme arms: both arms flared outward away from body!
        flare = 2 if phase == 1 else 1
        # Shoulder bridges so flared sleeves connect cleanly to the jacket
        block("ink", (cx + 3, 11 + bob, 2, 3))
        block("purple", (cx + 4, 11 + bob, 1, 2))
        block("ink", (cx + 11, 11 + bob, 2, 3))
        block("purple", (cx + 11, 11 + bob, 1, 2))
        # Left (trailing) arm flared out-left
        la_x = cx + 2 - flare
        block("ink", (la_x, 11 + bob, 4, 5))
        block("purple", (la_x + 1, 11 + bob, 3, 3))
        block("purple_light", (la_x + 1, 11 + bob, 2, 1))
        block("skin", (la_x, 14 + bob, 2, 2))
        # Right (leading) arm flared out-right
        ra_x = cx + 10 + flare
        block("ink", (ra_x, 11 + bob, 4, 5))
        block("purple", (ra_x, 11 + bob, 3, 3))
        block("purple_light", (ra_x + 1, 11 + bob, 2, 1))
        block("skin", (ra_x + 2, 14 + bob, 2, 2))

        # Legs: wide crisp lateral stride!
        if phase == 0:
            # Leading (right) leg steps wide right; trailing (left) leg pushes off
            left_leg_x, right_leg_x = cx + 4, cx + 10
            left_lift, right_lift = 1, 0
        else:
            # Peak glide: wide split stance, knees bent
            left_leg_x, right_leg_x = cx + 3, cx + 11
            left_lift, right_lift = 1, 0
        # Trailing leg
        block("ink", (left_leg_x - 1, 18, 4, 6 - left_lift))
        block("pants", (left_leg_x, 18, 2, 4 - left_lift))
        block("pants_light", (left_leg_x, 18, 1, 3 - left_lift))
        block("shoe_dark", (left_leg_x - 1, 22 - left_lift, 4, 2))
        block("shoe", (left_leg_x, 22 - left_lift, 3, 1))
        # Leading leg
        block("ink", (right_leg_x - 1, 18, 4, 6 - right_lift))
        block("pants", (right_leg_x, 18, 2, 4 - right_lift))
        block("pants_light", (right_leg_x, 18, 1, 3 - right_lift))
        block("shoe_dark", (right_leg_x - 1, 22 - right_lift, 5, 2))
        block("shoe", (right_leg_x, 22 - right_lift, 4, 1))

    if step_sign < 0:
        image = pygame.transform.flip(image, True, False)
    return image


def _sprite(facing, frame):
    return _character_sprite(facing, frame, "player", seated=False, has_bag=True)


def npc_sprite(facing="right", variant=0, *, seated=True, role="student"):
    key = "teacher" if role == "teacher" else variant
    return _character_sprite(facing, 0, key, seated=seated, has_bag=False)


@lru_cache(maxsize=1)
def _slide_sprite():
    """Lean back on the backpack with both feet out in front."""
    image = pygame.Surface((24, 24), pygame.SRCALPHA)
    seated = _character_sprite("right", 0, seated=True)
    image.blit(seated, (0, 2), (0, 0, 16, 12))
    image.blit(seated, (2, 14), (0, 12, 16, 7))
    pygame.draw.rect(image, PALETTE["ink"], (7, 20, 12, 4))
    pygame.draw.rect(image, PALETTE["pants"], (8, 20, 10, 3))
    pygame.draw.rect(image, PALETTE["pants_light"], (9, 20, 9, 1))
    for x, y in ((16, 16), (19, 18)):
        pygame.draw.rect(image, PALETTE["ink"], (x, y, 4, 6))
        pygame.draw.rect(image, PALETTE["shoe"], (x + 1, y + 1, 2, 4))
    return image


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
        elif vec.length_squared():
            if abs(vec.x) > abs(vec.y):
                self.facing = "right" if vec.x > 0 else "left"
            else:
                self.facing = "down" if vec.y > 0 else "up"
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
        if direction.length_squared():
            if abs(direction.x) > abs(direction.y):
                self.facing = "right" if direction.x > 0 else "left"
            else:
                self.facing = "down" if direction.y > 0 else "up"
        if moving and direction.length_squared():
            self.elapsed += step_dt * (1.65 if sprint else 1)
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

    def render(self, *, seated=False, sliding=False):
        if sliding:
            return _slide_sprite()
        if seated:
            return _character_sprite("right", 0, "player", seated=True, has_bag=True)
        if self.sidestepping:
            progress = self.sidestep_elapsed / self.sidestep_duration
            phase = 0 if progress < 0.28 else (1 if progress < 0.72 else 2)
            return _sidestep_sprite(self.facing, self._sidestep_step_x, phase, "player", has_bag=True)
        return _sprite(self.facing, self.frame)

    @property
    def image(self):
        return self.render()
