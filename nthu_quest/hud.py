"""Compact campus HUD, lower-right phone and a horizontal item tray."""
from dataclasses import dataclass
import math

import pygame

from .phone import Phone
from .portraits import portrait_image
from .progress import ITEMS, Status, TaskView

INK = "#183c34"
PANEL = "#213f37"
PAPER = "#f3f1e6"
MUTED = "#a9c5b4"
GOLD = "#f2cc77"

GUIDE_PAGES = (
    (
        "歡迎來到清大校園 · 操作說明",
        "第 1 / 2 頁 · 移動、互動與校園導航",
        (
            ("WASD / 方向鍵", "移動角色", "在校園與建築室內自由走動，探索各館舍與教室。"),
            ("空白鍵", "互動 / 按住加速", "靠近出入口、櫃檯或機器時按一下互動；移動時按住空白鍵可加速奔跑。"),
            ("M / F8", "地圖視角 / 背景音樂", "M 切換全圖與跟隨視角，金色箭頭指引目標；F8 靜音或恢復背景音樂。"),
        ),
    ),
    (
        "手機、道具欄與核心機制",
        "第 2 / 2 頁 · 手機 App、出示物品與重看說明",
        (
            ("T", "開啟手機", "查看待辦與切換導航、使用通訊／Email／系統，或在「休息與等待」推進時間（W/S 選擇、空白鍵確認、A 返回）。"),
            ("B", "出示隨身物品", "走到櫃檯、閘門、ATM 或影印機前按 B 開道具欄，A/D 選擇物品後按空白鍵出示或交付。"),
            ("H", "隨時重看說明", "所有任務可同時進行且自動存檔。之後隨時按 H 或在手機首頁都能重看操作說明。"),
        ),
    ),
)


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
    kind: str = "event"
    speaker: str = ""
    portrait: str = ""
    progress_badge: str = ""


class HUD:
    def __init__(self, progress):
        self.progress = progress
        self.type = Type()
        self.phone = Phone(progress)
        self.bag_open = False
        self.guide_open = False
        self.guide_page = 0
        self.dialog = None
        self.changed = False
        self._notification_count = 0
        self._toast_time = 0
        self._alarm_time = 0.0
        self._pulse_time = 0.0
        self._phone_body_max = 0
        self.navigation_position = None

    def trigger_alarm(self):
        self._alarm_time = 0.85
        self.changed = True

    @property
    def modal(self):
        return self.guide_open or self.phone.opened or self.bag_open or self.dialog is not None

    def open_guide(self):
        self.phone.opened = False
        self.bag_open = False
        self.guide_open = True
        self.guide_page = 0
        self.changed = True

    def close_guide(self):
        self.guide_open = False
        self.progress.guide_seen = True
        self.changed = True

    def begin_frame(self, dt):
        self.changed = False
        self._toast_time = max(0, self._toast_time-dt)
        self._alarm_time = max(0.0, self._alarm_time-dt)
        self._pulse_time += max(0.0, float(dt))
        if len(self.progress.notifications) != self._notification_count:
            self._notification_count = len(self.progress.notifications)
            self._toast_time = 6

    def present(self, title, body, choices=(), *, cancel_label=None, kind="event", speaker="", portrait="", progress_badge=""):
        options = list(choices)
        options.append((cancel_label or ("取消" if choices else "知道了"), self.dismiss))
        self.dialog = Dialog(title, body, options, kind=kind, speaker=speaker, portrait=portrait, progress_badge=progress_badge)
        self.changed = True

    def dismiss(self):
        self.dialog = None
        self.changed = True

    def activate(self):
        self.changed = True
        if self.dialog:
            dialog = self.dialog
            dialog.choices[dialog.index][1]()
        elif self.guide_open:
            if self.guide_page < len(GUIDE_PAGES) - 1:
                self.guide_page += 1
            else:
                self.close_guide()
        elif self.phone.opened:
            self.phone.choose()
        return True

    def key(self, key):
        """Handle overlay navigation; Space uses SceneManager's fresh-press latch."""
        if self.dialog:
            if key == pygame.K_ESCAPE:
                self.dismiss()
            elif self.dialog.kind != "speech" and key in (pygame.K_w, pygame.K_UP, pygame.K_s, pygame.K_DOWN):
                delta = -1 if key in (pygame.K_w, pygame.K_UP) else 1
                self.dialog.index = (self.dialog.index+delta) % len(self.dialog.choices)
            return True
        if self.guide_open:
            if key in (pygame.K_ESCAPE, pygame.K_h):
                self.close_guide()
            elif key in (pygame.K_a, pygame.K_LEFT):
                self.guide_page = max(0, self.guide_page - 1)
            elif key in (pygame.K_d, pygame.K_RIGHT):
                self.guide_page = min(len(GUIDE_PAGES) - 1, self.guide_page + 1)
            return True
        if key == pygame.K_h:
            self.open_guide()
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
            if key in (pygame.K_a, pygame.K_LEFT):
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

    def phone_wheel(self, delta_y):
        """Scroll phone body when it overflows; otherwise step through options."""
        if not self.phone.opened or not delta_y:
            return
        if self._phone_body_max > 0:
            self.phone.scroll -= delta_y * 3
        elif self.phone.view().options:
            self.phone.move(-1 if delta_y > 0 else 1)

    def reset(self):
        self.phone = Phone(self.progress)
        self.bag_open = False
        self.guide_open = False
        self.guide_page = 0
        self.dialog = None
        self.changed = True

    def _panel(self, screen, rect, color=PANEL, border=None, radius=12):
        pygame.draw.rect(screen, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(screen, border, rect, 2, border_radius=radius)

    def draw(self, screen, scene_title, target, player_position, prompt, floor_menu=False,
             *, navigation_position=None):
        p, t = self.progress, self.type
        if p.finished:
            self.draw_ending(screen)
            return
        width, height = screen.get_size()
        task = p.task(p.tracked)
        if p.ending_available:
            task = TaskView("ending", "回宿舍整理紀錄", Status.ACTIVE, "所有待辦已完成！回禮齋 103 室左下角 2 床書桌查看校園生活紀錄。")
        elif p.ready_to_return_home:
            task = TaskView("return_home", "回宿舍休息整理", Status.ACTIVE, "校內待辦都完成了！回禮齋 103 室左下角 2 床書桌整理校園生活紀錄。")
        location_w = min(242, max(168, width//4))
        location = pygame.Rect(width-location_w-18, 18, location_w, 71)
        tracker_w = min(418, max(240, location.left-36))
        objective_w = max(120, tracker_w-48)
        lines = t.wrap(task.objective, objective_w, 17)
        tracker = pygame.Rect(18, 18, tracker_w, 91+min(3, len(lines))*24)
        speech_active = self.dialog is not None and self.dialog.kind == "speech"
        if not speech_active:
            self._panel(screen, tracker)
            t.draw(screen, "NTHU / CAMPUS QUEST", (36, 30), 13, MUTED)
            status = task.status.value
            status_color = GOLD if task.status != Status.COMPLETE else "#9ce1ad"
            status_image = t.image(status, 16, status_color)
            title_w = max(80, tracker.w-48-status_image.get_width())
            t.draw(screen, t.fit(task.title, title_w, 23), (36, 54), 23)
            screen.blit(status_image, (tracker.right-18-status_image.get_width(), 60))
            t.paragraph(screen, task.objective, pygame.Rect(36, 89, objective_w, tracker.h-87), 17, MUTED)

            self._panel(screen, location)
            t.draw(screen, t.fit(scene_title, location.w-32, 18), (location.x+16, location.y+11))
            t.draw(screen, t.fit(p.time_label, location.w-32, 15), (location.x+16, location.y+39), 15, MUTED)
            if target is not None:
                _, position, _ = target
                direction_point = self.navigation_position if navigation_position is None else navigation_position
                if direction_point is not None:
                    position = direction_point
                vector = pygame.Vector2(position)-player_position
                if vector.length_squared() > 1:
                    heading = vector.normalize()
                    center = pygame.Vector2(width-53, location.bottom+41)
                    side = pygame.Vector2(-heading.y, heading.x)
                    pygame.draw.circle(screen, PANEL, center, 25)
                    pygame.draw.polygon(screen, GOLD, [center+heading*18, center-heading*9+side*8,
                                                       center-heading*9-side*8])

            if self._toast_time and p.notifications and not self.phone.opened:
                note = p.notifications[-1]
                toast_w = location.left-tracker.right-36
                if toast_w >= 200:
                    rect = pygame.Rect(tracker.right+18, 18, toast_w, 93)
                else:
                    rect = pygame.Rect(18, tracker.bottom+12, tracker.w, 88)
                self._panel(screen, rect, "#e8ecdc")
                t.draw(screen, t.fit(note.title, rect.w-30, 17), (rect.x+15, rect.y+10), 17, INK)
                t.paragraph(screen, note.body, pygame.Rect(rect.x+15, rect.y+37, rect.w-30, rect.h-50), 14, INK)

        if prompt and not self.modal and not floor_menu:
            label = t.image(t.fit(prompt, max(160, width-80), 18), 18, GOLD)
            rect = label.get_rect(midbottom=(width//2, height-67)).inflate(30, 20)
            self._panel(screen, rect)
            screen.blit(label, label.get_rect(center=rect.center))

        if not self.bag_open:
            rect = pygame.Rect(18, height-46, max(120, width-116), 30)
            self._panel(screen, rect, PANEL, radius=8)
            hint = t.fit("WASD / 方向鍵 移動   空白 互動 / 按住加速   T 手機   B 道具欄   M 地圖   F8 音樂   H 說明", max(80, rect.w-24), 14)
            t.draw(screen, hint, (30, height-41), 14, MUTED)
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
        if self.guide_open:
            self.draw_guide(screen)
        if self._alarm_time > 0:
            pulse = 0.5 + 0.5 * abs((self._alarm_time * 6) % 2 - 1)
            alpha = int(min(170, 55 + 115 * pulse * min(1.0, self._alarm_time / 0.85)))
            border = pygame.Surface((width, height), pygame.SRCALPHA)
            pygame.draw.rect(border, (212, 54, 46, alpha), border.get_rect(), 14)
            screen.blit(border, (0, 0))
        if self.dialog:
            if self.dialog.kind == "speech":
                self.draw_speech_dialog(screen)
            else:
                self.draw_dialog(screen)

    def draw_guide(self, screen):
        t = self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 175))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, min(690, max(360, width - 48)), min(520, max(340, height - 48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 18)
        title, subtitle, rows = GUIDE_PAGES[self.guide_page]
        t.draw(screen, t.fit(title, rect.w - 56, 24), (rect.x + 28, rect.y + 22), 24, INK)
        t.draw(screen, t.fit(subtitle, rect.w - 56, 14), (rect.x + 28, rect.y + 56), 14, "#5a7364")
        pygame.draw.line(screen, "#d4dcce", (rect.x + 28, rect.y + 82), (rect.right - 28, rect.y + 82))

        content_top = rect.y + 94
        footer_h = 56
        avail_h = max(120, rect.bottom - footer_h - content_top)
        row_gap = 10
        card_h = max(56, (avail_h - row_gap * (len(rows) - 1)) // len(rows))
        badge_w = min(132, max(92, rect.w // 5))
        for idx, (keycap, heading, desc) in enumerate(rows):
            card = pygame.Rect(rect.x + 28, content_top + idx * (card_h + row_gap), rect.w - 56, card_h)
            self._panel(screen, card, "#e7ebdd", "#c6d3be", 10)
            badge = pygame.Rect(card.x + 12, card.y + (card.h - 36) // 2, badge_w, 36)
            self._panel(screen, badge, PANEL, GOLD, 8)
            cap = t.image(t.fit(keycap, badge.w - 12, 14), 14, GOLD)
            screen.blit(cap, cap.get_rect(center=badge.center))
            text_x = badge.right + 14
            text_w = max(80, card.right - text_x - 14)
            t.draw(screen, t.fit(heading, text_w, 17), (text_x, card.y + 10), 17, INK)
            desc_rect = pygame.Rect(text_x, card.y + 34, text_w, max(20, card.h - 40))
            t.paragraph(screen, desc, desc_rect, 14, "#355447")

        is_last = self.guide_page == len(GUIDE_PAGES) - 1
        footer = "A 上一頁 · 空白鍵 開始探索 · Esc / H 關閉" if is_last else "D / 空白鍵 下一頁 · Esc / H 略過"
        t.draw(screen, t.fit(footer, rect.w - 140, 14), (rect.x + 28, rect.bottom - 38), 14, "#5a7364")
        btn_label = "開始探索" if is_last else "下一頁 →"
        btn_img = t.image(btn_label, 15, INK)
        btn = pygame.Rect(rect.right - 28 - max(104, btn_img.get_width() + 28), rect.bottom - 46,
                          max(104, btn_img.get_width() + 28), 32)
        self._panel(screen, btn, GOLD, "#b89643", 8)
        screen.blit(btn_img, btn_img.get_rect(center=btn.center))

    def draw_inventory(self, screen):
        p, t = self.progress, self.type
        width, height = screen.get_size()
        rect = pygame.Rect(18, height-204, max(280, width-36), 188)
        self._panel(screen, rect, PANEL, "#668574")
        t.draw(screen, f"隨身道具  {p.inventory.index+1 if p.inventory.items else 0}/{len(p.inventory.items)}", (rect.x+20, rect.y+14), 22)
        hint = t.image(t.fit("A / D 選擇   空白 出示 / 交付   B / Esc 收起", max(100, rect.w-220), 15), 15, MUTED)
        screen.blit(hint, hint.get_rect(topright=(rect.right-20, rect.y+20)))
        bag = p.inventory
        slots = max(4, min(8, (rect.w-32)//90))
        slot_width = (rect.w-32)//slots
        offset = max(0, bag.index-(slots-1))
        for index, item in enumerate(bag.items[offset:offset+slots], offset):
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
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 210))
        screen.blit(shade, (0, 0))
        rect = pygame.Rect(0, 0, min(760, max(360, width-40)), min(660, max(320, height-48)))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 20)
        t.draw(screen, t.fit("我的清大校園生活", rect.w-76, 30), (rect.x+38, rect.y+30), 30, INK)
        t.draw(screen, t.fit("七項待辦已完成 · 禮齋 103 室 2 床", rect.w-76, 18), (rect.x+38, rect.y+79), 18, "#657c69")
        t.paragraph(screen, p.life_record(), pygame.Rect(rect.x+38, rect.y+130, rect.w-76, max(60, rect.h-245)), 21, INK)
        t.draw(screen, t.fit("把紀錄收進書桌，準備迎接接下來的大學生活。", rect.w-76, 20), (rect.x+38, rect.bottom-95), 20, INK)
        t.draw(screen, t.fit("關閉視窗離開", rect.w-76, 18), (rect.x+38, rect.bottom-49), 18, "#657c69")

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

    def _draw_scrollbar(self, screen, track, offset, visible, total):
        if total <= visible or track.h < 12:
            return
        pygame.draw.rect(screen, "#d9e1d3", track, border_radius=3)
        thumb_h = max(18, round(track.h * visible / total))
        span = max(0, track.h - thumb_h)
        max_offset = max(1, total - visible)
        thumb_y = track.y + round(span * max(0, min(offset, max_offset)) / max_offset)
        pygame.draw.rect(screen, "#7a9782", pygame.Rect(track.x, thumb_y, track.w, thumb_h), border_radius=3)

    def _draw_phone_option(self, screen, rect, option, lines, selected):
        t = self.type
        self._panel(screen, rect, "#d7e3cf" if selected else "#e9ecdf", "#9bb38d" if selected else None, 7)
        x = rect.x + 12
        if option.icon:
            icon = pygame.Rect(x, rect.y + 8, 32, 32)
            self._panel(screen, icon, INK, radius=7)
            label = t.image(option.icon, 17)
            screen.blit(label, label.get_rect(center=icon.center))
            x += 43
        for line_index, line in enumerate(lines):
            t.draw(screen, line, (x, rect.y + 7 + line_index * 21), 16, INK)
        if option.detail:
            t.draw(screen, t.fit(option.detail, max(20, rect.right - x - 12), 12),
                   (x, rect.y + 9 + len(lines) * 21), 12, "#657c69")

    def draw_phone(self, screen):
        phone, t = self.phone, self.type
        view = phone.view()
        width, height = screen.get_size()
        case_w = min(382, max(280, width - 36))
        case_h = min(632, max(320, height - 36))
        case = pygame.Rect(width - case_w - 18, height - case_h - 18, case_w, case_h)
        self._panel(screen, case.move(5, 6), "#102b26", radius=28)
        self._panel(screen, case, "#122c28", "#91ad97", 26)
        inner = case.inflate(-18, -18)
        self._panel(screen, inner, PAPER, radius=20)
        t.draw(screen, f"{self.progress.minutes%1440//60:02}:{self.progress.minutes%60:02}", (inner.x + 16, inner.y + 11), 13, INK)
        pygame.draw.rect(screen, "#122c28", (inner.centerx - 38, inner.y + 6, 76, 13), border_radius=7)
        t.draw(screen, "T 收起", (inner.right - 57, inner.y + 11), 12, INK)
        t.draw(screen, t.fit(view.title, inner.w - 32, 22), (inner.x + 16, inner.y + 43), 22, INK)
        t.draw(screen, t.fit(view.subtitle, inner.w - 32, 13), (inner.x + 16, inner.y + 77), 13, "#647b6b")
        pygame.draw.line(screen, "#d4dcce", (inner.x + 16, inner.y + 102), (inner.right - 16, inner.y + 102))

        content = pygame.Rect(inner.x + 16, inner.y + 112, inner.w - 32, max(120, inner.h - 146))
        options = view.options

        def measure_options(card_width):
            wrapped = [t.wrap(option.label, max(80, card_width - 24 - (43 if option.icon else 0)), 16)[:3]
                       for option in options]
            height_each = max([47, *[max(47, len(lines) * 21 + 16 + (17 if option.detail else 0))
                                     for option, lines in zip(options, wrapped)]])
            return wrapped, height_each

        body_wrap_w = max(80, content.w - 14)
        body_lines = len(t.wrap(view.body, body_wrap_w, 16)) if view.body else 0
        full_body_h = body_lines * 23
        gap = 10 if (body_lines and options) else 0

        labels, option_height = measure_options(content.w)
        options_overflow = False
        list_indicator_h = 0
        if options:
            min_body = min(full_body_h, max(0, content.h - option_height - gap - 22), 69) if body_lines else 0
            avail_options = content.h - (min_body + gap if min_body else 0)
            if len(options) * option_height <= avail_options:
                max_visible = len(options)
                body_height = min(full_body_h, max(0, content.h - max_visible * option_height - gap)) if body_lines else 0
            else:
                options_overflow = True
                list_indicator_h = 24
                labels, option_height = measure_options(content.w - 11)
                min_body = min(full_body_h, max(0, content.h - option_height - gap - list_indicator_h), 69) if body_lines else 0
                avail_options = max(option_height, content.h - (min_body + gap if min_body else 0) - list_indicator_h)
                max_visible = min(len(options), max(1, avail_options // option_height))
                body_height = min(full_body_h, max(0, content.h - max_visible * option_height - list_indicator_h - gap)) if body_lines else 0
        else:
            max_visible = 0
            body_height = min(full_body_h, content.h) if body_lines else 0

        maximum = 0
        body_bottom = content.y
        if body_height:
            body_overflow = full_body_h > body_height
            hint_h = 16 if (body_overflow and body_height >= 39) else 0
            text_rect = pygame.Rect(content.x, content.y, body_wrap_w if body_overflow else content.w, body_height - hint_h)
            phone.scroll, maximum = t.paragraph(screen, view.body, text_rect, 16, INK, phone.scroll)
            if maximum:
                visible_lines = max(1, text_rect.h // 23)
                track = pygame.Rect(content.right - 5, text_rect.y, 5, text_rect.h)
                self._draw_scrollbar(screen, track, phone.scroll, visible_lines, visible_lines + maximum)
                if hint_h:
                    if phone.scroll < maximum:
                        body_cue = f"▼ 下方尚有內容（滾輪 / PgDn） {phone.scroll+1}/{maximum+1}"
                    else:
                        body_cue = f"▲ 上方尚有內容（滾輪 / PgUp） {phone.scroll+1}/{maximum+1}"
                    t.draw(screen, t.fit(body_cue, content.w, 11), (content.x, text_rect.bottom + 2), 11, "#557161")
            body_bottom = content.y + body_height
        self._phone_body_max = maximum

        if options:
            top = body_bottom + (gap if body_height else 0)
            card_w = content.w - 11 if options_overflow else content.w
            start = phone.option_window(len(options), max_visible)
            end = min(len(options), start + max_visible)
            hidden_above = start
            hidden_below = len(options) - end
            for index in range(start, end):
                rect = pygame.Rect(content.x, top + (index - start) * option_height, card_w, option_height - 6)
                self._draw_phone_option(screen, rect, options[index], labels[index], index == phone.index)

            list_limit = content.bottom - list_indicator_h
            peek_top = top + (end - start) * option_height
            peek_h = list_limit - 4 - peek_top
            if options_overflow and hidden_below > 0 and peek_h >= 12:
                peek_clip = pygame.Rect(content.x, peek_top, card_w, min(peek_h, option_height - 6))
                old_clip = screen.get_clip()
                screen.set_clip(peek_clip.clip(old_clip))
                peek_rect = pygame.Rect(content.x, peek_top, card_w, option_height - 6)
                self._draw_phone_option(screen, peek_rect, options[end], labels[end], False)
                fade = pygame.Surface(peek_clip.size, pygame.SRCALPHA)
                paper_rgb = pygame.Color(PAPER)[:3]
                for row in range(peek_clip.h):
                    alpha = round(65 + 175 * (row / max(1, peek_clip.h - 1)))
                    pygame.draw.line(fade, (*paper_rgb, alpha), (0, row), (peek_clip.w - 1, row))
                screen.blit(fade, peek_clip.topleft)
                screen.set_clip(old_clip)

            if options_overflow:
                track_h = max(12, list_limit - 4 - top)
                self._draw_scrollbar(screen, pygame.Rect(content.right - 5, top, 5, track_h),
                                     start, max_visible, len(options))
                badge = pygame.Rect(content.x, content.bottom - 20, content.w, 20)
                self._panel(screen, badge, "#dfe8d8", "#b2c7a7", 6)
                if hidden_above and hidden_below:
                    cue = f"▲ 上方 {hidden_above} 項 · ▼ 下方還有 {hidden_below} 項 ({phone.index+1}/{len(options)})"
                elif hidden_below:
                    cue = f"▼ 下方還有 {hidden_below} 項 · 按 S 往下滑 ({phone.index+1}/{len(options)})"
                else:
                    cue = f"▲ 上方還有 {hidden_above} 項 ({phone.index+1}/{len(options)})"
                cue_img = t.image(t.fit(cue, badge.w - 14, 12), 12, "#294d3f")
                screen.blit(cue_img, cue_img.get_rect(center=badge.center))

        footer = "W/S 選擇 · 空白確認 · A 返回"
        if maximum:
            footer = "滾輪/PgUp/PgDn 捲文 · W/S 選擇 · 空白確認 · A 返回"
        t.draw(screen, t.fit(footer, inner.w - 32, 12), (inner.x + 16, inner.bottom - 28), 12, "#657c69")
        pygame.draw.rect(screen, "#9aa999", (inner.centerx - 44, inner.bottom - 9, 88, 3), border_radius=2)

    def draw_speech_dialog(self, screen):
        """RPG-style top dialogue box with pixel portrait and advancing arrow."""
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        margin_x = max(16, min(32, width // 34))
        box_w = max(320, width - margin_x * 2)
        box_h = min(230, max(168, int(height * 0.30)))
        rect = pygame.Rect(margin_x, 16, box_w, box_h)

        # Retro outer dark outline + warm dark espresso box + golden amber border.
        pygame.draw.rect(screen, "#160c07", rect.inflate(4, 4), border_radius=4)
        pygame.draw.rect(screen, "#361c0c", rect, border_radius=3)
        pygame.draw.rect(screen, "#c8964c", rect, 3, border_radius=3)

        # Left pixel-art portrait inside a crisp square frame.
        pad = 16
        p_size = min(rect.h - pad * 2, max(84, min(148, rect.w // 5)))
        p_rect = pygame.Rect(rect.x + pad, rect.y + (rect.h - p_size) // 2, p_size, p_size)
        raw_portrait = portrait_image(dialog.portrait or "protagonist")
        inner = p_rect.inflate(-6, -6)
        if inner.w > 0 and inner.h > 0:
            scaled = pygame.transform.scale(raw_portrait, inner.size)
            screen.blit(scaled, inner.topleft)
        pygame.draw.rect(screen, "#160c07", p_rect.inflate(2, 2), 2)
        pygame.draw.rect(screen, "#c8964c", p_rect, 2)

        # Right dialogue text area.
        text_x = p_rect.right + 22
        text_w = max(120, rect.right - text_x - 38)
        speaker = dialog.speaker or dialog.title
        t.draw(screen, t.fit(speaker, text_w - 110 if dialog.progress_badge else text_w, 16),
               (text_x, rect.y + 16), 16, "#f2cc77")
        if dialog.progress_badge:
            badge_img = t.image(t.fit(dialog.progress_badge, max(60, text_w // 2), 14), 14, "#c7a882")
            screen.blit(badge_img, badge_img.get_rect(topright=(rect.right - 22, rect.y + 18)))

        body_size = 21 if width >= 860 else 15
        body_rect = pygame.Rect(text_x, rect.y + 44, text_w, max(48, rect.h - 72))
        t.paragraph(screen, dialog.body, body_rect, body_size, "#faf4e8")

        # Bottom-right animated pixel advance arrow + compact hint.
        bob = round(math.sin(self._pulse_time * 5.0) * 2.5)
        ax, ay = rect.right - 20 + bob, rect.bottom - 22
        pygame.draw.polygon(screen, "#d9c09e", [(ax - 7, ay - 7), (ax - 7, ay + 7), (ax + 4, ay)])
        hint_text = "空白鍵 繼續   Esc 暫停" if len(dialog.choices) > 1 else "空白鍵 繼續"
        hint_img = t.image(t.fit(hint_text, max(80, text_w - 24), 13), 13, "#b89872")
        screen.blit(hint_img, hint_img.get_rect(midright=(rect.right - 36, rect.bottom - 22)))

    def draw_dialog(self, screen):
        dialog, t = self.dialog, self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((9, 24, 19, 145))
        screen.blit(shade, (0, 0))
        dialog_w = min(568, max(320, width-40))
        lines = t.wrap(dialog.body, dialog_w-60, 19)
        rect = pygame.Rect(0, 0, dialog_w, 138+len(lines)*26+len(dialog.choices)*49)
        rect.h = min(rect.h, max(220, height-48))
        rect.center = screen.get_rect().center
        self._panel(screen, rect, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(dialog.title, rect.w-56, 23), (rect.x+28, rect.y+23), 23, INK)
        body_h = max(26, rect.h-129-len(dialog.choices)*49)
        body = pygame.Rect(rect.x+28, rect.y+74, rect.w-56, body_h)
        t.paragraph(screen, dialog.body, body, 19, INK)
        top = rect.bottom-49-len(dialog.choices)*49
        for index, (label, _) in enumerate(dialog.choices):
            option = pygame.Rect(rect.x+28, top+index*49, rect.w-56, 40)
            selected = index == dialog.index
            self._panel(screen, option, "#cddfc6" if selected else "#e4e8da", "#91ad97" if selected else None, 6)
            t.draw(screen, t.fit(label, option.w-28, 18), (option.x+14, option.y+9), 18, INK)
        t.draw(screen, t.fit("W / S 選擇 · 空白確認 · Esc 返回", rect.w-56, 13), (rect.x+28, rect.bottom-29), 13, "#657c69")

    def draw_floor_menu(self, screen, scenes):
        t = self.type
        width, height = screen.get_size()
        shade = pygame.Surface((width, height), pygame.SRCALPHA)
        shade.fill((13, 29, 25, 200))
        screen.blit(shade, (0, 0))
        count = max(1, len(scenes.floor_choices))
        dialog_w = min(520, max(300, width-40))
        max_h = max(220, height-48)
        step = min(55, max(36, (max_h-120)//count))
        option_h = min(44, step-8)
        dialog = pygame.Rect(0, 0, dialog_w, min(max_h, 142+step*count))
        dialog.center = screen.get_rect().center
        self._panel(screen, dialog, PAPER, "#91ad97", 16)
        t.draw(screen, t.fit(scenes.floor_menu_title, dialog.w-56, 24), (dialog.x+28, dialog.y+24), 24, INK)
        for index, (scene, label) in enumerate(scenes.floor_choices):
            option = pygame.Rect(dialog.x+28, dialog.y+79+index*step, dialog.w-56, option_h)
            if index == scenes.selected_floor:
                self._panel(screen, option, "#cddfc6", "#91ad97", 6)
            text = t.fit(label+("（目前樓層）" if scene == scenes.scene else ""), option.w-28, 18)
            t.draw(screen, text, (option.x+14, option.y+max(4, (option.h-24)//2)), 18, INK)
        t.draw(screen, t.fit("W / S 選擇 · 空白確認 · Esc 返回", dialog.w-56, 14), (dialog.x+28, dialog.bottom-32), 14, "#657c69")
