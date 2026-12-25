"""Keep 教育館's rear wall, open stair, porch and glazed roof on the footprint."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.buildings.education_hall_art import (BLUE, CANOPY, DOOR, HEIGHT, LOW, PANEL_LIGHT, RAIL, SHED_LIGHT,
                                                     SHEET, SIGN, SKYLIGHT_LIGHT, _corners, _parts)

MARGIN = 24
TOP = HEIGHT+MARGIN


class EducationHallArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hall = next(s for s in campus_map().render_shapes if s.name == "教育館")
        cls.origin = pygame.Vector2(cls.hall.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.hall.mask)
        cls.corner = _corners(_rings(cls.hall))
        cls.parts = _parts(cls.corner, cls.footprint)
        cls.props = building_props(cls.hall)
        cls.scene = cls.render(cls.props)

    @classmethod
    def render(cls, props):
        """Composite the props in depth order on a canvas whose (MARGIN, TOP)
        is the footprint's top-left corner at ground level."""
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+TOP+MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, prop.rect.move(MARGIN-cls.origin.x, TOP-cls.origin.y))
        return scene

    def box(self, color):
        """Bounds of every pixel of ``color``, in footprint coordinates."""
        mask = pygame.mask.from_threshold(self.scene, pygame.Color(color), (1, 1, 1, 255))
        boxes = mask.get_bounding_rects()
        self.assertTrue(boxes, color)
        return boxes[0].unionall(boxes[1:]).move(-MARGIN, -TOP)

    def test_outline_splits_into_the_hall_and_its_low_neighbours(self):
        self.assertIsNotNone(self.corner)
        pieces = [mask for name, mask in self.parts.items() if name != "roof"]
        self.assertEqual(sum(mask.count() for mask in pieces), self.footprint.count())
        for i, a in enumerate(pieces):
            self.assertGreater(a.count(), 60)
            for b in pieces[i+1:]:
                self.assertIsNone(a.overlap(b, (0, 0)))
        self.assertGreater(self.parts["hall"].count(), self.footprint.count()*.8)
        # The straight east eave only bridges the small recess in that wall.
        extra = self.parts["roof"].count()-self.parts["hall"].count()
        self.assertLess(extra, 300)

    def test_every_panel_belongs_to_the_building_and_stands_on_it(self):
        self.assertEqual({p.occluder_id for p in self.props}, {("building", self.hall.id)})
        bounds = self.hall.bounds
        for prop in self.props:
            self.assertGreaterEqual(prop.depth, bounds.top-RAIL)
            self.assertLessEqual(prop.depth, bounds.bottom+1)
            # Nothing hangs below the ground it sorts by.
            self.assertLessEqual(prop.rect.bottom, self.origin.y+self.footprint.get_size()[1]+1)

    def test_rear_wall_never_paints_over_the_raised_roof(self):
        roof = self.parts["roof"]
        stair = round(self.origin.x+self.corner["stair_se"].x)
        tall = [p for p in self.props if p.kind == "building-wall" and p.rect.width <= 4
                and p.rect.height >= HEIGHT and p.rect.x >= stair]
        self.assertGreater(len(tall), 50)
        for prop in tall:
            at = (round(self.origin.x)-prop.rect.x, round(self.origin.y)-HEIGHT-prop.rect.y)
            self.assertEqual(pygame.mask.from_surface(prop.image).overlap_area(roof, at), 0)

    def test_roof_lays_panels_around_the_glazed_atrium(self):
        glass, panels = self.box(SKYLIGHT_LIGHT), self.box(PANEL_LIGHT)
        self.assertGreater(glass.height, glass.width*2)
        self.assertLess(panels.left, glass.left-30)
        self.assertGreater(panels.right, glass.right+30)
        self.assertGreater(panels.bottom, glass.bottom)
        # The ribbed brown shed stands in the south-east of the roof.
        shed = self.box(SHED_LIGHT)
        self.assertGreater(shed.left, glass.right)
        self.assertGreater(shed.top, glass.bottom)
        for box in (glass, shed):
            raised = box.move(0, HEIGHT)
            self.assertGreaterEqual(raised.left, self.corner["sw"].x)
            self.assertLessEqual(raised.right, self.corner["ne"].x)

    def test_porch_shelters_red_doors_in_front_of_the_rear_wall(self):
        # The pavilion's shutter is painted the same red.
        pavilion = round(self.corner["pavilion_nw"].x)
        mask = pygame.mask.from_threshold(self.scene, pygame.Color(DOOR), (1, 1, 1, 255))
        mask.erase(pygame.Mask((self.scene.get_width(), self.scene.get_height()), fill=True),
                   (pavilion+MARGIN, 0))
        boxes = mask.get_bounding_rects()
        doors = boxes[0].unionall(boxes[1:]).move(-MARGIN, -TOP)
        west, east = self.corner["porch_sw"], self.corner["porch_se"]
        self.assertTrue(west.x < doors.left < doors.right < east.x)
        self.assertTrue(west.y-CANOPY < doors.top < doors.bottom <= west.y)

    def test_blue_railed_stair_and_its_shelter_stand_on_the_west_side(self):
        rails, sheet = self.box(BLUE), self.box(SHEET)
        stair = self.corner["stair_se"]
        self.assertLessEqual(rails.left, self.corner["stair_s"].x+1)
        self.assertLess(rails.bottom, stair.y)
        # The shelter runs from over the stair onto the main roof.
        self.assertLess(sheet.left, stair.x)
        signs = self.box(SIGN)
        self.assertGreater(signs.left, stair.x)
        self.assertLess(signs.right, self.corner["porch_nw"].x)

    def test_low_neighbours_stay_one_storey_high(self):
        east = round(self.corner["ne"].x)+12
        opaque = pygame.mask.from_surface(self.scene)
        for x in range(east, self.footprint.get_size()[0]):
            column = [y for y in range(self.footprint.get_size()[1]) if self.footprint.get_at((x, y))]
            if column:
                top = next(y for y in range(self.scene.get_height()) if opaque.get_at((x+MARGIN, y)))
                self.assertGreaterEqual(top-TOP, column[0]-LOW-1)

    def test_shifted_and_reversed_paths_render_identically(self):
        hall, pavilion = self.hall.polygons
        other = replace(self.hall, polygons=((hall[7:]+hall[:7])[::-1], (pavilion[2:]+pavilion[:2])[::-1]))
        self.assertEqual(pygame.image.tobytes(self.scene, "RGBA"),
                         pygame.image.tobytes(self.render(building_props(other)), "RGBA"))

    def test_changed_footprint_falls_back_to_generic_walls(self):
        hall, pavilion = self.hall.polygons
        moved = tuple((x+4, y) if i == 0 else (x, y) for i, (x, y) in enumerate(hall))
        other = replace(self.hall, polygons=(moved, pavilion))
        self.assertIsNone(_corners(_rings(other)))
        props = building_props(other)
        self.assertTrue(props)
        colors = {prop.image.get_at((x, y))[:3] for prop in props
                  for x in range(0, prop.image.get_width(), 2) for y in range(0, prop.image.get_height(), 2)}
        self.assertNotIn(pygame.Color(SKYLIGHT_LIGHT)[:3], colors)


if __name__ == "__main__":
    unittest.main()
