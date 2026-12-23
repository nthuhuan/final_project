"""Small rendered scenes checking visual behavior and movement independence."""
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE, Prop
from nthu_quest.atm_art import atm_props
from nthu_quest.building_art import building_props
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.map_manager import CampusMap
from nthu_quest.player_art import PlayerArt
from nthu_quest.special_art import special_ground


class PixelRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def scene(self, layers, terrain='<rect width="800" height="800" fill="#117733"/>'):
        contents = f'<g inkscape:label="terrain">{terrain}</g>'
        contents += ''.join(f'<g inkscape:label="{kind}">{art}</g>' for kind, art in layers)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "small.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" '
                            'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                            f'viewBox="0 0 800 800">{contents}</svg>', encoding="utf-8")
            return CampusMap(path)

    @staticmethod
    def pixels(image):
        return pygame.image.tobytes(image, "RGBA")

    def assert_near_color(self, image, point, color, radius=2):
        x, y = map(round, point)
        wanted = pygame.Color(color)
        matches = [image.get_at((px, py)) == wanted
                   for py in range(max(0, y-radius), min(image.get_height(), y+radius+1))
                   for px in range(max(0, x-radius), min(image.get_width(), x+radius+1))]
        self.assertTrue(any(matches), f"{color} missing near {(x, y)}")

    def test_rotated_atm_uses_its_footprint_and_joins_depth_sorted_scenery(self):
        campus = self.scene([
            ("ATM", '<g transform="translate(320 280)"><rect id="postal-atm" '
             'inkscape:label="郵局" width="40" height="8" transform="rotate(35)" fill="#00aa22"/></g>'),
        ])
        shape = next(s for s in campus.render_shapes if s.kind == "ATM")
        atm = campus.atms["郵局"]
        self.assertFalse(campus.can_stand(shape.bounds.center, radius=0))
        self.assertTrue(campus.can_stand(atm.entrance, radius=3))
        self.assertGreater(shape.polygons[0][1][1], shape.polygons[0][0][1])
        prop = atm_props(shape)[0]
        self.assertLess(prop.rect.top, shape.bounds.top*ART_SCALE)
        self.assertGreater(prop.image.get_bounding_rect().height, shape.bounds.height*ART_SCALE)
        self.assertEqual(self.pixels(prop.image), self.pixels(atm_props(shape)[0].image))
        renderer = CampusRenderer(campus)
        self.assertIn("atm", [p.kind for p in renderer.visible_props(prop.rect)])
        image = renderer._region(pygame.Rect(0, 0, 200, 200))
        self.assertIn(pygame.Color("#88c7bc"),
                      [image.get_at((x, y)) for y in range(prop.rect.top, prop.rect.bottom)
                       for x in range(prop.rect.left, prop.rect.right)])
        actor = pygame.Surface((80, 80), pygame.SRCALPHA)
        actor.fill("magenta")
        point = pygame.Vector2(shape.bounds.centerx, prop.depth+3)
        scene = renderer._region(pygame.Rect(0, 0, 200, 200), point, actor)
        self.assertEqual(scene.get_at(prop.rect.center), pygame.Color("magenta"))

    def test_species_remain_obstacles_and_preserve_walkway_priorities(self):
        campus = self.scene([
            ("樹木", '<circle id="tree" cx="160" cy="240" r="40"/>'),
            ("櫻花樹", '<circle id="cherry" cx="320" cy="240" r="40"/>'),
            ("梅樹", '<circle id="plum" cx="480" cy="240" r="40"/>'),
            ("龍柏", '<circle id="juniper" cx="600" cy="240" r="40"/>'),
            ("road", '<rect x="80" y="232" width="560" height="16"/>'),
            ("打造未來的清華", '<rect x="300" y="220" width="40" height="40"/>'),
            ("圍欄障壁", '<path d="M400 220 V260" fill="none" stroke="black" stroke-width="4"/>'),
        ])
        self.assertEqual([campus.layer_counts[k] for k in ("樹木", "櫻花樹", "梅樹", "龍柏")], [1, 1, 1, 1])
        for x in (40, 80, 120, 150):
            self.assertFalse(campus.can_stand((x, 67), radius=0))
        self.assertTrue(campus.can_stand((40, 60), radius=0))
        self.assertTrue(campus.can_stand((120, 60), radius=0))
        self.assertTrue(campus.can_stand((150, 60), radius=0))
        self.assertFalse(campus.can_stand((80, 60), radius=0))
        self.assertFalse(campus.can_stand((100, 60), radius=0))
        renderer = CampusRenderer(campus)
        self.assertEqual({p.kind for p in renderer.props if p.kind in ("樹木", "櫻花樹", "梅樹", "龍柏")},
                         {"樹木", "櫻花樹", "梅樹", "龍柏"})

    def test_lawn_does_not_generate_trees_or_change_traversal(self):
        campus = self.scene([("草皮", '<rect id="lawn" x="20" y="20" width="740" height="740"/>')])
        before = campus.walkable.copy()
        renderer = CampusRenderer(campus)
        trees = [p for p in renderer.props if p.kind == "樹木"]
        self.assertFalse(trees, "Lawns must not add random trees to the authored map")
        renderer._region(pygame.Rect(0, 0, 190, 190))
        self.assertEqual(campus.walkable.count(), before.count())
        self.assertEqual(campus.walkable.overlap_area(before, (0, 0)), before.count())

    def test_exterior_forest_stops_at_svg_paper_boundary(self):
        campus = self.scene([], terrain='<rect x="240" y="240" width="320" height="320"/>')
        renderer = CampusRenderer(campus)
        self.assertTrue(renderer._forest_allowed(10, 10))
        self.assertFalse(campus.can_stand((10, 10), radius=0))
        self.assertTrue(renderer._forest((0, 0)))
        world = pygame.Rect(4100, 4100, 80, 70)
        self.assertFalse(campus.can_stand(world.center, radius=0))
        props = renderer.visible_props(pygame.Rect(world.x*2, world.y*2, world.w*2, world.h*2))
        self.assertFalse(props, "The forest must stop at the SVG paper boundary")
        image = renderer._region(world)
        self.assertEqual(image.get_at((20, 20)), pygame.Color("#172b28"))
        image = renderer._region(pygame.Rect(0, 0, 40, 40))
        colors = {image.get_at((x, y))[:3]
                  for y in range(0, image.get_height(), 3) for x in range(0, image.get_width(), 3)}
        self.assertGreater(len(colors), 10)
        self.assertFalse(renderer._forest_allowed(-1, 20))
        self.assertFalse(renderer._forest_allowed(200, 20))

    def test_overview_margins_are_plain_and_use_prepared_cache(self):
        renderer = CampusRenderer(self.scene([], terrain='<rect x="240" y="240" width="320" height="320"/>'))
        class FixedCamera:
            overview = True
            def transform(self, size, position, viewport):
                return .5, pygame.Vector2(50, 50)
        screen = pygame.Surface((200, 200))
        with patch.object(renderer, "_make_overview", wraps=renderer._make_overview) as build:
            renderer.prepare_overview()
            renderer.draw(screen, FixedCamera(), (100, 100), screen.get_rect())
            self.assertEqual(build.call_count, 1)
        self.assertEqual(screen.get_at((20, 70)), pygame.Color("#172b28"))
        self.assertEqual(screen.get_at((170, 100)), pygame.Color("#172b28"))
        self.assertEqual(screen.get_at((55, 55)), pygame.Color("#172b28"))
        self.assertNotEqual(screen.get_at((85, 85)), pygame.Color("#172b28"))

    def test_campus_npc_uses_foot_depth_without_fading_or_entering_static_tiles(self):
        renderer = CampusRenderer(self.scene([]), occluder_opacity=0.1)
        world = pygame.Rect(0, 0, 60, 50)
        actor = pygame.Surface((10, 20), pygame.SRCALPHA)
        actor.fill("blue")
        npc = pygame.Surface((14, 14), pygame.SRCALPHA)
        npc.fill("orange")
        background = renderer._region(world)
        renderer.npcs = [(pygame.Vector2(30, 30), npc)]
        self.assertEqual(self.pixels(background), self.pixels(renderer._region(world)))
        for y, color in ((29, "orange"), (31, "blue")):
            frame = renderer._region(world, (30, y), actor)
            self.assertEqual(frame.get_at((60, 53)), pygame.Color(color))

    def test_foreground_stays_opaque_and_uses_ground_depth(self):
        renderer = CampusRenderer(self.scene([]))
        ground = pygame.Surface((512, 512)); ground.fill("black")
        roof = pygame.Surface((80, 65), pygame.SRCALPHA); roof.fill("red")
        prop = Prop(roof, pygame.Rect(20, 10, 80, 65), 31, "roof")
        actor = pygame.Surface((10, 20), pygame.SRCALPHA); actor.fill("blue")
        with patch.object(renderer, "visible_props", return_value=[prop]), \
                patch.object(renderer, "_ground_chunk", return_value=ground):
            behind = renderer._region(pygame.Rect(0, 0, 60, 50), (30, 30), actor)
            self.assertEqual(behind.get_at((25, 20)), pygame.Color("red"))
            overlap = behind.get_at((60, 50))
            self.assertEqual(overlap, pygame.Color("red"))
            in_front = renderer._region(pygame.Rect(0, 0, 60, 50), (30, 35), actor)
            self.assertEqual(in_front.get_at((60, 60)), pygame.Color("blue"))
        self.assertEqual(roof.get_at((40, 40)), pygame.Color("red"))

    def test_construction_renders_white_fence_mist_and_never_clips_south_buildings(self):
        campus = self.scene([
            ("buildings",
             '<rect id="inside-bld" inkscape:label="禮齋" x="240" y="256" width="80" height="80"/>'
             '<rect id="south-bld" inkscape:label="劉炯朗館" x="240" y="404" width="100" height="80"/>'),
            ("打造未來的清華", '<rect id="site" x="200" y="200" width="200" height="200"/>'),
        ])
        renderer = CampusRenderer(campus)
        kinds = {p.kind for p in renderer.props}
        self.assertIn("construction-fence", kinds)
        self.assertIn("construction-mist", kinds)

        # Render the region containing both the construction site and the south building.
        image = renderer._region(pygame.Rect(40, 40, 80, 90))
        # South building (劉炯朗館, 6 floors -> raised ~47 art px upward) extrudes
        # into y < 100 (screen-local y < 120) and must NOT be clipped to white.
        south_roof_px = image.get_at(((72 - 40) * ART_SCALE, (96 - 40) * ART_SCALE))
        self.assertNotEqual(south_roof_px[:3], (255, 255, 255))
        # Blue roof of 劉炯朗館 stays saturated blue rather than pale fog.
        self.assertGreater(south_roof_px.b, south_roof_px.r + 10)

        # Perimeter of the construction site has bright white hoarding panels.
        north_edge_colors = {
            image.get_at((x, y))[:3]
            for y in range((50 - 40) * ART_SCALE - 18, (50 - 40) * ART_SCALE + 2)
            for x in range((52 - 40) * ART_SCALE, (98 - 40) * ART_SCALE)
        }
        self.assertIn(pygame.Color("#f2f6f4")[:3], north_edge_colors)

        # Interior of the construction site (north of the south building's raised roof)
        # is hazy/pale rather than pure solid white.
        interior_colors = {
            image.get_at((x, y))[:3]
            for y in range((54 - 40) * ART_SCALE, (74 - 40) * ART_SCALE, 2)
            for x in range((56 - 40) * ART_SCALE, (94 - 40) * ART_SCALE, 2)
        }
        self.assertGreater(len(interior_colors), 3)
        self.assertTrue(all(min(rgb) >= 150 for rgb in interior_colors))

    def test_stroke_only_stadium_gets_full_art_without_changing_raw_svg_paint(self):
        campus = self.scene([("特別渲染", '<rect id="stadium" inkscape:label="操場" '
                            'x="80" y="80" width="480" height="240" fill="none" '
                            'stroke="black" stroke-width="4"/>')])
        shape = next(s for s in campus.render_shapes if s.id == "stadium")
        self.assertTrue(shape.mask.get_at((80-shape.bounds.x, 50-shape.bounds.y)))
        self.assertEqual(campus.surface.get_at((80, 50)), pygame.Color("#117733"))
        art = special_ground(shape)
        colors = {art.get_at((x, y))[:3] for y in range(art.get_height()) for x in range(art.get_width())}
        self.assertIn(pygame.Color("#9d5549")[:3], colors)
        self.assertIn(pygame.Color("#6f955d")[:3], colors)
        self.assertTrue(campus.can_stand((80, 50), radius=0))

    def test_l_shaped_building_facades_never_pierce_its_own_raised_roof(self):
        campus = self.scene([("buildings", '<path id="complex" inkscape:label="test-building" '
                            'd="M160 160 H640 V640 H480 V320 H160 Z"/>')])
        shape = next(s for s in campus.render_shapes if s.id == "complex")
        props = building_props(shape)
        roofs = [p for p in props if p.kind == "building-roof"]
        walls = [p for p in props if p.kind == "building-wall"]
        self.assertTrue(roofs)
        self.assertTrue(walls)
        roof_mask = pygame.Mask((400, 400))
        for prop in roofs:
            roof_mask.draw(pygame.mask.from_surface(prop.image), prop.rect.topleft)
        self.assertGreater(sum(pygame.mask.from_surface(p.image).count() for p in walls), 0)
        for prop in walls:
            wall_mask = pygame.mask.from_surface(prop.image)
            self.assertEqual(roof_mask.overlap_area(wall_mask, prop.rect.topleft), 0,
                             "A facade must not cover its own building's projected roof plane")

    def test_rotated_parking_and_court_keep_authored_orientation(self):
        campus = self.scene([
            ("停車位", '<rect id="park" x="160" y="120" width="240" height="80" '
             'transform="rotate(30 280 160)"/>'),
            ("特別渲染", '<rect id="court" inkscape:label="籃球場" '
             'x="120" y="360" width="320" height="160" transform="rotate(30 280 440)"/>'),
        ])
        renderer = CampusRenderer(campus)
        parking = next(s for s in campus.render_shapes if s.id == "park")
        points, closed = parking.lines[0]
        edge = pygame.Vector2(points[1])-points[0]
        self.assertTrue(closed)
        self.assertAlmostEqual(math.degrees(math.atan2(edge.y, edge.x)), 30, delta=.01)
        chunk = renderer._ground_chunk((0, 0))
        for a, b in zip(points, points[1:]+points[:1]):
            middle = (pygame.Vector2(a)+pygame.Vector2(b)) / 2 * ART_SCALE
            self.assert_near_color(chunk, middle, "#eeeeda")
        court = next(s for s in campus.render_shapes if s.id == "court")
        art = special_ground(court)
        center = pygame.Vector2(70, 110)
        # Four lanes span the source long axis; each court's long sideline
        # follows the perpendicular, 120° source-short-axis direction.
        lane_width = (1-2*.025-3*.016)/4
        for lane in range(4):
            across = .025+lane*(lane_width+.016)+lane_width*.05
            for length in (.30, .70):
                point = pygame.Vector2(30+80*across, 90+40*(.04+.92*length))
                point = (point-center).rotate(30)+center
                local = (point-pygame.Vector2(court.bounds.topleft))*ART_SCALE
                self.assert_near_color(art, local, "#e1e4cb", radius=2)

    def test_render_and_character_are_repeatable_across_cache_order(self):
        campus = self.scene([("草皮", '<rect id="green" x="40" y="40" width="600" height="600"/>')])
        renderer = CampusRenderer(campus)
        actor = PlayerArt()
        actor.update((1, 0), .15, moving=True)
        moving = self.pixels(actor.render())
        self.assertEqual(actor.facing, "right")
        first = renderer._region(pygame.Rect(0, 0, 120, 120), (60, 60), actor.render())
        renderer._region(pygame.Rect(-150, -150, 120, 120))
        again = renderer._region(pygame.Rect(0, 0, 120, 120), (60, 60), actor.render())
        self.assertEqual(self.pixels(first), self.pixels(again))
        actor.update((1, 0), .1, moving=False)
        self.assertEqual(actor.frame, 0)
        self.assertNotEqual(moving, self.pixels(actor.render()))
        actor.update((0, 0), .2, moving=False)
        self.assertEqual(actor.render().get_size(), (16, 24))

    def test_equal_depth_props_keep_order_when_viewport_candidates_change(self):
        renderer = CampusRenderer(self.scene([]))
        renderer.props = []
        renderer.prop_cells.clear()
        # Seven distant props change the spatial candidate set but must never
        # change which of the two overlapping equal-depth props is in front.
        for index in range(9):
            art = pygame.Surface((60, 60), pygame.SRCALPHA)
            art.fill("red" if index == 7 else "blue")
            bounds = pygame.Rect(300 if index < 7 else 20, 20, 60, 60)
            renderer.props.append(Prop(art, bounds, 10 if index < 7 else 20, "fixture"))
            for cell in renderer._cells(bounds, 256):
                renderer.prop_cells[cell].append(index)
        with patch.object(renderer, "_forest", return_value=[]):
            narrow = renderer._region(pygame.Rect(0, 0, 40, 40))
            wide = renderer._region(pygame.Rect(0, 0, 200, 40))
        self.assertEqual(narrow.get_at((40, 40)), pygame.Color("blue"))
        self.assertEqual(self.pixels(narrow), self.pixels(wide.subsurface(narrow.get_rect())))

    def test_overview_actor_patch_keeps_ground_filtering_and_global_alignment(self):
        renderer = CampusRenderer(self.scene([]))
        class FixedCamera:
            def transform(self, size, position, viewport):
                return .5, pygame.Vector2(0, 0)
        reference = pygame.Surface((100, 100))
        with_actor = reference.copy()
        invisible_actor = pygame.Surface((16, 24), pygame.SRCALPHA)
        # With no raised objects and a transparent actor, drawing the actor's
        # surroundings must not leave a differently filtered terrain rectangle.
        with patch.object(renderer, "visible_props", return_value=[]):
            renderer.draw(reference, FixedCamera(), (100, 100), reference.get_rect())
            renderer.draw(with_actor, FixedCamera(), (100, 100), with_actor.get_rect(), invisible_actor)
        self.assertEqual(self.pixels(reference), self.pixels(with_actor))


if __name__ == "__main__":
    unittest.main()
