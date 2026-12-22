"""Editable copy must not change identifiers or the decisions made by the game."""
import ast
import copy
import json
import os
from pathlib import Path
from string import Formatter
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".deps"))
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from nthu_quest import strings
from nthu_quest.dorm import RepairDraft, RESIDENCE
from nthu_quest.phone import Phone
from nthu_quest.progress import Progress
from nthu_quest.quest import NotebookQuest
from nthu_quest.text import Type


class TextCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(strings.TEXT_FILE.read_text(encoding="utf-8"))

    def catalog(self, data):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "game-text.json"
        # Windows editors may add a UTF-8 BOM.
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")
        return strings.TextCatalog(path)

    def test_all_references_and_format_parameters_exist(self):
        formatter = Formatter()
        referenced = set()
        for path in (ROOT / "nthu_quest").glob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == "tr"):
                    continue
                key = node.args[0].value
                with self.subTest(file=path.name, line=node.lineno, key=key):
                    self.assertIn(key, strings._catalog.messages)
                    referenced.add(key)
                    if node.keywords:
                        fields = set()
                        def collect(template):
                            for _, field, spec, _ in formatter.parse(template):
                                if field is not None:
                                    fields.add(field)
                                    collect(spec)
                        collect(strings._catalog.messages[key])
                        self.assertEqual(fields, {arg.arg for arg in node.keywords})
        self.assertEqual(referenced, set(strings._catalog.messages))

    def test_formatting_keeps_numbers_and_localizes_identifier_parameters(self):
        data = copy.deepcopy(self.data)
        data["labels"]["筆記本"] = "課堂筆記冊"
        data["text"]["test"] = {"format": "{name}：{count:03d} 元 {{保留}}"}
        catalog = self.catalog(data)
        self.assertEqual(catalog.text("test.format", name="筆記本", count=7),
                         "課堂筆記冊：007 元 {保留}")

    def test_edited_quest_copy_keeps_checkpoint_identifier(self):
        data = copy.deepcopy(self.data)
        data["text"]["quest"]["objective_04"] = "先去選一本新的筆記冊。"
        data["labels"]["筆記本"] = "課堂筆記冊"
        with patch.object(strings, "_catalog", self.catalog(data)):
            quest = NotebookQuest()
            self.assertEqual(quest.objective, "先去選一本新的筆記冊。")
            self.assertEqual(quest.target_name, "筆記本")
            self.assertEqual(strings.label(quest.target_name), "課堂筆記冊")

    def test_edited_form_labels_do_not_change_repair_values(self):
        data = copy.deepcopy(self.data)
        data["labels"].update({"一二區": "宿舍一、二區", "禮齋": "禮齋宿舍", "照明": "照明設備"})
        with patch.object(strings, "_catalog", self.catalog(data)):
            progress = Progress()
            progress.repair.broken = True
            phone = Phone(progress)
            phone.go("repair_field", "category")
            option = next(o for o in phone.view().options if o.label == "照明設備")
            option.action()
            self.assertEqual(phone.repair_draft.category, "照明")
            phone.go("repair_residence")
            phone.repair_draft = RepairDraft(area=RESIDENCE[0], dorm=RESIDENCE[1],
                                            building=RESIDENCE[2], room=RESIDENCE[3], bed=RESIDENCE[4])
            self.assertIn("禮齋宿舍", phone.view().options[0].detail)
            self.assertEqual(phone.repair_draft.residence, RESIDENCE)

    def test_rendering_and_measurement_use_the_same_edited_map_label(self):
        pygame.font.init()
        data = copy.deepcopy(self.data)
        data["labels"]["筆記本"] = "重新命名的課堂筆記冊"
        with patch.object(strings, "_catalog", self.catalog(data)):
            text = Type()
            self.assertEqual(text.wrap("筆記本", 1000), ["重新命名的課堂筆記冊"])
            self.assertEqual(text.fit("筆記本", 1000), "重新命名的課堂筆記冊")
            self.assertEqual(text.image("筆記本").get_size(),
                             text.image("重新命名的課堂筆記冊").get_size())

    def test_missing_keys_and_bad_parameters_report_the_text_file(self):
        catalog = self.catalog(self.data)
        with self.assertRaisesRegex(KeyError, "game-text.json"):
            catalog.text("missing.key")
        with self.assertRaisesRegex(ValueError, "game-text.json"):
            catalog.text("navigation.next_hop", destination="圖書館")

    def test_loading_does_not_depend_on_current_directory(self):
        original = Path.cwd()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        try:
            os.chdir(folder.name)
            self.assertEqual(strings.TextCatalog().text("phone.email_title"), "Email")
        finally:
            os.chdir(original)


if __name__ == "__main__":
    unittest.main()
