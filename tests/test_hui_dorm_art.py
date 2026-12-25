"""Keep 慧齋's bays, entrance, galleried courtyards and roof on the footprint."""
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
from nthu_quest.buildings.hui_dorm_art import (BINS, CROWN, EAST_COURT, HEIGHT, HYDRANT, LAP, LOWER_SILL,
                                               OUTLINE, SIGN, STAIR, UPPER_SILL, WEST_COURT, WINGS,
                                               _court_end, _east_end, _lounge, _north_wing, _rooms,
                                               hui_dorm_props)
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HEIGHT+CROWN+MARGIN


class HuiDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "慧齋")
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
            scene.blit(prop.image, cls.local(prop))
        return scene

    @classmethod
    def local(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), TOP-round(cls.origin.y))

    def spots(self, color):
        """Where a colour shows, whether or not its wall turns from the light."""
        found = pygame.Mask(self.scene.get_size())
        for light in (1, .9):
            value = round(255*light)
            shown = [c*value//255 for c in pygame.Color(color)[:3]]
            found.draw(pygame.mask.from_threshold(self.scene, shown, (2, 2, 2, 255)), (0, 0))
        self.assertTrue(found.count(), color)
        return found.get_bounding_rects()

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

    def test_walls_never_cover_the_roof_or_each_other(self):
        """A faded building must not show a wall through the one before it."""
        drawn = pygame.Mask(self.scene.get_size())
        drawn.draw(self.roof(), (MARGIN, TOP-HEIGHT))
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreater(len(columns), 80)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(drawn.overlap_area(piece, self.local(prop).topleft), 0)
            drawn.draw(piece, self.local(prop).topleft)

    def test_courtyards_show_galleries_and_paving_without_gaps(self):
        ink = pygame.mask.from_surface(self.scene)
        for court in (WEST_COURT, EAST_COURT):
            hole = pygame.Surface(self.footprint.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(hole, "white", list(court.values()))
            opening = pygame.mask.from_surface(hole)
            opening.erase(self.footprint, (0, 0))
            self.assertGreater(opening.count(), 1200)
            shown = ink.overlap_area(opening, (MARGIN, TOP-HEIGHT))
            self.assertEqual(shown, opening.count())
            # Pink paving still shows between the gallery and the near roof.
            (x0, y0), (x1, y1) = court["d"], court["c"]
            middle = round(MARGIN+(x0+x1)/2), round(TOP-HEIGHT+(y0+y1)/2-4)
            r, g, b = self.scene.get_at(middle)[:3]
            self.assertGreater(r, g+15)
            self.assertGreater(r, b+15)

    def test_north_wing_repeats_the_photographed_bays(self):
        width = 52
        wall = _north_wing(width, Random(1))
        self.assertEqual(wall.get_size(), (width, HEIGHT))

        def light(x, y):
            return sum(wall.get_at((x, y))[:3])/3

        for bay in range(WINGS):
            middle = round(bay*width/WINGS)+round(width/WINGS/2)
            for sill in (UPPER_SILL, LOWER_SILL):
                self.assertGreater(light(middle+1, sill-2), 215)   # A white mullion
                self.assertLess(light(middle, sill-6), 130)        # between dark panes,
                self.assertGreater(light(middle+3, sill+1), 215)   # with a unit below.
        # The end towards the road has no windows at all.
        blank = _east_end(55, Random(1))
        self.assertTrue(all(sum(blank.get_at((x, y))[:3])/3 > 140
                            for x in range(20, 38) for y in range(HEIGHT-1)))

    def test_courtyard_elevations_stack_two_galleries(self):
        for wall in (_rooms(79, 6, Random(1)), _court_end(21, Random(1)), _lounge(22, Random(1))):
            self.assertEqual(wall.get_height(), HEIGHT)
            self.assertEqual(pygame.mask.from_surface(wall).count(), wall.get_width()*HEIGHT)
        rooms = _rooms(79, 6, Random(1))
        for roof_band, gallery in ((4, 12), (18, 26)):
            dark, pale = (sum(sum(rooms.get_at((x, y))[:3]) for x in range(79))
                          for y in (roof_band, gallery))
            self.assertLess(dark, pale)

    def test_details_stand_where_the_photographs_show_them(self):
        def corner(name, court=OUTLINE):
            return MARGIN+court[name][0]

        # The name board and brick stairs belong to the entrance corner.
        for color in (SIGN, STAIR):
            for rect in self.spots(color):
                self.assertGreaterEqual(rect.left, corner("entry_a")-5)
                self.assertLessEqual(rect.right, corner("entry_b")+6)
        self.assertLess(max(r.right for r in self.spots(SIGN)),
                        max(r.right for r in self.spots(STAIR)))
        # Bins and hydrants are in the west courtyard, at opposite ends.
        hydrant, bins = self.spots(HYDRANT), [r for body, _ in BINS for r in self.spots(body)]
        self.assertGreater(min(r.left for r in hydrant), corner("b", WEST_COURT)-1)
        self.assertLess(max(r.right for r in bins), min(r.left for r in hydrant))
        self.assertGreater(min(r.left for r in bins), corner("a", WEST_COURT))

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        (ring, *_) = sorted(_rings(self.dorm), key=len, reverse=True)
        ring = [p+(MARGIN, TOP) for p in ring]
        radius = Player.RADIUS*ART_SCALE
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        # Only what lies on the ground in front of the walls is of interest.
        for x in range(MARGIN, self.scene.get_width()-MARGIN):
            column = [y for y in range(self.scene.get_height()) if self.scene.get_at((x, y)).a]
            limit = [y for y in range(self.scene.get_height()) if allowed.get_at((x, y))]
            if column and limit:
                self.assertLessEqual(max(column), max(limit), x)

    def test_walker_in_front_stays_whole_and_behind_is_revealed(self):
        walker = PlayerArt().image
        scaled = self.renderer._scale_actor(walker)
        view = self.dorm.bounds.inflate(60, 60)
        background = self.renderer._region(view)

        def ahead(a, b, t):
            a, b = pygame.Vector2(OUTLINE[a]), pygame.Vector2(OUTLINE[b])
            out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
            return a.lerp(b, t)+out+self.origin

        for a, b, t in (("east_c", "east_d", .2), ("east_c", "east_d", .7),
                        ("wing_b", "wing_c", .2), ("wing_b", "wing_c", .65)):
            with self.subTest(wall=a, t=t):
                feet = ahead(a, b, t)
                pos = feet.x/ART_SCALE, feet.y/ART_SCALE
                expected = background.copy()
                expected.blit(scaled, scaled.get_rect(midbottom=(
                    (pos[0]-view.x)*ART_SCALE, (pos[1]-view.y)*ART_SCALE)))
                frame = self.renderer._region(view, pos, walker)
                self.assertEqual(pygame.image.tobytes(frame, "RGB"),
                                 pygame.image.tobytes(expected, "RGB"))

        far = pygame.Vector2(OUTLINE["south_b"]).lerp(OUTLINE["south_c"], .5)-(9, 10)+self.origin
        behind = far.x/ART_SCALE, far.y/ART_SCALE
        opaque = CampusRenderer(self.campus, occluder_opacity=1.0)._region(view, behind, walker)
        self.assertNotEqual(pygame.image.tobytes(opaque, "RGB"),
                            pygame.image.tobytes(self.renderer._region(view, behind, walker), "RGB"))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[2:]+ring[:2])[::-1] for ring in self.dorm.polygons)
        other = replace(self.dorm, polygons=rings[::-1])
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        rings = self.dorm.polygons
        outline = max(range(len(rings)), key=lambda i: len(rings[i]))
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(rings[outline]))
        changed = rings[:outline]+(moved,)+rings[outline+1:]
        for polygons in (changed, rings[:-1]):
            other = replace(self.dorm, polygons=polygons)
            self.assertEqual(hui_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
