"""Keep 同位素館's white block, porch and cream bungalow on the traced footprint."""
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
from nthu_quest.buildings.isotope_art import (ANNEX, AWNING_LIGHT, CURTAIN, DOORWAY, GILT, GILT_LIGHT, IVORY, LOFT, LOW,
                                              MAIN, OUTLINE, PORCH, SHED, TIMBER, TOWER, _blank, _piers, _porch,
                                              isotope_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 30
TOP = TOWER+MARGIN
RING = [pygame.Vector2(p) for p in OUTLINE]


def light(color):
    return sum(color[:3])/3


class IsotopeArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "同位素館")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.hall.mask)
        cls.props = building_props(cls.hall)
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

    def at(self, point, z=0):
        return self.scene.get_at((round(point[0])+MARGIN, round(point[1]-z)+TOP))

    def box(self, *colors):
        """Bounds of some exact colours in the scene, in footprint pixels."""
        rects = [rect for color in colors for rect in pygame.mask.from_threshold(
            self.scene, pygame.Color(color), (2, 2, 2, 255)).get_bounding_rects()]
        self.assertTrue(rects, colors)
        return rects[0].unionall(rects[1:]).move(-MARGIN, -TOP)

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.hall.id)})
        self.assertGreater(len(self.props), 200)

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            piece = pygame.mask.from_surface(prop.image)
            place = self.local(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_every_roof_keeps_its_level(self):
        levels = {round(p.depth*ART_SCALE)-p.rect.bottom for p in self.props if p.kind == "building-roof"}
        self.assertLessEqual({LOW, PORCH, SHED, LOFT, ANNEX, MAIN, TOWER}, levels)
        self.assertTrue(LOW < PORCH < ANNEX < MAIN < TOWER)

    def test_flat_roofs_stay_on_the_footprint(self):
        for prop in self.props:
            z = round(prop.depth*ART_SCALE)-prop.rect.bottom
            if prop.kind != "building-roof" or z not in (PORCH, ANNEX, MAIN):
                continue
            piece = pygame.mask.from_surface(prop.image)
            place = prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+z
            # Vents and the rooftop hut rise a little over their own row.
            self.assertGreaterEqual(self.footprint.overlap_area(piece, place), piece.count()-12)

    def test_the_building_is_solid_without_gaps(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        inner = inset(self.footprint, 3)
        for z in range(0, LOW+1, 2):
            self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)
        image = pygame.Surface(inner.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [RING[3], RING[7], (193, 239), (236, 206), (280, 137), RING[10]])
        block = inset(inner.overlap_mask(pygame.mask.from_surface(image), (0, 0)), 2)
        self.assertGreater(block.count(), 6000)
        for z in range(0, MAIN+1, 4):
            self.assertEqual(gaps.overlap_area(block, (MARGIN, TOP-z)), 0, z)

    def test_the_porch_frames_dark_doors_and_gilt_characters(self):
        wall = _porch(17, Random(1))
        self.assertEqual(wall.get_size(), (17, PORCH))
        self.assertGreater(light(wall.get_at((8, 5))), 190)
        self.assertEqual(wall.get_at((8, 10)), pygame.Color(DOORWAY))
        self.assertGreater(min(light(wall.get_at((x, y))) for x in (0, 1, 2) for y in range(3, PORCH)), 180)
        gilt = self.box(GILT, GILT_LIGHT)         # On the right-hand pier only.
        self.assertGreater(gilt.left, RING[5].lerp(RING[6], .6).x)
        self.assertLessEqual(gilt.right, RING[6].x+1)
        self.assertGreater(gilt.h, 12)

    def test_green_curtains_hang_above_the_porch(self):
        curtains = self.box(CURTAIN)
        self.assertGreaterEqual(curtains.left, RING[3].x)
        self.assertLess(curtains.right, RING[7].x)
        self.assertLess(curtains.bottom, RING[7].y-PORCH+2)

    def test_the_annex_is_lower_and_blank(self):
        wall = _blank(26, ANNEX, Random(1))
        self.assertGreater(min(light(wall.get_at((x, y))) for x in range(26) for y in range(ANNEX)), 180)
        for t in (.62, .75, .9):
            spot = RING[7].lerp(RING[8], t)+(1, 0)
            for z in (14, 20, 26):
                self.assertGreater(light(self.at(spot, z)), 180, (t, z))

    def test_the_bungalow_is_cream_below_a_concrete_eave(self):
        wall = _piers(72, Random(1))
        self.assertEqual(wall.get_size(), (72, LOW))
        eave = pygame.transform.average_color(wall, (0, 1, 72, 5))
        pier = wall.get_at((1, 12))
        self.assertGreater(light(pier), light(eave)+60)
        self.assertGreater(pier.r, pier.b+25)

    def test_awning_and_pergola_shelter_the_road_end(self):
        left, right = RING[1], RING[2]
        awning, pergola = self.box(AWNING_LIGHT), self.box(TIMBER)
        self.assertLess(awning.left, left.x+3)
        self.assertGreater(awning.right, left.lerp(right, .6).x)
        self.assertGreater(pergola.left, left.lerp(right, .35).x)
        self.assertLess(pergola.right, right.x)

    def test_ivory_sheets_cover_the_middle_of_the_bungalow(self):
        sheets = self.box(IVORY)
        middle = RING[0].lerp(RING[1], .5)
        self.assertGreater(pygame.mask.from_threshold(
            self.scene, pygame.Color(IVORY), (2, 2, 2, 255)).count(), 2000)
        self.assertLess(sheets.top, middle.y)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        radius = Player.RADIUS*ART_SCALE
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in RING]
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        for x in range(self.scene.get_width()):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            if column:
                limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.hall.bounds.inflate(60, 80)
        background = self.renderer._region(view)
        for i, j in ((1, 2), (2, 3), (5, 6), (7, 8)):
            for t in (.1, .35, .6, .9):
                with self.subTest(wall=i, at=t):
                    a, b = RING[i], RING[j]
                    out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                    feet = a.lerp(b, t)+out+self.origin
                    pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                    if self.hall.mask.overlap_area(
                            pygame.Mask((2, 2), fill=True),
                            (round(pos[0])-self.hall.bounds.x, round(pos[1])-self.hall.bounds.y)):
                        continue                  # Inside the corner of the court.
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                     pygame.image.tobytes(expected, "RGB"))

        far = RING[0].lerp(RING[1], .4)+(0, -10)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[3:]+ring[:3])[::-1] for ring in self.hall.polygons)
        other = replace(self.hall, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.hall.polygons[0]
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.hall, polygons=polygons)
            self.assertEqual(isotope_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
