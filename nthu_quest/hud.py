"""Compact campus HUD, lower-right phone and a horizontal item tray."""
from dataclasses import dataclass

import pygame

from .phone import Phone
from .progress import ITEMS, Status, TaskView

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#a9c5b4"
GOLD = "#f2cc77"


class Type:
    def __init__(self):
        self.name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
        self.fonts = {}
        self.images = {}

    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font(self.name, size)
        return self.fonts[size]

    def image(self, text, size=18, color=PAPER):
        key = (str(text), size, color)
        if key not in self.images:
            if len(self.images) > 1500:
                self.images.clear()
            self.images[key] = self.font(size).render(str(text), True, color)
        return self.images[key]

    def draw(self, screen, text, xy, size=18, color=PAPER):
        screen.blit(self.image(text, size, color), xy)

    def fit(self, text, width, size=18):
        font = self.font(size)
        if font.size(text)[0] <= width:
            return text
        while text and font.size(text+"…")[0] > width:
            text = text[:-1]
        return text+"…"

    def wrap(self, text, width, size=18):
        lines = []
        font = self.font(size)
        for paragraph in text.split("\n"):
            line = ""
            for char in paragraph:
                if line and font.size(line+char)[0] > width:
                    lines.append(line)
                    line = ""
                line += char
            lines.append(line)
        return lines

    def paragraph(self, screen, text, rect, size=18, color=PAPER, scroll=0):
        lines = self.wrap(text, rect.w, size)
        height = size+7
        visible = max(1, rect.h//height)
        maximum = max(0, len(lines)-visible)
        scroll = min(maximum, max(0, scroll))
        old_clip = screen.get_clip()
        screen.set_clip(rect.clip(old_clip))
        for index, line in enumerate(lines[scroll:scroll+visible]):
            self.draw(screen, line, (rect.x, rect.y+index*height), size, color)
        screen.set_clip(old_clip)
        return scroll, maximum


@dataclass
class Dialog:
    title: str
    body: str
    choices: list
    index: int = 0


class HUD:
    def __init__(self, progress):
        self.progress = progress
        self.type = Type()
        self.phone = Phone(progress)
        self.bag_open = False
        self.dialog = None
        self.changed = False
        self._notification_count = 0
        self._toast_time = 0

    @property
    def modal(self):
        return self.phone.opened or self.bag_open or self.dialog is not None

    def begin_frame(self, dt):
        self.changed = False
        self._toast_time = max(0, self._toast_time-dt)
        if len(self.progress.notifications) != self._notification_count:
            self._notification_count = len(self.progress.notifications)
            self._toast_time = 6

    def present(self, title, body, choices=(), *, cancel_label=None):
        options = list(choices)
        options.append((cancel_label or ("取消" if choices else "知道了"), self.dismiss))
        self.dialog = Dialog(title, body, options)
        self.changed = True

    def dismiss(self):
        self.dialog = None
        self.changed = True

    def activate(self):
        self.changed = True
        if self.dialog:
            dialog = self.dialog
            dialog.choices[dialog.index][1]()
        elif self.phone.opened:
            self.phone.choose()
        return True

    def key(self, key):
        """Handle overlay navigation; Space uses SceneManager's fresh-press latch."""
        if self.dialog:
            if key == pygame.K_ESCAPE:
                self.dismiss()
            elif key in (pygame.K_w, pygame.K_UP, pygame.K_s, pygame.K_DOWN):
                delta = -1 if key in (pygame.K_w, pygame.K_UP) else 1
                self.dialog.index = (self.dialog.index+delta) % len(self.dialog.choices)
            return True
        if key == pygame.K_t:
            self.phone.opened = not self.phone.opened
            self.bag_open = False
            self.changed = True
            return True
        if key == pygame.K_b:
            self.bag_open = not self.bag_open
            self.phone.opened = False
            self.changed = True
            return True
        if self.phone.opened:
            if key == pygame.K_ESCAPE:
                self.phone.back()
                self.changed = True
            elif key in (pygame.K_w, pygame.K_UP):
                self.phone.move(-1)
            elif key in (pygame.K_s, pygame.K_DOWN):
                self.phone.move(1)
            elif key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                self.phone.scroll += -5 if key == pygame.K_PAGEUP else 5
            return True
        if self.bag_open:
            if key == pygame.K_ESCAPE:
                self.bag_open = False
                self.changed = True
            elif key in (pygame.K_a, pygame.K_LEFT):
                self.progress.inventory.move(-1)
            elif key in (pygame.K_d, pygame.K_RIGHT):
                self.progress.inventory.move(1)
            return True
        return False

    def focus_lost(self):
        # Preserve app pages/selection, but do not complete an interrupted purchase.
        if self.dialog and len(self.dialog.choices) > 1:
            self.dismiss()
        self.changed = True

    def reset(self):
        self.phone = Phone(self.progress)
        self.bag_open = False
        self.dialog = None
        self.changed = True

    def _panel(self, screen, rect, color=PANEL, border=None, radius=12):
        pygame.draw.rect(screen, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(screen, border, rect, 2, border_radius=radius)

    def draw(self, screen, scene_title, target, player_position, prompt, floor_menu=False):
        p, t = self.progress, self.type
        if p.finished:
            self.draw_ending(screen)
            return
        width, height = screen.get_size()
        task = p.task(p.tracked)
        if p.ending_available:
            task = TaskView("ending", "回宿舍整理紀錄", Status.ACTIVE, "七項待辦完成！回禮齋 103 室，在左下角 2 床書桌查看校園生活紀錄。")
        lines = t.wrap(task.objective, 370, 17)
        tracker = pygame.Rect(18, 18, 418, 91+min(3, len(lines))*24)
        self._panel(screen, tracker)
        t.draw(screen, "NTHU / CAMPUS QUEST", (36, 30), 13, MUTED)
        t.draw(screen, task.title, (36, 54), 23)
        status = task.status.value
        status_color = GOLD if task.status != Status.COMPLETE else "#9ce1ad"
        t.draw(screen, status, (tracker.right-94, 60), 16, status_color)
        t.paragraph(screen, task.objective, pygame.Rect(36, 89, 370, tracker.h-87), 17, MUTED)

        location = pygame.Rect(width-260, 18, 242, 71)
        self._panel(screen, location)
        t.draw(screen, t.fit(scene_title, 210, 18), (location.x+16, location.y+11))
        t.draw(screen, p.time_label, (location.x+16, location.y+39), 15, MUTED)
        if target is not None:
            _, position, _ = target
            vector = pygame.Vector2(position)-player_position
            if vector.length_squared() > 1:
                heading = vector.normalize()
                center = pygame.Vector2(width-53, 130)
                side = pygame.Vector2(-heading.y, heading.x)
                pygame.draw.circle(screen, PANEL, center, 25)
                pygame.draw.polygon(screen, GOLD, [center+heading*18, center-heading*9+side*8,
                                                   center-heading*9-side*8])

        if self._toast_time and p.notifications and not self.phone.opened:
            note = p.notifications[-1]
            rect = pygame.Rect(454, 18, max(180, width-734), 93)
            self._panel(screen, rect, "#e8ecdc")
            t.draw(screen, t.fit(note.title, rect.w-30, 17), (rect.x+15, rect.y+10), 17, INK)
            t.paragraph(screen, note.body, pygame.Rect(rect.x+15, rect.y+37, rect.w-30, 43), 14, INK)

        if prompt and not self.modal and not floor_menu:
            label = t.image(prompt, 18, GOLD)
            rect = label.get_rect(midbottom=(width//2, height-67)).inflate(30, 20)
            self._panel(screen, rect)
            screen.blit(label, label.get_rect(center=rect.center))

        if not self.bag_open:
            rect = pygame.Rect(18, height-46, width-116, 30)
            self._panel(screen, rect, PANEL, radius=8)
            t.draw(screen, "WASD / 方向鍵 移動   空白 互動 / 按住加速   T 手機   B 道具欄   M 地圖   R 重置", (30, height-41), 14, MUTED)
        if not self.phone.opened and not self.bag_open:
            badge = pygame.Rect(width-84, height-67, 66, 51)
            self._panel(screen, badge, GOLD)
            t.draw(screen, "T 手機", (badge.x+9, badge.y+17), 15, INK)
            unread = sum(not n.read for n in p.notifications)
            if unread:
                pygame.draw.circle(screen, "#c86d50", (badge.right-3, badge.top+3), 11)
                count = t.image(str(min(unread, 99)), 12)
                screen.blit(count, count.get_rect(center=(badge.right-3, badge.top+2)))
        if self.bag_open:
            self.draw_inventory(screen)
        if self.phone.opened:
            self.draw_phone(screen)
        if self.dialog:
            self.draw_dialog(screen)

    def draw_inventory(self, screen):
        p, t = self.progress, self.type
        rect = pygame.Rect(18, screen.get_height()-204, screen.get_width()-36, 188)
        self._panel(screen, rect, PANEL, "#668574")
        t.draw(screen, f"隨身道具  {p.inventory.index+1 if p.inventory.items else 0}/{len(p.inventory.items)}", (rect.x+20, rect.y+14), 22)
        t.draw(screen, "A / D 選擇   空白 出示 / 交付   B / Esc 收起", (rect.right-405, rect.y+20), 15, MUTED)
        bag = p.inventory
        slot_width = (rect.w-32)//8
        offset = max(0, bag.index-7)
        for index, item in enumerate(bag.items[offset:offset+8], offset):
            slot = pygame.Rect(rect.x+16+(index-offset)*slot_width, rect.y+53, slot_width-8, 85)
            selected = index == bag.index
            self._panel(screen, slot, "#3c5c48" if selected else "#2b4a3f", GOLD if selected else None, 7)
            icon = pygame.Rect(slot.centerx-18, slot.y+9, 36, 32)
            self.draw_item_icon(screen, item, icon)
            label = t.image(t.fit(p.item_label(item), slot.w-10, 14), 14, GOLD if selected else PAPER)
            screen.blit(label, label.get_rect(midtop=(slot.centerx, slot.y+52)))
        if bag.selected:
            description = ITEMS[bag.selected][1]
            if bag.selected == "notebook" and p.notebook.completed:
                description = "已完成付款；下次上課可以使用。"
            t.draw(screen, t.fit(description, rect.w-40, 16), (rect.x+20, rect.y+153), 16, MUTED)

    def draw_ending(self, screen):
        p, t = self.progress, self.type
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 210))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, 760, min(660, screen.get_height()-60))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 20)
        t.draw(screen, "我的清大校園生活", (rect.x+38, rect.y+30), 30, INK)
        t.draw(screen, "七項待辦已完成 · 禮齋 103 室 2 床", (rect.x+38, rect.y+79), 18, "#657c69")
        t.paragraph(screen, p.life_record(), pygame.Rect(rect.x+38, rect.y+130, rect.w-76, rect.h-245), 21, INK)
        t.draw(screen, "把紀錄收進書桌，準備迎接接下來的大學生活。", (rect.x+38, rect.bottom-95), 20, INK)
        t.draw(screen, "R 重新開始     Esc 離開遊戲", (rect.x+38, rect.bottom-49), 18, "#657c69")

    def draw_item_icon(self, screen, item, rect):
        if item in {"student_card", "bank_card", "transit_card", "cash"}:
            color = {"student_card": "#95cda4", "bank_card": "#82b9cf", "transit_card": GOLD, "cash": "#8cbd89"}[item]
            pygame.draw.rect(screen, color, rect.inflate(8, -7), border_radius=3)
            pygame.draw.rect(screen, INK, (rect.x+2, rect.y+9, 10, 12), border_radius=2)
            pygame.draw.line(screen, INK, (rect.x+17, rect.y+12), (rect.right-1, rect.y+12), 2)
            pygame.draw.line(screen, INK, (rect.x+17, rect.y+20), (rect.right-1, rect.y+20), 2)
        else:
            paper = rect.inflate(-9, 0)
            pygame.draw.rect(screen, GOLD if item == "notebook" else PAPER, paper, border_radius=2)
            pygame.draw.line(screen, "#809586", (paper.x+5, paper.y+8), (paper.right-4, paper.y+8), 2)
            for y in (15, 21, 27):
                pygame.draw.line(screen, "#809586", (paper.x+5, paper.y+y), (paper.right-4, paper.y+y), 1)

    def draw_phone(self, screen):
        phone, t = self.phone, self.type
        view = phone.view()
        case = pygame.Rect(screen.get_width()-400, screen.get_height()-654, 382, 632)
        self._panel(screen, case.move(5, 6), "#102b26", radius=28)
        self._panel(screen, case, "#122c28", "#91ad97", 26)
        inner = case.inflate(-18, -18)
        self._panel(screen, inner, PAPER, radius=20)
        t.draw(screen, f"{self.progress.minutes%1440//60:02}:{self.progress.minutes%60:02}", (inner.x+16, inner.y+11), 13, INK)
        pygame.draw.rect(screen, "#122c28", (inner.centerx-38, inner.y+6, 76, 13), border_radius=7)
        t.draw(screen, "T 收起", (inner.right-57, inner.y+11), 12, INK)
        t.draw(screen, t.fit(view.title, inner.w-32, 22), (inner.x+16, inner.y+43), 22, INK)
        t.draw(screen, t.fit(view.subtitle, inner.w-32, 13), (inner.x+16, inner.y+77), 13, "#647b6b")
        pygame.draw.line(screen, "#d4dcce", (inner.x+16, inner.y+102), (inner.right-16, inner.y+102))
        content = pygame.Rect(inner.x+16, inner.y+115, inner.w-32, inner.h-167)
        options = view.options
        labels = [t.wrap(option.label, content.w-24-(43 if option.icon else 0), 16)[:3] for option in options]
        option_height = max([47, *[max(47, len(lines)*21+16+(17 if option.detail else 0))
                                  for option, lines in zip(options, labels)]])
        max_visible = min(5, len(options), max(1, (content.h-30)//option_height))
        needed = max_visible*option_height
        body_height = min(len(t.wrap(view.body, content.w-8, 16))*23, max(0, content.h-needed-12)) if view.body else 0
        maximum = 0
        if body_height:
            phone.scroll, maximum = t.paragraph(screen, view.body,
                                                pygame.Rect(content.x, content.y, content.w-8, body_height),
                                                16, INK, phone.scroll)
            if maximum:
                t.draw(screen, f"{phone.scroll+1}/{maximum+1}", (content.right-37, content.y+body_height-14), 10, "#69816e")
        top = content.y+body_height+(12 if body_height else 0)
        start = max(0, phone.index-max_visible+1)
        for index in range(start, min(len(options), start+max_visible)):
            option = options[index]
            rect = pygame.Rect(content.x, top+(index-start)*option_height, content.w, option_height-6)
            selected = index == phone.index
            self._panel(screen, rect, "#d7e3cf" if selected else "#e9ecdf", "#9bb38d" if selected else None, 7)
            x = rect.x+12
            if option.icon:
                icon = pygame.Rect(x, rect.y+8, 32, 32)
                self._panel(screen, icon, INK, radius=7)
                label = t.image(option.icon, 17)
                screen.blit(label, label.get_rect(center=icon.center))
                x += 43
            for line_index, line in enumerate(labels[index]):
                t.draw(screen, line, (x, rect.y+7+line_index*21), 16, INK)
            if option.detail:
                t.draw(screen, t.fit(option.detail, rect.right-x-12, 12), (x, rect.y+9+len(labels[index])*21), 12, "#657c69")
        if len(options) > max_visible:
            t.draw(screen, f"{phone.index+1} / {len(options)}", (inner.right-65, inner.bottom-46), 11, "#657c69")
        footer = "W/S 選擇 · 空白確認 · Esc 返回"
        if maximum:
            footer = "PgUp/PgDn 閱讀 · W/S 選擇 · 空白確認"
        t.draw(screen, footer, (inner.x+16, inner.bottom-30), 12, "#657c69")
        pygame.draw.rect(screen, "#9aa999", (inner.centerx-44, inner.bottom-9, 88, 3), border_radius=2)

    def draw_dialog(self, screen):
        dialog, t = self.dialog, self.type
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 145))
        screen.blit(shade, (0, 0))
        lines = t.wrap(dialog.body, 508, 19)
        rect = pygame.Rect(0, 0, 568, 138+len(lines)*26+len(dialog.choices)*49)
        rect.h = min(rect.h, screen.get_height()-80)
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(dialog.title, rect.w-56, 23), (rect.x+28, rect.y+23), 23, INK)
        body = pygame.Rect(rect.x+28, rect.y+74, rect.w-56, rect.h-129-len(dialog.choices)*49)
        t.paragraph(screen, dialog.body, body, 19, INK)
        top = rect.bottom-49-len(dialog.choices)*49
        for index, (label, _) in enumerate(dialog.choices):
            option = pygame.Rect(rect.x+28, top+index*49, rect.w-56, 40)
            selected = index == dialog.index
            self._panel(screen, option, "#cddfc6" if selected else "#e4e8da", "#91ad97" if selected else None, 6)
            t.draw(screen, label, (option.x+14, option.y+9), 18, INK)
        t.draw(screen, "W / S 選擇 · 空白確認 · Esc 返回", (rect.x+28, rect.bottom-29), 13, "#657c69")

    def draw_floor_menu(self, screen, scenes):
        t = self.type
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((13, 29, 25, 200))
        screen.blit(shade, (0, 0))
        dialog = pygame.Rect(0, 0, 520, 142+55*len(scenes.floor_choices))
        dialog.center = screen.get_rect().center
        self._panel(screen, dialog, PAPER, "#91ad97", 16)
        t.draw(screen, scenes.floor_menu_title, (dialog.x+28, dialog.y+24), 24, INK)
        for index, (scene, label) in enumerate(scenes.floor_choices):
            option = pygame.Rect(dialog.x+28, dialog.y+79+index*55, dialog.w-56, 44)
            if index == scenes.selected_floor:
                self._panel(screen, option, "#cddfc6", "#91ad97", 6)
            t.draw(screen, label+("（目前樓層）" if scene == scenes.scene else ""), (option.x+14, option.y+10), 18, INK)
        t.draw(screen, "W / S 選擇 · 空白確認 · Esc 返回", (dialog.x+28, dialog.bottom-32), 14, "#657c69")
