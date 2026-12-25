"""Keep 立體機車停車場's brick ends, open bays and solar roof on the traced footprint."""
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
from nthu_quest.buildings.motorcycle_tower_art import (BASE, BLUE, BRICK, CANOPY, END, FASCIA, FASCIA_GREY, FRAME, GREEN_RAMP,
                                                       HEIGHT, HUT, LOUVRE, LOUVRE_DARK, OUTLINE, PANEL_RIDGE, PANELS, PIER, RED,
                                                       RIDGE, SHED, SOLAR, SOLAR_GLINT, STOREY, SUN_FRAME, TIN, YELLOW,
                                                       _bays, _brick, motorcycle_tower_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 30
TOP = CANOPY+MARGIN
RING = [pygame.Vector2(p) for p in OUTLINE]
LEFT = RING[7].x-END


def light(color):
    return sum(color[:3])/3


def pixels(surface, *colors):
    masks = [pygame.mask.from_threshold(surface, pygame.Color(color), (2, 2, 2, 255)) for color in colors]
    for mask in masks[1:]:
        masks[0].draw(mask, (0, 0))
    return masks[0]


class MotorcycleTowerArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.hall = next(s for s in cls.campus.render_shapes if s.name == "立體機車停車場")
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
        rects = pixels(self.scene, *colors).get_bounding_rects()
        self.assertTrue(rects, colors)
        return rects[0].unionall(rects[1:]).move(-MARGIN, -TOP)

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.hall.id)})
        self.assertGreater(len(self.props), 150)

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
        self.assertEqual(levels, {SHED, HUT, HEIGHT, CANOPY})
        self.assertTrue(HUT < BASE+STOREY < HEIGHT < CANOPY)

    def test_the_building_is_solid_without_gaps(self):
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        inner = inset(self.footprint, 3)
        for z in range(0, HUT+1, 2):
            self.assertEqual(gaps.overlap_area(inner, (MARGIN, TOP-z)), 0, z)
        image = pygame.Surface(inner.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [(LEFT, RING[7].y), RING[7], RING[8], RING[9]])
        block = inset(inner.overlap_mask(pygame.mask.from_surface(image), (0, 0)), 2)
        self.assertGreater(block.count(), 22000)
        for z in range(0, HEIGHT+1, 4):
            self.assertEqual(gaps.overlap_area(block, (MARGIN, TOP-z)), 0, z)

    def test_brick_ends_have_two_strips_of_windows_on_each_upper_floor(self):
        for mirrored in (False, True):
            wall = _brick(35, Random(1), mirrored=mirrored)
            self.assertEqual(wall.get_size(), (35, HEIGHT-FASCIA))
            frames = pixels(wall.subsurface((0, 0, 35, HEIGHT-FASCIA-BASE)), FRAME)
            self.assertEqual(len(frames.connected_components()), 6)
            brick = pygame.transform.average_color(wall, (13, 1, 8, HEIGHT-FASCIA-BASE-1))
            granite = pygame.transform.average_color(wall, (0, HEIGHT-FASCIA-5, 35, 4))
            self.assertGreater(brick[0], brick[2]+35)                # Pink above,
            self.assertLess(max(granite[:3])-min(granite[:3]), 12)   # grey below.

    def test_open_bays_lie_between_the_brick_ends(self):
        wall = _bays(BRICK[1][0]-BRICK[0][1], Random(1))
        for floor in range(3):
            void = 4+floor*STOREY
            self.assertLess(light(wall.get_at((14, void))), 60)
            self.assertGreater(light(wall.get_at((14, 13+floor*STOREY+(floor == 2)))), 200)
        self.assertGreater(light(wall.get_at((PIER-BRICK[0][1]-2, 5))), 200)
        colors = {tuple(wall.get_at((x, y))[:3]) for x in range(wall.get_width()) for y in (9, 10, 22, 23)}
        self.assertGreater(len(colors), 8)                           # Scooters of every kind.
        front = RING[7].y
        for x in (PIER-12, PIER+12):
            self.assertLess(light(self.at((LEFT+x, front), HEIGHT-FASCIA-4)), 70)
        for x in (BRICK[0][0]+17, BRICK[1][0]+17):
            red, _, blue, _ = self.at((LEFT+x, front), HEIGHT-FASCIA-9)
            self.assertGreater(red, blue+25)

    def test_a_pale_fascia_crowns_the_whole_front(self):
        for x in range(2, END-2, 5):
            self.assertGreater(light(self.at((LEFT+x, RING[7].y), HEIGHT-5)), 160, x)
        self.assertGreater(self.box(FASCIA_GREY).w, END-3)

    def test_curved_slabs_swing_round_both_ends(self):
        """Each slab edge climbs the screen from the brick towards the corner."""
        for edge, side in ((BRICK[0][0], -1), (BRICK[1][1], 1)):
            rows = []
            for k in (1, 4, 6):
                x = round(LEFT+(edge+k if side > 0 else edge-1-k))+MARGIN
                column = [self.scene.get_at((x, y)) for y in range(TOP+108, TOP+160)]
                # The deepest bright run is the lowest slab.
                rows.append(max(y for y, color in enumerate(column) if light(color) > 195))
            self.assertGreater(rows[0], rows[1], side)
            self.assertGreater(rows[1], rows[2], side)

    def test_solar_canopy_fills_the_roof_in_a_cream_frame(self):
        panels, frame = pixels(self.scene, SOLAR), self.box(SUN_FRAME)
        self.assertGreater(panels.count(), 5000)
        self.assertGreaterEqual(frame.left, PANELS.left-1)
        self.assertLessEqual(frame.right, PANELS.right+1)
        self.assertGreaterEqual(frame.top, PANELS.top-CANOPY-RIDGE)
        for y in (40, 74, 108, 140):                                 # The ridge parts the two slopes.
            self.assertGreater(light(self.at((PANEL_RIDGE, y), CANOPY+RIDGE)), 200)
        self.assertLess(self.box(SOLAR_GLINT).right, PANEL_RIDGE)    # Only the left one shines.

    def test_the_shed_and_the_hut_stand_in_front(self):
        louvres, roof = self.box(LOUVRE, LOUVRE_DARK), self.box(TIN)
        self.assertGreaterEqual(louvres.left, RING[4].x-1)
        self.assertLessEqual(louvres.right, RING[5].x+1)
        self.assertLess(roof.top, louvres.top)
        hut = self.at(RING[1].lerp(RING[2], .6)+(14, 0), HUT)
        self.assertLess(max(hut[:3])-min(hut[:3]), 70)

    def test_signs_mark_the_way_in_and_out(self):
        exits, parking, notice = self.box(RED), self.box(BLUE), self.box(YELLOW)
        self.assertLess(exits.left, RING[5].x+4)
        self.assertGreater(parking.left, LEFT+BRICK[1][0])
        self.assertGreater(notice.left, parking.right-2)
        self.assertGreater(self.box(GREEN_RAMP).left, LEFT+BRICK[1][1]-2)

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
        tried = 0
        for i, j in ((1, 2), (2, 3), (4, 5), (6, 7)):
            for t in (.1, .35, .6, .9):
                a, b = RING[i], RING[j]
                out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
                feet = a.lerp(b, t)+out+self.origin
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                if not self.campus.can_stand(pos):
                    continue                      # Inside the corner by the shed or the hut.
                tried += 1
                with self.subTest(wall=i, at=t):
                    expected = background.copy()
                    expected.blit(scaled, scaled.get_rect(midbottom=(
                        (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                    frame = self.renderer._region(view, pos, walker)
                    self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                     pygame.image.tobytes(expected, "RGB"))
        self.assertGreater(tried, 8)

        far = RING[9].lerp(RING[8], .4)+(0, -10)+self.origin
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
            self.assertEqual(motorcycle_tower_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
