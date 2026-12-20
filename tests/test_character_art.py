"""Exercise the same PNG frames used by the map, classroom and dialogue HUD."""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest.player_art import PlayerArt, character_frame, npc_sprite
from nthu_quest.portraits import ROLES, portrait_image


def pixels(surface):
    return pygame.image.tobytes(surface, "RGBA")


class CharacterArtTests(unittest.TestCase):
    def test_diagonal_walking_and_sidesteps_face_the_horizontal_input(self):
        for x, side in ((-1, "left"), (1, "right")):
            for y, vertical in ((-1, "up"), (1, "down")):
                with self.subTest(x=x, y=y):
                    player = PlayerArt()
                    player.update((0, y), .01)
                    self.assertEqual(player.facing, vertical)
                    player.update((x, y), .01)
                    self.assertEqual(player.facing, side)
                    player.update((0, 0), .01, moving=False)
                    self.assertEqual(player.facing, side)
                    player.update((0, y), .01)
                    self.assertEqual(player.facing, vertical)
                    player.trigger_sidestep(pygame.Vector2(x, y).normalize())
                    self.assertEqual(player.facing, side)
                    self.assertEqual(pixels(player.render()), pixels(character_frame("sidestep", 0, 1, flip=x < 0)))

    def test_walking_cycles_and_special_poses_have_transparent_margins(self):
        player = PlayerArt()
        for facing in ("down", "right", "up", "left"):
            player.facing = facing
            frames = []
            for i in range(4):
                player.frame = i
                sprite = player.render()
                self.assertEqual(sprite.get_size(), (16, 24))
                self.assertEqual(sprite.get_at((0, 0)).a, 0)
                self.assertEqual(sprite.get_bounding_rect().bottom, 24)
                frames.append(pixels(sprite))
            self.assertEqual(len(set(frames)), 3)
        self.assertEqual(player.render(seated=True).get_size(), (16, 24))
        self.assertEqual(player.render(sliding=True).get_size(), (24, 24))

    def test_ghost_tint_leaves_all_three_sidestep_poses_intact(self):
        for direction in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            player = PlayerArt()
            player.trigger_sidestep(direction, position=(1, 1))
            poses = []
            for dt in (0, .10, .10):
                player.update(direction, dt, position=(2, 1))
                original = pixels(player.render())
                poses.append(original)
                player.render_afterimages()
                self.assertEqual(pixels(player.render()), original)
            self.assertEqual(len(set(poses)), 3)

    def test_classroom_cast_dog_and_dialogue_portraits(self):
        cast = [npc_sprite(variant=i) for i in range(6)]
        cast.extend([npc_sprite("left", role="teacher"), PlayerArt().render(seated=True)])
        self.assertEqual(len({pixels(actor) for actor in cast}), 8)
        for row in range(3):
            for i in range(4):
                dogs = [character_frame(name, i, row) for name in ("dog", "dog_spotted")]
                self.assertNotEqual(pixels(dogs[0]), pixels(dogs[1]))
                for dog in dogs:
                    self.assertGreater(dog.get_bounding_rect().width, 12)
                    self.assertEqual(dog.get_at((0, 0)).a, 0)
        for size in ((48, 48), (142, 142)):
            portraits = [portrait_image(role, size) for role in ROLES]
            self.assertTrue(all(face.get_size() == size for face in portraits))
            self.assertEqual(len({pixels(face) for face in portraits}), 6)
        self.assertEqual(pixels(portrait_image("unknown")), pixels(portrait_image("protagonist")))
