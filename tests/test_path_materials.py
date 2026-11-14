import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
import pygame

from nthu_quest.art_types import ART_SCALE as S, RenderShape
from nthu_quest.path_materials import PathMaterials
from nthu_quest.vegetation_art import make_texture


SIZE = (128, 128)


def rectangle(kind, rect, name="", identifier=""):
    rect = pygame.Rect(rect)
    return RenderShape(identifier or kind+str(rect), kind, name, rect,
                       pygame.Mask(rect.size, fill=True))


def polygon(kind, points):
    xs, ys = zip(*points)
    bounds = pygame.Rect(min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1)
    image = pygame.Surface(bounds.size, pygame.SRCALPHA)
    pygame.draw.polygon(image, "white", [(x-bounds.x, y-bounds.y) for x, y in points])
    return RenderShape(kind, kind, "", bounds, pygame.mask.from_surface(image))


def materials(shapes, terrain=None):
    walks = pygame.Mask(SIZE)
    for shape in shapes:
        if shape.kind in {"road", "小徑", "階梯"}:
            walks.draw(shape.mask, shape.bounds.topleft)
    return PathMaterials(SimpleNamespace(size=SIZE, render_shapes=shapes,
                         terrain_mask=terrain or pygame.Mask(SIZE, fill=True),
                         walkway_mask=walks))


def opacity(alpha, x, y, origin=(0, 0)):
    return 0 if alpha is None else alpha.get_at(((x-origin[0])*S, (y-origin[1])*S)).a


class PathMaterialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_blend_follows_path_and_leaves_unrelated_roads_unchanged(self):
        path = rectangle("小徑", (10, 50, 55, 8))
        road = rectangle("road", (64, 25, 40, 70))
        art = materials([road, path])
        alpha = art.transition_alpha(pygame.Rect((0, 0), SIZE))
        self.assertEqual(opacity(alpha, 64, 53), 255)
        self.assertEqual(opacity(alpha, 63, 53), 255)
        self.assertLess(opacity(alpha, 62, 53), 255)
        self.assertGreater(opacity(alpha, 59, 53), 0)
        self.assertLess(opacity(alpha, 59, 53), opacity(alpha, 61, 53))
        self.assertEqual(opacity(alpha, 53, 53), 0)
        self.assertEqual(opacity(alpha, 85, 53), 0)  # Not a global road repaint.
        self.assertEqual(opacity(alpha, 59, 48), 0)  # No asphalt halo on grass.
        image = pygame.Surface((SIZE[0]*S, SIZE[1]*S))
        image.fill("#78816d")
        before = image.get_at((53*S, 53*S))
        art.finish(image, pygame.Rect((0, 0), SIZE))
        tile = make_texture("road")
        self.assertEqual(image.get_at((64*S, 53*S)),
                         tile.get_at((64*S % tile.get_width(), 53*S % tile.get_height())))
        self.assertEqual(image.get_at((53*S, 53*S)), before)

    def test_layer_order_does_not_change_the_contact(self):
        shapes = [rectangle("小徑", (10, 50, 55, 8)), rectangle("road", (64, 25, 40, 70))]
        a = materials(shapes).transition_alpha(pygame.Rect((0, 0), SIZE))
        b = materials(list(reversed(shapes))).transition_alpha(pygame.Rect((0, 0), SIZE))
        self.assertEqual(pygame.image.tobytes(a, "RGBA"), pygame.image.tobytes(b, "RGBA"))

    def test_rotated_junction_is_masked_and_matches_across_chunk_edges(self):
        path = polygon("小徑", [(20, 10), (28, 6), (78, 77), (70, 81)])
        road = polygon("road", [(30, 80), (98, 40), (115, 67), (47, 107)])
        art = materials([road, path])
        full_rect = pygame.Rect((0, 0), SIZE)
        alpha = art.transition_alpha(full_rect)
        self.assertGreater(opacity(alpha, 67, 68), 0)
        self.assertEqual(opacity(alpha, 35, 25), 0)
        self.assertEqual(opacity(alpha, 40, 60), 0)
        full = pygame.Surface((SIZE[0]*S, SIZE[1]*S))
        full.fill("#9a927c")
        art.finish(full, full_rect)
        assembled = pygame.Surface(full.get_size())
        for y in (0, 64):
            for x in (0, 64):
                part = pygame.Surface((64*S, 64*S))
                part.fill("#9a927c")
                art.finish(part, pygame.Rect(x, y, 64, 64))
                assembled.blit(part, (x*S, y*S))
        self.assertEqual(pygame.image.tobytes(full, "RGB"),
                         pygame.image.tobytes(assembled, "RGB"))

    def test_single_pixel_gap_can_blend_endpoints_without_painting_gap(self):
        art = materials([rectangle("小徑", (10, 50, 54, 8)),
                         rectangle("road", (65, 25, 40, 70))])
        alpha = art.transition_alpha(pygame.Rect((0, 0), SIZE))
        self.assertGreater(opacity(alpha, 63, 53), 0)
        self.assertEqual(opacity(alpha, 64, 53), 0)
        # A larger gap does not create a junction or repaint either surface.
        distant = materials([rectangle("小徑", (10, 50, 53, 8)),
                             rectangle("road", (65, 25, 40, 70))])
        self.assertIsNone(distant.transition_alpha(pygame.Rect((0, 0), SIZE)))

    def test_stairs_special_ground_parking_and_named_decks_are_protected(self):
        shapes = [rectangle("小徑", (10, 50, 70, 25)), rectangle("road", (64, 25, 40, 70))]
        protected = [rectangle("階梯", (58, 51, 6, 4)),
                     rectangle("特別渲染", (64, 55, 7, 4)),
                     rectangle("停車位", (60, 60, 8, 4)),
                     rectangle("小徑", (58, 66, 13, 5), name="湖畔木棧道")]
        alpha = materials(shapes+protected).transition_alpha(pygame.Rect((0, 0), SIZE))
        for x, y in ((61, 52), (67, 56), (63, 61), (63, 68)):
            with self.subTest(point=(x, y)):
                self.assertEqual(opacity(alpha, x, y), 0)
        self.assertGreater(opacity(alpha, 63, 73), 0)

    def test_terrain_holes_and_disconnected_fragments_do_not_receive_blend(self):
        terrain = pygame.Mask(SIZE, fill=True)
        terrain.erase(pygame.Mask((3, 3), fill=True), (60, 52))
        shapes = [rectangle("小徑", (54, 50, 11, 8)),
                  rectangle("小徑", (56, 60, 4, 2)),
                  rectangle("road", (64, 25, 40, 70))]
        alpha = materials(shapes, terrain).transition_alpha(pygame.Rect((0, 0), SIZE))
        self.assertEqual(opacity(alpha, 61, 53), 0)
        self.assertEqual(opacity(alpha, 58, 60), 0)


if __name__ == "__main__":
    unittest.main()
