"""Keep 靜齋's stepped roofs, gables, canopies and courtyards on the footprint."""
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
from nthu_quest.buildings.jing_dorm_art import (AWNING, BRICK, CANOPY, CANOPY_DARK, CREAM, CROWN, GOLD, HIGH,
                                                IXORA, LOW, MID, MORTAR, NORTH_COURT, NORTH_WELL, OUTLINE,
                                                SOUTH_COURT, SOUTH_WELL, STONE_STOOL, TANK_LIGHT, TERRACE,
                                                YARD, _gable, _gallery, _glass_stair, _rooms, _south_gable,
                                                jing_dorm_props)
from nthu_quest.plan_canvas import inset
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40
TOP = HIGH+CROWN+MARGIN


class JingDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.dorm = next(s for s in cls.campus.render_shapes if s.name == "靜齋")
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
        """Where a colour shows, as a mask over the whole scene."""
        found = pygame.mask.from_threshold(self.scene, pygame.Color(color), (2, 2, 2, 255))
        self.assertTrue(found.count(), color)
        return found

    def roofs(self):
        """The footprint covered at each roof height."""
        covered = {z: pygame.Mask(self.footprint.get_size()) for z in (LOW, MID, HIGH)}
        for prop in self.props:
            if prop.kind == "building-roof":
                z = round(prop.depth*ART_SCALE)-prop.rect.bottom
                self.assertIn(z, covered)
                covered[z].draw(pygame.mask.from_surface(prop.image),
                                (prop.rect.x-round(self.origin.x), prop.rect.y-round(self.origin.y)+z))
        return covered

    def test_every_piece_belongs_to_the_building(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.dorm.id)})

    def test_three_roofs_share_out_the_exact_footprint(self):
        roofs = self.roofs()
        together = pygame.Mask(self.footprint.get_size())
        for z, mask in roofs.items():
            self.assertGreater(mask.count(), 4000, z)
            self.assertEqual(together.overlap_area(mask, (0, 0)), 0)
            together.draw(mask, (0, 0))
        self.assertEqual(together.count(), self.footprint.count())
        self.assertEqual(together.overlap_area(self.footprint, (0, 0)), self.footprint.count())

        def height(x, y):
            return next(z for z, mask in roofs.items() if mask.get_at((round(x), round(y))))

        def middle(a, b, t=.5):
            return pygame.Vector2(a).lerp(b, t)

        # The entrance block and the north-east wing lie a storey below the link.
        self.assertEqual(height(*middle(OUTLINE[11], OUTLINE[6], .5)), LOW)
        self.assertEqual(height(*middle(OUTLINE[15], NORTH_COURT[2], .5)), LOW)
        self.assertEqual(height(*middle(OUTLINE[5], SOUTH_COURT[2], .5)), MID)
        self.assertEqual(height(*middle(OUTLINE[28], OUTLINE[6], .5)), MID)
        # The tanks stand a storey above the south courtyard's other sides.
        self.assertEqual(height(*middle(OUTLINE[37], SOUTH_COURT[0], .5)), HIGH)

    def test_walls_never_cover_each_other_or_their_own_roof(self):
        """A faded building must not show a wall through the one before it."""
        drawn = pygame.Mask(self.scene.get_size())
        for z, mask in self.roofs().items():
            drawn.draw(mask, (MARGIN, TOP-z))
        columns = [p for p in self.props if p.kind == "building-wall"]
        self.assertGreater(len(columns), 120)
        for prop in columns:
            self.assertLessEqual(prop.rect.width, 4)
            piece = pygame.mask.from_surface(prop.image)
            self.assertEqual(drawn.overlap_area(piece, self.local(prop).topleft), 0)
            drawn.draw(piece, self.local(prop).topleft)

    def test_courtyards_show_no_gaps(self):
        ink = pygame.mask.from_surface(self.scene)
        for court, roof in ((SOUTH_WELL, MID), (SOUTH_COURT, MID), (NORTH_WELL, LOW), (NORTH_COURT, LOW)):
            hole = pygame.Surface(self.footprint.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(hole, "white", court)
            opening = pygame.mask.from_surface(hole)
            opening.erase(self.footprint, (0, 0))
            self.assertGreater(opening.count(), 150)
            self.assertEqual(ink.overlap_area(opening, (MARGIN, TOP-roof)), opening.count())

    def test_stepped_roofs_meet_without_a_seam(self):
        """Walls rise from each lower roof to the next without a pinhole."""
        gaps = pygame.mask.from_surface(self.scene)
        gaps.invert()
        over = pygame.Mask(self.scene.get_size())
        # Anything within the footprint raised by LOW lies behind a solid block.
        # The outermost columns are left out: only the eaves reach over them.
        over.draw(inset(self.footprint, 2), (MARGIN, TOP-LOW))
        self.assertEqual(gaps.overlap_area(over, (0, 0)), 0)

    def test_each_courtyard_keeps_its_own_furniture(self):
        def inside(color, court, roof):
            area = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(area, "white", [pygame.Vector2(p)+(MARGIN, TOP-roof) for p in court])
            found = self.spots(color)
            self.assertEqual(found.overlap_area(pygame.mask.from_surface(area), (0, 0)), found.count())

        inside(IXORA, SOUTH_COURT, MID)          # Yellow ixora on the southern lawn,
        inside(STONE_STOOL, NORTH_COURT, LOW)    # stools round the northern table.
        for court, roof in ((SOUTH_COURT, MID), (NORTH_COURT, LOW)):
            box = pygame.Rect(0, 0, 60, 60)
            box.center = pygame.Vector2(court[0])+(MARGIN, TOP-roof)
            kerb = pygame.mask.from_threshold(self.scene.subsurface(box), pygame.Color(BRICK), (2, 2, 2, 255))
            self.assertGreater(kerb.count(), 2)

    def test_photographed_details_stand_in_their_places(self):
        def box(color):
            rects = self.spots(color).get_bounding_rects()
            return rects[0].unionall(rects[1:])

        # Five big tanks and the small one, all on the south-west roof.
        lids = [p for p in self.props if p.kind == "building-fixture"
                and pygame.mask.from_threshold(p.image, pygame.Color(TANK_LIGHT), (2, 2, 2, 255)).count() > 4]
        self.assertEqual(len(lids), 6)
        for lid in lids:
            self.assertLess(self.local(lid).centery-TOP+HIGH, OUTLINE[31][1])
        # The canopy pokes out behind the entrance block; the yard lies west.
        canopy = box(CANOPY).union(box(CANOPY_DARK))
        self.assertGreaterEqual(canopy.left, MARGIN+OUTLINE[9][0]-3)
        self.assertLessEqual(canopy.right, MARGIN+OUTLINE[7][0]+3)
        self.assertGreater(box(YARD).left, MARGIN+OUTLINE[30][0])
        # Gilded names stand on the rubble wall, left of the link's awning.
        self.assertGreater(box(GOLD).left, MARGIN+OUTLINE[5][0])
        self.assertLess(box(GOLD).centerx, box(AWNING).centerx)

    def test_gables_are_blank_and_stairwells_are_glass(self):
        def light(wall, x, y):
            return sum(wall.get_at((x, y))[:3])/3

        gable = _gable(44, LOW, Random(1))
        self.assertTrue(all(light(gable, x, y) > 130 for x in range(44) for y in range(LOW-1)))
        stair = _glass_stair(24, LOW, Random(1))
        mortar = pygame.mask.from_threshold(stair, pygame.Color(MORTAR), (2, 2, 2, 255))
        self.assertGreater(mortar.count(), 24*LOW//5)
        # The south wing's lawn and rubble wall take the lowest storey.
        wing = _south_gable(44, Random(1))
        pale, dark = (sum(light(wing, x, y) for x in range(44))/44 for y in (MID-TERRACE-4, MID-3))
        self.assertLess(dark, pale-50)

    def test_bedroom_fronts_stack_a_window_over_each_unit(self):
        for height, floors in ((LOW, 2), (MID, 3), (HIGH, 4)):
            wall = _rooms(48, height, 4, Random(1))
            self.assertEqual(wall.get_size(), (48, height))
            for floor in range(floors):
                top = 5+11*floor
                for bay in range(4):
                    x = round((bay+.5)*12)-3
                    panes = [sum(wall.get_at((x+i, top+2))[:3])/3 for i in (1, 2, 4, 5)]
                    self.assertLess(min(panes), 80)

    def test_courtyard_elevations_are_solid(self):
        for rows in (LOW, MID):
            wall = _gallery(21, rows, 3, Random(1), hydrant=True)
            self.assertEqual(pygame.mask.from_surface(wall).count(), 21*rows)
            cream = pygame.mask.from_threshold(wall, pygame.Color(CREAM), (2, 2, 2, 255))
            self.assertGreater(cream.count(), rows)

    def test_ground_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        ring = [p+(MARGIN, TOP) for p in max(_rings(self.dorm), key=len)]
        radius = Player.RADIUS*ART_SCALE
        pygame.draw.polygon(reach, "white", ring)
        for a, b in zip(ring, ring[1:]+ring[:1]):
            steps = max(1, round(a.distance_to(b)/2))
            for i in range(steps):
                pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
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

        for a, b, t in ((1, 2, .5), (5, 6, .3), (11, 12, .6), (15, 16, .5), (18, 19, .1)):
            with self.subTest(wall=a):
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

        far = pygame.Vector2(OUTLINE[0]).lerp(OUTLINE[39], .5)+(9, -10)+self.origin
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
            self.assertEqual(jing_dorm_props(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))


if __name__ == "__main__":
    unittest.main()
