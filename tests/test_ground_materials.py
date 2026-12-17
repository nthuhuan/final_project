"""Physical shores and shoulders, intact paths and chunk-independent pixels."""
import itertools
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE as S, RenderShape
from nthu_quest.camera import Camera
from nthu_quest.campus_renderer import CampusRenderer
from nthu_quest.path_materials import GroundMaterials, PathMaterials
from nthu_quest.vegetation_art import water_texture


SIZE = (128, 128)
KINDS = GroundMaterials.KINDS


def rectangle(kind, rect, name=""):
    rect = pygame.Rect(rect)
    return RenderShape(kind+str(rect), kind, name, rect, pygame.Mask(rect.size, fill=True))


def campus(shapes, terrain=None, size=SIZE):
    if terrain is None:
        terrain = pygame.Mask(size, fill=True)
    base = RenderShape("land", "terrain", "", pygame.Rect((0, 0), size), terrain)
    walks = pygame.Mask(size)
    for shape in shapes:
        if shape.kind in {"road", "小徑", "階梯"}:
            walks.draw(shape.mask, shape.bounds.topleft)
    return SimpleNamespace(size=size, render_shapes=[base, *shapes], terrain_mask=terrain,
                           walkway_mask=walks, construction_mask=pygame.Mask(size))


def masked_pixels(image, mask):
    result = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    result.blit(image, (0, 0))
    result.blit(mask.to_surface(setcolor="white", unsetcolor=(0, 0, 0, 0)),
                (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return pygame.image.tobytes(result, "RGBA")


class GroundMaterialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_all_21_pairs_use_physical_edges_or_leave_flush_joints_alone(self):
        for left, right in itertools.combinations(KINDS, 2):
            with self.subTest(pair=(left, right)):
                art = GroundMaterials(campus([rectangle(left, (0, 0, 64, 128)),
                                              rectangle(right, (64, 0, 64, 128))]))
                edge = art.edge_image(pygame.Rect((0, 0), SIZE))
                if ({left, right} <= set(GroundMaterials.PAVED) or
                    {left, right} == {"草皮", "山壁"}):
                    self.assertIsNone(edge)
                    continue
                self.assertIsNotNone(edge)
                self.assertEqual(edge.get_at((55*S, 64*S)).a, 0)
                self.assertEqual(edge.get_at((72*S, 64*S)).a, 0)
                self.assertLessEqual(edge.get_bounding_rect().width, 5)
                # New edges contain actual opaque soil/stone pixels, never
                # translucent bands of the adjacent material's texture.
                self.assertLessEqual({edge.get_at((x, 64*S)).a for x in range(256)}, {0, 255})
                painted = pygame.mask.from_surface(edge)
                for kind in GroundMaterials.PAVED:
                    self.assertEqual(painted.overlap_area(art.masks[kind].scale(edge.get_size()), (0, 0)), 0)

    def test_road_path_finish_keeps_existing_pixels(self):
        scene = campus([rectangle("road", (0, 0, 64, 128)),
                        rectangle("小徑", (64, 0, 64, 128))])
        old = pygame.Surface((256, 256))
        old.fill("#8c9172")
        new = old.copy()
        PathMaterials(scene).finish(old, pygame.Rect((0, 0), SIZE))
        GroundMaterials(scene).finish(new, pygame.Rect((0, 0), SIZE))
        self.assertEqual(pygame.image.tobytes(old, "RGB"), pygame.image.tobytes(new, "RGB"))

    def test_grass_shore_has_a_turf_lip_soil_face_and_waterline(self):
        art = GroundMaterials(campus([rectangle("草皮", (0, 0, 64, 128)),
                                      rectangle("water", (64, 0, 64, 128))]))
        edge = art.edge_image((0, 0, 128, 128))
        self.assertEqual(edge.get_at((127, 100)), pygame.Color("#526b38"))
        self.assertEqual(edge.get_at((128, 100)), pygame.Color("#9a8056"))
        self.assertIn(edge.get_at((129, 100))[:3],
                      [pygame.Color(color)[:3] for color in ("#806849", "#70583f", "#987c55", "#5c503b")])
        self.assertEqual(edge.get_at((130, 100)), pygame.Color("#365c6c"))
        self.assertEqual(edge.get_at((131, 100)).a, 0)

    def test_paved_shore_has_a_stone_cap_in_water_without_repainting_paving(self):
        for kind in GroundMaterials.PAVED:
            with self.subTest(kind=kind):
                art = GroundMaterials(campus([rectangle(kind, (0, 0, 64, 128)),
                                              rectangle("water", (64, 0, 64, 128))]))
                edge = art.edge_image((0, 0, 128, 128))
                self.assertEqual(edge.get_at((127, 100)).a, 0)
                self.assertEqual(edge.get_at((128, 100)), pygame.Color("#a8ac9c"))
                self.assertEqual(edge.get_at((130, 100)), pygame.Color("#365c6c"))

    def test_front_facing_banks_show_more_soil_height(self):
        art = GroundMaterials(campus([rectangle("草皮", (0, 0, 128, 40)),
                                      rectangle("water", (0, 40, 128, 40)),
                                      rectangle("草皮", (0, 80, 128, 48))]))
        edge = art.edge_image((0, 0, 128, 128))
        self.assertNotEqual(edge.get_at((100, 82)), pygame.Color("#365c6c"))
        self.assertEqual(edge.get_at((100, 83)), pygame.Color("#365c6c"))
        self.assertEqual(edge.get_at((100, 157)), pygame.Color("#365c6c"))
        self.assertEqual(edge.get_at((100, 156)).a, 0)

    def test_hidden_materials_and_edges_between_same_material_do_not_blend(self):
        scene = campus([rectangle("草皮", (0, 0, 128, 128)),
                        rectangle("water", (0, 0, 64, 128)),
                        rectangle("water", (64, 0, 64, 128))])
        art = GroundMaterials(scene)
        self.assertIsNone(art.edge_image(pygame.Rect((0, 0), SIZE)))
        self.assertEqual(art.masks["water"].count(), 128*128)
        self.assertEqual(art.masks["terrain"].count(), 0)
        self.assertEqual(art.masks["草皮"].count(), 0)

    def test_holes_and_protected_decorations_never_receive_edges(self):
        terrain = pygame.Mask(SIZE, fill=True)
        terrain.erase(pygame.Mask((3, 3), fill=True), (61, 24))
        shapes = [rectangle("特別渲染", (59, 30, 8, 3)),
                  rectangle("停車位", (59, 34, 8, 3)),
                  rectangle("小徑", (59, 38, 8, 3), name="湖畔木棧道"),
                  rectangle("草皮", (50, 20, 14, 21)),
                  rectangle("草皮", (58, 44, 4, 2)),
                  rectangle("road", (64, 20, 30, 50))]
        art = GroundMaterials(campus(shapes, terrain))
        before = {kind: mask.copy() for kind, mask in art.masks.items()}
        edge = art.edge_image(pygame.Rect((0, 0), SIZE))
        for x, y in ((62, 25), (61, 31), (61, 35), (61, 39)):
            self.assertEqual(edge.get_at((x*S, y*S)).a, 0)
        for kind, mask in before.items():
            self.assertEqual(mask.count(), art.masks[kind].overlap_area(mask, (0, 0)))

    def test_a_protected_strip_or_grass_separating_paving_and_water_is_not_bridged(self):
        protected = campus([rectangle("草皮", (0, 0, 64, 128)),
                            rectangle("water", (64, 0, 64, 128)),
                            rectangle("特別渲染", (64, 0, 1, 128))])
        self.assertIsNone(GroundMaterials(protected).edge_image((0, 0, 128, 128)))
        land_strip = campus([rectangle("草皮", (0, 0, 64, 128)),
                             rectangle("water", (64, 0, 64, 128)),
                             rectangle("小徑", (60, 20, 3, 80))])
        edge = GroundMaterials(land_strip).edge_image((0, 0, 128, 128))
        self.assertEqual(edge.get_at((128, 100)), pygame.Color("#9a8056"))

    def test_narrow_lakeside_paths_keep_every_pavement_pixel(self):
        for width in (1, 2, 4):
            with self.subTest(width=width):
                scene = campus([rectangle("草皮", (0, 0, 64, 128)),
                                rectangle("water", (64, 0, 64, 128)),
                                rectangle("小徑", (64-width, 0, width, 128))])
                renderer = CampusRenderer(scene)
                with patch.object(renderer.ground_materials, "finish", side_effect=renderer.ground_materials.paths.finish):
                    before = renderer._ground_chunk((0, 0)).copy()
                renderer.chunks.clear()
                after = renderer._ground_chunk((0, 0))
                path = renderer.ground_materials.masks["小徑"].scale((256, 256))
                before = before.subsurface((0, 0, 256, 256))
                after = after.subsurface((0, 0, 256, 256))
                self.assertEqual(masked_pixels(before, path), masked_pixels(after, path))

    def test_diagonal_and_three_way_contacts_match_across_chunk_edges(self):
        shape = rectangle("草皮", (0, 0, 128, 128))
        surface = pygame.Surface(SIZE, pygame.SRCALPHA)
        pygame.draw.polygon(surface, "white", [(0, 0), (127, 0), (0, 127)])
        shape.mask = pygame.mask.from_surface(surface)
        art = GroundMaterials(campus([rectangle("water", (0, 0, 128, 128)), shape,
                                      rectangle("小徑", (64, 64, 64, 64))]))
        raw = pygame.Surface((256, 256))
        raw.fill("#9a927c")
        full = raw.copy()
        art.finish(full, pygame.Rect((0, 0), SIZE))
        assembled = raw.copy()
        # Uneven splits also verify that soil grains follow world coordinates
        # rather than restarting their pattern for each requested rectangle.
        for y, height in ((0, 47), (47, 81)):
            for x, width in ((0, 53), (53, 75)):
                part = raw.subsurface((x*S, y*S, width*S, height*S)).copy()
                art.finish(part, pygame.Rect(x, y, width, height))
                assembled.blit(part, (x*S, y*S))
        self.assertEqual(pygame.image.tobytes(full, "RGB"),
                         pygame.image.tobytes(assembled, "RGB"))
        self.assertNotEqual(pygame.image.tobytes(full, "RGB"), pygame.image.tobytes(raw, "RGB"))

    def test_banks_cross_the_actual_cache_boundary_without_new_outlines(self):
        art = GroundMaterials(campus([rectangle("草皮", (0, 0, 512, 128)),
                                      rectangle("water", (0, 128, 512, 128)),
                                      rectangle("小徑", (248, 112, 16, 144))], size=(512, 256)))
        whole = art.edge_image((0, 0, 512, 256))
        assembled = pygame.Surface(whole.get_size(), pygame.SRCALPHA)
        for x in (0, 256):
            assembled.blit(art.edge_image((x, 0, 256, 256)), (x*S, 0))
        self.assertEqual(pygame.image.tobytes(whole, "RGBA"),
                         pygame.image.tobytes(assembled, "RGBA"))

    def test_only_open_water_moves_under_shores_and_decks(self):
        deck = rectangle("小徑", (60, 0, 7, 128), name="湖畔木棧道")
        deck.lines = (([(63, 0), (63, 127)], False),)
        renderer = CampusRenderer(campus([rectangle("water", (0, 20, 128, 108)), deck,
                                          rectangle("road", (0, 85, 128, 9))]))
        world = pygame.Rect((0, 0), SIZE)
        first = renderer._region(world)
        chunk = renderer._ground_chunk((0, 0))
        later = renderer._region(world, animation_time=.75)
        self.assertIs(renderer._ground_chunk((0, 0)), chunk)
        self.assertNotEqual(pygame.image.tobytes(first, "RGB"), pygame.image.tobytes(later, "RGB"))
        water = renderer.ground_materials.masks["water"].scale(first.get_size())
        water.erase(pygame.mask.from_surface(renderer.ground_materials.edge_image(world)), (0, 0))
        water.invert()
        self.assertEqual(masked_pixels(first, water), masked_pixels(later, water))
        self.assertEqual(pygame.image.tobytes(first, "RGB"),
                         pygame.image.tobytes(renderer._region(world), "RGB"))

    def test_water_follows_world_grid_across_camera_and_chunk_boundaries(self):
        size = (512, 512)
        renderer = CampusRenderer(campus([rectangle("water", (0, 0, *size))], size=size))
        world = pygame.Rect(217, 213, 100, 83)
        frame = renderer._region(world, animation_time=1.25)
        tile = water_texture(1.25)
        for y in range(frame.get_height()):
            for x in range(frame.get_width()):
                source = (world.x*S+x) % tile.get_width(), (world.y*S+y) % tile.get_height()
                self.assertEqual(frame.get_at((x, y)), tile.get_at(source))

    def test_follow_camera_animates_while_stationary_and_overview_stays_still(self):
        renderer = CampusRenderer(campus([rectangle("water", (0, 0, *SIZE))]))
        camera = Camera(follow_zoom=2)
        screen = pygame.Surface((160, 160))

        def draw(ticks):
            with patch("pygame.time.get_ticks", return_value=ticks):
                renderer.draw(screen, camera, (64, 64), screen.get_rect())
            return pygame.image.tobytes(screen, "RGB")

        self.assertNotEqual(draw(0), draw(1000))
        camera.toggle_instant()
        self.assertEqual(draw(0), draw(1000))

    def test_renderer_keeps_all_stair_treads_and_collision_masks_intact(self):
        steps = rectangle("階梯", (40, 0, 40, 128))
        steps.lines = (([(60, 0), (60, 127)], False),)
        scene = campus([rectangle("草皮", (0, 0, 40, 128)), steps,
                        rectangle("water", (80, 0, 48, 128))])
        walk_before = scene.walkway_mask.copy()
        terrain_before = scene.terrain_mask.copy()
        renderer = CampusRenderer(scene)
        with patch.object(renderer.ground_materials, "finish", side_effect=renderer.ground_materials.paths.finish):
            before = renderer._ground_chunk((0, 0)).copy()
        renderer.chunks.clear()
        after = renderer._ground_chunk((0, 0))
        self.assertNotEqual(before.get_at((80*S, 50*S)), after.get_at((80*S, 50*S)))
        treads = renderer.ground_materials.masks["階梯"].scale((256, 256))
        self.assertEqual(masked_pixels(before.subsurface((0, 0, 256, 256)), treads),
                         masked_pixels(after.subsurface((0, 0, 256, 256)), treads))
        self.assertGreater(len({after.get_at((60*S, y*S))[:3] for y in range(10, 118)}), 1)
        for actual, expected in ((scene.walkway_mask, walk_before), (scene.terrain_mask, terrain_before)):
            self.assertEqual(actual.count(), expected.count())
            self.assertEqual(actual.overlap_area(expected, (0, 0)), expected.count())

    def test_invalid_native_size_is_rejected_and_empty_rect_has_no_transition(self):
        art = GroundMaterials(campus([]))
        self.assertIsNone(art.edge_image((0, 0, 0, 0)))
        with self.assertRaises(ValueError):
            art.finish(pygame.Surface((10, 10)), (0, 0, 10, 10))


if __name__ == "__main__":
    unittest.main()
