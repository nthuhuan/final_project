"""Keep 君山音樂廳 recognisable, on its traced footprint and inside the site's mist."""
from random import Random
import unittest

from block_checks import BlockChecks
import pygame
import test_pixel_renderer

from nthu_quest.buildings import junshan_art as art
from nthu_quest.campus_renderer import CampusRenderer


class JunshanArtTests(BlockChecks, unittest.TestCase):
    NAME = "君山音樂廳（聯電館）"
    TOP = max(z for _, z in art.CROWN)
    MAKE = staticmethod(art.junshan_props)
    BLOCK = art._Hall
    CORNERS = art.OUTLINE
    FRONT = 18, 19

    def test_it_fades_as_one_building(self):
        self.assertEqual(len(self.body), len(self.props))

    def test_a_moved_shed_also_falls_back_to_generic_walls(self):
        rings = [[pygame.Vector2(p) for p in ring] for ring in (art.OUTLINE, art.SHED)]
        self.assertTrue(art._matches(rings))
        self.assertTrue(art._matches(rings[::-1]))
        self.assertFalse(art._matches(rings[:1]))
        self.assertFalse(art._matches([rings[0], [p+(9, 0) for p in rings[1]]]))

    def test_the_motto_reads_down_from_the_right_column(self):
        self.assertEqual(art.COLUMNS[::-1], ("自強不息", "厚德載物"))
        wall = art._motto_wall(122, Random(1))
        ink = pygame.Color(art.INK)
        for x, column in zip(art.MOTTO_X, art.COLUMNS):
            for k, name in enumerate(column):
                rows = tuple("".join("#" if wall.get_at((x+i, art.MOTTO_TOP+7*k+j)) == ink else "."
                                     for i in range(7)) for j in range(6))
                self.assertEqual(rows, art.MOTTO[name], name)

    def test_the_whole_motto_shows_above_the_lobby_roof(self):
        strokes = sum(row.count("#") for name in "".join(art.COLUMNS) for row in art.MOTTO[name])
        left, _, _, front = art.WALL
        x0, x1, d = left+art.MOTTO_X[0]-3, left+art.MOTTO_X[1]+10, art.NEAR-front
        seen = self.within(self.find(art.INK), (x0, d, art.LOBBY), (x1, d, art.LOBBY),
                           (x1, d, art.HALL+2), (x0, d, art.HALL+2))
        self.assertEqual(seen, strokes)

    def test_roofs_step_up_from_the_canopies_to_the_hall(self):
        self.assertLess(art.LOW, art.CANOPY)
        self.assertLess(art.CANOPY, art.LOBBY)
        self.assertLess(art.LOBBY, art.WING[-1][1])
        self.assertLess(art.WING[0][1], art.AISLE)
        self.assertLess(art.AISLE, art.HALL)
        for color, (x0, x1, y0, y1), z in ((art.RIBS, (76, 134, 225, 236), art.CANOPY), (art.ROOF, (74, 130, 196, 216), art.LOBBY),
                                           (art.ROOF, (16, 60, 184, 212), art.OFFICE), (art.PANEL, (33, 44, 84, 150), art.AISLE)):
            self.assertGreater(self.on_roof(color, x0, x1, art.NEAR-y1, art.NEAR-y0, z, spread=12), .5, (color, z))

    def test_the_wing_falls_away_from_the_entrance(self):
        heights = [z for _, z in art.WING]
        self.assertEqual(heights, sorted(heights, reverse=True))
        first, last, pitch = art.SLITS
        self.assertEqual(len(range(first, last, pitch)), 15)

    def test_terraces_fall_towards_the_open_pit(self):
        rows, heights = [tier[0] for tier in self.block.tiers], [tier[2] for tier in self.block.tiers]
        self.assertEqual(rows, sorted(rows, reverse=True))
        self.assertEqual(heights, sorted(heights, reverse=True))
        self.assertGreater(self.find(art.TREAD, spread=10).count(), 1200)
        pit = pygame.mask.from_surface(self.scene)
        self.assertEqual(self.within(pit, *((x, art.NEAR-y, 0) for x, y in ((56, 4), (156, 4), (156, 40), (56, 40)))), 0)


class VeiledSiteTests(unittest.TestCase):
    """The hall stands inside 打造未來的清華, so the site's mist covers it."""
    def test_the_hall_is_a_pale_silhouette_behind_the_mist(self):
        pygame.init()
        campus = test_pixel_renderer.PixelRendererTests.scene(self, [
            ("buildings", f'<rect id="hall" inkscape:label="{JunshanArtTests.NAME}" x="240" y="240" width="60" height="80"/>'),
            ("打造未來的清華", '<rect id="site" x="200" y="200" width="200" height="200"/>')])
        renderer = CampusRenderer(campus)
        hall = next(s for s in campus.render_shapes if s.kind == "buildings")
        drawn = [p for p in renderer.props if p.occluder_id == ("building", hall.id)]
        self.assertTrue(drawn)
        for prop in drawn:
            solid = pygame.mask.from_surface(prop.image)
            if solid.count():
                self.assertGreater(min(pygame.transform.average_color(solid.to_surface(
                    setsurface=prop.image, unsetcolor=(228, 235, 233)), consider_alpha=False)[:3]), 150)
        self.assertTrue(any(bank.kind == "construction-mist" and bank.rect.colliderect(prop.rect)
                            for bank in renderer.props for prop in drawn))


if __name__ == "__main__":
    unittest.main()
