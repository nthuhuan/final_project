"""General Building I keeps its four authored doors and a low main canopy."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props
from nthu_quest.portals import safe_spawn


class AdministrationArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "第一綜合大樓")
        cls.doors = {p.name: p for p in cls.campus.checkpoints.values()
                     if p.name.startswith(cls.hall.name)}
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE

    def render(self, hall):
        props = building_props(hall)
        self.assertEqual({p.occluder_id for p in props}, {("building", hall.id)})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        image = pygame.Surface((hall.bounds.w*ART_SCALE, hall.bounds.h*ART_SCALE+64),
                               pygame.SRCALPHA)
        for p in sorted(props, key=lambda p: p.depth):
            image.blit(p.image, p.rect.move(-self.origin.x, 64-self.origin.y))
        return image

    def test_solar_banks_and_portico_survive_depth_sorting(self):
        image = self.render(self.hall)
        for area in ((35, 50, 120, 126), (180, 10, 190, 143)):
            panels = pygame.mask.from_threshold(image.subsurface(area), pygame.Color("#324e70"),
                                                (1, 1, 1, 255))
            self.assertGreater(panels.count(), 400)
        lobby = image.subsurface((50, 166, 30, 56))
        for color in ("#689b87", "#ffe1a0"):
            self.assertTrue(pygame.mask.from_threshold(lobby, pygame.Color(color),
                                                       (1, 1, 1, 255)).count())

    def test_portico_leaves_the_lawn_exit_clear(self):
        spawn = safe_spawn(self.campus, self.doors["第一綜合大樓1"], 2)
        actor = pygame.Rect(0, 0, 12, 22)
        actor.midbottom = spawn*ART_SCALE
        for p in building_props(self.hall):
            part = actor.clip(p.rect)
            if part and p.depth > spawn.y:
                self.assertFalse(p.image.subsurface(part.move(-p.rect.x, -p.rect.y)).get_bounding_rect())

    def test_reordered_path_keeps_art_collision_and_landings(self):
        mask = self.hall.mask.copy()
        self.assertEqual(len(self.doors), 4)
        spawns = [safe_spawn(self.campus, p, 2) for p in self.doors.values()]
        ring = self.hall.polygons[0]
        other = replace(self.hall, polygons=((ring[17:]+ring[:17])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.hall), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
        self.assertEqual(self.hall.mask.count(), mask.count())
        self.assertEqual(mask.overlap_area(self.hall.mask, (0, 0)), mask.count())
        self.assertEqual(spawns, [safe_spawn(self.campus, p, 2) for p in self.doors.values()])
