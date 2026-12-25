"""Fengyun's stepped exterior must leave the approach from the bridge visible."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.fengyun_art import OVERHANG
from nthu_quest.player import Player
from nthu_quest.portals import safe_spawn


class FengyunArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        campus = campus_map()
        cls.hall = next(s for s in campus.render_shapes if s.name == "風雲樓")
        cls.bridge = campus.bridge_south
        point = next(p for p in campus.checkpoints.values() if p.name == "風雲樓1")
        cls.entrance = safe_spawn(campus, point, 2)
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE

    def render(self, hall):
        props = building_props(hall)
        self.assertEqual({p.occluder_id for p in props}, {("building", hall.id)})
        for kind in ("building-roof", "building-wall"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        image = pygame.Surface((hall.bounds.w*ART_SCALE, hall.bounds.h*ART_SCALE+80),
                               pygame.SRCALPHA)
        for p in sorted(props, key=lambda p: p.depth):
            image.blit(p.image, p.rect.move(-self.origin.x, 80-self.origin.y))
        return image

    def test_terraces_and_portico_keep_the_bridge_clear(self):
        mask = self.hall.mask.copy()
        image = self.render(self.hall)
        x, y = self.bridge*ART_SCALE-self.origin
        self.assertEqual(image.get_at((round(x), 80+round(y)-5)).a, 0)
        self.assertEqual(image.get_at((round(x), 80+round(y)+5)).a, 255)
        # Both inscriptions survive depth sorting in front of the lower roof.
        letters = pygame.mask.from_threshold(image, pygame.Color("#28564f"), (1, 1, 1, 255))
        self.assertGreater(letters.count(), 200)
        self.assertEqual(self.hall.mask.count(), mask.count())
        self.assertEqual(mask.overlap_area(self.hall.mask, (0, 0)), mask.count())

    def test_glass_portico_does_not_cover_the_ground_floor_spawn(self):
        actor = pygame.Rect(0, 0, 12, 22)
        actor.midbottom = self.entrance*ART_SCALE
        for prop in building_props(self.hall):
            if prop.depth > self.entrance.y:
                visible = prop.rect.clip(actor)
                if visible:
                    area = visible.move(-prop.rect.x, -prop.rect.y)
                    self.assertFalse(prop.image.subsurface(area).get_bounding_rect())

    def test_reversed_and_shifted_path_renders_identically(self):
        ring = self.hall.polygons[0]
        shifted = (ring[15:]+ring[:15])[::-1]
        other = replace(self.hall, polygons=(shifted,))
        self.assertEqual(pygame.image.tobytes(self.render(self.hall), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_walking_below_the_overhang_fades_the_hall_instead_of_standing_on_it(self):
        renderer = CampusRenderer(campus_map(), player_scale=1.4, occluder_opacity=.25)
        key = "building", self.hall.id
        own = [p for p in renderer.props if p.occluder_id == key]
        self.assertTrue(all(p.image.get_flags() & pygame.SRCALPHA for p in own))
        actor = pygame.Surface((16, 24), pygame.SRCALPHA)
        actor.fill("magenta")
        scaled = renderer._scale_actor(actor)
        left, right = OVERHANG[0][0], OVERHANG[-3][0]
        walked = 0
        for y in range(OVERHANG[0][1]+4, OVERHANG[-1][1]-20, 6):
            for x in range(left, right, 4):
                feet = (self.origin+(x, y))/ART_SCALE
                if not campus_map().can_stand(feet, Player.RADIUS):
                    continue
                walked += 1
                rect = scaled.get_rect(midbottom=(round(feet.x*ART_SCALE), round(feet.y*ART_SCALE)))
                props = renderer.visible_props(rect.inflate(40, 40))
                behind = renderer._panels_behind_player(props, feet, rect)
                self.assertFalse([p for p in props if p.overhang and id(p) in behind], tuple(feet))
                window = pygame.Rect(rect.x//2-20, rect.y//2-20, 60, 60)
                native = pygame.Rect(window.x*2, window.y*2, 120, 120)
                keys = renderer._occluding_keys(props, feet, rect.move(-native.x, -native.y), scaled, native, behind)
                self.assertIn(key, keys, tuple(feet))
        self.assertGreater(walked, 20)
        # Half seen through the storeys above, never drawn on top of them.
        feet = pygame.Vector2(1627, 2670)
        frame = renderer._region(pygame.Rect(1600, 2630, 60, 60), feet, actor)
        shade = frame.get_at((54, 80-16))
        self.assertNotEqual(shade[:3], (255, 0, 255))
        self.assertGreater(min(shade.r, shade.b)-shade.g, 60)
