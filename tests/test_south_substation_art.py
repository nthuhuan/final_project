"""Keep 南校區變電站's gable, red door and green ribbed roof on the footprint."""
from dataclasses import replace
import os
from pathlib import Path
from random import Random
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.south_substation_art import (BEIGE, DOOR, DOOR_TOP, EAVE, OUTLINE, RED_LIGHT, RIDGE, VERGE,
                                                       _gable, south_substation_props)

MARGIN = 20
TOP = RIDGE+MARGIN


class SouthSubstationArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shed = next(s for s in cls.campus.render_shapes if s.name == "南校區變電站")
        cls.origin = pygame.Vector2(cls.shed.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shed.mask)
        cls.props = building_props(cls.shed)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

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

    def at(self, x, d, z=0):
        """A plan point in the scene, as fractions of the gable and the side."""
        near_left, near_right, far_right, far_left = map(pygame.Vector2, OUTLINE)
        point = near_left.lerp(near_right, x).lerp(far_left.lerp(far_right, x), d)
        return round(point.x)+MARGIN, round(point.y-z)+TOP

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.shed.id)})

    def test_pieces_never_cover_each_other(self):
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece = pygame.mask.from_surface(prop.image)
            place = self.local(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_the_building_is_solid_without_gaps(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        inner = inset(self.footprint, 3)
        for z in range(0, EAVE+1, 2):
            self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)

    def test_roof_rises_to_its_ridge(self):
        """The near verge is a gable: highest in the middle, level at both ends."""
        def top(x):
            return next(y for y in range(self.scene.get_height())
                        if self.scene.get_at((self.at(x, 1)[0], y)).a)
        ends = [top(x)-self.at(x, 1)[1] for x in (.06, .94)]
        self.assertLess(abs(ends[0]-ends[1]), 3)
        self.assertLessEqual(top(.5)-self.at(.5, 1)[1], min(ends)-(RIDGE-EAVE)//2)
        for x in (.2, .8):                        # Green sheets on both slopes.
            r, g, b, _ = self.scene.get_at(self.at(x, .45, 22))
            self.assertGreater(g, r)
            self.assertGreater(g, b+10)

    def test_gable_carries_a_red_door_in_grey_render_over_a_beige_dado(self):
        wall = _gable(54, Random(1))
        self.assertEqual(wall.get_size(), (54, RIDGE))
        self.assertEqual(wall.get_at((0, 0)).a, 0)
        self.assertEqual(wall.get_at((27, 1)).a, 255)
        red = pygame.mask.from_threshold(wall, pygame.Color(RED_LIGHT), (2, 2, 2, 255))
        for rect in red.get_bounding_rects():
            self.assertGreaterEqual(rect.left, DOOR[0])
            self.assertLessEqual(rect.right, DOOR[1])
            self.assertGreaterEqual(rect.top, RIDGE-DOOR_TOP)
        beige = pygame.mask.from_threshold(wall, pygame.Color(BEIGE), (2, 2, 2, 255))
        self.assertGreater(beige.count(), 100)
        # And it faces the viewer, in the middle of the front.
        shown = pygame.mask.from_threshold(self.scene, pygame.Color(RED_LIGHT), (2, 2, 2, 255))
        rects = shown.get_bounding_rects()
        door = rects[0].unionall(rects[1:])
        self.assertLess(abs(door.centerx-self.at(.5, 0)[0]), 4)
        self.assertGreater(door.bottom, self.at(.5, 0)[1]-5)

    def test_roof_and_doorstep_keep_within_the_walkers_clearance(self):
        radius = Player.RADIUS*ART_SCALE
        self.assertLess(VERGE, radius)
        lowest = max(y for y in range(self.scene.get_height())
                     for x in range(self.scene.get_width()) if self.scene.get_at((x, y)).a)
        self.assertLess(lowest, max(p[1] for p in OUTLINE)+TOP+radius)
        box = self.scene.get_bounding_rect()
        self.assertGreater(box.left, MARGIN-radius)
        self.assertLess(box.right, MARGIN+self.footprint.get_size()[0]+radius)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.shed.bounds.inflate(60, 60)
        background = self.renderer._region(view)
        a, b = pygame.Vector2(OUTLINE[0]), pygame.Vector2(OUTLINE[1])
        for t in (.1, .5, .9):
            with self.subTest(at=t):
                out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                feet = a.lerp(b, t)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE[2]).lerp(OUTLINE[3], .5)+(0, -12)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[2:]+ring[:2])[::-1] for ring in self.shed.polygons)
        other = replace(self.shed, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.shed.polygons[0]
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.shed, polygons=polygons)
            self.assertEqual(south_substation_props(other, _rings(other)), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
