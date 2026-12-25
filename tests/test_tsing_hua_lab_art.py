"""Keep 清華實驗室's wings, court, terrace and skybridge on the footprint."""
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
from nthu_quest.buildings.tsing_hua_lab_art import (BASE, BAYS, BELT, COURT, EAVES, END, FIN_RED, FLOORS, FOLD, GLASS,
                                                    HEIGHT, LOUVRES, OUTLINE, PODIUM, PORCH, RED_DECK, RISE, SPAN,
                                                    STOREY, STRIP, TEAL, TERRACE, TERRACOTTA, TOWER, WELL, WELL_DARK,
                                                    WHITE, WING, _court, _foot, _front, _glass, _louvres,
                                                    tsing_hua_lab_props)

MARGIN = 40
TOP = HEIGHT+RISE+MARGIN
NEAR, FAR = pygame.Vector2(OUTLINE[2]), pygame.Vector2(OUTLINE[3])


def light(color):
    return sum(color[:3])/3


class TsingHuaLabArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.lab = next(s for s in cls.campus.render_shapes if s.name == "清華實驗室")
        cls.origin = pygame.Vector2(cls.lab.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.lab.mask)
        cls.props = building_props(cls.lab)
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

    def spot(self, x, d=0, z=0):
        """A plan point in the scene: x along the front, d into the building."""
        along = (FAR-NEAR).normalize()
        point = NEAR+along*x+pygame.Vector2(along.y, -along.x)*d
        return round(point.x)+MARGIN, round(point.y-z)+TOP

    def box(self, color):
        """Where a colour shows, as one box over the whole scene."""
        found = pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))
        self.assertTrue(found.count(), color)
        rects = found.get_bounding_rects()
        return rects[0].unionall(rects[1:])

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.lab.id)})

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        self.assertGreater(len(self.props), 200)
        for prop in self.props:
            piece = pygame.mask.from_surface(prop.image)
            place = self.local(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_roofs_stay_on_the_footprint(self):
        """Every level roof sorts by the ground below it and stays above it."""
        levels = set()
        for prop in self.props:
            if prop.kind != "building-roof":
                continue
            z = round(prop.depth*ART_SCALE)-prop.rect.bottom
            levels.add(z)
            if z < HEIGHT:
                continue                          # The bridge may reach past the outline.
            piece = pygame.mask.from_surface(prop.image)
            place = prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+z
            # The frame over the galleries is a drawn line, not a cut of the mask.
            self.assertGreaterEqual(self.footprint.overlap_area(piece, place), piece.count()-2)
        self.assertLessEqual({0, BASE, HEIGHT, HEIGHT+RISE}, levels)

    def test_the_building_is_solid_without_gaps(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        # The outermost pixels are left out: the mask's edge is stepped two by two.
        inner = inset(self.footprint, 3)
        wing = pygame.Surface(self.footprint.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(wing, "white", [pygame.Vector2(self.spot(*p))-(MARGIN, TOP) for p in
                                            ((0, 0), (END-2, 0), (END-2, WING), (0, WING))])
        tall = inner.overlap_mask(pygame.mask.from_surface(wing), (0, 0))
        self.assertGreater(tall.count(), END*WING*.8)
        for z in range(0, HEIGHT+1, 4):
            self.assertEqual(gaps.overlap_area(tall, (MARGIN, TOP-z)), 0, z)
            if z <= BASE:
                self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)

    def test_front_sets_louvres_beside_the_glass_over_dark_brick(self):
        def mean(x0, x1, z0, z1):
            total = pygame.Vector3()
            for x in range(x0, x1):
                for z in range(z0, z1):
                    total += self.scene.get_at(self.spot(x, 0, z))[:3]
            return total/((x1-x0)*(z1-z0))

        louvres = mean(LOUVRES[0]+2, LOUVRES[1]-2, BASE+3, HEIGHT-8)
        glass = mean(GLASS+3, END-4, BASE+12, HEIGHT-8)
        pink = mean(6, LOUVRES[0]-2, BASE+3, HEIGHT-8)
        brick = mean(6, FOLD-10, 8, BASE-5)
        self.assertGreater(glass.z, glass.x+30)           # Teal.
        self.assertGreater(louvres.x, louvres.z+10)       # Brown slats.
        self.assertGreater(light(pink), light(louvres)+40)
        self.assertGreater(light(louvres), light(brick))
        self.assertGreater(light(mean(6, PODIUM, BASE-1, BASE)), 190)     # The white belt.

    def test_louvres_fill_eight_bays_on_every_floor(self):
        wall = _louvres(120, Random(1))
        self.assertEqual(wall.get_size(), (120, STOREY))
        dark = [wall.get_at((x, 0))[:3] == tuple(pygame.Color(STRIP))[:3] for x in range(120)]
        self.assertEqual(sum(b and not a for a, b in zip([False]+dark, dark)), BAYS)
        front = _front(191, Random(1))
        self.assertEqual(front.get_height(), HEIGHT-BASE)
        for floor in range(FLOORS):
            y = EAVES+floor*STOREY
            self.assertEqual(front.get_at((60, y+STOREY-1)), pygame.Color(WHITE))
            self.assertLess(light(front.get_at((60, y))), 110)

    def test_glass_tower_keeps_a_pale_band_at_every_floor(self):
        wall = _glass(40, Random(1))
        for floor in range(FLOORS):
            band = [wall.get_at((x, floor*STOREY+1))[:3] for x in range(40)]
            panes = [wall.get_at((x, floor*STOREY+6))[:3] for x in range(40)]
            self.assertGreater(band.count(tuple(pygame.Color(TEAL))[:3]), 30)
            self.assertGreater(sum(map(light, band)), sum(map(light, panes))*1.4)

    def test_elevations_are_solid(self):
        for wall in (_front(191, Random(1)), _foot(220, Random(1)), _court(170, Random(1))):
            self.assertEqual(pygame.mask.from_surface(wall).count(), wall.get_width()*wall.get_height())

    def test_porch_slab_folds_down_to_the_ground(self):
        wall = _foot(220, Random(1))
        def slab(x):
            return next(y for y in range(BELT+1, BASE) if wall.get_at((x, y)) == pygame.Color(WHITE))
        self.assertEqual({slab(x) for x in range(PODIUM, 220)}, {BASE-PORCH})
        slope = [slab(x) for x in range(FOLD, PODIUM)]
        self.assertEqual(slope, sorted(slope, reverse=True))
        self.assertGreaterEqual(slope[0], BASE-2)

    def test_court_shows_window_columns_above_the_front_roof(self):
        rows = [light(self.scene.get_at(self.spot(x, COURT, HEIGHT-EAVES-3))) for x in range(62, 160)]
        dark = [value < 110 for value in rows]
        self.assertGreaterEqual(sum(b and not a for a, b in zip([False]+dark, dark)), 6)

    def test_roof_details_follow_the_orthophoto(self):
        # The red floor lies between the stair tower and the front wing's plant.
        red = self.box(RED_DECK)
        self.assertLess(red.right, self.spot(WING+6)[0])
        self.assertGreater(red.top, self.spot(0, TOWER[1]+6, HEIGHT)[1])
        # The light well opens in the terrace, past the glass end.
        well = self.box(WELL_DARK)
        self.assertLess(abs(well.centerx-self.spot(*WELL)[0]), 3)
        self.assertGreater(self.spot(END+4, WELL[1])[0], self.spot(END, WELL[1])[0])
        # Tower and machines rise above the roofs; the aerial's end stays clear.
        self.assertGreater(light(self.scene.get_at(self.spot(212, 130, HEIGHT))), 170)
        self.assertLess(light(self.scene.get_at(self.spot(30, 100, HEIGHT+RISE))), 160)

    def test_red_fins_show_on_the_south_east_end_only(self):
        fins = pygame.mask.from_threshold(self.scene, pygame.Color(*[round(c*.93) for c in
                                          pygame.Color(FIN_RED)[:3]]), (3, 3, 3, 255))
        self.assertGreater(fins.count(), 10)
        for rect in fins.get_bounding_rects():
            self.assertLess(rect.right, self.spot(6, TOWER[1])[0])

    def test_skybridge_meets_the_innovation_centre(self):
        centre = next(s for s in self.campus.render_shapes if s.name == "創新育成中心（新）")
        ring = [p+pygame.Vector2(centre.bounds.topleft)*ART_SCALE for p in _rings(centre)[0]]
        for d in (4, 34):
            end = pygame.Vector2(self.spot(SPAN, d))-(MARGIN, TOP)+self.origin
            reach = min(self.to_segment(end, a, b) for a, b in zip(ring, ring[1:]+ring[:1]))
            self.assertLess(reach, 2.5)
        deck = self.scene.get_at(self.spot(TERRACE+20, 18, BASE))
        self.assertLess(max(abs(a-b) for a, b in zip(deck[:3], pygame.Color(TERRACOTTA)[:3])), 25)

    @staticmethod
    def to_segment(p, a, b):
        t = max(0, min(1, (p-a).dot(b-a)/(b-a).length_squared()))
        return p.distance_to(a.lerp(b, t))

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in _rings(self.lab)[0]]
        radius = Player.RADIUS*ART_SCALE
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        overhang = self.spot(self.width())[0]
        for x in range(self.scene.get_width()):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            if not column:
                continue
            if x > overhang+2:                    # Only the deck hangs over the gap.
                self.assertLess(max(column), self.spot(SPAN, 0, BASE-8)[1], x)
                continue
            limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
            self.assertTrue(limit, x)
            self.assertLessEqual(max(column), max(limit), x)

    @staticmethod
    def width():
        return NEAR.distance_to(FAR)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.lab.bounds.inflate(60, 60)
        background = self.renderer._region(view)
        for a, b, t in ((2, 3, .05), (2, 3, .3), (2, 3, .5), (2, 3, .62), (2, 3, .8), (2, 3, .95)):
            with self.subTest(wall=a, at=t):
                a, b = pygame.Vector2(OUTLINE[a]), pygame.Vector2(OUTLINE[b])
                out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                feet = a.lerp(b, t)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE[0]).lerp(OUTLINE[1], .5)+(0, -14)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[4:]+ring[:4])[::-1] for ring in self.lab.polygons)
        other = replace(self.lab, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.lab.polygons[0]
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.lab, polygons=polygons)
            self.assertEqual(tsing_hua_lab_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
