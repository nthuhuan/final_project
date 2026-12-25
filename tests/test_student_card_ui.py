"""Online reporting and actual authored kiosk / pickup contacts."""
from pathlib import Path
import math
import os
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.deps'))
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame
from nthu_quest.progress import Progress
from nthu_quest.phone import Phone
from nthu_quest.hud import HUD
from nthu_quest.camera import Camera
from nthu_quest.player import Player
from nthu_quest.map_manager import CampusMap
from nthu_quest.map_assets import indoor_map_path
from nthu_quest.interior import InteriorMap
from nthu_quest.scenes import SceneManager, LIBRARY_POINTS, GENERAL_2_POINTS
from nthu_quest.interactions import WorldActions
from nthu_quest.profile import PROTAGONIST
from shared_maps import campus_map, interior_map


class CardPhoneTests(unittest.TestCase):
    def choose(self, phone, label):
        options = phone.view().options
        phone.indices[phone.path[-1]] = next(i for i, option in enumerate(options) if option.label == label)
        phone.choose()

    def test_full_online_report_requires_navigation_and_confirmation(self):
        p = Progress(); p.card.lose(p); phone = Phone(p)
        # Refund defaults to "none" and campus system is directly accessible without reading first.
        self.assertEqual(phone.card_refund, 'none')
        phone.go('browser')
        self.assertFalse(p.card.known)
        self.choose(phone, '校務資訊系統')
        # The single-choice menu levels are shown as a path; one press reaches the form.
        self.assertIn('校園電子票證掛失／補發／密碼變更系統', phone.view().body)
        self.choose(phone, '掛失退費')
        option_labels = [o.label for o in phone.view().options]
        self.assertEqual(option_labels, ['填寫遺失原因：學生證遺失', '核對個人基本資料', '掛失方式：立即送出', '預覽掛失資料'])
        # Missing "掛失方式：立即送出" fails and offers guide link.
        for label in ('填寫遺失原因：學生證遺失', '核對個人基本資料', '預覽掛失資料'):
            self.choose(phone, label)
        self.assertIn('不退費', phone.view().body)
        self.choose(phone, '確認掛失並停用原卡')
        self.assertFalse(p.card.reported)
        self.assertIn('查看相關辦理說明', [o.label for o in phone.view().options])
        phone.back(); phone.back()
        for label in ('掛失方式：立即送出', '預覽掛失資料'):
            self.choose(phone, label)
        self.assertFalse(p.card.reported)
        self.choose(phone, '確認掛失並停用原卡')
        self.assertTrue(p.card.reported)
        self.assertEqual((p.cash, p.transit), (0, 10))
        p.withdraw(); p.card.pay(p)
        phone.go('wait'); self.choose(phone, '等到新學生證製作完成')
        self.assertTrue(p.card.ready)
        self.assertFalse(p.card.completed)


class CardWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.campus = campus_map()
        cls.foodcourt = interior_map()
        ids = ('administration-1f-main', 'campus-security-1f', *LIBRARY_POINTS, *GENERAL_2_POINTS)
        cls.interiors = {scene: interior_map(scene) for scene in ids}

    def setUp(self):
        pygame.init()
        self.p = Progress(); self.ui = HUD(self.p)
        self.s = SceneManager(self.campus, self.foodcourt, Player(self.campus.landmarks['新齋'].entrance, radius=1), Camera(), self.interiors)
        self.w = WorldActions(self.s, self.p, self.ui.present)

    def place(self, scene, name):
        self.s.enter_scene(scene)
        self.s.player.position.update(self.s.action_positions[scene, name])
        self.s.begin_frame()

    def report(self):
        self.p.card.lose(self.p); self.p.card.known = True
        self.p.card.report(self.p, reason=True, details=True, refund='none', immediate=True)

    def click(self, label):
        dialog = self.ui.dialog
        dialog.index = next(i for i, (text, _) in enumerate(dialog.choices) if text == label)
        self.s.release_space(); self.s.begin_frame()
        self.assertTrue(self.s.press_space(item_action=self.ui.activate))

    def type(self, text):
        for character in text:
            self.ui.key(getattr(pygame, f'K_{character}'))

    def verified_kiosk(self, name='繳費機1'):
        self.place('administration-1f-main', name)
        self.w.interact()
        self.click('學位生')
        for digits in (PROTAGONIST.id_code, PROTAGONIST.birthday_code):
            self.type(digits)
            self.ui.key(pygame.K_RETURN)
        self.click('學生證遺失補發 · 200 元 · 1 個工作天')

    def test_four_admin_entrances_and_two_kiosks_have_safe_contacts(self):
        self.assertEqual(sum(scene == 'administration-1f-main' for scene, _ in self.s.portal_spawns), 4)
        for name in ('繳費機1', '繳費機2'):
            self.place('administration-1f-main', name)
            self.assertTrue(self.w.nearby().id.startswith('card_payment:'))
            with patch.object(self.s.active_map, 'can_move', return_value=False):
                self.assertIsNone(self.w.nearby())

    @patch("nthu_quest.interactions.play_sfx")
    def test_kiosk_confirmation_cancel_insufficient_cash_and_single_payment(self, play):
        self.report()
        # Too little cash is said at once, before any typing.
        self.place('administration-1f-main', '繳費機1'); self.w.interact()
        self.assertIn('現金不足', self.ui.dialog.body)
        self.assertFalse(self.ui.dialog.fields)
        self.assertIn('atm', self.p.started)
        self.assertFalse(self.p.card.paid)
        self.p.withdraw(); self.ui.dismiss()
        self.verified_kiosk('繳費機2')
        self.click('取消')
        self.assertEqual(self.p.cash, 500)
        play.assert_not_called()
        self.verified_kiosk('繳費機2'); self.click('確認以現金支付 200 元')
        self.assertEqual(self.p.cash, 300)
        self.assertTrue(self.p.card.paid)
        self.ui.dismiss(); self.w.interact()
        self.assertEqual(self.p.cash, 300)
        play.assert_called_once_with("payment")

    def test_wrong_answers_stay_on_their_page_and_never_charge(self):
        self.report(); self.p.withdraw()
        self.place('administration-1f-main', '繳費機1'); self.w.interact()
        dialog = lambda: self.ui.dialog
        self.assertEqual(dialog().error, '')
        self.click('其他身分')
        self.assertIn('學位生', dialog().error)
        self.click('學位生')
        # The page shows what to type, and offers no made-up answers.
        self.assertIn(PROTAGONIST.id_code, dialog().body)
        self.assertIn('民國 97 年 4 月 29 日', dialog().body)
        self.assertEqual([label for label, _ in dialog().choices], ['確定驗證', '取消'])
        self.type('123456'); self.ui.key(pygame.K_RETURN)
        self.assertEqual(dialog().focus, 1)
        self.type(PROTAGONIST.birthday_code); self.ui.key(pygame.K_RETURN)
        self.assertEqual((dialog().focus, [item.text for item in dialog().fields]),
                         (0, ['123456', PROTAGONIST.birthday_code]))
        self.assertIn('證號不符', dialog().error)
        # Only the wrong number has to be typed again.
        self.type(PROTAGONIST.id_code); self.ui.key(pygame.K_RETURN)  # Takes the place of the rejected number.
        self.assertFalse(dialog().fields)
        self.click('其他證明文件')
        self.assertIn('學生證遺失補發', dialog().error)
        self.click('學生證遺失補發 · 200 元 · 1 個工作天')
        self.assertIn('份數：1', dialog().body)
        self.assertEqual(self.p.cash, 500)
        self.assertFalse(self.p.card.paid)
        self.ui.dismiss()

    def test_an_unfinished_birthday_says_what_is_missing(self):
        self.report(); self.p.withdraw()
        self.place('administration-1f-main', '繳費機1'); self.w.interact()
        self.click('學位生')
        self.type(PROTAGONIST.id_code); self.ui.key(pygame.K_TAB)
        self.type('970429'); self.ui.key(pygame.K_RETURN)
        self.assertEqual(self.ui.dialog.focus, 1)
        self.assertIn('前面補 0', self.ui.dialog.error)

    def test_leaving_the_kiosk_before_confirming_never_charges(self):
        self.report(); self.p.withdraw()
        self.verified_kiosk()
        self.s.enter_scene('campus')
        self.click('確認以現金支付 200 元')
        self.assertFalse(self.p.card.paid)
        self.verified_kiosk(); self.click('確認以現金支付 200 元')
        self.assertEqual(self.p.cash, 300)

    def test_lost_card_blocks_library_then_receipt_pickup_restores_entrance(self):
        self.report(); self.p.withdraw(); self.p.card.pay(self.p)
        self.s.enter_scene('learning-center-1f')
        door = next(q for q in self.s.active_map.checkpoints.values() if q.name == '圖書館')
        self.s.player.position.update(self.s.portal_spawns[self.s.scene, door.id])
        self.assertFalse(self.w.before_travel('library-1f', 'unused'))
        self.assertEqual(self.s.scene, 'learning-center-1f')
        self.place('campus-security-1f', '發卡中心')
        self.w.use_item('card_payment_receipt')
        self.assertFalse(self.p.card.completed)
        self.p.advance(self.p.card.ready_at-self.p.minutes)
        self.w.use_item('card_payment_receipt')
        self.assertTrue(self.p.has_student_card)
        self.s.enter_scene('learning-center-1f')
        self.s.player.position.update(self.s.portal_spawns[self.s.scene, door.id])
        self.w.use_item('student_card')
        self.assertEqual(self.s.scene, 'library-1f')

    def test_sdl_wait_triggers_loss_and_reset_starts_a_new_single_loss_schedule(self):
        from collections import defaultdict
        from nthu_quest import game
        record, frames = {}, []
        original_progress = game.Progress
        def progress(*args):
            record['p'] = original_progress(*args)
            return record['p']
        events = [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE), pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t)],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        class Renderer:
            def __init__(self, floor): self.floor = floor
            def prepare_overview(self, *args, **kwargs): pass
            def apply_construction(self, *args): pass
            def draw(self, screen, camera, position, viewport, player_image=None):
                p = record['p']
                frames.append((p.card.lost, p.has_student_card, p.transit))
                return camera.transform(self.floor.size, position, viewport)
        with patch.object(sys, 'argv', ['main.py', '--card-loss-in', '1', '--phone', 'wait']), \
             patch.object(game, 'INDOOR_SCENES', tuple(self.interiors)), \
             patch.object(game, 'CampusMap', return_value=self.campus), \
             patch.object(game, 'InteriorMap', side_effect=lambda filename=None: self.foodcourt if filename is None else self.interiors[Path(filename).stem]), \
             patch.object(game, 'Progress', side_effect=progress), \
             patch.object(game, 'CampusRenderer', Renderer), patch.object(game, 'IndoorRenderer', Renderer), \
             patch.object(pygame.event, 'get', side_effect=events), \
             patch.object(pygame.key, 'get_pressed', return_value=defaultdict(bool)), \
             patch.object(pygame.key, 'get_focused', return_value=True):
            game.main()
        self.assertEqual(frames, [(True, False, 10)]*4)
        self.assertEqual(record['p'].card.loss_at, 541)


if __name__ == '__main__':
    unittest.main()
