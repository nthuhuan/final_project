"""Campus exploration with concurrent tasks, phone apps and item handovers."""
import argparse
import math
import os
from pathlib import Path
import sys

import pygame

from .audio import start_background_music, toggle_music_mute
from .map_assets import indoor_map_path
from .map_manager import CampusMap
from .player import Player
from .quest import FirstQuest, ATMQuest, NotebookQuest
from .camera import Camera
from .campus_renderer import CampusRenderer
from .interior import InteriorMap, IndoorRenderer
from .player_art import PlayerArt
from .scenes import INDOOR_SCENES, SceneManager
from .settings import load_move_speed
from .marker_labels import place_marker_label
from .progress import Progress
from .interactions import WorldActions
from .hud import HUD
from .course import CLASS_SCENE, LECTURE, COURSE_ID, GOOD_MAIL, MailDraft, classroom_npcs
from .dorm import ROOM_SCENE, desk_position, RepairDraft, RESIDENCE, DESCRIPTION, CAPTCHA
from .savegame import SAVE_PATH, load_game, save_game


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


def draw_markers(screen, scenes, player_art, renderer, viewport, zoom, origin, target, font, desk=None, seat=None):
    def project(point):
        return pygame.Vector2(point)*zoom+origin

    nearby = scenes.nearby_checkpoint()
    service = scenes.nearby_service_point()
    markers = []
    if (scenes.scene == ROOM_SCENE and desk is not None and
            (target is None or target[0] != ROOM_SCENE or desk.distance_to(target[1]) > 12)):
        markers.append(("我的書桌 · 左下角 2 床", desk, "#ffe59a"))
    if (scenes.scene == CLASS_SCENE and seat is not None and
            (target is None or target[0] != CLASS_SCENE or seat.distance_to(target[1]) > 12)):
        markers.append(("空座位 · 坐下聽課", seat, "#ffe59a"))
    if target is not None and target[0] == scenes.scene:
        markers.append((target[2], target[1], "#ffe59a"))
    for name, point in scenes.action_points.get(scenes.scene, {}).items():
        if target is None or pygame.Vector2(point.center).distance_to(target[1]) > 12:
            markers.append((name, point.center, "#c9f5bf" if point is service else "#73cbb2"))
    for point in scenes.checkpoints:
        if target is None or pygame.Vector2(point.center).distance_to(target[1]) > 12:
            markers.append((point.name if scenes.indoors or zoom >= 2 else None, point.center,
                            "#c9f5bf" if point is nearby else "#73cbb2"))
    screen.set_clip(viewport)
    occupied = []
    if scenes.indoors and scenes.camera.blend > 0:
        for _, point, _ in markers:
            p = project(point)
            if viewport.collidepoint(p):
                occupied.append(pygame.Rect(round(p.x)-12, round(p.y)-12, 24, 24))
        image = player_art.render()
        factor = max(zoom/2, 12/image.get_height())
        box = pygame.Rect(0, 0, max(1, round(image.get_width()*factor)), max(1, round(image.get_height()*factor)))
        box.midbottom = tuple(map(round, project(scenes.player.position)))
        occupied.append(box)
    draws = []
    for name, point, color in markers:
        p = project(point)
        if not viewport.inflate(400, 80).collidepoint(p):
            continue
        pygame.draw.circle(screen, color, p, 12 if name else 6, 3)
        if name is None:
            continue
        label = font.render(name, True, "#ffffff")
        actor = project(scenes.player.position)
        offset = max(17, player_art.render().get_height()*zoom/2+12) if p.distance_to(actor) < 100 else 17
        box = label.get_rect(midbottom=(p.x, p.y-offset)).inflate(12, 6)
        if scenes.indoors and scenes.camera.blend > 0 and viewport.collidepoint(p):
            preferred = box.copy()
            box = place_marker_label(box, viewport, occupied)
            occupied.append(box)
            if box != preferred:
                endpoint = (max(box.left+4, min(p.x, box.right-4)), max(box.top+4, min(p.y, box.bottom-4)))
                pygame.draw.line(screen, color, p, endpoint, 1)
        draws.append((label, box))
    for label, box in draws:
        pygame.draw.rect(screen, "#243c36", box, border_radius=5)
        screen.blit(label, label.get_rect(center=box.center))
    if not scenes.indoors:
        if zoom < 2:
            for title, points in scenes.campus_groups:
                if points:
                    center = sum((point.center for point in points), pygame.Vector2())/len(points)
                    label = font.render(f"{title} · {len(points)}處出入口", True, "#ffffff")
                    box = label.get_rect(midbottom=project(center)+(0, -18)).inflate(12, 6)
                    pygame.draw.rect(screen, "#243c36", box, border_radius=5)
                    screen.blit(label, label.get_rect(center=box.center))
    screen.set_clip(None)


DEFAULT_WINDOW_SIZE = (1200, 820)
MIN_WINDOW_SIZE = (640, 480)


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


def initial_window_size(preferred=DEFAULT_WINDOW_SIZE, *, work_area=None, desktop_size=None):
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
    overlays.add_argument("--phone", choices=("home", "tasks", "chat", "browser", "form", "notifications", "email", "enrollment", "compose", "mail_inbox", "card_system", "card_report", "wait", "repair_home", "repair_form", "repair_track", "repair_record", "guide"))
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
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
    pygame.init()
    display_flags = pygame.RESIZABLE
    window_size = initial_window_size()
    min_window_size = (min(MIN_WINDOW_SIZE[0], window_size[0]), min(MIN_WINDOW_SIZE[1], window_size[1]))
    screen = pygame.display.set_mode(window_size, display_flags)
    pygame.key.stop_text_input()
    pygame.display.set_caption("清大冒險島 · 校園生活")
    font_name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
    font = pygame.font.Font(font_name, 22)
    small_font = pygame.font.Font(font_name, 16)
    screen.fill("#172b28")
    screen.blit(font.render("正在準備校園與室內場景…", True, "#edf2e8"), (40, 40))
    pygame.display.flip()
    try:
        camera = Camera()
        campus = CampusMap()
        start = campus.landmarks["新齋"].entrance
        interior = InteriorMap()
        interiors = {name: InteriorMap(indoor_map_path(name)) for name in INDOOR_SCENES}
        player = Player(start, radius=math.ceil(Player.RADIUS/camera.follow_zoom), speed=load_move_speed())
        scenes = SceneManager(campus, interior, player, camera, interiors)
        if ROOM_SCENE in scenes.maps:
            scenes.set_home(ROOM_SCENE, desk_position(scenes))
        scenes.reset()
        renderer = CampusRenderer(campus)
        indoor_renderers = {name: IndoorRenderer(floor) for name, floor in {"foodcourt-1f": interior, **interiors}.items()}
        if ROOM_SCENE in indoor_renderers:
            # The source labels number drawing groups, while the user identifies
            # the lower-left desk as bed 2. Show its gameplay marker without
            # guessing roommates' bed numbers or editing the shared SVG.
            indoor_renderers[ROOM_SCENE].hidden_labels = {
                label["text"] for label in interiors[ROOM_SCENE].labels
                if label["text"].startswith("床位") and label["text"][2:].isdigit()}
        screen.blit(font.render("正在建立校園全圖…", True, "#edf2e8"), (40, 80))
        pygame.display.flip()
        renderer.prepare_overview()
        if camera.follow_zoom < .8:
            renderer.prepare_overview(terrain_only=False)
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
        scenes.camera.toggle()
        scenes.camera.update(2)

    progress = Progress(FirstQuest(), ATMQuest(), NotebookQuest())
    ui = HUD(progress)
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

    music_available = not args.smoke_test and start_background_music()
    while running:
        dt = clock.tick(60)/1000
        autosave_timer += dt
        scenes.begin_frame()
        ui.begin_frame(dt)
        old_scene = scenes.scene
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
                pygame.key.stop_text_input()
            elif event.type == pygame.WINDOWFOCUSLOST:
                scenes.focus_lost()
                ui.focus_lost()
            elif event.type == pygame.MOUSEWHEEL and ui.phone.opened:
                ui.phone_wheel(event.y)
            elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                scenes.release_space()
            elif event.type == pygame.KEYDOWN:
                key = event.key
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
                    or (ui.phone.opened and key in (pygame.K_a, pygame.K_LEFT))
                ):
                    continue
                if key == pygame.K_SPACE:
                    if ui.dialog or ui.guide_open or ui.phone.opened:
                        scenes.press_space(item_action=ui.activate)
                    elif ui.bag_open:
                        scenes.press_space(item_action=lambda: world.use_item(progress.inventory.selected))
                    else:
                        scenes.press_space(world.interact, before_travel=world.before_travel)
                elif scenes.floor_menu_open:
                    if key in (pygame.K_w, pygame.K_UP):
                        scenes.move_floor_selection(-1)
                    elif key in (pygame.K_s, pygame.K_DOWN):
                        scenes.move_floor_selection(1)
                    elif key == pygame.K_ESCAPE:
                        scenes.cancel_floor_selection()
                elif ui.key(key):
                    continue
                elif key == pygame.K_m:
                    scenes.camera.toggle()
        if scenes.scene != old_scene:
            world.on_scene_changed(old_scene)
            progress.advance(15)
            if not ui.modal:
                world.on_scene_entered()
        keys = pygame.key.get_pressed()
        before = player.position.copy()
        direction = (0, 0)
        sprint = keys[pygame.K_SPACE] and not ui.modal
        if pygame.key.get_focused() and not scenes.transitioned and not scenes.floor_menu_open and not ui.modal and not ui.changed and not progress.finished:
            direction = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                         int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]))
            player.move(direction, dt, scenes.active_map, sprint)
        player_art.update(direction, dt, moving=player.position.distance_squared_to(before) > 1e-8, sprint=sprint)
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
        active_renderer = indoor_renderers[scenes.scene] if scenes.indoors else renderer
        render_pos = world.seat_chair if (world.seated_in_class and world.seat_chair is not None) else player.position
        render_sprite = player_art.render(seated=world.seated_in_class)
        zoom, origin = active_renderer.draw(screen, camera, render_pos, viewport, render_sprite)
        active_seat = world.seat if (scenes.scene == CLASS_SCENE and not progress.first.completed) else None
        draw_markers(screen, scenes, player_art, renderer, viewport, zoom, origin, target, small_font, world.desk, active_seat)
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
