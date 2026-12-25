"""Authored security-office entrance and the contextual card pickup service."""
import copy
import hashlib
import math
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps'))
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'

import pygame

from nthu_quest.camera import Camera
from nthu_quest.interior import InteriorMap
from nthu_quest.interactions import WorldActions
from nthu_quest.map_assets import MAP_ROOT, indoor_map_path
from nthu_quest.map_manager import CampusMap
from nthu_quest.navigation import Navigator
from nthu_quest.player import Player
from nthu_quest.progress import Progress
from nthu_quest.scenes import INDOOR_SCENES, SceneManager
from nthu_quest.settings import load_follow_zoom
from shared_maps import campus_map, interior_map

SCENE='campus-security-1f'
ENTRANCE='駐警隊'
RESERVED='發卡中心'


class CampusSecurityPortalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.assets=[ROOT/'map-settings.json',*MAP_ROOT.rglob('*.svg')]
        cls.hashes={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in cls.assets}
        cls.campus=campus_map()
        cls.foodcourt=interior_map()
        cls.floor=interior_map(SCENE)
        cls.radius=math.ceil(Player.RADIUS/load_follow_zoom())

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def manager(self,campus=None,floor=None):
        campus=self.campus if campus is None else campus
        player=Player(campus.landmarks['新齋'].entrance,radius=self.radius)
        return SceneManager(campus,self.foodcourt,player,Camera(),
                            {SCENE:self.floor if floor is None else floor})

    @staticmethod
    def point(floor,name):
        return next(p for p in floor.checkpoints.values() if p.name==name)

    @staticmethod
    def press(manager,**kwargs):
        manager.release_space()
        manager.begin_frame()
        return manager.press_space(**kwargs)

    def test_authored_entrance_round_trip_requires_fresh_space_presses(self):
        manager=self.manager()
        outside=self.point(self.campus,ENTRANCE)
        inside=self.point(self.floor,ENTRANCE)
        manager.enter_scene('campus',outside.id)
        self.assertEqual(manager.prompt,'空白鍵：進入駐警隊')
        self.assertTrue(self.press(manager))
        self.assertEqual(manager.scene,SCENE)
        self.assertTrue(inside.touches(manager.player.position,self.radius))
        self.assertTrue(self.floor.can_stand(manager.player.position,self.radius))
        self.assertEqual(manager.prompt,'空白鍵：返回校園')
        manager.begin_frame()
        self.assertFalse(manager.press_space())
        self.assertEqual(manager.scene,SCENE)
        self.assertTrue(self.press(manager))
        self.assertEqual(manager.scene,'campus')
        self.assertTrue(outside.touches(manager.player.position,self.radius))
        self.assertTrue(self.campus.can_stand(manager.player.position,self.radius))
        manager.release_space()
        self.assertFalse(manager.press_space())  # Same-frame bounce is blocked.

    def test_card_center_is_a_contextual_service_and_never_a_portal(self):
        manager=self.manager()
        manager.enter_scene(SCENE)
        point=self.point(self.floor,RESERVED)
        self.assertNotIn((SCENE,point.id),manager.portal_links)
        self.assertNotIn((SCENE,point.id),manager.portal_spawns)
        self.assertIn(RESERVED,manager.action_points.get(SCENE,{}))
        self.assertNotIn(SCENE,manager.elevators)
        manager.player.position.update(point.center)
        self.assertTrue(self.floor.can_stand(manager.player.position,self.radius))
        self.assertIsNone(manager.nearby_checkpoint())
        self.assertIsNone(manager.nearby_service_point())
        self.assertIsNone(manager.prompt)
        present=Mock()
        world=WorldActions(manager,Progress(),present)
        self.assertIn('發卡中心',world.prompt)
        self.assertTrue(self.press(manager,on_interact=world.interact))
        self.assertEqual(manager.scene,SCENE)
        present.assert_called_once()

    def test_entrance_reaches_the_central_aisle_and_navigation_can_leave(self):
        manager=self.manager()
        manager.enter_scene(SCENE)
        entrance=self.point(self.floor,ENTRANCE)
        landing=manager.player.position.copy()
        self.assertTrue(self.floor.can_move(landing,(300,222),self.radius))
        manager.player.position.update(300,222)
        target=self.campus.atms['郵局'].entrance
        result=Navigator(manager).toward('campus',target,'郵局 ATM')
        self.assertIsNotNone(result)
        self.assertEqual(result[0],SCENE)
        self.assertTrue(entrance.touches(result[1],self.radius))
        self.assertEqual(result[2],'離開駐警隊 → 郵局 ATM')

    def test_only_one_office_portal_is_registered_in_preview_and_campus_legend(self):
        manager=self.manager()
        groups={title:{p.name for p in points} for title,points in manager.campus_groups}
        self.assertEqual(groups[ENTRANCE],{ENTRANCE})
        self.assertIn(SCENE,INDOOR_SCENES)
        self.assertEqual(sum(scene==SCENE for scene,_ in manager.portal_spawns),1)
        manager.enter_scene(SCENE)
        self.assertEqual(manager.scene_title,ENTRANCE)
        self.assertEqual([p.name for p in manager.checkpoints],[ENTRANCE])

    def test_missing_or_duplicate_entrances_and_missing_card_center_fail(self):
        broken=copy.copy(self.floor)
        broken.checkpoints={k:p for k,p in self.floor.checkpoints.items() if p.name!=ENTRANCE}
        with self.assertRaisesRegex(ValueError,'缺少互動點'):
            self.manager(floor=broken)
        campus=copy.copy(self.campus)
        campus.checkpoints={k:p for k,p in self.campus.checkpoints.items() if p.name!=ENTRANCE}
        with self.assertRaisesRegex(ValueError,'找不到互動點'):
            self.manager(campus=campus)
        for source,is_campus in ((self.floor,False),(self.campus,True)):
            duplicate=copy.copy(self.point(source,ENTRANCE))
            duplicate.id='duplicate-entrance'
            broken=copy.copy(source)
            broken.checkpoints={**source.checkpoints,duplicate.id:duplicate}
            with self.subTest(campus=is_campus),self.assertRaisesRegex(ValueError,'重複'):
                self.manager(campus=broken) if is_campus else self.manager(floor=broken)
        without_reserved=copy.copy(self.floor)
        without_reserved.checkpoints={k:p for k,p in self.floor.checkpoints.items() if p.name!=RESERVED}
        with self.assertRaisesRegex(ValueError,'缺少互動點'):
            self.manager(floor=without_reserved)

    def test_contact_and_unblocked_path_are_required_for_travel(self):
        manager=self.manager()
        manager.enter_scene(SCENE)
        with patch.object(self.floor,'can_move',return_value=False):
            self.assertIsNone(manager.nearby_checkpoint())
            self.assertFalse(self.press(manager))
        manager.player.position.update(300,222)
        self.assertFalse(self.press(manager))
        self.assertEqual(manager.scene,SCENE)

    def test_travel_preserves_progress_and_all_hand_authored_map_bytes(self):
        manager=self.manager()
        progress=Progress()
        progress.cash=73
        progress.first.completed=True
        progress.notebook.has_notebook=True
        world=WorldActions(manager,progress,Mock())
        before=(progress.cash,progress.bank,progress.transit,progress.inventory.items[:],
                progress.first.completed,progress.notebook.has_notebook,progress.tracked)
        manager.enter_scene('campus',self.point(self.campus,ENTRANCE).id)
        for scene in (SCENE,'campus'):
            self.assertTrue(self.press(manager,on_interact=world.interact,before_travel=world.before_travel))
            self.assertEqual(manager.scene,scene)
            world.on_scene_entered()
        self.assertEqual((progress.cash,progress.bank,progress.transit,progress.inventory.items[:],
                          progress.first.completed,progress.notebook.has_notebook,progress.tracked),before)
        self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.assets},self.hashes)


if __name__=='__main__':
    unittest.main()
