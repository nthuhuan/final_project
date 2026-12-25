"""Keep 駐警隊's red porch, stair tower and tiled end on the traced footprint."""
from contextlib import ExitStack
from dataclasses import replace
import os
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.buildings.campus_security_art import (
    ANNEX,
    BADGE_BLUE,
    FLAG_BLUE,
    FLAG_RED,
    GOLD,
    HEIGHT,
    NO_ENTRY,
    NOTICE,
    OUTLINE,
    RED_LIGHT,
    STEEL_LIGHT,
    TOWER,
    _Office,
    _east_end,
    campus_security_props,
)
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = TOWER+40


class CampusSecurityArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.office = next(s for s in cls.campus.render_shapes if s.name == "駐警隊")
        cls.origin = pygame.Vector2(cls.office.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.office.mask)
        cls.props = building_props(cls.office)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite props in depth order with the footprint at (MARGIN, TOP)."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, cls.local(prop))
        return scene

    @classmethod
    def local(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y))

    def spots(self, color):
        """Bounding box of one exact colour in the finished picture."""
        found = pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))
        self.assertGreater(found.count(), 2, color)
        boxes = found.get_bounding_rects()
        return boxes[0].unionall(boxes[1:])

    def roof(self, height):
        """Footprint pixels covered by the roof strips of one height."""
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof" and prop.rect.bottom+height == round(prop.depth*ART_SCALE):
                covered.draw(pygame.mask.from_surface(prop.image),
                             (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+height))
        return covered

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.office.id)})

    def test_three_roofs_together_cover_the_exact_footprint(self):
        main, tower, store = (self.roof(z) for z in (HEIGHT, TOWER, ANNEX))
        self.assertGreater(main.count(), tower.count()*4)
        self.assertGreater(tower.count(), store.count()*2)
        self.assertGreater(store.count(), 60)
        # The raised tower hides the strip of roof right behind it.
        shown = main.count()+tower.count()+store.count()
        hidden = self.footprint.count()-shown
        self.assertEqual(main.overlap_area(tower, (0, 0)), 0)
        self.assertEqual(main.overlap_area(store, (0, 0)), 0)
        self.assertEqual(tower.overlap_area(main, (0, TOWER-HEIGHT)), 0)
        self.assertGreaterEqual(hidden, 0)
        self.assertLess(hidden, (TOWER-HEIGHT)*tower.get_bounding_rects()[0].w)
        for part in (main, tower, store):
            self.assertEqual(part.overlap_area(self.footprint, (0, 0)), part.count())

    def test_roofs_walls_and_porch_never_overlap(self):
        """A faded building must not show a wall through the one before it."""
        loose = ("paving", "grounds", "rooftop", "flag")
        with ExitStack() as patches:
            for part in loose:
                patches.enter_context(patch.object(_Office, part, lambda office: None))
            props = building_props(self.office)
        self.assertGreater(len(props), 60)
        drawn = pygame.Mask(self.scene.get_size())
        for prop in props:
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(drawn.overlap_area(piece, self.local(prop).topleft), 0)
            drawn.draw(piece, self.local(prop).topleft)

    def test_roof_and_walls_join_without_gaps(self):
        ink = pygame.mask.from_surface(self.scene)
        raised = pygame.Mask(self.scene.get_size())
        raised.draw(self.footprint, (MARGIN, TOP-HEIGHT))
        missing = raised.copy()
        missing.erase(ink, (0, 0))
        # The two last columns of the mask lie beyond the traced corner.
        missing.erase(pygame.Mask((4, self.scene.get_height()), fill=True),
                      (MARGIN+round(OUTLINE["rear_w"][0]), 0))
        self.assertEqual(missing.count(), 0)
        # Right of the porch every column is solid down to its foot, except
        # where the eave of the low store leaves the paving in view.
        for x in (*range(30, 75), *range(79, 95)):
            rows = [y for y in range(self.scene.get_height()) if raised.get_at((MARGIN+x, y))]
            shown = [y for y in range(self.scene.get_height()) if ink.get_at((MARGIN+x, y))]
            for y in range(min(rows), max(shown)):
                self.assertTrue(ink.get_at((MARGIN+x, y)), (x, y-TOP))

    def test_photographed_features_stand_where_they_belong(self):
        def x(name):
            return MARGIN+OUTLINE[name][0]

        flag, badge, notice = self.spots(FLAG_RED), self.spots(BADGE_BLUE), self.spots(NOTICE)
        # Flag and badge reach out past the front, the flag flying above the roof.
        self.assertLess(flag.bottom, TOP+OUTLINE["bay_e"][1]-HEIGHT+2)
        self.assertGreaterEqual(flag.w, 10)
        self.assertLess(self.spots(FLAG_BLUE).right, flag.right)
        self.assertLess(badge.right, x("bay_e"))
        self.assertLess(flag.bottom, badge.top)
        self.assertLessEqual(self.spots(GOLD).left, badge.left)
        # The notice board and the round sign stand before the tiled end.
        for spot in (notice, self.spots(NO_ENTRY)):
            self.assertGreater(spot.left, x("front_e"))
            self.assertLess(spot.right, x("rear_e"))
        self.assertGreater(notice.top, TOP+OUTLINE["front_e"][1]-HEIGHT)
        # The steel tank is the top of the tower at the far end.
        tank = self.spots(STEEL_LIGHT)
        self.assertGreater(tank.right, x("store_w"))
        self.assertGreater(self.spots(RED_LIGHT).right, tank.right)

    def test_east_end_is_windowless_pale_tile_with_an_overhang(self):
        wall = _east_end(43, Random(1))
        self.assertEqual(wall.get_size(), (43, HEIGHT))

        def light(y):
            return sum(sum(wall.get_at((x, y))[:3]) for x in range(6, 30))/72

        self.assertGreater(light(1), 190)
        self.assertGreater(light(10), 170)
        self.assertLess(light(18), 110)                         # Shadow below the upper storey.
        self.assertGreater(light(25), 165)
        r, g, b = wall.get_at((0, 10))[:3]                      # Red tile returns at the corner.
        self.assertGreater(r, 2*g)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing upright stands where a walker's feet can reach it."""
        ring = [p+(MARGIN, TOP) for p in _rings(self.office)[0]]
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), Player.RADIUS*ART_SCALE)
        allowed = pygame.mask.from_surface(reach)
        for x in range(round(ring_x(ring, min)), round(ring_x(ring, max))):
            shown = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
            if shown and limit:
                self.assertLessEqual(max(shown), max(limit), x)

    def test_walker_before_the_walls_stays_whole_and_at_the_door_is_revealed(self):
        walker = PlayerArt().image
        renderer = CampusRenderer(self.campus, occluder_opacity=.25)
        scaled = renderer._scale_actor(walker)
        view = self.office.bounds.inflate(60, 70)
        background = renderer._region(view)
        for a, b, t in (("rear_e", "store_e", .3), ("store_w", "rear_w", .4), ("store_w", "rear_w", .8)):
            with self.subTest(wall=a, t=t):
                a, b = pygame.Vector2(OUTLINE[a]), pygame.Vector2(OUTLINE[b])
                feet = a.lerp(b, t)+(b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"), pygame.image.tobytes(expected, "RGB"))

        # Inside the western bay's shadow the roof would hide the walker.
        behind = pygame.Vector2(OUTLINE["bay_w"]).lerp(OUTLINE["bay_e"], .5)-(9, 4)+self.origin
        pos = behind.x/ART_SCALE, behind.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, pos, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(renderer._region(view, pos, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.office.polygons
        other = replace(self.office, polygons=((ring[4:]+ring[:4])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.office.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.office, polygons=polygons)
            self.assertEqual(campus_security_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


def ring_x(ring, pick):
    return pick(p.x for p in ring)


if __name__ == "__main__":
    unittest.main()
