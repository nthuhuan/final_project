"""Keep 學齋's porthole tower, lobby and courtyard arcade registered to its footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.xue_dorm_art import CROWN, HEIGHT, LETTER, LOBBY, PORTHOLE, RAIL, TOWER_DEPTH


class XueDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "學齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        # The lobby's entrance faces southwest from the footprint's lowest tip.
        ring = [pygame.Vector2(p) for p in cls.dorm.polygons[0]]
        tip = max(range(len(ring)), key=lambda i: ring[i].y)
        a, b = ring[tip], max(ring[tip-1], ring[(tip+1) % len(ring)], key=lambda p: -p.x)
        normal = (b-a).rotate(90).normalize()
        if normal.y < 0:
            normal = -normal
        cls.entrance = (a+b)/2+normal*5

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        expected = _native_mask(shape.mask)
        roofs = {HEIGHT: pygame.Mask(expected.get_size()), LOBBY: pygame.Mask(expected.get_size())}
        top = HEIGHT+CROWN+TOWER_DEPTH
        w, h = expected.get_size()
        scene = pygame.Surface((w, h+top), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(-self.origin.x, top-self.origin.y)
            if prop.kind == "building-roof":
                raised = round(prop.depth*ART_SCALE-prop.rect.bottom)
                self.assertIn(raised, roofs)
                roofs[raised].draw(pygame.mask.from_surface(prop.image), pos.move(0, raised-top).topleft)
            scene.blit(prop.image, pos)
        # The tall roof and the low lobby roof partition the footprint exactly.
        tall, lobby = roofs[HEIGHT], roofs[LOBBY]
        self.assertEqual(tall.overlap_area(lobby, (0, 0)), 0)
        self.assertEqual(tall.count()+lobby.count(), expected.count())
        self.assertEqual(tall.overlap_area(expected, (0, 0))+lobby.overlap_area(expected, (0, 0)),
                         expected.count())
        self.assertGreater(lobby.count(), 2000)
        self.assertEqual(len(tall.connected_components()), 1)
        return scene, lobby

    def test_porthole_tower_rises_behind_the_lobby(self):
        original = self.dorm.mask.copy()
        scene, lobby = self.render(self.dorm)
        letters = pygame.mask.from_threshold(scene, pygame.Color(LETTER), (1, 1, 1, 255))
        portholes = pygame.mask.from_threshold(scene, pygame.Color(PORTHOLE), (1, 1, 1, 255))
        self.assertGreater(letters.count(), 80)
        self.assertGreater(portholes.count(), 100)
        # Silver railings keep their cool grey on every shaded, curving face.
        rail = pygame.Color(RAIL)
        railings = 0
        for x in range(scene.get_width()):
            for y in range(scene.get_height()):
                r, g, b, a = scene.get_at((x, y))
                if a and r > 150 and 3 <= g-r <= rail.g-rail.r+1 and abs(g-b) <= 1:
                    railings += 1
        self.assertGreater(railings, 800)
        # The lettering sits on the tower wall directly above the lobby roof.
        x, y = letters.centroid()
        box = lobby.get_bounding_rects()[0].unionall(lobby.get_bounding_rects())
        self.assertTrue(box.left < x < box.right)
        self.assertLess(y, box.top+HEIGHT+CROWN+TOWER_DEPTH-LOBBY)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_lobby_entrance_spawn_stays_in_front_of_the_facade(self):
        actor = pygame.Rect(0, 0, 12, 22)
        actor.midbottom = self.entrance*ART_SCALE
        for prop in building_props(self.dorm):
            if prop.depth > self.entrance.y:
                visible = prop.rect.clip(actor)
                if visible:
                    area = visible.move(-prop.rect.x, -prop.rect.y)
                    self.assertFalse(prop.image.subsurface(area).get_bounding_rect())

    def test_shifted_and_reversed_path_renders_identically(self):
        ring = self.dorm.polygons[0]
        other = replace(self.dorm, polygons=((ring[23:]+ring[:23])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm)[0], "RGBA"),
                         pygame.image.tobytes(self.render(other)[0], "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.dorm.polygons[0]
        moved = tuple((x+4, y) if i == 42 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.dorm, polygons=(moved,))
        props = building_props(other)
        self.assertTrue(props)
        self.assertNotIn(LOBBY, {round(p.depth*ART_SCALE-p.rect.bottom)
                                 for p in props if p.kind == "building-roof"})


if __name__ == "__main__":
    unittest.main()
