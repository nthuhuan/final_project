"""Checks shared by the buildings that block_art puts together."""
from dataclasses import replace
import os
from pathlib import Path
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame
from shared_maps import campus_map

from nthu_quest.art_types import ART_SCALE
from nthu_quest.block_art import split_shape
from nthu_quest.building_art import _native_mask, _rings, building_props
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt

MARGIN = 40


class BlockChecks:
    """Mix into a TestCase that names its building and the code that draws it."""
    NAME = ""
    TOP = 0               # Highest artwork above the pavement, trees included.
    MAKE = None           # The module's props function,
    BLOCK = None          # ... its BlockBuilding
    CORNERS = ()          # ... and its traced outline.
    FRONT = 0, 0          # Outline indices of the front wall, from left to right.
    PART = None           # Which outline to check, where a building has several.
    PIECES = 150          # Small buildings are cut into fewer pieces.

    @classmethod
    def setUpClass(cls):
        cls.campus = campus_map()
        cls.shape = next(s for s in cls.campus.render_shapes if s.kind == "buildings" and s.name == cls.NAME)
        if cls.PART is not None:
            cls.shape = split_shape(cls.shape)[cls.PART]
        cls.origin = pygame.Vector2(cls.shape.bounds.topleft)*ART_SCALE
        cls.footprint = _native_mask(cls.shape.mask)
        cls.block = cls.BLOCK(cls.shape, cls.footprint)
        cls.props = building_props(cls.shape)
        cls.body = [p for p in cls.props if p.occluder_id == ("building", cls.shape.id)]
        cls.scene = cls.render(cls.body)

    @classmethod
    def place(cls, prop):
        return prop.rect.move(MARGIN-round(cls.origin.x), cls.TOP+MARGIN-round(cls.origin.y))

    @classmethod
    def render(cls, props):
        w, h = cls.footprint.get_size()
        scene = pygame.Surface((w+2*MARGIN, h+cls.TOP+2*MARGIN), pygame.SRCALPHA)
        for prop in sorted(props, key=lambda p: p.depth):
            scene.blit(prop.image, cls.place(prop))
        return scene

    def at(self, x, d, z=0):
        """A plan station in scene pixels."""
        p = self.block.corner+self.block.along*x+self.block.inward*d
        return round(p.x)+MARGIN, round(p.y)+self.TOP+MARGIN-z

    def find(self, *colors, spread=2):
        found = pygame.Mask(self.scene.get_size())
        for color in colors:
            found.draw(pygame.mask.from_threshold(self.scene, pygame.Color(color), (spread, spread, spread, 255)), (0, 0))
        return found

    def within(self, mask, *corners):
        """How much of ``mask`` lies inside a polygon of (x, d, z) stations."""
        image = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(image, "white", [self.at(*p) for p in corners])
        return mask.overlap_area(pygame.mask.from_surface(image), (0, 0))

    def on_roof(self, color, x0, x1, d0, d1, z, spread=2):
        """The share of a level rectangle that wears ``color``."""
        found = self.within(self.find(color, spread=spread), (x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z))
        return found/((x1-x0)*(d1-d0))

    def test_the_building_uses_its_own_art(self):
        own = type(self).MAKE(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(len(own), len(self.props))
        self.assertGreater(len(self.body), self.PIECES)

    def test_pieces_never_cover_each_other(self):
        """A faded building must not show one piece through another."""
        drawn = pygame.Mask(self.scene.get_size())
        for prop in self.body:
            piece, place = pygame.mask.from_surface(prop.image), self.place(prop).topleft
            self.assertEqual(drawn.overlap_area(piece, place), 0)
            drawn.draw(piece, place)

    def test_the_building_is_solid_without_gaps(self):
        gap = pygame.mask.from_surface(self.scene)
        gap.invert()
        body = self.block.solid(self.block.heights())
        shift = [MARGIN-round(self.block.canvas.offset.x), self.TOP+MARGIN-round(self.block.canvas.offset.y)]
        self.assertGreater(body.count(), self.footprint.count())
        self.assertEqual(gap.overlap_area(body, shift), 0)

    def test_roofs_share_out_the_whole_footprint(self):
        parts = self.block.roofs.values()
        self.assertTrue(all(part.count() > 150 for part in parts))
        self.assertEqual(sum(part.count() for part in parts), self.footprint.count())

    def test_the_seal_only_closes_slivers(self):
        """Most of every wall must be real artwork, not the plain filling."""
        block, filled = type(self).BLOCK(self.shape, self.footprint), []
        seal = block.seal

        def counted(heights, color):
            before = block.cover.count()
            seal(heights, color)
            filled.append(block.cover.count()-before)

        block.seal = counted
        block.build()
        self.assertLess(sum(filled), 160)

    def test_details_keep_within_the_walkers_clearance(self):
        """Nothing beside the walls reaches where a walker's feet can stand."""
        radius = Player.RADIUS*ART_SCALE
        reach = pygame.Surface(self.scene.get_size(), pygame.SRCALPHA)
        for ring in _rings(self.shape):
            ring = [p+(MARGIN, self.TOP+MARGIN) for p in ring]
            pygame.draw.polygon(reach, "white", ring)
            for a, b in zip(ring, ring[1:]+ring[:1]):
                steps = max(1, round(a.distance_to(b)/2))
                for i in range(steps):
                    pygame.draw.circle(reach, "white", a.lerp(b, i/steps), radius)
        allowed = pygame.mask.from_surface(reach)
        height = self.scene.get_height()
        for x in range(self.scene.get_width()):
            column = [y for y in range(height) if self.scene.get_at((x, y)).a]
            if column:
                limit = [y for y in range(height) if allowed.get_at((x, y))]
                self.assertTrue(limit, x)
                self.assertLessEqual(max(column), max(limit), x)

    def test_a_walker_stays_in_front_of_the_front_wall(self):
        walker = PlayerArt().image
        body = pygame.mask.from_surface(walker)
        a, b = (pygame.Vector2(self.CORNERS[i]) for i in self.FRONT)
        out = (b-a).normalize().rotate(90)*(Player.RADIUS*ART_SCALE+2)
        for t in (.03, .2, .4, .6, .8, .97):
            feet = a.lerp(b, t)+out+self.origin
            rect = walker.get_rect(midbottom=(round(feet.x), round(feet.y)))
            for prop in self.props:
                if prop.depth > feet.y/ART_SCALE:
                    offset = prop.rect.x-rect.x, prop.rect.y-rect.y
                    self.assertFalse(body.overlap(pygame.mask.from_surface(prop.image), offset), (t, prop.rect))

    def test_shifted_and_reversed_paths_render_identically(self):
        rings = tuple((ring[1:]+ring[:1])[::-1] for ring in self.shape.polygons)
        other = building_props(replace(self.shape, polygons=rings))
        self.assertEqual(pygame.image.tobytes(self.render(self.props), "RGBA"),
                         pygame.image.tobytes(self.render(other), "RGBA"))

    def test_drawing_leaves_the_footprint_mask_untouched(self):
        before = self.footprint.count()
        type(self).MAKE(self.shape, _rings(self.shape), self.footprint)
        self.assertEqual(self.footprint.count(), before)

    def test_changed_footprint_falls_back_to_generic_walls(self):
        first, *rest = self.shape.polygons
        moved = tuple((x+5, y) if i == 0 else (x, y) for i, (x, y) in enumerate(first))
        for ring in (moved, first[:-1]):
            other = replace(self.shape, polygons=(ring, *rest))
            self.assertEqual(type(self).MAKE(other, _rings(other), self.footprint), [])
            self.assertTrue(building_props(other))
