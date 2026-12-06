"""Campus exploration with concurrent tasks, phone apps and item handovers."""
import argparse
import math
import os
from pathlib import Path
import sys

import pygame

from .audio import play_sidestep_sfx, set_music_volume_percent, start_background_music, toggle_music_mute
from .map_assets import indoor_map_path
from .map_manager import CampusMap
from .player import Player
from .quest import FirstQuest, ATMQuest, NotebookQuest
from .camera import Camera
from .campus_renderer import CampusRenderer
from .interior import InteriorMap, IndoorRenderer
from .portals import box_touches
from .player_art import PlayerArt
from .scenes import INDOOR_SCENES, SceneManager
from .schematic_map import CampusSchematicMap
from .settings import (
    load_indoor_scale,
    load_move_speed,
    load_occluder_opacity,
    load_player_scale,
    load_text_scale,
    load_ui_scale,
)
from .marker_labels import place_marker_label
from .progress import Progress
from .interactions import WorldActions
from .hud import HUD
from .course import CLASS_SCENE, LECTURE, COURSE_ID, GOOD_MAIL, MailDraft, classroom_npcs
from .dorm import ROOM_SCENE, desk_position, RepairDraft, RESIDENCE, DESCRIPTION, CAPTCHA
from .savegame import SAVE_PATH, load_game, save_game
from .text_input import read_windows_ime_composition, reset_ime_rect_cache
from .user_settings import load_user_settings, save_user_settings


def preview_progress(progress, stage):
    """Explicit development previews; normal play always starts from new state."""
    if stage in {"repair-fault", "repair-filed", "ending"}:
        if stage == "ending":
            preview_progress(progress, "enrolled")
            preview_progress(progress, "accepted")
            preview_progress(progress, "card-replaced")
            progress.pickup_notebook(); progress.buy_notebook()
        progress.repair.transition(progress, ROOM_SCENE, "li-dorm-1f")
        progress.repair.transition(progress, "li-dorm-1f", ROOM_SCENE)
        if stage != "repair-fault":
            progress.repair.known = True
            progress.repair.submit(progress, RepairDraft(True, *RESIDENCE, RESIDENCE, "照明", "日光燈", DESCRIPTION, True, CAPTCHA))
        progress.check_completion()
        return
    if stage.startswith("card-"):
        progress.card.lose(progress)
        if stage == "card-lost":
            return
        progress.card.known = True
        progress.card.report(progress, reason=True, details=True, refund="none", immediate=True)
        if stage == "card-reported":
            return
        progress.activate("atm"); progress.withdraw(); progress.card.pay(progress)
        if stage == "card-paid":
            return
        progress.advance(progress.card.ready_at-progress.minutes)
        if stage == "card-replaced":
            progress.card.collect(progress)
        return
    course_stages = {"after-class", "mail-pending", "mail-replied", "application-pending", "enrollment-approved", "enrolled"}
    if stage in course_stages or stage == "shopping":
        for index in range(len(LECTURE)):
            progress.acknowledge_class(CLASS_SCENE, index)
        if stage == "after-class":
            return
        if stage in course_stages:
            mission = progress.enrollment
            mission.course_known = True
            mission.send_mail(progress, MailDraft(**GOOD_MAIL))
            if stage == "mail-pending":
                return
            progress.advance(30)
            if stage == "mail-replied":
                return
            mission.read_reply(0)
            mission.apply(progress, COURSE_ID, "希望加強閱讀理解與中文表達，願意配合課程作業。")
            if stage == "application-pending":
                return
            progress.advance(60)
            if stage == "enrolled":
                mission.confirm_timetable(progress)
            return
    if stage == "shopping":
        progress.activate("notebook")
        progress.activate("atm")
        progress.withdraw()
        progress.pickup_notebook()
        return
    e = progress.english
    e.read("english"); e.read("parcel"); e.read("printing")
    e.request_original(); e.send_address(progress); progress.advance(80)
    if stage == "parcel":
        return
    e.collect(progress); e.file_form(); e.load_printer(progress); e.print_documents(progress)
    if stage == "accepted":
        for item in ("student_card", "ielts_original", "ielts_copy", "english_form"):
            e.submit(progress, item)


def draw_markers(screen, scenes, player_art, renderer, viewport, zoom, origin, target, font, desk=None, seat=None, stair_dim=None, ui_scale=1.0, player_scale=1.0, seats=None):
    scale = max(0.5, float(ui_scale))
    p_scale = max(0.5, float(player_scale))
    actor_world_scale = (
        getattr(scenes, "active_visual_scale", getattr(scenes, "active_scale", 1.0))
        if scenes.indoors else 1.0
    )
    dot_r = max(6, round(12 * scale))
    small_r = max(3, round(6 * scale))
    ring_w = max(1, round(3 * scale))
    pad_x = max(6, round(12 * scale))
    pad_y = max(3, round(6 * scale))
    radius = max(3, round(5 * scale))
    base_offset = round(17 * scale)
    extra_offset = round(12 * scale)

    def project(point):
        return pygame.Vector2(point)*zoom+origin

    def in_stair_cutout(point):
        if stair_dim is None:
            return True
        left, top, right, bottom = stair_dim[0]
        return left <= point[0] <= right and top <= point[1] <= bottom

    nearby = scenes.nearby_checkpoint()
    service = scenes.nearby_service_point()
    near_thresh = 12 * actor_world_scale
    markers = []
    if (scenes.scene == ROOM_SCENE and desk is not None and
            (target is None or target[0] != ROOM_SCENE or desk.distance_to(target[1]) > near_thresh)):
        markers.append(("我的書桌 · 左下角 2 床", desk, "#ffe59a", False))
    if scenes.scene == CLASS_SCENE and seats:
        nearest_seat = min(seats, key=lambda item: scenes.player.position.distance_squared_to(item.approach))
        for item in seats:
            touching = box_touches(item.box, scenes.player.position, scenes.player.radius)
            is_target_seat = (target is not None and target[0] == CLASS_SCENE
                              and item.approach.distance_to(target[1]) <= 6)
            if is_target_seat:
                continue
            label_text = "空座位 · 坐下聽課" if (touching or (item is nearest_seat and (target is None or target[0] != CLASS_SCENE))) else None
            markers.append((label_text, item.approach, "#c9f5bf" if touching else "#ffe59a", False))
    elif (scenes.scene == CLASS_SCENE and seat is not None and
            (target is None or target[0] != CLASS_SCENE or seat.distance_to(target[1]) > near_thresh)):
        markers.append(("空座位 · 坐下聽課", seat, "#ffe59a", False))
    target_anchor = target[1] if (target is not None and target[0] == scenes.scene) else None
    if target is not None and target[0] == scenes.scene:
        # Snap target circle onto the authored checkpoint polygon centroid when targeting a portal/action.
        for point in (*scenes.action_points.get(scenes.scene, {}).values(), *scenes.checkpoints):
            if point.touches(target[1], scenes.player.radius) or pygame.Vector2(point.center).distance_to(target[1]) <= near_thresh:
                target_anchor = point.center
                break
        markers.append((target[2], target_anchor, "#ffe59a", True))
    for name, point in scenes.action_points.get(scenes.scene, {}).items():
        if target_anchor is None or (not point.touches(target[1], scenes.player.radius) and pygame.Vector2(point.center).distance_to(target_anchor) > near_thresh):
            markers.append((name, point.center, "#c9f5bf" if point is service else "#73cbb2", False))
    for point in scenes.checkpoints:
        if target_anchor is None or (not point.touches(target[1], scenes.player.radius) and pygame.Vector2(point.center).distance_to(target_anchor) > near_thresh):
            markers.append((point.name if scenes.indoors or zoom >= 2 else None, point.center,
                            "#c9f5bf" if point is nearby else "#73cbb2", False))
    screen.set_clip(viewport)
    occupied = []
    if scenes.indoors and scenes.camera.blend > 0:
        for _, point, _, _ in markers:
            p = project(point)
            if viewport.collidepoint(p):
                occupied.append(pygame.Rect(round(p.x)-dot_r, round(p.y)-dot_r, dot_r*2, dot_r*2))
        image = player_art.render()
        factor = max(zoom/2*actor_world_scale*p_scale, 12*p_scale/image.get_height())
        box = pygame.Rect(0, 0, max(1, round(image.get_width()*factor)), max(1, round(image.get_height()*factor)))
        box.midbottom = tuple(map(round, project(scenes.player.position)))
        occupied.append(box)
    exterior_alpha = 255 if stair_dim is None else max(0, min(255, round(255 * (1.0 - stair_dim[1]))))
    exterior_layer = None
    exterior_draws = []
    draws = []
    for name, point, color, is_target in markers:
        is_exterior = stair_dim is not None and not is_target and not in_stair_cutout(point)
        if is_exterior and exterior_alpha <= 0:
            continue
        p = project(point)
        if not viewport.inflate(400, 80).collidepoint(p):
            continue
        if is_exterior:
            if exterior_layer is None:
                exterior_layer = pygame.Surface(viewport.size, pygame.SRCALPHA)
            canvas = exterior_layer
            draw_p = pygame.Vector2(p.x - viewport.left, p.y - viewport.top)
        else:
            canvas = screen
            draw_p = p
        pygame.draw.circle(canvas, color, draw_p, dot_r if name else small_r, ring_w)
        if name is None:
            continue
        label = font.render(name, True, "#ffffff")
        actor = project(scenes.player.position)
        offset = max(base_offset, player_art.render().get_height()*zoom/2*actor_world_scale*p_scale+extra_offset) if p.distance_to(actor) < 100 else base_offset
        box = label.get_rect(midbottom=(p.x, p.y-offset)).inflate(pad_x, pad_y)
        if scenes.indoors and scenes.camera.blend > 0 and viewport.collidepoint(p):
            preferred = box.copy()
            box = place_marker_label(box, viewport, occupied)
            occupied.append(box)
            if box != preferred:
                endpoint = (max(box.left+4, min(p.x, box.right-4)), max(box.top+4, min(p.y, box.bottom-4)))
                draw_end = (endpoint[0] - viewport.left, endpoint[1] - viewport.top) if is_exterior else endpoint
                pygame.draw.line(canvas, color, draw_p, draw_end, max(1, round(scale)))
        if is_exterior:
            exterior_draws.append((label, box.move(-viewport.left, -viewport.top)))
        else:
            draws.append((label, box))
    if exterior_layer is not None:
        for label, box in exterior_draws:
            pygame.draw.rect(exterior_layer, "#243c36", box, border_radius=radius)
            exterior_layer.blit(label, label.get_rect(center=box.center))
        exterior_layer.set_alpha(exterior_alpha)
        screen.blit(exterior_layer, viewport.topleft)
    for label, box in draws:
        pygame.draw.rect(screen, "#243c36", box, border_radius=radius)
        screen.blit(label, label.get_rect(center=box.center))
    if not scenes.indoors:
        if zoom < 2:
            for title, points in scenes.campus_groups:
                if points:
                    center = sum((point.center for point in points), pygame.Vector2())/len(points)
                    label = font.render(f"{title} · {len(points)}處出入口", True, "#ffffff")
                    box = label.get_rect(midbottom=project(center)+(0, -round(18 * scale))).inflate(pad_x, pad_y)
                    pygame.draw.rect(screen, "#243c36", box, border_radius=radius)
                    screen.blit(label, label.get_rect(center=box.center))
    screen.set_clip(None)


DEFAULT_WINDOW_SIZE = (1200, 820)
MIN_WINDOW_SIZE = (640, 480)


def enable_windows_dpi_awareness():
    """Enable per-monitor DPI awareness on Windows before pygame creates a window."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        user32 = getattr(ctypes, "windll", None)
        if user32 is None:
            return False
        try:
            # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4
            if ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
                return True
        except Exception:
            pass
        try:
            # PROCESS_PER_MONITOR_DPI_AWARE = 2
            if ctypes.windll.shcore.SetProcessDpiAwareness(2) == 0:
                return True
        except Exception:
            pass
        try:
            return bool(ctypes.windll.user32.SetProcessDPIAware())
        except Exception:
            return False
    except Exception:
        return False


def _windows_work_area():
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        import ctypes.wintypes as wintypes
        rect = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            width = rect.right - rect.left
            height = rect.bottom - rect.top
            if width > 0 and height > 0:
                return width, height
    except Exception:
        return None
    return None


def initial_window_size(preferred=DEFAULT_WINDOW_SIZE, *, work_area=None, desktop_size=None, ui_scale=1.0):
    """Choose an initial window size that fits inside the usable screen area."""
    pref_w, pref_h = preferred
    if work_area is None and desktop_size is None:
        if pygame.display.get_driver() == "dummy":
            return pref_w, pref_h
        work_area = _windows_work_area()
        if work_area is None:
            sizes = pygame.display.get_desktop_sizes()
            if sizes and sizes[0][0] > 0 and sizes[0][1] > 0:
                desktop_size = sizes[0]
            else:
                info = pygame.display.Info()
                if info.current_w > 0 and info.current_h > 0:
                    desktop_size = (info.current_w, info.current_h)
    scale = max(1.0, float(ui_scale))
    pref_w = round(pref_w * scale)
    pref_h = round(pref_h * scale)
    if work_area is not None:
        avail_w = max(320, int(work_area[0]) - 40)
        avail_h = max(240, int(work_area[1]) - 80)
    elif desktop_size is not None:
        avail_w = max(320, min(int(desktop_size[0]) - 60, round(desktop_size[0] * 0.92)))
        avail_h = max(240, min(int(desktop_size[1]) - 120, round(desktop_size[1] * 0.86)))
    else:
        return pref_w, pref_h
    return min(pref_w, avail_w), min(pref_h, avail_h)


def _resize_event_size(event):
    if event.type == pygame.VIDEORESIZE:
        size = getattr(event, "size", None)
        if size is not None:
            return int(size[0]), int(size[1])
        return int(getattr(event, "w", 0)), int(getattr(event, "h", 0))
    if event.type in (pygame.WINDOWRESIZED, pygame.WINDOWSIZECHANGED):
        return int(getattr(event, "x", 0)), int(getattr(event, "y", 0))
    return None


def draw_loading_screen(screen, font, small_font, stage, progress, *, detail="", step_index=0, ui_scale=1.0):
    """Render a centered loading screen with stage text, animated dots, and progress bar."""
    ratio = max(0.0, min(1.0, float(progress)))
    s = max(0.5, float(ui_scale))
    width, height = screen.get_size()
    screen.fill("#172b28")
    pad = round(28 * s)
    card_w = min(round(560 * s), max(320, width - round(64 * s)))
    card_h = min(round(228 * s), max(180, height - 32))
    radius = max(8, round(16 * s))
    card = pygame.Rect(0, 0, card_w, card_h)
    card.center = (width // 2, height // 2)
    pygame.draw.rect(screen, "#213f37", card, border_radius=radius)
    pygame.draw.rect(screen, "#789d86", card, max(1, round(2 * s)), border_radius=radius)

    tag = small_font.render("NTHU / CAMPUS QUEST", True, "#f2cc77")
    screen.blit(tag, (card.x + pad, card.y + round(24 * s)))
    title = font.render("清大冒險島 · 校園生活", True, "#f3f1e6")
    screen.blit(title, (card.x + pad, card.y + round(50 * s)))

    dots = "。" * ((step_index % 3) + 1) if stage.endswith("中") else "." * ((step_index % 3) + 1)
    stage_label = f"{stage.rstrip('….')}{dots}"
    stage_img = small_font.render(stage_label, True, "#edf2e8")
    screen.blit(stage_img, (card.x + pad, card.y + round(98 * s)))

    pct_text = f"{int(round(ratio * 100))}%"
    pct_img = small_font.render(pct_text, True, "#f2cc77")
    screen.blit(pct_img, pct_img.get_rect(topright=(card.right - pad, card.y + round(98 * s))))

    bar_h = max(10, round(16 * s))
    bar_radius = max(5, bar_h // 2)
    bar = pygame.Rect(card.x + pad, card.y + round(132 * s), card.w - pad * 2, bar_h)
    pygame.draw.rect(screen, "#132925", bar, border_radius=bar_radius)
    fill_w = round(bar.w * ratio)
    if fill_w > 0:
        pygame.draw.rect(screen, "#f2cc77", pygame.Rect(bar.x, bar.y, max(bar_radius + 2, fill_w), bar.h), border_radius=bar_radius)
    pygame.draw.rect(screen, "#5f8572", bar, 1, border_radius=bar_radius)

    if detail:
        detail_img = small_font.render(detail, True, "#a9c5b4")
        screen.blit(detail_img, (card.x + pad, bar.bottom + round(16 * s)))
    hint_img = small_font.render("首次載入校園與館舍地圖需要數秒，請稍候", True, "#7ea08d")
    screen.blit(hint_img, (card.x + pad, card.bottom - round(34 * s)))


def main():
    parser = argparse.ArgumentParser(description="清大冒險島：校園探索")
    parser.add_argument("--smoke-test", action="store_true", help="離屏繪製一幀後結束，不開啟視窗")
    parser.add_argument("--screenshot", type=Path, help="儲存 PNG 預覽")
    parser.add_argument("--overview", action="store_true", help="從目前場景全圖開始")
    parser.add_argument("--quest", type=int, choices=(1, 2, 3, 4, 5, 6, 7), default=1,
                        help="開發預覽導航：1 首堂中文課、2 ATM、3 筆記本、4 英文免修、5 中文課加簽、6 補發學生證、7 宿舍報修")
    parser.add_argument("--scene", choices=("campus", "foodcourt", *INDOOR_SCENES), default=None)
    parser.add_argument("--at", nargs=2, type=float, metavar=("X", "Y"))
    parser.add_argument("--preview", choices=("parcel", "documents", "accepted", "shopping", "after-class", "mail-pending",
                                             "mail-replied", "application-pending", "enrollment-approved", "enrolled",
                                             "card-lost", "card-reported", "card-paid", "card-ready", "card-replaced",
                                             "repair-fault", "repair-filed", "ending"),
                        help="開發用進度預覽；省略時從新遊戲開始")
    overlays = parser.add_mutually_exclusive_group()
    overlays.add_argument("--phone", choices=("home", "tasks", "chat", "browser", "profile", "form", "notifications", "email", "enrollment", "compose", "mail_inbox", "card_system", "card_report", "wait", "repair_home", "repair_form", "repair_track", "repair_record", "guide"))
    overlays.add_argument("--inventory", action="store_true")
    loss_options = parser.add_mutually_exclusive_group()
    loss_options.add_argument("--card-loss-in", type=int, metavar="MINUTES", help="開發用：指定幾分鐘遊戲時間後遺失")
    loss_options.add_argument("--no-card-loss", action="store_true", help="開發用：停用隨機遺失")
    parser.add_argument("--save-file", type=Path, default=None, help="指定存檔檔案路徑")
    parser.add_argument("--new-game", action="store_true", help="忽略既有紀錄，從新遊戲開始")
    args = parser.parse_args()
    if args.card_loss_in is not None and args.card_loss_in < 0:
        parser.error("遺失時間必須為非負整數。")
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    elif os.environ.get("SDL_VIDEODRIVER") != "dummy":
        enable_windows_dpi_awareness()
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        os.environ.setdefault("SDL_IME_SHOW_UI", "1")
    pygame.init()
    try:
        ui_scale = load_ui_scale()
        text_scale = load_text_scale()
        player_scale = load_player_scale()
        occluder_opacity = load_occluder_opacity()
        load_indoor_scale()
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(f"無法載入遊戲設定：{error}") from error
    display_flags = pygame.RESIZABLE
    window_size = initial_window_size(ui_scale=ui_scale)
    min_window_size = (min(MIN_WINDOW_SIZE[0], window_size[0]), min(MIN_WINDOW_SIZE[1], window_size[1]))
    screen = pygame.display.set_mode(window_size, display_flags)
    pygame.key.stop_text_input()
    pygame.display.set_caption("清大冒險島 · 校園生活")
    font_name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
    font = pygame.font.Font(font_name, max(12, round(22 * ui_scale * text_scale)))
    small_font = pygame.font.Font(font_name, max(10, round(16 * ui_scale * text_scale)))
    indoor_total = len(INDOOR_SCENES)
    total_steps = max(1, 5 + indoor_total * 2)
    load_step = 0

    def report_loading(stage, detail=""):
        nonlocal load_step
        draw_loading_screen(screen, font, small_font, stage, load_step / total_steps, detail=detail, step_index=load_step, ui_scale=ui_scale)
        pygame.display.flip()
        pygame.event.pump()
        load_step += 1

    report_loading("正在載入校園地圖", "讀取清大校園地形與館舍資料")
    try:
        camera = Camera()
        campus = CampusMap()
        start = campus.landmarks["新齋"].entrance
        report_loading("正在載入室內場景", f"風雲樓美食街（0 / {indoor_total}）")
        interior = InteriorMap()
        interiors = {}
        for idx, name in enumerate(INDOOR_SCENES, 1):
            report_loading("正在載入室內場景", f"載入館舍室內圖（{idx} / {indoor_total}）")
            interiors[name] = InteriorMap(indoor_map_path(name))
        player = Player(start, radius=math.ceil(Player.RADIUS/camera.follow_zoom), speed=load_move_speed())
        scenes = SceneManager(campus, interior, player, camera, interiors)
        if ROOM_SCENE in scenes.maps:
            scenes.set_home(ROOM_SCENE, desk_position(scenes))
        scenes.reset()
        report_loading("正在初始化場景畫面", "建立校園繪圖引擎")
        renderer = CampusRenderer(campus)
        renderer.player_scale = player_scale
        renderer.occluder_opacity = occluder_opacity
        indoor_items = list({"foodcourt-1f": interior, **interiors}.items())
        indoor_renderers = {}
        for idx, (name, floor) in enumerate(indoor_items, 1):
            report_loading("正在建立室內圖層", f"準備館舍畫面（{idx} / {len(indoor_items)}）")
            indoor_renderer = IndoorRenderer(floor)
            indoor_renderer.text_scale = text_scale
            indoor_renderer.player_scale = player_scale
            indoor_renderer.world_scale = scenes.visual_scales.get(name, 1.0)
            indoor_renderers[name] = indoor_renderer
        if ROOM_SCENE in indoor_renderers:
            # The source labels number drawing groups, while the user identifies
            # the lower-left desk as bed 2. Show its gameplay marker without
            # guessing roommates' bed numbers or editing the shared SVG.
            indoor_renderers[ROOM_SCENE].hidden_labels = {
                label["text"] for label in interiors[ROOM_SCENE].labels
                if label["text"].startswith("床位") and label["text"][2:].isdigit()}
        report_loading("正在建立校園簡圖", "繪製道路、館舍與導航路線底圖")
        schematic_map = CampusSchematicMap(campus, scenes, ui_scale=ui_scale, text_scale=text_scale)
        if camera.follow_zoom < .8:
            renderer.prepare_overview(terrain_only=False)
        draw_loading_screen(screen, font, small_font, "載入完成，即將進入校園", 1.0, detail="準備完成", step_index=load_step, ui_scale=ui_scale)
        pygame.display.flip()
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(f"無法載入遊戲地圖：{error}") from error
    if args.scene is not None:
        scenes.enter_scene("foodcourt-1f" if args.scene == "foodcourt" else args.scene)
    if args.at:
        if not all(math.isfinite(value) for value in args.at):
            pygame.quit()
            raise SystemExit("預覽座標必須是有限數字。")
        player.position.update(args.at)
    if args.overview:
        scenes.camera.toggle_instant()

    user_settings = load_user_settings()
    progress = Progress(FirstQuest(), ATMQuest(), NotebookQuest())

    def persist_user_settings(settings_obj):
        try:
            save_user_settings(settings_obj)
        except OSError:
            pass

    ui = HUD(progress)
    ui.set_ui_scale(ui_scale)
    ui.set_text_scale(text_scale)
    ui.configure_settings(
        user_settings,
        on_volume_change=set_music_volume_percent,
        on_save_settings=persist_user_settings,
    )
    player_art = PlayerArt()
    dev_flags = bool(args.smoke_test or args.preview or args.at or args.scene is not None
                     or args.quest != 1 or args.phone or args.inventory
                     or args.card_loss_in is not None or args.no_card_loss)
    save_path = args.save_file if args.save_file is not None else SAVE_PATH
    save_enabled = args.save_file is not None or not dev_flags
    loaded_save = False
    offline_remainder = 0.0
    if save_enabled and not args.new_game:
        loaded_save, offline_remainder, pre_offline_notes = load_game(
            save_path, scenes, progress, ui.phone, player_art)
        if loaded_save:
            ui._notification_count = pre_offline_notes
    if not loaded_save:
        if args.preview:
            preview_progress(progress, args.preview)
        # Explicit scene/quest/overlay previews remain deterministic unless loss is requested.
        preview_mode = bool(args.preview or args.at or args.scene is not None or args.quest != 1 or args.phone or args.inventory)
        def schedule_loss():
            if not args.no_card_loss and (args.card_loss_in is not None or not preview_mode):
                progress.schedule_card_loss(args.card_loss_in)
                progress.card.tick(progress)
        schedule_loss()
        task_id = ("campus", "atm", "notebook", "english", "enrollment", "card", "repair")[args.quest-1]
        if task_id == "card" and not progress.card.lost:
            progress.card.lose(progress)
        if task_id == "repair" and not progress.repair.broken:
            progress.repair.transition(progress, ROOM_SCENE, "li-dorm-1f")
            progress.repair.transition(progress, "li-dorm-1f", ROOM_SCENE)
        progress.activate(task_id)
        progress.track(task_id)
    if args.phone:
        ui.phone.opened = True
        if args.phone != "home":
            ui.phone.go(args.phone)
    ui.bag_open = args.inventory
    if not loaded_save and not dev_flags and not progress.guide_seen and not progress.finished and not ui.modal:
        ui.open_guide()
    world = WorldActions(
        scenes, progress, ui.present,
        on_alarm=ui.trigger_alarm,
        on_sit=lambda: setattr(player_art, "facing", "right"),
    )
    ui.on_use_item = world.use_item
    class_npcs = classroom_npcs(scenes) if CLASS_SCENE in indoor_renderers else []
    if not ui.modal and not progress.finished:
        world.on_scene_entered()
    viewport = screen.get_rect()
    running = True
    clock = pygame.time.Clock()
    autosave_timer = 0.0
    last_saved_minutes = progress.minutes

    def persist_progress():
        if not save_enabled:
            return
        try:
            save_game(save_path, scenes, progress, ui.phone, player_art,
                      remainder_seconds=offline_remainder)
        except OSError:
            pass

    music_available = not args.smoke_test and start_background_music(user_settings.bgm_volume_percent)
    text_input_enabled = False

    def sync_text_input_mode():
        nonlocal text_input_enabled
        if ui.text_input_active != text_input_enabled:
            text_input_enabled = ui.text_input_active
            if text_input_enabled:
                reset_ime_rect_cache()
                pygame.key.start_text_input()
                pygame.key.set_repeat(350, 35)
            else:
                pygame.key.stop_text_input()
                pygame.key.set_repeat(0)

    while running:
        dt = clock.tick(60)/1000
        autosave_timer += dt
        scenes.begin_frame()
        ui.begin_frame(dt)
        sync_text_input_mode()
        old_scene = scenes.scene
        sidestep_requests = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif (resized := _resize_event_size(event)) is not None:
                if resized[0] > 0 and resized[1] > 0:
                    target_size = (max(min_window_size[0], resized[0]), max(min_window_size[1], resized[1]))
                    current = pygame.display.get_surface()
                    if current is not None and current.get_size() == target_size:
                        screen = current
                    else:
                        screen = pygame.display.set_mode(target_size, display_flags)
                    viewport = screen.get_rect()
            elif event.type == pygame.WINDOWFOCUSGAINED:
                if ui.text_input_active:
                    reset_ime_rect_cache()
                    pygame.key.start_text_input()
                else:
                    pygame.key.stop_text_input()
            elif event.type == pygame.WINDOWFOCUSLOST:
                scenes.focus_lost()
                ui.focus_lost()
            elif event.type == pygame.TEXTINPUT:
                ui.handle_text_input(event.text)
            elif event.type == pygame.TEXTEDITING:
                comp_text = event.text
                comp_start = getattr(event, "start", 0)
                comp_length = getattr(event, "length", 0)
                if comp_text:
                    imm_text, imm_cursor = read_windows_ime_composition()
                    if imm_text and len(imm_text) >= len(comp_text):
                        comp_text = imm_text
                        if imm_cursor is not None:
                            comp_start = imm_cursor
                ui.handle_text_editing(comp_text, comp_start, comp_length)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if not scenes.floor_menu_open:
                    ui.handle_mouse_down(event.pos, event.button, pygame.key.get_mods())
            elif event.type == pygame.MOUSEMOTION:
                if not scenes.floor_menu_open:
                    ui.handle_mouse_motion(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP:
                ui.handle_mouse_up(event.button)
            elif event.type == pygame.MOUSEWHEEL and not scenes.floor_menu_open and (
                ui.composer.opened
                or (ui.phone.opened and not ui.settings_modal.opened)
                or (ui.bag_open and not ui.settings_modal.opened and ui.dialog is None and not ui.guide_open)
            ):
                delta = -event.x if (event.y == 0 and getattr(event, "x", 0) and ui.bag_open) else event.y
                ui.phone_wheel(delta)
            elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                scenes.release_space()
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if ui.text_input_active:
                    ui.key(key, getattr(event, "mod", 0))
                    continue
                if key == pygame.K_F8:
                    if music_available and not getattr(event, "repeat", False):
                        toggle_music_mute()
                    continue
                if progress.finished:
                    continue
                if getattr(event, "repeat", False) and (
                    key not in (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d,
                                pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                                pygame.K_PAGEUP, pygame.K_PAGEDOWN)
                    or (ui.phone.opened and not ui.settings_modal.opened and key in (pygame.K_a, pygame.K_LEFT))
                ):
                    continue
                if key == pygame.K_SPACE:
                    if ui.settings_modal.opened or ui.composer.opened or ui.dialog or ui.profile_open or ui.guide_open or ui.phone.opened:
                        scenes.press_space(item_action=ui.activate)
                    elif ui.bag_open:
                        scenes.press_space(item_action=lambda: world.use_item(progress.inventory.selected))
                    else:
                        fresh_space = not scenes._space_down
                        handled = scenes.press_space(world.interact, before_travel=world.before_travel)
                        if fresh_space and not handled and not scenes.floor_menu_open and not scenes.transitioned:
                            sidestep_requests += 1
                elif scenes.floor_menu_open:
                    if key in (pygame.K_w, pygame.K_UP):
                        scenes.move_floor_selection(-1)
                    elif key in (pygame.K_s, pygame.K_DOWN):
                        scenes.move_floor_selection(1)
                    elif key == pygame.K_ESCAPE:
                        scenes.cancel_floor_selection()
                elif ui.key(key, getattr(event, "mod", 0)):
                    continue
                elif key == pygame.K_m:
                    scenes.camera.toggle_instant()
                elif key == pygame.K_ESCAPE and scenes.camera.overview:
                    scenes.camera.toggle_instant()
        sync_text_input_mode()
        if ui.text_input_active:
            imm_text, imm_cursor = read_windows_ime_composition()
            if imm_text:
                ui.sync_ime_composition(imm_text, imm_cursor if imm_cursor is not None else len(imm_text))
        if scenes.scene != old_scene:
            player_art.cancel_sidestep(clear_afterimages=True)
            world.on_scene_changed(old_scene)
            progress.advance(15)
            if not ui.modal:
                world.on_scene_entered()
        keys = pygame.key.get_pressed()
        before = player.position.copy()
        scene_before_move = scenes.scene
        direction = (0, 0)
        can_control = (
            pygame.key.get_focused()
            and not scenes.transitioned
            and not scenes.floor_menu_open
            and not ui.modal
            and not ui.changed
            and not progress.finished
        )
        if can_control:
            direction = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                         int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]))
            if sidestep_requests:
                for _ in range(sidestep_requests):
                    step_dir, stationary = player.start_sidestep(direction)
                    player_art.trigger_sidestep(
                        step_dir,
                        stationary=stationary,
                        position=player.position,
                        duration=player.SIDESTEP_DURATION,
                    )
                    if not args.smoke_test:
                        play_sidestep_sfx()
            if player.sidestepping:
                player.update_sidestep(dt, scenes.active_map, speed_scale=scenes.active_visual_scale)
            else:
                player.move(direction, dt, scenes.active_map, speed_scale=scenes.active_visual_scale)
            check_stairs = getattr(scenes, "check_stair_transition", None)
            if check_stairs is not None and check_stairs(before):
                player_art.cancel_sidestep(clear_afterimages=True)
                world.on_scene_changed(scene_before_move)
                progress.advance(15)
                if not ui.modal:
                    world.on_scene_entered()
        else:
            player.cancel_sidestep()
            player_art.cancel_sidestep(clear_afterimages=True)
        moved = scenes.scene != scene_before_move or player.position.distance_squared_to(before) > 1e-8
        player_art.update(direction, dt, moving=moved, position=player.position)
        progress.check_completion()
        if save_enabled and (scenes.scene != old_scene or ui.changed
                             or progress.minutes != last_saved_minutes or autosave_timer >= 5.0):
            persist_progress()
            last_saved_minutes = progress.minutes
            autosave_timer = 0.0
        if CLASS_SCENE in indoor_renderers:
            indoor_renderers[CLASS_SCENE].npcs = [] if progress.first.completed else class_npcs
        if not ui.dialog or scenes.scene != CLASS_SCENE or progress.first.completed:
            world.seated_in_class = False
        target = world.navigation()
        renderer.navigation_route = world.navigator.road_route if target is not None and not scenes.indoors else None
        viewport = screen.get_rect()
        screen.fill("#172b28")
        camera = scenes.camera
        camera.update(dt)
        campus_schematic = not scenes.indoors and camera.overview
        if campus_schematic:
            schematic_map.draw(
                screen,
                viewport,
                player.position,
                route=world.navigator.road_route,
                target=target,
                pulse_time=ui._pulse_time,
            )
            if ui.modal or scenes.floor_menu_open:
                prompt = (world.prompt or scenes.prompt) if world.travel_gate() else (scenes.prompt or world.prompt)
                ui.navigation_position = world.navigator.arrow_position
                ui.draw(screen, scenes.scene_title, target, player.position, prompt, scenes.floor_menu_open)
                if scenes.floor_menu_open:
                    ui.draw_floor_menu(screen, scenes)
        else:
            active_renderer = indoor_renderers[scenes.scene] if scenes.indoors else renderer
            render_pos = world.seat_chair if (world.seated_in_class and world.seat_chair is not None) else player.position
            render_sprite = player_art.render(seated=world.seated_in_class)
            active_renderer.afterimages = None if world.seated_in_class else player_art.render_afterimages()
            zoom, origin = active_renderer.draw(screen, camera, render_pos, viewport, render_sprite)
            active_seat = world.seat if (scenes.scene == CLASS_SCENE and not progress.first.completed) else None
            active_seats = world.seats if (scenes.scene == CLASS_SCENE and not progress.first.completed) else None
            stair_dim = (active_renderer.stair_dim_state(render_pos, camera)
                         if scenes.indoors and hasattr(active_renderer, "stair_dim_state") else None)
            draw_markers(screen, scenes, player_art, renderer, viewport, zoom, origin, target, small_font, world.desk, active_seat, stair_dim=stair_dim, ui_scale=ui_scale, player_scale=player_scale, seats=active_seats)
            prompt = (world.prompt or scenes.prompt) if world.travel_gate() else (scenes.prompt or world.prompt)
            ui.navigation_position = world.navigator.arrow_position
            ui.draw(screen, scenes.scene_title, target, player.position, prompt, scenes.floor_menu_open)
            if scenes.floor_menu_open:
                ui.draw_floor_menu(screen, scenes)
        pygame.display.flip()
        if args.smoke_test:
            running = False
    persist_progress()
    if args.screenshot:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(screen, str(args.screenshot))
    pygame.quit()


if __name__ == "__main__":
    main()
