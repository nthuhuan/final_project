"""Tests for persistent save/load and offline waiting advancement."""
from collections import defaultdict
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame

from nthu_quest import game
from nthu_quest.course import CLASS_SCENE, COURSE_ID, GOOD_MAIL, LECTURE, MailDraft
from nthu_quest.dorm import CAPTCHA, DESCRIPTION, RESIDENCE, ROOM_SCENE, RepairDraft
from nthu_quest.hud import HUD
from nthu_quest.phone import Phone
from nthu_quest.player_art import PlayerArt
from nthu_quest.progress import Progress
from nthu_quest.savegame import load_game, save_game


class _StubMap:
    def __init__(self, standable=True):
        self.standable = standable

    def can_stand(self, position, radius):
        return self.standable


class _StubPlayer:
    def __init__(self, pos=(10.0, 20.0), radius=3):
        self.position = pygame.Vector2(pos)
        self.radius = radius


class _StubScenes:
    def __init__(self, scene="li-dorm-103", pos=(10.0, 20.0), standable=True):
        self.maps = {
            "campus": _StubMap(standable),
            "li-dorm-103": _StubMap(standable),
            "fengyun-1f": _StubMap(standable),
        }
        self.scene = scene
        self.player = _StubPlayer(pos)
        self._acted = False
        self._transitioned = False

    @property
    def active_map(self):
        return self.maps[self.scene]

    def enter_scene(self, scene_id, checkpoint_id=None):
        self.scene = scene_id
        self.player.position.update((5.0, 5.0))
        self._acted = True
        self._transitioned = True

    def begin_frame(self):
        self._acted = False
        self._transitioned = False


class SaveGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_campus_bridge_height_is_restored_before_checking_landing(self):
        scenes = _StubScenes("campus", (90, 120))
        floor = scenes.maps["campus"]
        floor.elevation = scenes.player.elevation = "bridge"
        progress, art = Progress(), PlayerArt()
        phone = Phone(progress)
        with TemporaryDirectory() as directory:
            path = Path(directory)/"bridge.json"
            save_game(path, scenes, progress, phone, art, saved_at=100)
            floor.elevation = scenes.player.elevation = "ground"
            # This landing can only be occupied on the elevated deck.
            with patch.object(floor, "can_stand", side_effect=lambda pos, radius: floor.elevation == "bridge"):
                loaded, _, _ = load_game(path, scenes, progress, phone, art, now=100)
        self.assertTrue(loaded)
        self.assertEqual(scenes.player.position, pygame.Vector2(90, 120))
        self.assertEqual((floor.elevation, scenes.player.elevation), ("bridge", "bridge"))

    def test_diagonal_facing_returns_and_older_saves_turn_the_walker_with_the_scooter(self):
        # Older saves kept a side view next to a scooter that pointed diagonally.
        for saved, pushing, expected in (("up_left", False, "up_left"), ("right", False, "right"),
                                         ("right", True, "down_right")):
            with self.subTest(saved=saved, pushing=pushing), TemporaryDirectory() as directory:
                scenes, progress, art = _StubScenes("campus"), Progress(), PlayerArt()
                scenes.oloo = Mock(riding=False, pushing=pushing, facing="down_right")
                scenes.oloo.dump.return_value = None
                phone = Phone(progress)
                art.facing = saved
                path = Path(directory) / "facing.json"
                save_game(path, scenes, progress, phone, art, saved_at=100)
                art = PlayerArt()
                self.assertTrue(load_game(path, scenes, progress, phone, art, now=100)[0])
                self.assertEqual(art.facing, expected)

    def test_full_state_and_phone_drafts_roundtrip_across_restart(self):
        p1 = Progress()
        for i in range(len(LECTURE)):
            p1.acknowledge_class(CLASS_SCENE, i)
        p1.activate("atm")
        p1.withdraw()
        p1.pickup_notebook()
        p1.buy_notebook()
        p1.english.read("english")
        p1.english.request_original()
        p1.english.send_address(p1)
        p1.enrollment.course_known = True
        p1.enrollment.send_mail(p1, MailDraft(**GOOD_MAIL))
        p1.advance(30)
        p1.enrollment.read_reply(0)
        p1.repair.transition(p1, ROOM_SCENE, "li-dorm-1f")
        p1.repair.transition(p1, "li-dorm-1f", ROOM_SCENE)
        p1.repair.known = True
        p1.repair.submit(p1, RepairDraft(True, *RESIDENCE, RESIDENCE, "照明", "日光燈", DESCRIPTION, True, CAPTCHA))
        p1.track("enrollment")
        p1.inventory.select("notebook")
        p1.notifications[0].read = True
        p1.guide_seen = True
        p1.english.greet_family()
        p1.chats.reply("senior", "shop")

        phone1 = Phone(p1)
        phone1.exam, phone1.exam_score, phone1.exam_confirmed = "ielts", "6.5", True
        phone1.mail_draft = MailDraft(recipient="teacher", subject="clear")
        phone1.application_course = COURSE_ID
        phone1.application_reason = "想加強表達能力"
        phone1.card_reason = True
        phone1.card_refund = "none"
        phone1.card_immediate = True
        phone1.repair_draft = RepairDraft(applicant=True, area="一二區", dorm="禮齋")

        scenes1 = _StubScenes("fengyun-1f", (123.5, 456.25))
        art1 = PlayerArt()
        art1.facing = "left"

        with TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "savegame.json"
            save_game(save_path, scenes1, p1, phone1, art1, saved_at=1000.0)

            p2 = Progress()
            phone2 = Phone(p2)
            scenes2 = _StubScenes("li-dorm-103", (0.0, 0.0))
            art2 = PlayerArt()
            loaded, remainder, pre_count = load_game(save_path, scenes2, p2, phone2, art2, now=1000.0)

        self.assertTrue(loaded)
        self.assertEqual(remainder, 0.0)
        self.assertEqual(pre_count, len(p1.notifications))
        self.assertEqual(scenes2.scene, "fengyun-1f")
        self.assertEqual(scenes2.player.position, pygame.Vector2(123.5, 456.25))
        self.assertEqual(art2.facing, "left")
        self.assertFalse(scenes2._acted or scenes2._transitioned)
        self.assertEqual((p2.minutes, p2.cash, p2.bank, p2.transit), (p1.minutes, p1.cash, p1.bank, p1.transit))
        self.assertEqual(p2.started, p1.started)
        self.assertEqual(p2.tracked, "enrollment")
        self.assertEqual(p2.inventory.items, p1.inventory.items)
        self.assertEqual(p2.inventory.selected, "notebook")
        self.assertTrue(p2.first.completed and p2.atm.completed and p2.notebook.completed)
        self.assertEqual(p2.english.family, p1.english.family)
        self.assertEqual(p2.english.messages, p1.english.messages)
        self.assertEqual(len(p2.enrollment.sent), 1)
        self.assertEqual(len(p2.enrollment.replies), 1)
        self.assertTrue(p2.enrollment.consent_read)
        self.assertTrue(p2.repair.completed)
        self.assertEqual(p2.repair.receipt, p1.repair.receipt)
        self.assertTrue(p2.notifications[0].read)
        self.assertTrue(p2.guide_seen)
        self.assertTrue(p2.english.greeted)
        self.assertIn("senior:shop", p2.chats.used)
        self.assertEqual(p2.chats.messages["senior"], p1.chats.messages["senior"])
        self.assertTrue(p2.chats.lamp_noted and p2.chats.repair_noted)
        self.assertEqual((phone2.exam, phone2.exam_score, phone2.exam_confirmed), ("ielts", "6.5", True))
        self.assertEqual(phone2.mail_draft, phone1.mail_draft)
        self.assertEqual(phone2.application_course, COURSE_ID)
        self.assertEqual(phone2.application_reason, "想加強表達能力")
        self.assertTrue(phone2.card_reason and phone2.card_immediate)
        self.assertEqual(phone2.card_refund, "none")
        self.assertEqual(phone2.repair_draft, phone1.repair_draft)

    def test_offline_waiting_completes_parcel_enrollment_and_card_at_eight_seconds_per_minute(self):
        p1 = Progress()
        for i in range(len(LECTURE)):
            p1.acknowledge_class(CLASS_SCENE, i)
        p1.english.request_original()
        p1.english.send_address(p1)  # dispatch +20, arrival +80
        p1.enrollment.course_known = True
        p1.enrollment.send_mail(p1, MailDraft(**GOOD_MAIL))  # reply +30
        p1.schedule_card_loss(50)  # scheduled random loss +50

        start_minutes = p1.minutes
        expected_dispatch = p1.english.dispatch_at
        expected_arrival = p1.english.arrival_at
        expected_reply = p1.enrollment.reply_at
        expected_loss = p1.card.loss_at

        with TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "savegame.json"
            save_game(save_path, _StubScenes(), p1, Phone(p1), PlayerArt(), saved_at=5000.0)

            p2 = Progress()
            ui2 = HUD(p2)
            # Reopen 720 real seconds later => +90 in-game minutes.
            loaded, _, pre_count = load_game(save_path, _StubScenes(), p2, ui2.phone, PlayerArt(), now=5720.0)
            ui2._notification_count = pre_count
            with patch("nthu_quest.hud.play_sfx") as play:
                ui2.begin_frame(0.016)
                ui2.begin_frame(0.016)
                play.assert_called_once_with("message")

            # With no elapsed time, restored messages alone must stay silent.
            restored = Progress()
            history = HUD(restored)
            ok, _, count = load_game(save_path, _StubScenes(), restored, history.phone, PlayerArt(), now=5000.0)
            self.assertTrue(ok)
            history._notification_count = count
            with patch("nthu_quest.hud.play_sfx") as play:
                history.begin_frame(0.016)
                play.assert_not_called()

        self.assertTrue(loaded)
        self.assertEqual(p2.minutes, start_minutes + 90)
        self.assertEqual(p2.english.family, "arrived")
        self.assertTrue(p2.enrollment.consent)
        self.assertTrue(p2.card.lost)
        self.assertFalse(p2.has_student_card)
        self.assertGreater(ui2._toast_time, 0)

        # Verify events fired chronologically with their exact milestone timestamps.
        offline_notes = p2.notifications[pre_count:]
        by_title = {n.title: n.time for n in offline_notes}
        self.assertEqual(by_title["家人傳來訊息"], expected_dispatch)
        self.assertEqual(by_title["中文課老師回覆"], expected_reply)
        self.assertEqual(by_title["學生證不見了"], expected_loss)
        self.assertEqual(by_title["宿舍包裹到貨"], expected_arrival)
        self.assertEqual([n.time for n in offline_notes], sorted(n.time for n in offline_notes))

    def test_offline_card_production_ready_and_enrollment_review_complete_on_reopen(self):
        p1 = Progress()
        for i in range(len(LECTURE)):
            p1.acknowledge_class(CLASS_SCENE, i)
        p1.enrollment.course_known = True
        p1.enrollment.send_mail(p1, MailDraft(**GOOD_MAIL))
        p1.advance(30)
        p1.enrollment.read_reply(0)
        p1.enrollment.apply(p1, COURSE_ID, "修課理由")  # review +60
        p1.card.lose(p1)
        p1.card.known = True
        p1.card.report(p1, reason=True, details=True, refund="none", immediate=True)
        p1.activate("atm")
        p1.withdraw()
        p1.card.pay(p1)  # ready_at = next workday 13:00
        needed_seconds = (p1.card.ready_at - p1.minutes) * 8

        with TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "savegame.json"
            save_game(save_path, _StubScenes(), p1, Phone(p1), PlayerArt(), saved_at=10000.0)
            p2 = Progress()
            loaded, _, _ = load_game(save_path, _StubScenes(), p2, Phone(p2), PlayerArt(), now=10000.0 + needed_seconds)

        self.assertTrue(loaded)
        self.assertTrue(p2.enrollment.approved)
        self.assertTrue(p2.card.ready)

    def test_subsecond_remainder_and_backward_clock_and_corrupt_save_are_handled_safely(self):
        p1 = Progress()
        with TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "savegame.json"
            # 0.6s + 7.6s should accumulate into 1 full game minute with 0.2s left.
            save_game(save_path, _StubScenes(), p1, Phone(p1), PlayerArt(), saved_at=200.0)
            p2 = Progress()
            _, rem, _ = load_game(save_path, _StubScenes(), p2, Phone(p2), PlayerArt(), now=200.6)
            self.assertEqual(p2.minutes, p1.minutes)
            self.assertAlmostEqual(rem, 0.6, places=5)
            save_game(save_path, _StubScenes(), p2, Phone(p2), PlayerArt(), saved_at=300.0, remainder_seconds=rem)
            p3 = Progress()
            _, rem2, _ = load_game(save_path, _StubScenes(), p3, Phone(p3), PlayerArt(), now=307.6)
            self.assertEqual(p3.minutes, p1.minutes + 1)
            self.assertAlmostEqual(rem2, 0.2, places=5)

            # Clock moving backward must never decrease game time.
            p4 = Progress()
            load_game(save_path, _StubScenes(), p4, Phone(p4), PlayerArt(), now=100.0)
            self.assertEqual(p4.minutes, p2.minutes)

            # Unstandable saved position falls back to safe scene spawn.
            scenes_blocked = _StubScenes("campus", (999.0, 999.0), standable=False)
            load_game(save_path, scenes_blocked, Progress(), Phone(Progress()), PlayerArt(), now=300.0)
            self.assertEqual(scenes_blocked.player.position, pygame.Vector2(5.0, 5.0))

            # Corrupt JSON falls back cleanly to unloaded new game.
            save_path.write_text("{corrupt", encoding="utf-8")
            loaded, _, _ = load_game(save_path, _StubScenes(), Progress(), Phone(Progress()), PlayerArt())
            self.assertFalse(loaded)
            # The unreadable file is moved aside so the next autosave cannot overwrite it.
            self.assertFalse(save_path.exists())
            kept = save_path.with_name(save_path.stem + ".unreadable" + save_path.suffix)
            self.assertEqual(kept.read_text(encoding="utf-8"), "{corrupt")

            # Missing file returns False.
            loaded_missing, _, _ = load_game(Path(tmp) / "missing.json", _StubScenes(), Progress(), Phone(Progress()), PlayerArt())
            self.assertFalse(loaded_missing)

    def test_game_main_persists_on_exit_and_resumes_with_offline_waiting(self):
        class StubCampus:
            render_shapes = ()
            size = (400, 400)
            landmarks = {"新齋": Mock(entrance=pygame.Vector2(50, 50))}
            checkpoints = {}
            atms = {"郵局": Mock(entrance=pygame.Vector2(60, 60))}

            def can_stand(self, pos, radius):
                return True

        class StubSceneManager(_StubScenes):
            def __init__(self, campus, interior, player, camera, interiors=None):
                super().__init__("campus", player.position)
                self.maps = {"campus": _StubMap(True)}
                self.campus = campus
                self.player = player
                self.camera = camera
                self.campus_groups = []
                self.action_points = {}
                self.action_positions = {}
                self.portal_links = {}
                self.portal_spawns = {}
                self.elevator_stops = {}
                self.elevator_buildings = {}
                self.checkpoints = []
                self.floor_menu_open = False
                self.indoors = False
                self.scene_title = "校園"
                self.prompt = None
                self.visual_scales = {}
                self.active_visual_scale = 1.0

            def set_home(self, scene, pos):
                pass

            @property
            def transitioned(self):
                return self._transitioned

            def reset(self):
                self.scene = "campus"
                self.player.position.update((50, 50))

            def nearby_checkpoint(self):
                return None

            def nearby_service_point(self):
                return None

            def release_space(self):
                pass

            def focus_lost(self):
                pass

        class StubRenderer:
            def __init__(self, floor):
                self.floor = floor

            def prepare_overview(self, *args, **kwargs):
                pass

            def apply_construction(self, *args, **kwargs):
                pass

            def draw(self, screen, camera, position, viewport, player_image=None):
                return 2.0, pygame.Vector2(0, 0)

        captured = []
        original_progress = game.Progress

        def make_progress(*args):
            p = original_progress(*args)
            p.guide_seen = True  # Otherwise a new game begins with the opening.
            captured.append(p)
            return p

        with TemporaryDirectory() as tmp:
            save_path = Path(tmp) / "savegame.json"
            # First session: open game, trigger family shipping + schedule card loss, then quit at t=1000.
            def run_session(argv, now_ts, mutate=None, frame_ms=0, rate=8.0):
                frame = 0

                def events():
                    nonlocal frame
                    frame += 1
                    if frame == 1 and mutate is not None:
                        mutate(captured[-1])
                        return []
                    return [pygame.event.Event(pygame.QUIT)]

                with patch.object(sys, "argv", argv), \
                     patch.object(game, "load_real_seconds_per_game_minute", return_value=rate), \
                     patch.object(pygame.time, "Clock", return_value=Mock(tick=lambda fps: frame_ms)), \
                     patch.object(game, "INDOOR_SCENES", ()), \
                     patch.object(game, "CampusMap", return_value=StubCampus()), \
                     patch.object(game, "InteriorMap", return_value=Mock()), \
                     patch.object(game, "SceneManager", StubSceneManager), \
                     patch.object(game, "CampusRenderer", StubRenderer), \
                     patch.object(game, "IndoorRenderer", StubRenderer), \
                     patch.object(game, "Progress", side_effect=make_progress), \
                     patch.object(game, "desk_position", return_value=None), \
                     patch.object(pygame.event, "get", side_effect=events), \
                     patch.object(pygame.key, "get_pressed", return_value=defaultdict(bool)), \
                     patch.object(pygame.key, "get_focused", return_value=True), \
                     patch("nthu_quest.savegame.time.time", return_value=now_ts):
                    game.main()

            def start_waits(p):
                p.english.request_original()
                p.english.send_address(p)
                p.card.loss_at = p.minutes + 40

            run_session(["main.py", "--save-file", str(save_path)], 1000.0, mutate=start_waits, frame_ms=2500)
            self.assertTrue(save_path.is_file())
            self.assertEqual(json.loads(save_path.read_text(encoding="utf-8"))["remainder_seconds"], 5)

            # 5 seconds in play + 675 offline make 85 game minutes.
            run_session(["main.py", "--save-file", str(save_path)], 1675.0)
            resumed = captured[-1]
            self.assertEqual(resumed.english.family, "arrived")
            self.assertTrue(resumed.card.lost)
            self.assertEqual(resumed.minutes, 540 + 85)

            # Third session with --new-game ignores existing save.
            run_session(["main.py", "--save-file", str(save_path), "--new-game"], 1700.0)
            fresh = captured[-1]
            self.assertEqual(fresh.english.family, "new")
            self.assertEqual(fresh.minutes, 540)

            # A custom 2s rate applies both to the 3s offline and the 1s live frame.
            run_session(["main.py", "--save-file", str(save_path)], 1703.0, frame_ms=1000, rate=2)
            self.assertEqual(captured[-1].minutes, 542)


if __name__ == "__main__":
    unittest.main()
