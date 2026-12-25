"""Photographs for the ending, taken with the game's own renderers where each errand was run."""
import pygame

from .camera import Camera
from .course import CLASS_SCENE
from .dorm import ROOM_SCENE
from .player_art import character_frame

SCALE = 6  # Pixels per world unit, as close as the game itself.
SIZE = 72*SCALE, 48*SCALE
# Where the protagonist stood: a scene, and a door, machine or counter in it.
SPOTS = {
    "campus": (CLASS_SCENE, None), "english": ("campus", "第二綜合大樓2"), "notebook": ("fengyun-bookshop", "櫃檯"),
    "enrollment": ("campus", "劉炯朗館3"), "atm": ("campus", "郵局"), "card": ("campus", "駐警隊"),
    "repair": (ROOM_SCENE, None),
}


class Photographer:
    def __init__(self, scenes, campus_renderer, indoor_renderers, world, classmates=()):
        self.scenes, self.world = scenes, world
        self.outdoors, self.indoors = campus_renderer, indoor_renderers
        self.classmates = classmates

    def _spot(self, scene, name):
        s, w = self.scenes, self.world
        if scene == CLASS_SCENE:
            return w.seat_chair
        if scene == ROOM_SCENE:
            return w.desk
        if scene != "campus":
            return s.action_positions.get((scene, name))
        if name in s.campus.atms:
            return s.campus.atms[name].entrance
        return next((s.portal_spawns.get(("campus", point.id)) for point in s.campus.checkpoints.values()
                     if point.name == name), None)

    def take(self, task):
        """A picture of the place of a task with the protagonist in it, or None if it is not loaded."""
        scene, name = SPOTS[task]
        if scene not in self.scenes.maps or scene != "campus" and scene not in self.indoors:
            return None
        spot = self._spot(scene, name)
        if spot is None:
            return None
        sprite = character_frame("classroom", 3, 1) if scene == CLASS_SCENE else character_frame("player")
        frame = pygame.Rect((0, 0), SIZE)
        if scene == "campus":
            # Leave room above the head for the building behind.
            area = pygame.Rect(0, 0, SIZE[0]//SCALE, SIZE[1]//SCALE)
            area.center = round(spot[0]), round(spot[1])-10
            return pygame.transform.scale(self.outdoors._region(area, spot, sprite), SIZE)
        picture = pygame.Surface(SIZE)
        renderer = self.indoors[scene]
        npcs, renderer.npcs = renderer.npcs, list(self.classmates) if scene == CLASS_SCENE else renderer.npcs
        try:
            renderer.draw(picture, Camera(SCALE/self.scenes.visual_scales.get(scene, 1.0)), spot, frame, sprite)
        finally:
            renderer.npcs = npcs
        return picture
