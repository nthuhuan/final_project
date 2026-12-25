"""Keep 創新育成中心（新）'s tall slab, low glass hall and roof garden on the footprint."""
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
from nthu_quest.buildings.incubation_art import (BALCONY, BED, BLACK, BOARD, COPING, CROWN, DECK, FAN, FINS, GLASS_TOP,
                                                 GREAT, HEIGHT, HALL_FIN, LATTICE, LEAN, LEAN_PANE, LINK, LOW, OUTLINE, PIPE, RECESS,
                                                 RIBBONS, ROOF_WALL, SLAB, SOFFIT, TAR, TILES, UNDERCROFT, _court_wall,
                                                 _end_wall, _low_front, _slab_front, incubation_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HEIGHT+CROWN+MARGIN
NEAR, WEST = pygame.Vector2(OUTLINE[12]), pygame.Vector2(OUTLINE[13])


def light(color):
    return sum(color[:3])/3


class IncubationArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "創新育成中心（新）")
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

    def spot(self, x, d=0, z=0):
        """A plan point in the scene: x along the front, d into the building."""
        along = (WEST-NEAR).normalize()
        point = NEAR+along*x+pygame.Vector2(along.y, -along.x)*d
        return round(point.x)+MARGIN, round(point.y-z)+TOP

    def count(self, color, rect=None):
        scene = self.scene if rect is None else self.scene.subsurface(rect)
        return pygame.mask.from_threshold(scene, pygame.Color(color), (2, 2, 2, 255)).count()

    def box(self, color):
        """Where a colour shows, as one box over the whole scene."""
        found = pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))
        self.assertTrue(found.count(), color)
        rects = found.get_bounding_rects()
        return rects[0].unionall(rects[1:])

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.hall.id)})

    def test_two_roofs_cover_the_exact_footprint(self):
        covered = {LOW: pygame.Mask(self.footprint.get_size()), HEIGHT: pygame.Mask(self.footprint.get_size())}
        for prop in self.props:
            if prop.kind == "building-roof":
                rise = round(prop.depth*ART_SCALE)-prop.rect.bottom
                self.assertIn(rise, covered)
                covered[rise].draw(pygame.mask.from_surface(prop.image),
                                   (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+rise))
        self.assertEqual(covered[LOW].overlap_area(covered[HEIGHT], (0, 0)), 0)
        whole = covered[LOW].copy()
        whole.draw(covered[HEIGHT], (0, 0))
        self.assertEqual(whole.count(), self.footprint.count())
        self.assertEqual(whole.overlap_area(self.footprint, (0, 0)), self.footprint.count())

    def test_the_slab_stands_behind_the_low_hall(self):
        """The brick slab ends at its own line; the beds lie in front of it."""
        foot = self.spot(281, SLAB, LOW)[1], self.spot(0, SLAB, LOW)[1]
        self.assertLess(self.box(COPING).bottom, foot[1])
        self.assertGreater(self.box(BED).top, foot[0])
        for x in (30, 140, 270):
            # Sky glass rises above the garden, black glass under its eave.
            self.assertGreater(self.scene.get_at(self.spot(x, SLAB, HEIGHT-GREAT[0]-2)).b, 80)
            self.assertLess(light(self.scene.get_at(self.spot(x, 0, LOW-SOFFIT-2))), 80)
        highest = min(self.local(p).top for p in self.props)
        self.assertLess(highest, self.spot(0, SLAB, HEIGHT)[1]-SLAB/2)

    def test_walls_never_cover_each_other_or_the_roofs(self):
        """A faded building must not show a wall through the one before it."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.props:
            if prop.kind == "building-roof":
                drawn.draw(pygame.mask.from_surface(prop.image), self.local(prop).topleft)
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreater(len(columns), 150)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(drawn.overlap_area(piece, self.local(prop).topleft), 0)
            drawn.draw(piece, self.local(prop).topleft)

    def test_walls_rise_to_both_roofs_without_a_gap(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        # The outermost pixels are left out: the mask's edge is stepped two by two.
        inner = inset(self.footprint, 3)
        for z in range(0, LOW+1, 3):
            self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)
        slab = pygame.Surface(self.footprint.get_size(), pygame.SRCALPHA)
        along = (WEST-NEAR).normalize()
        inward = pygame.Vector2(along.y, -along.x)
        a, b = NEAR-along*60+inward*(SLAB+1), WEST+along*60+inward*(SLAB+1)
        pygame.draw.polygon(slab, "white", (a, b, b+inward*300, a+inward*300))
        slab = inner.overlap_mask(pygame.mask.from_surface(slab), (0, 0))
        for z in range(0, HEIGHT+1, 4):
            self.assertEqual(gaps.overlap_area(slab, (MARGIN, TOP-z)), 0, z)

    def test_elevations_are_solid(self):
        rng = Random(1)
        for wall, size in ((_slab_front(282, rng), (282, HEIGHT-LOW)), (_low_front(281, rng), (281, LOW)),
                           (_court_wall(75, rng), (75, LOW)), (_end_wall(8, rng), (8, HEIGHT))):
            self.assertEqual(wall.get_size(), size)
            self.assertEqual(pygame.mask.from_surface(wall).count(), size[0]*size[1])

    def test_slab_stacks_one_great_window_over_three_ribbons(self):
        wall = _slab_front(282, Random(1))

        def blue(y):
            row = [wall.get_at((x, y)) for x in range(20, 270)]
            return sum(c.b > c.r+12 for c in row)/len(row)

        self.assertGreater(min(blue(y) for y in range(GREAT[0], GREAT[1]-4)), .9)
        for top in RIBBONS:
            self.assertGreater(blue(top+1), .85)
            self.assertLess(blue(top+6), .02)         # Brick between the ribbons.
        # The whole slab floats over the dark recess of the fourth floor.
        self.assertEqual({tuple(wall.get_at((x, RECESS))[:3]) for x in range(282)},
                         {tuple(pygame.Color(BLACK)[:3])})

    def test_glass_hall_leans_out_between_the_canopy_and_the_fins(self):
        wall = _low_front(281, Random(1))

        def glazed(y):
            row = [x for x in range(281) if wall.get_at((x, y)) in (pygame.Color(LEAN), pygame.Color(LEAN_PANE))]
            return min(row), max(row)

        top, bottom = glazed(GLASS_TOP+3), glazed(BALCONY-2)
        self.assertGreater(bottom[0], top[0]+3)
        self.assertLess(bottom[1], top[1]-2)
        # Coloured fins stand only past the corner, behind the balcony.
        for color in FINS[1:]:
            fin = self.box(color)
            self.assertGreater(fin.left, self.spot(272)[0])
        self.assertLess(self.box(HALL_FIN).right, self.spot(LINK+4)[0])
        dark = [light(wall.get_at((x, LOW-8))) for x in range(UNDERCROFT[0], UNDERCROFT[0]+20)]
        self.assertLess(max(dark), 45)

    def test_roof_details_follow_the_orthophoto(self):
        self.assertGreater(self.count(DECK), 4000)
        self.assertGreater(self.count(BED), 2000)
        self.assertGreater(self.count(TAR), 10000)
        # Two banks of three fans on the left of the stair tower's white kerb.
        fans = pygame.mask.from_threshold(self.scene, pygame.Color(FAN), (2, 2, 2, 255))
        fans = [r for r in fans.connected_components(12)]
        self.assertGreaterEqual(len(fans), 6)
        self.assertLess(self.box(PIPE).right, self.spot(166, 218)[0])
        self.assertGreater(self.count(ROOF_WALL), 300)
        # The steel lattice closes the inner end of the court.
        lattice = self.box(LATTICE)
        self.assertGreater(lattice.left, self.spot(128, 127)[0])
        self.assertLess(lattice.right, self.spot(174, 68)[0])
        # The brick terrace over the link lies at the far left, beside the lab.
        self.assertLess(self.box(TILES).right, self.spot(LINK)[0])

    def test_name_board_stands_by_the_undercroft(self):
        x, y = self.spot(254, -6)
        board = pygame.Rect(x, y-14, 28, 16)
        self.assertGreater(self.count(BOARD, board), 60)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in _rings(self.hall)[0]]
        radius = Player.RADIUS*ART_SCALE
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        for x in range(MARGIN-radius, self.scene.get_width()-MARGIN+radius):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
            if column:
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.hall.bounds.inflate(60, 60)
        background = self.renderer._region(view)
        out = (WEST-NEAR).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
        for t in (.05, .2, .33, .5, .7, .86, .95):
            with self.subTest(at=t):
                feet = NEAR.lerp(WEST, t)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE[0]).lerp(OUTLINE[1], .5)+(0, -12)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[4:]+ring[:4])[::-1] for ring in self.hall.polygons)
        other = replace(self.hall, polygons=rings)
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        ring = self.hall.polygons[0]
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(ring))
        for polygons in ((moved,), (ring[:-1],)):
            other = replace(self.hall, polygons=polygons)
            self.assertEqual(incubation_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
