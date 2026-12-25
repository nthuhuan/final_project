"""合勤演藝廳 keeps its window front, box, terrace, stair and timber deck."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.zyxel_hall_art import (
    AUDITORIUM, BAYS, BOX, DECK, GLASS, GLASS_DARK, IRON, OCHRE, ROOF, SIGN,
    TERRACE, TERRACE_FLOOR, TIMBER, WHITE, _canonical, _Plan,
)

MARGIN = 60


class ZyxelHallArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        # The authored map label reads 演藝聽.
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "合勤演藝聽")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        cls.plan = _Plan(_canonical(_rings(cls.hall)))
        cls.props = building_props(cls.hall)
        cls.key = ("building", cls.hall.id)
        cls.image = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        size = pygame.Vector2(cls.hall.bounds.size)*ART_SCALE+(2*MARGIN, 2*MARGIN)
        image = pygame.Surface(size, pygame.SRCALPHA)
        for p in sorted(props, key=lambda p: p.depth):
            image.blit(p.image, p.rect.move(MARGIN-cls.origin.x, MARGIN-cls.origin.y))
        return image

    def color(self, u, d, z):
        x, y = self.plan.point(u, d, z)
        return self.image.get_at((x+MARGIN, y+MARGIN))[:3]

    def count(self, color, rect=None):
        image = self.image if rect is None else self.image.subsurface(rect)
        return pygame.mask.from_threshold(image, pygame.Color(color), (1, 1, 1, 255)).count()

    def world(self, u, d):
        return tuple((self.origin+self.plan.ground(u, d))/ART_SCALE)

    def named(self, name):
        return [p for p in self.props if p.occluder_id == (name, self.hall.id)]

    def test_massing_steps_down_to_the_terrace_and_up_to_the_box(self):
        # The two flat roofs, the blue-grey terrace between them and the stair.
        near = pygame.Vector3(pygame.Color(ROOF)[:3])
        for u, d, z in ((95, -30, DECK), (140, -90, DECK), (self.plan.length+18, 9, BOX-3)):
            self.assertLess(near.distance_to(self.color(u, d, z)), 40)
        self.assertEqual(self.color(27, -22, TERRACE), pygame.Color(TERRACE_FLOOR)[:3])
        # The auditorium's road end stays a blank painted wall.
        self.assertEqual(self.color(AUDITORIUM, -118, 28), pygame.Color(WHITE)[:3])

    def test_three_window_bays_stand_behind_the_deck(self):
        for bay in range(3):
            left = self.plan.point(BAYS+2+27*bay, 0)[0]+MARGIN
            foot = self.plan.point(BAYS+15+27*bay, 0)[1]+MARGIN
            area = pygame.Rect(left, foot-45, 18, 55)
            glass = self.count(GLASS, area)+self.count(GLASS_DARK, area)
            self.assertGreater(glass, 110, f"bay {bay}")
        self.assertGreater(self.count(OCHRE), 40)
        self.assertGreater(self.count(SIGN), 60)
        self.assertGreater(self.count(IRON), 30)

    def test_relief_is_drawn_once_per_pixel(self):
        roofs = [p for p in self.props if p.kind == "building-roof"]
        self.assertGreater(len({p.depth for p in roofs}), 40)
        seen = pygame.Mask(self.image.get_size())
        total = 0
        for p in roofs:
            mask = pygame.mask.from_surface(p.image)
            seen.draw(mask, p.rect.move(MARGIN-self.origin.x, MARGIN-self.origin.y).topleft)
            total += mask.count()
        self.assertEqual(seen.count(), total)

    def test_paving_keeps_clear_of_roads_buildings_and_guided_routes(self):
        (deck,), (walk,), (sign,) = map(self.named, ("hall-deck", "hall-walk", "hall-sign"))
        blocked = [s for s in self.campus.render_shapes if s is not self.hall
                   and s.kind in ("road", "buildings")]
        for p in (deck, walk, sign):
            ink = pygame.mask.from_surface(p.image)
            for x in range(0, p.rect.w, 2):
                for y in range(0, p.rect.h, 2):
                    if not ink.get_at((x, y)):
                        continue
                    at = (p.rect.x+x)//ART_SCALE, (p.rect.y+y)//ART_SCALE
                    for s in blocked:
                        if s.bounds.collidepoint(at):
                            self.assertFalse(s.mask.get_at((at[0]-s.bounds.x, at[1]-s.bounds.y)), (p.occluder_id, s.name))
        # The route glow is painted under every prop, so no route may cross.
        for p in (deck, walk):
            ink = pygame.mask.from_surface(p.image)
            for edge in self.campus.road_network.edges:
                for point in edge.points:
                    x, y = (round(v*ART_SCALE) for v in point)
                    if p.rect.collidepoint(x, y):
                        self.assertFalse(ink.get_at((x-p.rect.x, y-p.rect.y)), edge.path_id)

    def test_walker_on_the_deck_is_never_covered(self):
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        walker = PlayerArt().image
        view = self.hall.bounds.inflate(60, 60)
        empty = renderer._region(view)
        for u, d in ((90, 14), (60, 20), (120, 25)):
            spot = self.world(u, d)
            with self.subTest(spot=spot):
                self.assertTrue(self.campus.can_stand(spot))
                expected = empty.copy()
                actor = renderer._scale_actor(walker)
                expected.blit(actor, actor.get_rect(midbottom=(
                    round(spot[0]*ART_SCALE)-view.x*ART_SCALE,
                    round(spot[1]*ART_SCALE)-view.y*ART_SCALE)))
                frame = renderer._region(view, spot, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

    def test_hall_fades_for_a_walker_behind_it_but_its_paving_does_not(self):
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        walker = PlayerArt().image
        view = self.hall.bounds.inflate(60, 60)
        spot = self.world(60, -92)
        self.assertTrue(self.campus.can_stand(spot))
        empty, frame = renderer._region(view), renderer._region(view, spot, walker)

        def at(u, d, z):
            p = self.origin+self.plan.point(u, d, z)-pygame.Vector2(view.topleft)*ART_SCALE
            return round(p.x), round(p.y)

        self.assertNotEqual(empty.get_at(at(95, -30, DECK)), frame.get_at(at(95, -30, DECK)))
        self.assertEqual(empty.get_at(at(90, 24, TIMBER)), frame.get_at(at(90, 24, TIMBER)))

    def test_shifted_and_reversed_paths_render_identically(self):
        ring, = self.hall.polygons
        other = replace(self.hall, polygons=((ring[5:]+ring[:5])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.image, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring, = self.hall.polygons
        moved = tuple((x+6, y) if i == 3 else (x, y) for i, (x, y) in enumerate(ring))
        other = replace(self.hall, polygons=(moved,))
        self.assertIsNone(_canonical(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        self.assertEqual({p.occluder_id for p in props}, {self.key})


if __name__ == "__main__":
    unittest.main()
