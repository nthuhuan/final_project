"""Keep 文齋's window grid, porch, raised north wing and roof on the footprint."""
from dataclasses import replace
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.buildings.wen_dorm_art import (BAY, BED, BIN, FENCE, FRONT, GAS, HEIGHT, LAP, NORTH_BAYS, OUTLINE,
                                               PARAPET, PORCH, PORCH_TOP, SIGN, SOLAR, SOUTH_BAYS, STOREY,
                                               TOWER, UPPER, _front, wen_dorm_props)

MARGIN = 40
TOP = HEIGHT+TOWER+MARGIN


class WenDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "文齋")
        cls.origin = pygame.Vector2(cls.dorm.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.dorm.mask)
        cls.props = building_props(cls.dorm)
        cls.scene = cls.render(cls.props)
        cls.renderer = CampusRenderer(cls.campus, occluder_opacity=.25)

    @classmethod
    def render(cls, props):
        """Composite props in depth order with the footprint at (MARGIN, TOP)."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y)))
        return scene

    def pixels(self, color):
        return pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))

    def roof(self):
        covered = pygame.Mask(self.footprint.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                self.assertEqual(prop.rect.bottom+HEIGHT, round(prop.depth*ART_SCALE))
                covered.draw(pygame.mask.from_surface(prop.image),
                             (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+HEIGHT))
        return covered

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.dorm.id)})

    def test_flat_roof_covers_the_exact_footprint(self):
        roof = self.roof()
        self.assertEqual(roof.count(), self.footprint.count())
        self.assertEqual(roof.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_wall_columns_never_paint_over_the_raised_roof(self):
        roof = self.roof()
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreaterEqual(len(columns), (FRONT+50)//4)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            at = round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y
            self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(roof, at), 0)

    def test_front_repeats_the_photographed_grid(self):
        from random import Random
        wall = _front(Random(1))
        self.assertEqual(wall.get_size(), (FRONT, HEIGHT+LAP))
        self.assertEqual(len(SOUTH_BAYS), 7)

        def light(x, y):
            return sum(wall.get_at((x, y+LAP))[:3])/3

        for bays, lowest in ((SOUTH_BAYS, 0), (NORTH_BAYS, 1)):
            for x in bays:
                for floor in range(lowest, UPPER+1):
                    glass = PARAPET+(UPPER-floor)*STOREY+1
                    self.assertGreater(light(x, glass), 200)      # A pale pier, then
                    self.assertLess(light(x+BAY-1, glass), 130)   # the deep-set window.
        # Blank tile at the south end and between the porch and the north wing.
        for x in (3, (PORCH[1]+NORTH_BAYS[0])//2):
            # Only a thin grey conduit crosses it.
            self.assertTrue(all(light(x, y) > 170 for y in range(HEIGHT-3)))
        # The porch is open for two storeys beneath three ribbon windows.
        middle = sum(PORCH)//2
        self.assertEqual(wall.get_at((middle, HEIGHT-5+LAP)).a, 0)
        self.assertEqual(wall.get_at((middle, PORCH_TOP-2+LAP)).a, 255)

    def test_details_stand_in_the_photographed_order(self):
        """Ramp sign and gas pipes south of the porch, bins and fence north of it."""
        sign, gas, bins, fence = (self.pixels(c).get_bounding_rects() for c in (SIGN, GAS, BIN, FENCE))
        left = round(self.origin.x)
        self.assertEqual(left % 2, 0)
        south, north = OUTLINE[0][0], OUTLINE[1][0]
        porch = [MARGIN+south+(north-south)*x/FRONT for x in PORCH]
        self.assertLess(max(r.right for r in sign), porch[0])
        self.assertLess(max(r.right for r in gas), porch[0]+1)
        self.assertGreater(min(r.left for r in bins), porch[1]-6)
        self.assertGreater(min(r.left for r in fence), max(r.left for r in bins))
        self.assertGreater(min(r.left for r in fence), MARGIN+south+BED[0]-6)
        # Six solar racks lie on the roof of the north wing.
        panels = self.pixels(SOLAR)
        self.assertGreater(panels.count(), 600)
        self.assertGreater(panels.get_bounding_rects()[0].left, porch[1])

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the wall reaches where a walker's feet can stand."""
        reach = pygame.Mask(self.scene.get_size())
        reach.draw(self.footprint, (MARGIN, TOP))
        ink = pygame.mask.from_surface(self.scene)
        w, h = self.footprint.get_size()
        for x in range(MARGIN, MARGIN+w):
            column = [y for y in range(self.scene.get_height()) if ink.get_at((x, y))]
            foot = [y for y in range(TOP, TOP+h) if reach.get_at((x, y))]
            if column and foot:
                # Measured straight down a wall that runs at about 50 degrees.
                self.assertLess(max(column)-max(foot), Player.RADIUS*ART_SCALE/.64)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.dorm.bounds.inflate(60, 60)
        south, north = (pygame.Vector2(p) for p in OUTLINE[:2])
        background = self.renderer._region(view)
        out = (north-south).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
        for along in (.05, .2, .33, .45, .58, .8):
            with self.subTest(along=along):
                feet = south.lerp(north, along)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE[3]).lerp(OUTLINE[2], .4)-out+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        (ring,) = self.dorm.polygons
        other = replace(self.dorm, polygons=((ring[2:]+ring[:2])[::-1],))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        (ring,) = self.dorm.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.dorm, polygons=polygons)
            self.assertEqual(wen_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
