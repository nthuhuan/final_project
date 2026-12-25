"""Keep Qing Dorm's four 10-storey wings, glass shafts and gable sign registered."""
from dataclasses import replace
import unittest

from shared_maps import campus_map
import pygame

from nthu_quest.art_types import ART_SCALE
from nthu_quest.building_art import _native_mask, building_props
from nthu_quest.buildings.qing_dorm_art import HEIGHT


class QingDormArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dorm = next(s for s in campus_map().render_shapes if s.name == "清齋")

    def render(self, shape):
        props = building_props(shape)
        self.assertEqual({p.occluder_id for p in props}, {("building", shape.id)})
        for kind in ("building-wall", "building-roof"):
            self.assertGreater(len({p.depth for p in props if p.kind == kind}), 10)
        origin = pygame.Vector2(shape.bounds.topleft) * ART_SCALE
        expected = _native_mask(shape.mask)
        roof = pygame.Mask(expected.get_size())
        w, h = roof.get_size()
        scene = pygame.Surface((w + 32, h + HEIGHT + 24), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            pos = prop.rect.move(-origin.x, HEIGHT + 16 - origin.y)
            if prop.kind == "building-roof":
                roof.draw(pygame.mask.from_surface(prop.image), pos.move(0, -16).topleft)
            scene.blit(prop.image, pos.move(16, 0))
        self.assertEqual(roof.count(), expected.count())
        self.assertEqual(roof.overlap_area(expected, (0, 0)), expected.count())
        return scene

    def test_signature_facades_and_gable_sign_survive_depth_sorting(self):
        original = self.dorm.mask.copy()
        scene = self.render(self.dorm)
        # Vertical "清齋" lettering on the B-wing eastern gable wall.
        sign = pygame.mask.from_threshold(scene, pygame.Color("#26313a"), (1, 1, 1, 255))
        self.assertGreater(sign.count(), 40)
        # Raised gold block letters (A, B, D, E) and teal glass curtain walls.
        gold = pygame.mask.from_threshold(scene, pygame.Color("#ebc454"), (1, 1, 1, 255))
        glass = pygame.mask.from_threshold(scene, pygame.Color("#488995"), (1, 1, 1, 255))
        cages = pygame.mask.from_threshold(scene, pygame.Color("#4a362f"), (1, 1, 1, 255))
        self.assertGreater(gold.count(), 15)
        self.assertGreater(glass.count(), 500)
        self.assertGreater(cages.count(), 200)
        self.assertEqual(self.dorm.mask.count(), original.count())
        self.assertEqual(original.overlap_area(self.dorm.mask, (0, 0)), original.count())

    def test_winding_and_start_vertex_do_not_move_facades(self):
        ring, = self.dorm.polygons
        other = replace(self.dorm, polygons=(list(reversed(ring[13:] + ring[:13])),))
        self.assertEqual(pygame.image.tobytes(self.render(self.dorm), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))
