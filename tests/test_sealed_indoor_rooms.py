"""Verify non-interactive indoor rooms are solid beige while interactive rooms stay grey-green."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from nthu_quest.interior import InteriorMap
from nthu_quest.map_assets import indoor_map_path
from shared_maps import interior_map

BEIGE = pygame.Color("#e8e1d3")
INTERACTIVE = pygame.Color("#c1c8b2")


class SealedIndoorRoomsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.floors = {
            name: interior_map(name)
            for name in (
                "li-dorm-1f",
                "ee-1f",
                "general-2-1f",
                "general-2-2f",
                "administration-1f-main",
                "fengyun-1f",
            )
        }

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def assert_solid_color(self, scene, point, expected_color, label):
        floor = self.floors[scene]
        self.assertFalse(floor.can_stand(point, 0), f"{scene} {label} 應不可進入")
        actual = floor.surface.get_at((round(point[0]), round(point[1])))
        self.assertEqual(actual[:3], expected_color[:3], f"{scene} {label} 顏色不符")

    def test_li_dorm_1f_seals_non_interactive_rooms_in_beige_and_keeps_103_distinct(self):
        self.assert_solid_color("li-dorm-1f", (960, 410), INTERACTIVE, "103 寢室")
        for label, point in (
            ("110 寢室", (720, 260)),
            ("101 寢室", (1040, 410)),
            ("120 寢室", (278, 520)),
            ("上翼浴室", (1190, 275)),
            ("下翼男洗手間", (140, 535)),
            ("北側未編號空間", (525, 130)),
        ):
            self.assert_solid_color("li-dorm-1f", point, BEIGE, label)
        # Corridors and stair platforms remain walkable.
        for point in ((650, 475), (981, 354), (900, 335), (655, 759)):
            self.assertTrue(self.floors["li-dorm-1f"].can_stand(point, 2), point)

    def test_ee_1f_seals_non_interactive_rooms_in_beige_and_keeps_125_distinct(self):
        self.assert_solid_color("ee-1f", (175, 282), INTERACTIVE, "125 教室")
        for label, point in (
            ("106 教室", (200, 980)),
            ("128 室", (385, 115)),
            ("131 室", (920, 115)),
            ("102 機械室", (753, 690)),
            ("男洗手間", (820, 720)),
        ):
            self.assert_solid_color("ee-1f", point, BEIGE, label)
        # Entrance vestibule (with 劉炯朗館1) and main hall remain walkable.
        for point in ((501, 524), (228, 220), (630, 525)):
            self.assertTrue(self.floors["ee-1f"].can_stand(point, 2), point)

    def test_general_2_1f_and_2f_seal_rooms_and_highlight_206_as_interactive(self):
        for label, point in (
            ("103 教室", (1833, 194)),
            ("110 教室", (1694, 438)),
            ("茶水間", (1878, 466)),
            ("男洗手間", (2046, 642)),
        ):
            self.assert_solid_color("general-2-1f", point, BEIGE, label)
        self.assert_solid_color("general-2-2f", (1633, 172), INTERACTIVE, "206 室")
        for label, point in (
            ("204 室", (1804, 172)),
            ("205 室", (1694, 438)),
            ("200 茶水間", (1878, 466)),
            ("女洗手間", (2046, 720)),
        ):
            self.assert_solid_color("general-2-2f", point, BEIGE, label)
        # 206 exterior interaction point remains standable.
        self.assertTrue(self.floors["general-2-2f"].can_stand((1641, 239), 2))
        self.assertTrue(self.floors["general-2-1f"].can_stand((1260, 300), 2))

    def test_administration_1f_main_seals_offices_and_restrooms_in_beige(self):
        for label, point in (
            ("105 註冊組", (147, 345)),
            ("109 註冊組", (370, 575)),
            ("104 課務組", (147, 1210)),
            ("106 文書組", (371, 1175)),
            ("女洗手間", (284, 137)),
            ("男洗手間", (401, 137)),
        ):
            self.assert_solid_color("administration-1f-main", point, BEIGE, label)
        # Corridors, exhibit, and both payment kiosks remain walkable.
        for point in ((247, 810), (311, 791), (208, 1451)):
            self.assertTrue(self.floors["administration-1f-main"].can_stand(point, 2), point)

    def test_fengyun_1f_seals_bookshop_envelope_in_interactive_grey_green(self):
        for label, point in (
            ("水木書苑中央", (490, 412)),
            ("水木書苑北側", (700, 190)),
            ("水木書苑南側", (490, 680)),
        ):
            self.assert_solid_color("fengyun-1f", point, INTERACTIVE, label)
        # Entrance hall, bookshop portal landing, elevator and stairs remain walkable.
        for point in ((818, 338), (878, 422), (829, 213), (875, 199)):
            self.assertTrue(self.floors["fengyun-1f"].can_stand(point, 1), point)


if __name__ == "__main__":
    unittest.main()
