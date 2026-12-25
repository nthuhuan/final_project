import math
import os
from collections import defaultdict
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))

import pygame

from nthu_quest import game
from nthu_quest.campus_weather import WindGust
from nthu_quest.map_manager import CampusMap, _oloo_lines
from nthu_quest.oloo import FACINGS, Oloo
from nthu_quest.oloo_art import (GROUND_SQUASH, MINT, PUSH_FOOT_Y, facing_axis, fallen_sprite,
                                 parked_sprite, pushing_sprite, riding_sprite)
from nthu_quest.player import Player
from nthu_quest.player_art import PlayerArt
from nthu_quest.phone import Phone
from nthu_quest.portals import safe_spawn
from nthu_quest.progress import Progress
from nthu_quest.settings import OlooMotion
from nthu_quest.savegame import dump_state, apply_state
from shared_maps import campus_map, interior_map
from test_savegame import _StubScenes


class OlooTests(unittest.TestCase):
    def test_only_station_lines_with_transforms_and_zero_length_tail(self):
        root = ElementTree.fromstring("""
            <svg xmlns="http://www.w3.org/2000/svg" transform="translate(4 8)">
                <g id="campus-oloo" stroke="green" transform="scale(2)">
                    <path d="m 4,8 16,20 v 0"/>
                    <line x1="8" y1="0" x2="16" y2="0"/>
                    <g style="display:none"><path d="M0 0 L10 10"/></g>
                    <circle r="4"/><text>old</text>
                    <path d="M0 0 L10 10 M0 10 L10 0"/>
                    <path d="M0 0 L5 10 L10 0 Z"/>
                    <path d="M0 0 Q50 20 80 0"/>
                </g>
                <g id="campus-youbike"><path stroke="green" d="M0 0 L10 10"/></g>
            </svg>""")
        self.assertEqual(list(_oloo_lines(root)), [((3, 6), (11, 16)), ((5, 2), (9, 2))])

    def test_real_rows_have_accessible_centers(self):
        campus = campus_map()
        self.assertEqual(len(campus.oloo_lines), 10)
        rental = Oloo(campus)
        for station in rental.stations:
            player = Player(station.start.lerp(station.end, .5), radius=1)
            self.assertIs(rental.station_at(player.position, 1), station)
            self.assertTrue(rental.space(player))
            self.assertTrue(rental.pushing)
            self.assertTrue(rental.space(player))
            self.assertEqual(rental.mode, "free")

    def test_fengyun_lower_road_edge_has_no_catch_at_stair_landing(self):
        campus = campus_map()
        rental = Oloo(campus)
        wind, progress = WindGust(), Progress()
        for mode in ("free", "pushing", "riding"):
            for start, direction in (((1546, 2570), (-1, 1)), ((1514, 2591), (1, 0))):
                for fps in (30, 60, 120):
                    with self.subTest(mode=mode, direction=direction, fps=fps):
                        player = Player(start, radius=1, speed=45)
                        rental.mode = mode
                        rental.velocity = pygame.Vector2(direction).normalize() * rental.top_speed
                        tangent = pygame.Vector2(1, -.65).normalize() * direction[0]
                        for _ in range(fps * 2):
                            before = player.position.copy()
                            if rental.riding:
                                rental.ride(player, direction, 1 / fps, wind, progress)
                            elif rental.pushing or rental.roads.crossing_fengyun_landing(player, direction):
                                rental.roads.move(player, direction, 1 / fps, wind, progress)
                            else:
                                wind.apply(player, campus, progress, 1 / fps, direction)
                            self.assertGreater((player.position - before).dot(tangent), 0, before)
                            self.assertTrue(rental.roads.can_stand(player.position, player.radius))
                            if (player.position.x - 1532) * direction[0] > 11:
                                break
                        else:
                            self.fail(f"Stopped at {player.position}")

    def test_fengyun_road_seams_and_diagonal_release_from_the_edge(self):
        campus = campus_map()
        roads = Oloo(campus).roads
        for point in ((1519, 2590), (1530, 2583), (1533, 2581), (1544, 2574)):
            self.assertTrue(roads.on_route(point), point)
            self.assertTrue(roads.can_stand(point, 0), point)
        for radius in (1, 2):
            player = Player((1514.4, 2594 - radius), radius=radius, speed=45)
            self.assertTrue(campus.can_stand(player.position, radius))
            for _ in range(20):
                before = player.position.copy()
                player.move((1, -1), 1 / 60, campus)
                self.assertTrue(campus.can_move(before, player.position, radius))
                self.assertLess(player.position.y, before.y)
            self.assertGreater(player.position.x, 1524)

    def test_fengyun_stair_descent_is_still_open_only_on_foot(self):
        campus = campus_map()
        roads = Oloo(campus).roads
        player = Player((1531, 2577), radius=1, speed=45)
        for _ in range(20):
            self.assertFalse(roads.crossing_fengyun_landing(player, (0, 1)))
            player.move((0, 1), 1 / 60, campus)
        self.assertGreater(player.position.y, 2590)
        self.assertFalse(roads.can_stand(player.position, player.radius))

    def test_eight_distinct_directions_and_ground_anchor(self):
        for draw in (riding_sprite, parked_sprite):
            frames = [draw(facing) for facing in FACINGS]
            self.assertEqual(len({pygame.image.tobytes(frame, "RGBA") for frame in frames}), 8)
            for frame in frames:
                self.assertEqual(frame.get_bounding_rect().bottom, frame.get_height())
                self.assertEqual(frame.get_at((0, 0)).a, 0)

    def test_pushing_places_scooter_on_walkers_own_right(self):
        walker = PlayerArt()
        frames = set()
        for i, facing in enumerate(FACINGS):
            walker.facing = facing.split("_")[-1]
            right = pygame.Vector2(0, 1).rotate(45 * i)
            for step in range(4):
                walker.frame = step
                frame = pushing_sprite(walker.image, facing)
                if not step:
                    frames.add(pygame.image.tobytes(frame, "RGBA"))
                pixels = [pygame.Vector2(x, y) for x in range(frame.get_width())
                          for y in range(frame.get_height()) if frame.get_at((x, y)) == pygame.Color(MINT)]
                self.assertTrue(pixels, facing)
                # Use the low edge of the deck for depth and the mint body for lateral offset.
                offset = pygame.Vector2(sum(p.x for p in pixels) / len(pixels) - frame.get_width() // 2,
                                        max(p.y for p in pixels) + 5 - PUSH_FOOT_Y)
                self.assertGreater(offset.dot(right), 0, (facing, step, offset))
        self.assertEqual(len(frames), 8)

    def test_fallen_scooter_lies_towards_its_side_and_animates_the_topple(self):
        def centroid(sprite, anchor):
            pixels = [pygame.Vector2(x, y) - anchor for x in range(sprite.get_width())
                      for y in range(sprite.get_height()) if sprite.get_at((x, y)).a == 255]
            return sum(pixels, pygame.Vector2()) / len(pixels)

        frames = set()
        for facing in FACINGS:
            fall = facing_axis(facing).rotate(90)
            fall.y *= GROUND_SQUASH
            lying = {}
            for side in (-1, 1):
                sprite, anchor = fallen_sprite(facing, side)
                self.assertTrue(sprite.get_rect().collidepoint(anchor), (facing, side))
                frames.add(pygame.image.tobytes(sprite, "RGBA"))
                lying[side] = centroid(sprite, anchor)
                leans = {pygame.image.tobytes(fallen_sprite(facing, side, lean)[0], "RGBA")
                         for lean in (30, 60, 90)}
                self.assertEqual(len(leans), 3)
            self.assertGreater((lying[1] - lying[-1]).dot(fall), 2, facing)
        self.assertEqual(len(frames), 16)


class RentalTests(unittest.TestCase):
    # Three times walking pace leaves room between walking, falling and top speed.
    QUICK = OlooMotion(top_speed_multiplier=3)

    def setUp(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "campus.svg"
            path.write_text("""<svg xmlns="http://www.w3.org/2000/svg"
                    xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
                    viewBox="0 0 1600 800">
                <g inkscape:label="terrain"><rect width="1600" height="800"/></g>
                <g inkscape:label="road"><rect y="200" width="1300" height="80"/></g>
                <g inkscape:label="小徑"><rect x="1300" y="200" width="200" height="80"/></g>
                <g inkscape:label="階梯"><rect x="1160" y="200" width="8" height="160"/>
                    <rect x="1360" y="200" width="8" height="160"/></g>
                <g inkscape:label="buildings"><rect x="400" y="400" width="100" height="100"/></g>
                <g inkscape:label="山壁"><rect x="600" y="400" width="100" height="100"/></g>
                <g inkscape:label="樹木"><rect x="800" y="400" width="100" height="100"/></g>
                <g id="campus-oloo" stroke="green">
                    <path d="M40 80 h200"/><path d="M800 240 h200"/>
                </g></svg>""", encoding="utf8")
            self.campus = CampusMap(path)
        self.rental = Oloo(self.campus, motion=self.QUICK)
        self.player = Player((30, 20), radius=1, speed=45)
        self.assertFalse(self.rental.toggle_ride(self.player))
        self.assertTrue(self.rental.space(self.player))

    def test_navigation_prioritizes_reserved_scooter_and_stops_on_pickup(self):
        rental, p = self.rental, self.player
        rental.toggle_navigation(p.position)
        self.assertIsNone(rental.navigation_target)
        rental.space(p)
        rental.toggle_navigation((225, 65))
        self.assertEqual(rental.navigation_target[1], (225, 60))
        rental.toggle_navigation(p.position)
        self.assertIsNone(rental.navigation_target)
        rental.space(p)
        p.position.update(100, 60)
        rental.space(p)
        rental.toggle_navigation(None)
        self.assertEqual(rental.navigation_target[1], (100, 60))
        self.assertTrue(rental.toggle_ride(p))
        self.assertIsNone(rental.navigation_target)

    def test_push_park_remount_and_return_at_different_station(self):
        rental, p = self.rental, self.player
        self.assertFalse(rental.toggle_ride(p))
        p.position.update(50, 60)
        self.assertTrue(rental.toggle_ride(p))
        self.assertFalse(rental.space(p))
        self.assertTrue(rental.toggle_ride(p))
        p.position.update(30, 20)
        self.assertEqual(rental.parked, (50, 60))
        self.assertFalse(rental.space(p))
        self.assertFalse(rental.toggle_ride(p))
        p.position.update(50, 60)
        self.assertTrue(rental.space(p))
        self.assertTrue(rental.pushing)
        self.assertTrue(rental.space(p))
        self.assertTrue(rental.toggle_ride(p))
        p.position.update(249, 60)
        self.assertTrue(rental.toggle_ride(p))
        self.assertEqual(rental.mode, "free")
        self.assertEqual([s.count for s in rental.stations], [2, 4])
        for _ in range(10):
            self.assertTrue(rental.space(p))
            p.position.update(30, 20)
            self.assertTrue(rental.space(p))
            p.position.update(225, 60)
        self.assertEqual([s.count for s in rental.stations], [4, 1])

    def test_acceleration_coasting_and_walking_speed_off_road(self):
        rental, p = self.rental, self.player
        p.position.update(40, 60)
        self.assertTrue(rental.toggle_ride(p))
        progress, wind = Progress(), WindGust()
        def step(direction):
            rental.ride(p, direction, .05, wind, progress)
        step((1, 0))
        self.assertTrue(40 < p.position.x < 41)
        for _ in range(16):
            step((1, 0))
        x = p.position.x
        step((1, 0))
        self.assertAlmostEqual(p.position.x - x, 3 * p.speed * .05)
        x = p.position.x
        step((0, 0))
        self.assertGreater(p.position.x, x)
        for _ in range(12):
            step((0, 0))
        self.assertEqual(rental.velocity, (0, 0))
        p.position.update(330, 60)
        for _ in range(20):
            step((0, 1))
        self.assertGreater(p.position.y, 80)
        self.assertTrue(rental.riding)
        self.assertIn("步行速度", rental.prompt(p, None))
        y = p.position.y
        step((0, 1))
        self.assertAlmostEqual(p.position.y - y, p.speed * .05)
        loaded = Oloo(self.campus)
        loaded.restore(rental.dump(), p, outdoors=True)
        self.assertTrue(loaded.riding)
        loaded.ride(p, (0, 0), .1, wind, progress)
        self.assertTrue(loaded.toggle_ride(p))
        self.assertTrue(loaded.space(p))
        self.assertTrue(loaded.pushing)
        self.assertFalse(loaded.toggle_ride(p))

    def test_off_road_speed_falls_progressively_to_walking_speed_at_different_frame_rates(self):
        rental, p = self.rental, self.player
        p.position.update(330, 69)
        self.assertTrue(rental.toggle_ride(p))
        progress, wind = Progress(), WindGust()
        for fps in (10, 30, 60, 120):
            p.position.update(330, 69)
            rental.velocity.update(0, 3)
            speeds = []
            for _ in range(fps):
                rental.ride(p, (0, 1), 1 / fps, wind, progress)
                speeds.append(rental.velocity.length())
            self.assertGreater(speeds[0], 2.5)
            self.assertGreater(speeds[fps // 2 - 1], 1)
            self.assertTrue(all(a >= b >= 1 for a, b in zip(speeds, speeds[1:])))
            self.assertEqual(speeds[-1], 1)

    def test_brake_overrides_throttle_and_holds_until_release(self):
        rental, p = self.rental, self.player
        p.position.update(120, 60)
        self.assertTrue(rental.toggle_ride(p))
        wind, progress = WindGust(), Progress()
        for fps in (10, 60, 120):
            for y in (60, 85):
                p.position.update(120, y)
                rental.velocity.update(3, 0)
                rental.ride(p, (0, 1), 1 / fps, wind, progress, braking=True)
                self.assertTrue(0 < rental.velocity.x < 3)
                for _ in range(fps // 5):
                    rental.ride(p, (0, 1), 1 / fps, wind, progress, braking=True)
                self.assertEqual(rental.velocity, (0, 0))
                self.assertEqual(p.position.y, y)
                self.assertLess(p.position.x, 133)
                stopped = p.position.copy()
                rental.ride(p, (1, 0), .1, wind, progress, braking=True)
                self.assertEqual(p.position, stopped)
                rental.ride(p, (1, 0), .1, wind, progress)
                self.assertGreater(p.position.x, stopped.x)

    def test_custom_motion_strengths_and_top_speed_are_independent(self):
        motion = OlooMotion(acceleration_strength=2, coast_strength=.5,
                            brake_strength=1.5, top_speed_multiplier=4)
        rental = Oloo(self.campus, motion=motion, off_road_decel_seconds=.6)
        p = self.player
        rental.space(p)
        p.position.update(40, 60)
        self.assertTrue(rental.toggle_ride(p))
        wind, progress = WindGust(), Progress()
        rental.ride(p, (1, 0), .1, wind, progress)
        self.assertAlmostEqual(rental.velocity.x, .8)
        for _ in range(6):
            rental.ride(p, (1, 0), .1, wind, progress)
        self.assertEqual(rental.velocity.x, 4)
        rental.ride(p, (0, 0), .1, wind, progress)
        self.assertAlmostEqual(rental.velocity.x, 4 - .1 * .5 * 3 / .55)
        rental.velocity.update(4, 0)
        rental.ride(p, (1, 0), .1, wind, progress, braking=True)
        self.assertAlmostEqual(rental.velocity.x, 1.5)
        p.position.update(30, 80)
        rental.velocity.update(4, 0)
        for _ in range(6):
            rental.ride(p, (1, 0), .1, wind, progress)
        self.assertAlmostEqual(rental.velocity.x, 1)

    def test_configured_off_road_duration_does_not_affect_coasting(self):
        wind, progress = WindGust(), Progress()
        for seconds in (.5, 1.5):
            rental = Oloo(self.campus, motion=self.QUICK, off_road_decel_seconds=seconds)
            p = Player((30, 20), radius=1, speed=20)
            rental.space(p)
            p.position.update(300, 60)
            self.assertTrue(rental.toggle_ride(p))
            p.position.update(300, 80)
            rental.velocity.update(0, 3)
            for expected in (2, 1):
                for _ in range(round(seconds * 10)):
                    rental.ride(p, (0, 1), .05, wind, progress)
                self.assertAlmostEqual(rental.velocity.length(), expected)
            rental.velocity.update(0, 3)
            rental.ride(p, (0, 0), .1, wind, progress)
            self.assertAlmostEqual(rental.velocity.length(), 3 * (1 - .1 / .55))

    def test_default_top_speed_is_twice_walking_pace(self):
        rental, p = Oloo(self.campus), self.player
        self.assertTrue(rental.space(p))
        p.position.update(40, 60)
        self.assertTrue(rental.toggle_ride(p))
        wind, progress = WindGust(), Progress()
        for _ in range(10):
            rental.ride(p, (1, 0), .05, wind, progress)
        self.assertAlmostEqual(rental.velocity.length(), 2)
        x = p.position.x
        rental.ride(p, (1, 0), .1, wind, progress)
        self.assertAlmostEqual(p.position.x - x, 2 * p.speed * .1)

    def test_turning_carries_far_less_than_the_width_of_a_road(self):
        for fps in (30, 60, 120):
            with self.subTest(fps=fps):
                rental, p = Oloo(self.campus), self.player
                rental.mode = "riding"
                p.position.update(120, 52)
                rental.velocity.update(2, 0)
                wind, progress = WindGust(), Progress()
                for _ in range(math.ceil(fps * .15)):
                    rental.ride(p, (0, 1), 1 / fps, wind, progress)
                self.assertLess(abs(rental.velocity.angle_to((0, 1))), 10)
                self.assertGreater(rental.velocity.length(), 1.5)  # It turns without stopping first.
                self.assertLess(p.position.x - 120, 9)

    def test_weaker_steering_turns_more_slowly(self):
        headings = []
        for strength in (.5, 1):
            rental, p = Oloo(self.campus, motion=OlooMotion(turn_strength=strength)), self.player
            rental.mode = "riding"
            p.position.update(120, 60)
            rental.velocity.update(2, 0)
            rental.ride(p, (0, 1), .05, WindGust(), Progress())
            headings.append(pygame.Vector2(1, 0).angle_to(rental.velocity))
        self.assertLess(headings[0], headings[1] - 10)

    def test_pressing_back_brakes_first_and_never_swings_round(self):
        rental, p = Oloo(self.campus), self.player
        rental.mode = "riding"
        p.position.update(120, 60)
        rental.velocity.update(2, 0)
        for _ in range(30):
            rental.ride(p, (-1, 0), 1 / 60, WindGust(), Progress())
            self.assertEqual(rental.velocity.y, 0)
        self.assertEqual(p.position.y, 60)
        self.assertLess(rental.velocity.x, -1)
        self.assertLess(p.position.x, 120)

    def test_rider_follows_all_eight_headings_and_remembers_the_last_when_parked(self):
        rental, p = self.rental, self.player
        p.position.update(120, 60)
        self.assertTrue(rental.toggle_ride(p))
        progress, wind = Progress(), WindGust()
        for x, y, expected in ((0, -1, "up"), (1, -1, "up_right"), (1, 0, "right"),
                               (1, 1, "down_right"), (0, 1, "down"), (-1, 1, "down_left"),
                               (-1, 0, "left"), (-1, -1, "up_left")):
            rental.ride(p, (x, y), .05, wind, progress)
            self.assertEqual(rental.facing, expected)
            rental.ride(p, (0, 0), .1, wind, progress)
            rental.ride(p, (0, 0), .1, wind, progress)
            self.assertEqual(rental.facing, expected)
        rental.toggle_ride(p)
        loaded = Oloo(self.campus)
        loaded.restore(rental.dump(), p, outdoors=True)
        self.assertEqual(loaded.facing, "up_left")
        self.assertTrue(loaded.toggle_ride(p))
        self.assertEqual(loaded.facing, "up_left")

    def test_through_road_and_path_win_over_stair_ends(self):
        p = self.player
        for x in (290, 340):
            rental = Oloo(self.campus, motion=self.QUICK)
            p.position.update(30, 20)
            self.assertTrue(rental.space(p))
            p.position.update(x, 60)
            self.assertTrue(rental.toggle_ride(p))
            p.position.x -= 5
            rental.velocity.update(3, 0)
            rental.ride(p, (1, 0), .1, WindGust(), Progress())
            self.assertGreater(p.position.x, x + 3)
            self.assertAlmostEqual(rental.velocity.x, 3)
            p.position.update(x, 65)
            rental.velocity.update(0, 3)
            rental.ride(p, (0, 1), .1, WindGust(), Progress())
            self.assertLess(p.position.y, 70)

    def test_stairs_block_riding_coasting_and_pushing_but_not_walking(self):
        rental, p = self.rental, self.player
        p.position.update(290, 80)
        self.assertFalse(rental.toggle_ride(p))
        p.position.update(288, 60)
        self.assertTrue(rental.toggle_ride(p))
        p.position.update(288, 80)
        rental.velocity.update(3, 0)
        progress, wind = Progress(), WindGust()
        for direction in ((0, 0), (1, 0)):
            rental.ride(p, direction, .1, wind, progress)
            self.assertLess(p.position.x, 290)
        self.assertTrue(rental.toggle_ride(p))
        self.assertTrue(rental.space(p))
        for _ in range(3):
            rental.roads.move(p, (1, 0), .1, wind, progress)
        self.assertLess(p.position.x, 290)
        self.assertTrue(rental.space(p))
        p.move((1, 0), .05, self.campus)
        self.assertFalse(rental.space(p))
        p.move((1, 0), .1, self.campus)
        self.assertGreater(p.position.x, 292)

    def test_legacy_rider_on_stairs_can_walk_off_and_retrieve_vehicle(self):
        rental, p = self.rental, self.player
        p.position.update(290, 80)
        rental.restore({"mode": "riding"}, p, outdoors=True)
        self.assertEqual(rental.mode, "parked")
        p.move((1, 0), .1, self.campus)
        self.assertTrue(rental.space(p))
        self.assertTrue(rental.pushing)

    def test_coasting_off_road_and_colliding_with_solid_terrain(self):
        rental, p = self.rental, self.player
        p.position.update(100, 69)
        self.assertTrue(rental.toggle_ride(p))
        rental.velocity.update(0, 3)
        progress, wind = Progress(), WindGust()
        rental.ride(p, (0, 0), .1, wind, progress)
        self.assertTrue(80 < p.position.y < 83)
        self.assertTrue(2 < rental.velocity.length() < 3)
        for _ in range(5):
            rental.ride(p, (0, 0), .1, wind, progress)
        self.assertEqual(rental.velocity.length(), 0)
        for x in (110, 160, 210):
            with self.subTest(x=x):
                p.position.update(x, 60)
                rental.velocity.update(0, 3)
                for _ in range(12):
                    rental.ride(p, (0, 1), .1, wind, progress)
                self.assertTrue(97 < p.position.y < 100)
                self.assertTrue(self.campus.can_stand(p.position, p.radius))

    def test_old_save_only_awards_the_badge_silently_when_riding(self):
        scenes = _StubScenes("campus", (40, 60))
        progress, art = Progress(), PlayerArt()
        phone = Phone(progress)
        scenes.oloo = self.rental
        state = dump_state(scenes, progress, phone, art, saved_at=100)
        for mode in ("pushing", "riding"):
            with self.subTest(mode=mode):
                state["oloo"]["mode"] = mode
                scenes.oloo = Oloo(self.campus)
                apply_state(state, scenes, progress, phone, art, now=100)
                self.assertEqual("oloo_scooter" in progress.achievements, mode == "riding")
                self.assertFalse(any(n.badge == "oloo_scooter" for n in progress.notifications))

    def test_saved_reservation_survives_indoor_visit(self):
        rental, p = self.rental, self.player
        p.position.update(40, 60)
        rental.park(p)
        loaded = Oloo(self.campus)
        loaded.restore(rental.dump(), p, outdoors=False)
        self.assertEqual(loaded.dump(), rental.dump())
        self.assertTrue(loaded.toggle_ride(p))
        resumed = Oloo(self.campus)
        resumed.restore(loaded.dump(), p, outdoors=True)
        self.assertTrue(resumed.riding)

    def test_wind_drifts_reserved_vehicle_and_preserves_pickup_and_save(self):
        rental, p = self.rental, self.player
        p.position.update(60, 60)
        rental.facing = "right"
        rental.park(p)
        rental.toggle_navigation(p.position)
        gust = WindGust()
        gust.remaining = 3
        gust.direction.update(1, 0)
        counts = rental.dump()["counts"]
        for _ in range(10):
            rental.update_parked(.1, gust)
        self.assertEqual(p.position, (60, 60))
        self.assertGreater(rental.parked.x, 75)
        self.assertEqual(rental.navigation_target[1], rental.parked)
        self.assertFalse(rental.beside_vehicle(p))
        self.assertEqual(counts, rental.dump()["counts"])
        loaded = Oloo(self.campus)
        loaded.restore(rental.dump(), p, outdoors=True)
        self.assertEqual(loaded.parked, rental.parked)
        p.position.update(rental.parked)
        self.assertTrue(rental.space(p))
        rental.update_parked(.1, gust)
        self.assertTrue(rental.pushing)
        self.assertIsNone(rental.parked)
        self.assertIsNone(rental.navigation_target)
        self.assertEqual(rental.wind_velocity, (0, 0))

    def test_unattended_scooter_stops_at_buildings_and_stairs(self):
        gust = WindGust()
        gust.remaining = 3
        gust.direction.update(0, 1)
        for x, edge in ((110, 100), (290, 70)):
            self.player.position.update(x, 60)
            self.rental.park(self.player)
            for _ in range(20):
                self.rental.update_parked(.1, gust)
            self.assertTrue(edge - 3 < self.rental.parked.y < edge)

    def test_mass_response_is_frame_independent_and_braking_holds(self):
        distances = []
        for fps in (10, 30, 60):
            gust, progress = WindGust(), Progress()
            gust.remaining = 2
            gust.direction.update(1, 0)
            rental = Oloo(self.campus)
            p = Player((30, 20), radius=1, speed=45)
            rental.space(p)
            p.position.update(60, 60)
            self.assertTrue(rental.toggle_ride(p))
            walker = Player(p.position, radius=1, speed=p.speed)
            for _ in range(fps):
                rental.ride(p, (0, 0), 1 / fps, gust, progress)
                gust.apply(walker, self.campus, progress, 1 / fps)
            distances.append(p.position.x - 60)
            self.assertTrue(60 < p.position.x < walker.position.x)
            self.assertAlmostEqual(rental.wind_velocity.x, gust.strength * .75, delta=.01)
            stopped = p.position.copy()
            rental.ride(p, (1, 0), .1, gust, progress, braking=True)
            self.assertEqual(p.position, stopped)
            rental.park(p)
            for _ in range(fps):
                rental.update_parked(1 / fps, gust)
            self.assertGreater(rental.parked.x - stopped.x, distances[-1])
            gust.remaining = 0
            last = rental.parked.copy()
            for _ in range(2 * fps):
                rental.update_parked(1 / fps, gust)
            self.assertGreater(rental.parked.x, last.x)
            self.assertEqual(rental.wind_velocity, (0, 0))
        self.assertAlmostEqual(max(distances), min(distances))

    def _dismount_at(self, position, velocity, *, mount_at=None, **options):
        """Ride from a fresh rental and jump off at a position and velocity."""
        rental = Oloo(self.campus, **{"motion": self.QUICK, **options})
        p = Player((30, 20), radius=1, speed=45)
        self.assertTrue(rental.space(p))
        p.position.update(mount_at or position)
        self.assertTrue(rental.toggle_ride(p))
        p.position.update(position)
        rental.velocity.update(velocity)
        self.assertTrue(rental.toggle_ride(p))
        self.assertEqual(rental.mode, "parked")
        self.assertEqual(rental.velocity, (0, 0))
        return rental, p

    @staticmethod
    def _roll(rental, fps, frames, wind=None):
        wind = wind or WindGust()
        for _ in range(frames):
            rental.update_parked(1 / fps, wind)

    def test_dismount_at_walking_pace_leaves_the_scooter_in_place(self):
        rental, p = self._dismount_at((120, 60), (1, 0))
        self._roll(rental, 60, 60)
        self.assertEqual(rental.parked, (120, 60))
        self.assertEqual(rental.fallen, 0)

    def test_dismount_faster_than_walking_rolls_on_like_coasting_at_any_frame_rate(self):
        for fps in (10, 30, 60, 120):
            with self.subTest(fps=fps):
                rental, p = self._dismount_at((120, 60), (2, 0))
                self._roll(rental, fps, fps)
                self.assertEqual(p.position, (120, 60))
                self.assertEqual(rental.slide_velocity, (0, 0))
                self.assertEqual(rental.fallen, 0)
                self.assertAlmostEqual(rental.parked.x, 120 + 2 ** 2 / (2 * rental.coast_rate) * 45, places=6)
                self.assertEqual(rental.parked.y, 60)

    def test_near_top_speed_it_balances_to_walking_pace_then_topples_and_scrapes(self):
        for fps in (10, 60, 120):
            with self.subTest(fps=fps):
                rental, p = self._dismount_at((120, 60), (3, 0))
                balancing = (3 - 1) / rental.coast_rate
                self._roll(rental, fps, math.floor(balancing * fps) - 1)
                self.assertEqual(rental.fallen, 0)
                self.assertGreater(rental.slide_velocity.length(), 1)
                self._roll(rental, fps, 2)
                self.assertIn(rental.fallen, (-1, 1))
                self._roll(rental, fps, fps)
                self.assertEqual(rental.slide_velocity, (0, 0))
                self.assertEqual(rental.fallen_lean, 90)
                rolled = (3 ** 2 - 1) / (2 * rental.coast_rate)
                scraped = 1 / (2 * rental.coast_rate * rental.SCRAPE_FRICTION_RATIO)
                self.assertAlmostEqual(rental.parked.x, 120 + (rolled + scraped) * 45, places=6)
        # Going faster still means rolling further, despite the scrape.
        self.assertGreater(rolled + scraped, 2.09 ** 2 / (2 * rental.coast_rate))

    def test_fall_threshold_follows_top_speed_but_rolling_follows_walking_pace(self):
        self.assertFalse(Oloo(self.campus).falls_at(1.39))
        self.assertTrue(Oloo(self.campus).falls_at(1.41))
        quick = Oloo(self.campus, motion=OlooMotion(top_speed_multiplier=4))
        self.assertFalse(quick.falls_at(2.79))
        self.assertTrue(quick.falls_at(2.81))
        rental, _ = self._dismount_at((120, 60), (2.5, 0), motion=OlooMotion(top_speed_multiplier=4))
        self._roll(rental, 60, 60)
        self.assertEqual(rental.fallen, 0)
        self.assertAlmostEqual(rental.parked.x, 120 + 2.5 ** 2 / (2 * rental.coast_rate) * 45, places=6)
        # Even a slow top speed never topples a scooter without a roll.
        slow, _ = self._dismount_at((120, 60), (.9, 0), motion=OlooMotion(top_speed_multiplier=1.2))
        self.assertTrue(slow.slide_velocity)
        self._roll(slow, 60, 60)
        self.assertIn(slow.fallen, (-1, 1))
        self.assertGreater(slow.parked.x, 120)

    def test_station_takes_back_a_moving_scooter_unless_it_would_fall(self):
        rental, p = self.rental, self.player
        p.position.update(225, 60)
        self.assertTrue(rental.toggle_ride(p))
        rental.velocity.update(2, 0)
        self.assertEqual(rental.prompt(p, None), "oloo · F 下車並還車")
        self.assertTrue(rental.toggle_ride(p))
        self.assertEqual(rental.mode, "free")
        self.assertEqual([s.count for s in rental.stations], [2, 4])
        self.assertTrue(rental.space(p))
        p.position.update(245, 60)
        self.assertTrue(rental.toggle_ride(p))
        rental.velocity.update(-3, 0)
        self.assertIn("太快", rental.prompt(p, None))
        self.assertTrue(rental.toggle_ride(p))
        self.assertEqual(rental.mode, "parked")
        self.assertEqual([s.count for s in rental.stations], [2, 3])
        self._roll(rental, 60, 60)
        self.assertIn(rental.fallen, (-1, 1))
        # It came to rest inside the row: one press stands it up and returns it.
        p.position.update(rental.parked)
        self.assertEqual(rental.prompt(p, None), "oloo · 空白鍵扶起還車")
        self.assertTrue(rental.space(p))
        self.assertEqual(rental.mode, "free")
        self.assertEqual([s.count for s in rental.stations], [2, 4])

    def test_crosswind_tips_a_standing_scooter_but_a_45_degree_gust_rolls_it(self):
        rental, p = self.rental, self.player
        gust = WindGust()
        gust.remaining = 3
        for facing, direction, side in (("right", (0, 1), 1), ("right", (0, -1), -1),
                                        ("left", (0, 1), -1), ("up_right", (1, 1), 1)):
            with self.subTest(facing=facing, direction=direction):
                p.position.update(120, 60)
                rental.facing = facing
                rental.park(p)
                gust.direction.update(pygame.Vector2(direction).normalize())
                leans = []
                for _ in range(4):
                    rental.update_parked(.05, gust)
                    leans.append(rental.fallen_lean)
                self.assertEqual(rental.fallen, side)
                self.assertEqual(leans, [30, 30, 60, 90])
                # It falls towards the downwind side and the gust no longer moves it.
                lying = facing_axis(facing).rotate(90 * side)
                self.assertGreater(lying.dot(gust.direction), .99)
                for _ in range(20):
                    rental.update_parked(.1, gust)
                self.assertEqual(rental.parked, (120, 60))
                self.assertEqual(rental.wind_velocity, (0, 0))
        p.position.update(120, 60)
        rental.facing = "right"
        rental.park(p)
        gust.direction.update(pygame.Vector2(1, -1).normalize())
        for _ in range(10):
            rental.update_parked(.1, gust)
        self.assertEqual(rental.fallen, 0)
        self.assertGreater(rental.parked.x, 120)
        self.assertEqual(rental.parked.y, 60)
        self.assertAlmostEqual(rental.wind_velocity.length(),
                               gust.strength * Oloo.EMPTY_AREA_RATIO * 3 * math.sqrt(.5), delta=.01)

    def test_rider_can_catch_a_rolling_scooter_and_stands_up_a_fallen_one(self):
        rental, p = self._dismount_at((120, 60), (3, 0))
        rental.update_parked(1 / 60, WindGust())
        self.assertGreater(rental.slide_velocity.length(), 1)
        p.position.update(rental.parked)
        self.assertTrue(rental.space(p))
        self.assertTrue(rental.pushing)
        self.assertEqual(rental.slide_velocity, (0, 0))
        self.assertEqual(rental.fallen, 0)
        self.assertTrue(rental.toggle_ride(p))
        rental.velocity.update(3, 0)
        self.assertTrue(rental.toggle_ride(p))
        self._roll(rental, 60, 60)
        self.assertTrue(rental.fallen)
        p.position.update(rental.parked)
        self.assertEqual(rental.prompt(p, None), "oloo · 空白鍵扶起牽車　F 扶起再騎")
        self.assertTrue(rental.toggle_ride(p))
        self.assertTrue(rental.riding)
        self.assertEqual(rental.fallen, 0)

    def test_roll_stops_at_a_wall_and_an_unbalanced_scooter_falls_there(self):
        for speed, falls in ((2, False), (3, True)):
            with self.subTest(speed=speed):
                rental, p = self._dismount_at((112, 85), (0, speed), mount_at=(112, 60))
                self._roll(rental, 60, 60)
                self.assertTrue(97 < rental.parked.y < 100)
                self.assertEqual(rental.slide_velocity, (0, 0))
                self.assertEqual(bool(rental.fallen), falls)

    def test_fallen_state_survives_saves_and_a_balancing_roll_saves_as_fallen(self):
        rental, p = self._dismount_at((120, 60), (3, 0))
        rental.update_parked(.1, WindGust())
        self.assertEqual(rental.fallen, 0)
        data = rental.dump()
        self.assertIn(data["fallen"], (-1, 1))
        loaded = Oloo(self.campus)
        loaded.restore(data, p, outdoors=True)
        self.assertEqual((loaded.fallen, loaded.fallen_lean), (data["fallen"], 90))
        self.assertEqual(loaded.parked, rental.parked)
        self.assertEqual(loaded.slide_velocity, (0, 0))
        self.assertEqual(loaded.dump(), data)
        for legacy in (None, True, 2, "1"):
            with self.subTest(fallen=legacy):
                data["fallen"] = legacy
                loaded = Oloo(self.campus)
                loaded.restore(data, p, outdoors=True)
                self.assertEqual(loaded.fallen, 0)
                self.assertIsNotNone(loaded.parked)

    def test_renderer_lays_the_fallen_scooter_from_its_ground_point(self):
        from nthu_quest.campus_renderer import CampusRenderer
        renderer = CampusRenderer(self.campus, player_scale=1.4)
        rental = renderer.oloo = self.rental
        self.player.position.update(120, 60)
        rental.facing = "right"
        rental.park(self.player)
        world = pygame.Rect(100, 40, 40, 40)

        def mint_rows():
            image = renderer._region(world)
            return {y for x in range(image.get_width()) for y in range(image.get_height())
                    if image.get_at((x, y)) == pygame.Color(MINT)}

        ground = (60 - world.y) * 2
        standing = mint_rows()
        self.assertTrue(standing)
        self.assertLess(max(standing), ground)
        rental._topple(1)
        rental.fall_time = 1
        lying = mint_rows()
        # Lying towards the camera, its stem reaches below the ground point.
        self.assertGreater(max(lying), ground + 4)
        self.assertLess(max(lying) - min(lying), max(standing) - min(standing))

    def test_off_road_rider_resists_wind_more_than_walker(self):
        rental, p = self.rental, self.player
        p.position.update(350, 60)
        self.assertTrue(rental.toggle_ride(p))
        gust = WindGust()
        gust.remaining = 2
        gust.direction.update(0, -1)
        progress = Progress()
        for _ in range(4):
            rental.ride(p, (0, -1), .1, gust, progress)
        self.assertLess(p.position.y, 49)
        walker = Player(p.position, radius=p.radius, speed=p.speed)
        gust.apply(walker, self.campus, progress, .1, (0, -1))
        rental.ride(p, (0, -1), .1, gust, progress)
        self.assertGreater(p.position.y, walker.position.y)
        self.assertTrue(self.campus.can_stand(p.position, p.radius))
        self.assertTrue(rental.riding)


class OlooDoorTests(unittest.TestCase):
    def test_scooter_left_at_a_door_waits_beside_it(self):
        campus = campus_map()
        rental, doors = Oloo(campus), list(campus.checkpoints.values())
        self.addCleanup(setattr, campus, "elevation", "ground")
        for door in doors:
            with self.subTest(door.name):
                campus.elevation = "bridge" if door.name == "風雲樓2" else "ground"
                player = Player(safe_spawn(campus, door, 1), radius=1)
                rental.mode = "pushing"
                rental.park_beside(player, doors)
                self.assertTrue(7.9 < rental.parked.distance_to(player.position) < 30.1)
                self.assertTrue(campus.can_move(player.position, rental.parked, 1))
                player.position.update(rental.parked)
                self.assertFalse(any(other.touches(player.position, 1) for other in doors))
                self.assertTrue(rental.space(player))
                self.assertTrue(rental.pushing)

    def test_f_takes_a_parked_scooter_along_where_it_cannot_be_ridden(self):
        campus = campus_map()
        rental, door = Oloo(campus), next(p for p in campus.checkpoints.values() if p.name == "第二綜合大樓3")
        player = Player(safe_spawn(campus, door, 1), radius=1)
        self.assertFalse(rental.roads.can_mount(player.position, 1))
        rental.park(player)
        prompt = rental.prompt(player, "空白鍵：進入", at_door=True)
        self.assertEqual(prompt, "空白鍵：進入　F 牽車")
        rental.fallen = 1
        self.assertEqual(rental.prompt(player, "空白鍵：進入", at_door=True), "空白鍵：進入　F 扶起牽車")
        self.assertTrue(rental.toggle_ride(player))
        self.assertTrue(rental.pushing)
        self.assertFalse(rental.toggle_ride(player), "F cannot ride here, and must not drop the scooter")
        self.assertTrue(rental.pushing)
        self.assertIn("停在門外", rental.prompt(player, "空白鍵：進入", at_door=True))
        self.assertEqual(rental.prompt(player, "空白鍵：互動", at_door=False), "空白鍵：互動")


class OlooGameTests(unittest.TestCase):
    def test_space_f_and_door_in_game_loop(self):
        campus = campus_map()
        rental = Oloo(campus, motion=OlooMotion(road_assist=0))  # Face exactly where the keys point.
        station = next(s for s in rental.stations if rental.roads.can_mount(s.start.lerp(s.end, .5), 1))
        start = station.start.lerp(station.end, .5)
        managers = []

        def create_manager(*args):
            from nthu_quest.scenes import SceneManager
            managers.append(SceneManager(*args))
            return managers[-1]

        def key(code):
            return [pygame.event.Event(kind, key=code) for kind in (pygame.KEYDOWN, pygame.KEYUP)]

        keys = defaultdict(bool)
        gust = WindGust()
        progress = Progress()

        def frames():
            scenes = managers[0]
            player = scenes.player
            yield key(pygame.K_g)
            self.assertEqual(rental.navigation_target[1], start)
            yield key(pygame.K_SPACE)
            self.assertIsNone(rental.navigation_target)
            self.assertTrue(rental.pushing)
            yield key(pygame.K_t)
            yield key(pygame.K_f)
            self.assertTrue(rental.pushing)
            self.assertNotIn("oloo_scooter", progress.achievements)
            yield key(pygame.K_t)
            yield key(pygame.K_f)
            self.assertTrue(rental.riding)
            self.assertIn("oloo_scooter", progress.achievements)
            keys[pygame.K_w] = keys[pygame.K_d] = True
            yield []
            self.assertEqual(rental.facing, "up_right")
            speed = rental.velocity.length()
            keys[pygame.K_SPACE] = True
            yield key(pygame.K_SPACE)
            self.assertLess(rental.velocity.length(), speed)
            self.assertTrue(rental.riding)
            self.assertFalse(player.sidestepping)
            keys[pygame.K_SPACE] = False
            yield []
            stopped = player.position.copy()
            yield key(pygame.K_m)
            self.assertTrue(scenes.camera.overview)
            zoom = scenes.camera.map_view.zoom
            yield [pygame.event.Event(pygame.MOUSEWHEEL, y=1, pos=(400, 300))]
            self.assertGreater(scenes.camera.map_view.zoom, zoom)
            yield key(pygame.K_f)
            self.assertTrue(rental.riding)
            self.assertEqual(rental.velocity, (0, 0))
            self.assertEqual(player.position, stopped)
            keys.clear()
            yield key(pygame.K_ESCAPE)
            self.assertFalse(scenes.camera.overview)
            yield key(pygame.K_SPACE)
            self.assertFalse(player.sidestepping)
            yield key(pygame.K_f)
            self.assertEqual(rental.mode, "free")
            yield key(pygame.K_SPACE)
            yield key(pygame.K_f)
            self.assertTrue(rental.riding)
            self.assertEqual(sum(n.badge == "oloo_scooter" for n in progress.notifications), 1)
            yield key(pygame.K_f)
            yield key(pygame.K_SPACE)
            with patch.object(rental, "station_at", return_value=None):
                yield key(pygame.K_SPACE)
                self.assertIsNotNone(rental.parked)
                parked = rental.parked.copy()
                gust.direction.update(1, 0)
                gust.remaining = gust.duration = 3
                yield key(pygame.K_m)
                self.assertEqual(rental.parked, parked)
                yield key(pygame.K_ESCAPE)
                self.assertNotEqual(rental.parked, parked)
                gust.remaining = 0
                keys[pygame.K_s] = True
                yield []
                keys.clear()
                yield key(pygame.K_SPACE)
                self.assertTrue(rental.pushing)
                self.assertEqual(rental.facing, "down")
            door = next(pos for (scene, _), pos in scenes.portal_spawns.items() if scene == "campus")
            player.position.update(door)
            yield key(pygame.K_SPACE)
            self.assertTrue(scenes.indoors)
            self.assertTrue(7.9 < rental.parked.distance_to(door) < 30.1)
            phone, art = Phone(progress), PlayerArt()
            state = dump_state(scenes, progress, phone, art, saved_at=100)
            scenes.oloo = Oloo(campus)
            apply_state(state, scenes, progress, phone, art, now=100)
            self.assertEqual(scenes.oloo.dump(), rental.dump())
            self.assertIn("oloo_scooter", progress.achievements)
            scenes.oloo = rental
            yield key(pygame.K_SPACE)
            self.assertFalse(scenes.indoors)
            player.position.update(player.position.move_towards(rental.parked, 3))
            self.assertIsNotNone(scenes.nearby_checkpoint())
            yield key(pygame.K_f)  # Space would go back in; F takes the scooter.
            self.assertTrue(rental.pushing)
            progress.activate("atm")
            player.position.update(campus.atms["郵局"].entrance)
            for mode in ("pushing", "parked"):
                if mode == "parked":
                    rental.park(player)
                yield key(pygame.K_SPACE)  # A machine comes before the scooter, just like a door.
                self.assertEqual(rental.mode, mode)
                yield key(pygame.K_ESCAPE)
            yield [pygame.event.Event(pygame.QUIT)]

        events = frames()
        with patch.object(game, "CampusMap", return_value=campus), \
             patch.object(game, "Progress", return_value=progress), \
             patch.object(game, "INDOOR_SCENES", ()), \
             patch.object(game, "InteriorMap", return_value=interior_map()), \
             patch.object(game, "load_oloo_off_road_decel_seconds", return_value=1.25), \
             patch.object(game, "load_oloo_motion", return_value=OlooMotion(brake_strength=2)), \
             patch.object(game, "Oloo", return_value=rental) as create_rental, \
             patch.object(game, "SceneManager", side_effect=create_manager), \
             patch.object(game, "WindGust", return_value=gust), \
             patch.object(game, "start_background_music", return_value=False), \
             patch.object(game, "play_sfx"), \
             patch.object(pygame.event, "get", side_effect=lambda: next(events)), \
             patch.object(pygame.key, "get_pressed", return_value=keys), \
             patch.object(pygame.key, "get_focused", return_value=True):
            game.main(["--scene", "campus", "--at", str(start.x), str(start.y), "--no-card-loss"])
            create_rental.assert_called_once_with(campus, motion=OlooMotion(brake_strength=2),
                                                  off_road_decel_seconds=1.25)
