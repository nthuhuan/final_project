"""Campus exploration with concurrent tasks, phone apps and item handovers."""
from .strings import tr
import argparse
import math
import os
from pathlib import Path
import sys

import pygame

from .achievements import HAWAII_JET, OLOO_SCOOTER
from .ui_common import cjk_font_path
from .audio import (
    DEFAULT_AUDIO_VOLUMES, play_sfx, play_sidestep_sfx, set_music_volume_percent,
    start_background_music, toggle_music_mute,
)
from .map_assets import indoor_map_path
from .map_manager import CampusMap
from .player import Player
from .quest import FirstQuest, ATMQuest, NotebookQuest
from .camera import Camera
from .photos import Photographer
from .places import PlaceWatcher
from .pothole import PotholeSpill
from .campus_dog import CampusDogs
from .campus_weather import CampusPlane, WindGust
from .slope import SlopeSlide
from .traffic_light import TrafficLight
from .campus_renderer import CampusRenderer
from .cutscene import ending, opening
from .interior import InteriorMap, IndoorRenderer
from .player_art import PlayerArt
from .oloo import Oloo
from .oloo_art import riding_sprite
from .scenes import INDOOR_SCENES, SceneManager
from .schematic_map import CampusSchematicMap
from .settings import (
    load_audio_volumes,
    load_dialogue_chars_per_second,
    load_indoor_scale,
    load_move_speed,
    load_oloo_motion,
    load_oloo_off_road_decel_seconds,
    load_occluder_opacity,
    load_plane_route,
    load_plane_scale,
    load_plane_speed,
    load_player_scale,
    load_real_seconds_per_game_minute,
    load_red_light_seconds,
    load_sidestep_start_ms,
    load_sprint_multiplier,
    load_text_scale,
    load_ui_scale,
    load_wind_strength,
)
from .markers import draw_markers
from .progress import Progress
from .interactions import WorldActions
from .hud import HUD
from .course import CLASS_SCENE, LECTURE, COURSE_ID, GOOD_MAIL, MailDraft, classroom_npcs
from .dorm import ROOM_SCENE, desk_position, RepairDraft, RESIDENCE, DESCRIPTION, CAPTCHA
from .savegame import SAVE_PATH, load_game, save_game
from .text_input import read_windows_ime_composition, reset_ime_rect_cache
from .user_settings import UserSettings, load_user_settings, save_user_settings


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
            mission.apply(progress, COURSE_ID, tr('game.preview_progress_01'))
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

    tag = small_font.render(tr('game.tag_01'), True, "#f2cc77")
    screen.blit(tag, (card.x + pad, card.y + round(24 * s)))
    title = font.render(tr('game.title_01'), True, "#f3f1e6")
    screen.blit(title, (card.x + pad, card.y + round(50 * s)))

    dots = "。" * ((step_index % 3) + 1) if stage.endswith("中") else "." * ((step_index % 3) + 1)
    stage_label = tr('game.format_01', value=(stage.rstrip('….')), dots=(dots))
    stage_img = small_font.render(stage_label, True, "#edf2e8")
    screen.blit(stage_img, (card.x + pad, card.y + round(98 * s)))

    pct_text = tr('game.format_02', value=(int(round(ratio * 100))))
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
    hint_img = small_font.render(tr('game.hint_img_01'), True, "#7ea08d")
    screen.blit(hint_img, (card.x + pad, card.bottom - round(34 * s)))


def main(argv=None):
    """Run the game; the ending screen can ask for a fresh game, which reloads everything."""
    argv = sys.argv[1:] if argv is None else list(argv)
    while _run(argv) == "new-game":
        if "--new-game" not in argv:
            argv = [*argv, "--new-game"]


def _run(argv):
    parser = argparse.ArgumentParser(description=tr('game.parser_01'))
    parser.add_argument("--smoke-test", action="store_true", help=tr('game.run_01'))
    parser.add_argument("--screenshot", type=Path, help=tr('game.run_02'))
    parser.add_argument("--overview", action="store_true", help=tr('game.run_03'))
    parser.add_argument("--quest", type=int, choices=(1, 2, 3, 4, 5, 6, 7), default=1,
                        help=tr('game.run_04'))
    parser.add_argument("--scene", choices=("campus", "foodcourt", *INDOOR_SCENES), default=None)
    parser.add_argument("--at", nargs=2, type=float, metavar=("X", "Y"))
    parser.add_argument("--preview", choices=("parcel", "documents", "accepted", "shopping", "after-class", "mail-pending",
                                             "mail-replied", "application-pending", "enrollment-approved", "enrolled",
                                             "card-lost", "card-reported", "card-paid", "card-ready", "card-replaced",
                                             "repair-fault", "repair-filed", "ending"),
                        help=tr('game.run_05'))
    overlays = parser.add_mutually_exclusive_group()
    overlays.add_argument("--phone", choices=("home", "tasks", "achievements", "chat", "browser", "profile", "form", "notifications", "email", "enrollment", "compose", "mail_inbox", "card_system", "card_report", "wait", "repair_home", "repair_form", "repair_track", "repair_record", "guide"))
    overlays.add_argument("--inventory", action="store_true")
    loss_options = parser.add_mutually_exclusive_group()
    loss_options.add_argument("--card-loss-in", type=int, metavar="MINUTES", help=tr('game.run_06'))
    loss_options.add_argument("--no-card-loss", action="store_true", help=tr('game.run_07'))
    parser.add_argument("--cutscene", choices=("opening", "ending"), help=tr('game.run_27'))
    parser.add_argument("--cutscene-at", type=float, default=0.0, metavar="SECONDS", help=tr('game.run_28'))
    parser.add_argument("--save-file", type=Path, default=None, help=tr('game.run_08'))
    parser.add_argument("--new-game", action="store_true", help=tr('game.run_09'))
    args = parser.parse_args(argv)
    if args.card_loss_in is not None and args.card_loss_in < 0:
        parser.error(tr('game.run_10'))
    if args.cutscene == "ending" and args.preview is None:
        args.preview = "ending"
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    elif os.environ.get("SDL_VIDEODRIVER") != "dummy":
        enable_windows_dpi_awareness()
        os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        os.environ.setdefault("SDL_IME_SHOW_UI", "1")
    # Request ~5.8 ms mixer blocks at 44.1 kHz before SDL opens the device.
    pygame.mixer.pre_init(buffer=256)
    pygame.init()
    try:
        ui_scale = load_ui_scale()
        text_scale = load_text_scale()
        player_scale = load_player_scale()
        seconds_per_minute = load_real_seconds_per_game_minute()
        dialogue_speed = load_dialogue_chars_per_second()
        oloo_motion = load_oloo_motion()
        oloo_decel_seconds = load_oloo_off_road_decel_seconds()
        wind_strength = load_wind_strength()
        red_light_seconds = load_red_light_seconds()
        plane_speed = load_plane_speed()
        plane_scale = load_plane_scale()
        plane_start, plane_end = load_plane_route()
        audio_volumes = load_audio_volumes(DEFAULT_AUDIO_VOLUMES)
        sidestep_start_ms = load_sidestep_start_ms()
        sprint_multiplier = load_sprint_multiplier()
        occluder_opacity = load_occluder_opacity()
        load_indoor_scale()
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(tr('game.run_11', error=(error))) from error
    display_flags = pygame.RESIZABLE
    window_size = initial_window_size(ui_scale=ui_scale)
    min_window_size = (min(MIN_WINDOW_SIZE[0], window_size[0]), min(MIN_WINDOW_SIZE[1], window_size[1]))
    screen = pygame.display.set_mode(window_size, display_flags)
    pygame.key.stop_text_input()
    pygame.display.set_caption(tr('game.title_01'))
    font_name = cjk_font_path()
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

    report_loading(tr('game.run_12'), tr('game.run_13'))
    try:
        camera = Camera()
        campus = CampusMap()
        start = campus.landmarks["新齋"].entrance
        report_loading(tr('game.run_14'), tr('game.run_15', indoor_total=(indoor_total)))
        interior = InteriorMap()
        interiors = {}
        for idx, name in enumerate(INDOOR_SCENES, 1):
            report_loading(tr('game.run_14'), tr('game.run_16', idx=(idx), indoor_total=(indoor_total)))
            interiors[name] = InteriorMap(indoor_map_path(name))
        player = Player(start, radius=math.ceil(Player.RADIUS/camera.follow_zoom), speed=load_move_speed(),
                        sprint_multiplier=sprint_multiplier)
        scenes = SceneManager(campus, interior, player, camera, interiors)
        if ROOM_SCENE in scenes.maps:
            scenes.set_home(ROOM_SCENE, desk_position(scenes))
        scenes.reset()
        report_loading(tr('game.run_17'), tr('game.run_18'))
        renderer = CampusRenderer(campus)
        oloo = scenes.oloo = renderer.oloo = Oloo(
            campus, motion=oloo_motion, off_road_decel_seconds=oloo_decel_seconds)
        renderer.player_scale = player_scale
        renderer.occluder_opacity = occluder_opacity
        indoor_items = list({"foodcourt-1f": interior, **interiors}.items())
        indoor_renderers = {}
        for idx, (name, floor) in enumerate(indoor_items, 1):
            report_loading(tr('game.run_19'), tr('game.run_20', idx=(idx), value=(len(indoor_items))))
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
        report_loading(tr('game.run_21'), tr('game.run_22'))
        schematic_map = CampusSchematicMap(campus, scenes, ui_scale=ui_scale, text_scale=text_scale)
        if camera.follow_zoom < .8:
            renderer.prepare_overview(terrain_only=False)
        draw_loading_screen(screen, font, small_font, tr('game.run_23'), 1.0, detail=tr('game.run_24'), step_index=load_step, ui_scale=ui_scale)
        pygame.display.flip()
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(tr('game.run_25', error=(error))) from error
    if args.scene is not None:
        scenes.enter_scene("foodcourt-1f" if args.scene == "foodcourt" else args.scene)
    if args.at:
        if not all(math.isfinite(value) for value in args.at):
            pygame.quit()
            raise SystemExit(tr('game.run_26'))
        player.position.update(args.at)
    if args.overview:
        scenes.camera.toggle_instant(player.position)

    # Offline render previews must never use a player's saved API credentials.
    user_settings = UserSettings() if args.smoke_test else load_user_settings()
    progress = Progress(FirstQuest(), ATMQuest(), NotebookQuest())
    progress.real_seconds_per_game_minute = seconds_per_minute

    def persist_user_settings(settings_obj):
        try:
            save_user_settings(settings_obj)
        except OSError:
            pass

    ui = HUD(progress)
    ui.dialogue_chars_per_second = dialogue_speed
    ui.oloo = oloo
    ui.set_ui_scale(ui_scale)
    ui.set_text_scale(text_scale)
    ui.configure_settings(
        user_settings,
        on_volume_change=set_music_volume_percent,
        on_save_settings=persist_user_settings,
    )
    player_art = PlayerArt()
    dev_flags = bool(args.smoke_test or args.preview or args.at or args.scene is not None
                     or args.quest != 1 or args.phone or args.inventory or args.cutscene
                     or args.card_loss_in is not None or args.no_card_loss)
    save_path = args.save_file if args.save_file is not None else SAVE_PATH
    save_enabled = args.save_file is not None or not dev_flags
    loaded_save = False
    remainder_seconds = 0.0
    if save_enabled and not args.new_game:
        loaded_save, remainder_seconds, pre_offline_notes = load_game(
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
        if not preview_mode:
            import random
            progress.choice_seed = random.SystemRandom().randrange(1, 2**31)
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
    world = WorldActions(
        scenes, progress, ui.present,
        on_alarm=ui.trigger_alarm,
        on_sit=lambda: setattr(player_art, "facing", "right"),
    )
    ui.on_use_item = world.use_item
    world.navigator.prepare()
    places = PlaceWatcher(campus)
    slope = SlopeSlide(campus)
    spill = PotholeSpill(oloo)
    lights = renderer.traffic_light = TrafficLight(campus, red_light_seconds)
    campus_dogs = CampusDogs.spawn(campus)
    wind = WindGust(strength=wind_strength)
    plane = CampusPlane(speed=plane_speed, scale=plane_scale, start=plane_start, end=plane_end,
                        flown=HAWAII_JET.id in progress.achievements)
    class_npcs = classroom_npcs(scenes) if CLASS_SCENE in indoor_renderers else []
    photographer = Photographer(scenes, renderer, indoor_renderers, world, class_npcs)
    # A scene plays instead of the game. Until the opening is over there is nothing to save.
    begins = not loaded_save and not dev_flags and not progress.guide_seen and not progress.finished and not ui.modal
    play = opening() if begins or args.cutscene == "opening" else None
    if args.cutscene == "ending":
        progress.finish()
        play = ending(progress, photographer.take)
    if play is not None:
        play.seek(args.cutscene_at)
    ended = progress.finished
    if not ui.modal and not progress.finished:
        world.on_scene_entered()
    viewport = screen.get_rect()
    running = True
    new_game_requested = False
    clock = pygame.time.Clock()
    autosave_timer = 0.0
    save_dirty = False
    last_saved_minutes = progress.minutes

    def persist_progress():
        if not save_enabled:
            return
        try:
            save_game(save_path, scenes, progress, ui.phone, player_art,
                      remainder_seconds=remainder_seconds)
        except OSError:
            pass

    music_available = not args.smoke_test and start_background_music(
        user_settings.bgm_volume_percent, volumes=audio_volumes, sidestep_start_ms=sidestep_start_ms
    )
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

    def window_event(event):
        """Closing and resizing work the same way during a scene as in the game."""
        nonlocal running, screen, viewport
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
        else:
            return False
        return True

    def scene_switched(origin):
        player_art.cancel_sidestep(clear_afterimages=True)
        world.on_scene_changed(origin)
        if not ui.modal:
            world.on_scene_entered()

    def before_travel(scene, checkpoint):
        if oloo.riding or not world.before_travel(scene, checkpoint):
            return False
        if oloo.pushing:
            oloo.park_beside(player, scenes.checkpoints)
        return True

    def scooter_action():
        nonlocal save_dirty
        if not oloo.space(player):
            return False
        if oloo.pushing:
            oloo.facing = player_art.facing
        save_dirty = True
        return True

    while running:
        dt = clock.tick(60)/1000
        if play is not None:
            for event in pygame.event.get():
                if window_event(event):
                    continue
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F8:
                    if music_available and not getattr(event, "repeat", False):
                        toggle_music_mute()
                else:
                    play.handle(event)
            if pygame.key.get_focused():
                play.update(dt)
            if not play.over:
                play.draw(screen)
                pygame.display.flip()
            else:
                play = None
                if begins:
                    begins = False
                    ui.open_guide()
            if args.smoke_test:
                running = False
            continue
        if not progress.finished:
            remainder_seconds = progress.advance_elapsed(remainder_seconds + dt)
        autosave_timer += dt
        scenes.begin_frame()
        ui.begin_frame(dt)
        sync_text_input_mode()
        old_scene = scenes.scene
        sidestep_requests = 0
        summon_plane = False
        # Pump SDL first, then use one movement snapshot for Space and walking.
        events = pygame.event.get()
        keys = pygame.key.get_pressed()
        braking = keys[pygame.K_SPACE]
        movement = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                    int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]))
        for event in events:
            if window_event(event):
                continue
            if event.type == pygame.WINDOWFOCUSGAINED:
                if ui.text_input_active:
                    reset_ime_rect_cache()
                    pygame.key.start_text_input()
                else:
                    pygame.key.stop_text_input()
            elif event.type == pygame.WINDOWFOCUSLOST:
                if scenes.camera.map_view:
                    scenes.camera.map_view.drag_start = None
                scenes.focus_lost()
                ui.focus_lost()
            elif (scenes.camera.overview and not ui.modal and
                  event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION, pygame.MOUSEWHEEL)):
                if scenes.camera.map_view:
                    scenes.camera.map_view.mouse(event)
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
                    if key == pygame.K_n:
                        new_game_requested = True
                        running = False
                    continue
                if getattr(event, "repeat", False) and (
                    key not in (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d,
                                pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT,
                                pygame.K_PAGEUP, pygame.K_PAGEDOWN)
                    or (ui.phone.opened and not ui.settings_modal.opened
                        and key in (pygame.K_a, pygame.K_LEFT) and ui.phone.left_goes_back)
                ):
                    continue
                if scenes.camera.overview and not ui.modal and not scenes.floor_menu_open:
                    if key in (pygame.K_m, pygame.K_ESCAPE):
                        scenes.camera.toggle_instant()
                    elif key == pygame.K_g:
                        oloo.toggle_navigation(None if scenes.indoors else player.position)
                    elif key == pygame.K_n:
                        ui.toggle_navigation()
                    continue
                if key == pygame.K_SPACE:
                    if ui.settings_modal.opened or ui.composer.opened or ui.dialog or ui.profile_open or ui.guide_open or ui.phone.opened:
                        handled = scenes.press_space(item_action=ui.activate)
                    elif ui.bag_open:
                        handled = scenes.press_space(item_action=lambda: world.use_item(progress.inventory.selected))
                    elif oloo.riding:
                        braking = True  # Include a short tap released within this frame.
                        continue
                    elif spill.active:
                        continue  # Still sitting on the road.
                    elif (not scenes.indoors and not slope.active and not player.sidestepping
                          and oloo.handles_space(player, any(movement))
                          and (any(movement) or not (scenes.nearby_checkpoint() or world.nearby()))):
                        handled = scenes.press_space(item_action=scooter_action)
                    else:
                        fresh_space = not scenes._space_down
                        handled = scenes.press_space(world.interact, before_travel=before_travel,
                                                     moving=any(movement) or player.sidestepping or slope.active)
                        if (fresh_space and not handled and not scenes.floor_menu_open
                                and not scenes.transitioned and not oloo.pushing):
                            sidestep_requests += 1
                    if handled and not args.smoke_test:
                        play_sfx("action")
                elif key == pygame.K_f and not ui.modal and not ui.changed and not scenes.indoors:
                    if not scenes.transitioned and not slope.active and not spill.active and oloo.toggle_ride(player):
                        if oloo.riding:
                            progress.unlock_achievement(OLOO_SCOOTER)
                        elif oloo.pushing:
                            oloo.facing = player_art.facing
                        player.cancel_sidestep()
                        player_art.cancel_sidestep()
                        sidestep_requests = 0
                        save_dirty = True
                        if not args.smoke_test:
                            play_sfx("action")
                elif scenes.floor_menu_open:
                    if key in (pygame.K_w, pygame.K_UP):
                        scenes.move_floor_selection(-1)
                    elif key in (pygame.K_s, pygame.K_DOWN):
                        scenes.move_floor_selection(1)
                    elif key == pygame.K_ESCAPE:
                        scenes.cancel_floor_selection()
                elif key == pygame.K_F9 and not ui.modal:
                    summon_plane = True
                elif ui.key(key, getattr(event, "mod", 0)):
                    continue
                elif key == pygame.K_g:
                    oloo.toggle_navigation(None if scenes.indoors else player.position)
                elif key == pygame.K_m:
                    scenes.camera.toggle_instant(player.position)
        sync_text_input_mode()
        if ui.text_input_active:
            imm_text, imm_cursor = read_windows_ime_composition()
            if imm_text:
                ui.sync_ime_composition(imm_text, imm_cursor if imm_cursor is not None else len(imm_text))
        if scenes.scene != old_scene:
            scene_switched(old_scene)
        before = player.position.copy()
        scene_before_move = scenes.scene
        direction = (0, 0)
        scene_active = (
            pygame.key.get_focused()
            and not scenes.transitioned
            and not scenes.floor_menu_open
            and not progress.finished
        )
        input_active = scene_active and not ui.modal and not ui.changed
        if input_active and scenes.camera.map_view:
            scenes.camera.map_view.pan(movement, dt, viewport)
        can_control = input_active and not scenes.camera.overview
        # Phone navigation consumes input, but the visible campus keeps moving.
        outdoor_active = (scene_active and not scenes.indoors and not scenes.camera.overview
                          and not ui.pauses_campus)
        # A gust would sweep away someone who waits at the lights, so no new one rises there.
        wind.update(dt, enabled=outdoor_active and (wind.active or not lights.waiting))
        if outdoor_active:
            oloo.update_parked(dt, wind)
        if summon_plane and outdoor_active:
            plane.summon(viewport)
        plane.update(dt, viewport, enabled=outdoor_active)
        # Only the left key: Windows offers Filter Keys when the right one is held.
        sprint = keys[pygame.K_LSHIFT] and not (oloo.riding or oloo.pushing)
        if can_control and oloo.riding:
            direction = oloo.ride(player, movement, dt, wind, progress, braking=braking)
            if spill.ride(player, player.position.distance_to(before), progress):
                renderer.pothole = spill.hole
                save_dirty = True
        elif can_control and spill.update(player, campus, dt):
            direction = player.position - before
        elif can_control and not scenes.indoors and not oloo.pushing and slope.update(player, progress, dt):
            player_art.cancel_sidestep()
            direction = player.position - before
        elif can_control:
            direction = movement
            if sidestep_requests and not oloo.pushing:
                for _ in range(sidestep_requests):
                    if not args.smoke_test and user_settings.sidestep_sound:
                        play_sidestep_sfx()
                    step_dir, stationary = player.start_sidestep(direction)
                    progress.sidesteps += 1
                    player_art.trigger_sidestep(
                        step_dir,
                        stationary=stationary,
                        position=player.position,
                        duration=player.SIDESTEP_DURATION,
                    )
            if oloo.pushing or (not scenes.indoors and oloo.roads is not None
                                and oloo.roads.crossing_fengyun_landing(player, direction)):
                oloo.roads.move(player, direction, dt, wind, progress, sprint=sprint)
            elif not scenes.indoors:
                wind.apply(player, scenes.active_map, progress, dt, direction, sprint=sprint)
            elif player.sidestepping:
                player.update_sidestep(dt, scenes.active_map, sprint=sprint, speed_scale=scenes.active_visual_scale)
            else:
                player.move(direction, dt, scenes.active_map, sprint, speed_scale=scenes.active_visual_scale)
            check_stairs = getattr(scenes, "check_stair_transition", None)
            if check_stairs is not None and check_stairs(before):
                scene_switched(scene_before_move)
        else:
            oloo.velocity.update(0, 0)
            player.cancel_sidestep()
            player_art.cancel_sidestep(clear_afterimages=True)
        moved = scenes.scene != scene_before_move or player.position.distance_squared_to(before) > 1e-8
        player_art.update(direction, dt, moving=moved, sprint=sprint, position=player.position)
        if oloo.pushing:
            oloo.face_movement(direction)
        if scenes.indoors:
            lights.leave()
        elif outdoor_active:
            lights.update(dt, player.position, progress)
        if not scenes.indoors:
            progress.visited |= places.at(player.position)
            if campus_dogs is not None:
                if outdoor_active:
                    campus_dogs.update(dt, player.position, progress)
                renderer.npcs = [(dog.position, dog.render()) for dog in campus_dogs.dogs]
        progress.check_completion()
        # Menu presses mark the save dirty but are written at most every 2 s;
        # scene changes save at once and walking is captured every 5 s.
        save_dirty = save_dirty or ui.changed or progress.minutes != last_saved_minutes
        if save_enabled and (scenes.scene != old_scene or autosave_timer >= 5.0
                             or (save_dirty and autosave_timer >= 2.0)):
            persist_progress()
            save_dirty = False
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
        outdoor_audible = outdoor_active and not args.smoke_test
        wind.sync_audio(audible=outdoor_audible)
        plane.sync_audio(viewport, audible=outdoor_audible)
        if campus_schematic:
            schematic_map.draw(
                screen,
                viewport,
                player.position,
                route=world.navigator.road_route,
                target=target,
                pulse_time=ui._pulse_time,
                parked_oloo=oloo.parked,
                view=camera.map_view,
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
            render_sprite = player_art.render(seated=world.seated_in_class, sliding=slope.active or spill.active,
                                              flip=spill.active and spill.heading.x < 0)
            if oloo.riding:
                render_sprite = riding_sprite(oloo.facing)
            active_renderer.afterimages = None if world.seated_in_class else player_art.render_afterimages()
            zoom, origin = active_renderer.draw(screen, camera, render_pos, viewport, render_sprite)
            active_seat = world.seat if (scenes.scene == CLASS_SCENE and not progress.first.completed) else None
            active_seats = world.seats if (scenes.scene == CLASS_SCENE and not progress.first.completed) else None
            stair_dim = (active_renderer.stair_dim_state(render_pos, camera)
                         if scenes.indoors and hasattr(active_renderer, "stair_dim_state") else None)
            draw_markers(screen, scenes, player_art, renderer, viewport, zoom, origin, target, small_font, world.desk, active_seat, stair_dim=stair_dim, ui_scale=ui_scale, player_scale=player_scale, seats=active_seats)
            if not scenes.indoors:
                if outdoor_active:
                    wind.draw(screen, viewport)
                plane.draw(screen, viewport, progress if outdoor_active else None)
            prompt = (world.prompt or scenes.prompt) if world.travel_gate() else (scenes.prompt or world.prompt)
            if prompt and can_control and (any(movement) or player.sidestepping):
                prompt = tr('game.prompt_01') + prompt if prompt.startswith("空白鍵") else tr('game.prompt_02')
            if not scenes.indoors and not (slope.active or spill.active):
                prompt = oloo.prompt(player, prompt, any(movement) or player.sidestepping,
                                     at_door=scenes.prompt is not None)
            ui.navigation_position = world.navigator.arrow_position
            if camera.overview and not ui.modal and not scenes.floor_menu_open:
                hint = small_font.render(tr('game.hint_01'), True, "#f3f1e6", "#1a332d")
                screen.blit(hint, hint.get_rect(midbottom=(viewport.centerx, viewport.bottom - 8)))
            else:
                ui.draw(screen, scenes.scene_title, target, player.position, prompt, scenes.floor_menu_open)
            if scenes.floor_menu_open:
                ui.draw_floor_menu(screen, scenes)
        pygame.display.flip()
        if progress.finished and not ended:
            ended = True
            persist_progress()
            play = ending(progress, photographer.take)
        if args.smoke_test:
            running = False
    if not begins:
        persist_progress()
    if args.screenshot:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(screen, str(args.screenshot))
    pygame.quit()
    return "new-game" if new_game_requested else None


if __name__ == "__main__":
    main()
