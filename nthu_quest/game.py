import argparse
import math
import os
from pathlib import Path

import pygame

from .map_manager import CampusMap
from .player import Player
from .quest import FirstQuest, ATMQuest, NotebookQuest
from .camera import Camera
from .campus_renderer import CampusRenderer
from .interior import InteriorMap, IndoorRenderer
from .player_art import PlayerArt
from .scenes import INDOOR_SCENES, SERVICE_POINTS, SceneManager
from .settings import load_move_speed
from .marker_labels import place_marker_label


def main():
    parser = argparse.ArgumentParser(description="清大冒險島：校園探索原型")
    parser.add_argument("--smoke-test", action="store_true", help="離屏渲染一幀並結束")
    parser.add_argument("--screenshot", type=Path, help="儲存畫面到指定 PNG 路徑")
    parser.add_argument("--overview", action="store_true", help="從目前場景全圖開始")
    parser.add_argument("--quest", type=int, choices=(1, 2, 3), default=1,
                        help="選擇任務：1 校園初探、2 ATM 領錢、3 買筆記本")
    parser.add_argument("--scene", choices=("campus", "foodcourt", *INDOOR_SCENES),
                        default="campus", help="預覽校園、小吃部、風雲樓、學習資源中心、圖書館、禮齋或第二綜合大樓")
    parser.add_argument("--at", nargs=2, type=float, metavar=("X", "Y"), help="預覽指定遊戲座標")
    args = parser.parse_args()
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    screen = pygame.display.set_mode((1200, 820))
    # Gameplay has no text field. Opt out of SDL text input so IME composition
    # cannot intercept movement, actions or Escape.
    pygame.key.stop_text_input()
    pygame.display.set_caption("清大冒險島 · 校園探索")
    font_name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
    font = pygame.font.Font(font_name, 19)
    title_font = pygame.font.Font(font_name, 28)
    small_font = pygame.font.Font(font_name, 16)

    def text(message, xy, color="#edf2e8", small=False, large=False):
        face = title_font if large else small_font if small else font
        screen.blit(face.render(message, True, color), xy)

    screen.fill("#172b28")
    text("正在解析 SVG 校園地圖…", (50, 50), large=True)
    pygame.display.flip()
    try:
        camera = Camera()
        move_speed = load_move_speed()
        campus = CampusMap()
        start = campus.landmarks["新齋"].entrance
        targets = (campus.landmarks["第四綜合大樓"].entrance, campus.atms["郵局"].entrance)
        interior = InteriorMap()
        map_directory = Path(__file__).resolve().parents[1]/"nthu_map"
        interiors = {name: InteriorMap(map_directory/f"{name}.svg") for name in INDOOR_SCENES}
        player = Player(start, radius=math.ceil(Player.RADIUS / camera.follow_zoom), speed=move_speed)
        scenes = SceneManager(campus, interior, player, camera, interiors)
        bookshop_entrance = next(point for point in campus.checkpoints.values() if point.name == "風雲樓1")
        targets = (*targets, scenes.portal_spawns["campus", bookshop_entrance.id])
        renderer = CampusRenderer(campus)
        indoor_renderers = {name: IndoorRenderer(floor)
                            for name, floor in {"foodcourt-1f": interior, **interiors}.items()}
        screen.fill("#172b28")
        text("正在建立校園全圖…", (50, 50), large=True)
        pygame.display.flip()
        renderer.prepare_overview()
        if camera.follow_zoom < .8:
            renderer.prepare_overview(terrain_only=False)
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(f"無法載入遊戲地圖：{error}") from error
    if args.scene == "foodcourt":
        scenes.enter(min(interior.checkpoints, key=lambda key: interior.checkpoints[key].name))
    elif args.scene != "campus":
        scenes.enter_scene(args.scene)
    if args.at:
        if not all(math.isfinite(value) for value in args.at):
            pygame.quit()
            raise SystemExit("預覽座標必須是有限數字。")
        player.position.update(args.at)
    if args.overview:
        scenes.camera.toggle()
        scenes.camera.update(2)
    player_art = PlayerArt()
    notebook = NotebookQuest()
    quests = (FirstQuest(), ATMQuest(), notebook)
    active_quest = args.quest-1
    target_names = ("第四綜合大樓 · 目的地", "郵局 ATM · 領錢", "風雲樓 1F · 水木書苑")
    service_notice = None

    def quest_target():
        if active_quest == 2 and scenes.scene == notebook.scene_id:
            point = scenes.action_points[notebook.scene_id][notebook.target_name]
            return notebook.scene_id, point.center, f"水木書苑 · {notebook.target_name}"
        return "campus", targets[active_quest], target_names[active_quest]

    def quest_interaction(interact=False):
        # Resolve at the press position, before movement; holding the key while
        # approaching an interaction must not defer it until a later frame.
        current_quest = quests[active_quest]
        context = {}
        if active_quest == 2:
            if scenes.scene != notebook.scene_id:
                return False
            destination = scenes.action_points[notebook.scene_id][notebook.target_name]
            approach = scenes.action_positions[notebook.scene_id, notebook.target_name]
            context = {"scene": scenes.scene, "radius": player.radius}
        else:
            if scenes.indoors:
                return False
            destination = approach = targets[active_quest]
        if (not current_quest.can_interact(player.position, destination, **context)
                or not scenes.active_map.can_stand(player.position, player.radius)
                or not scenes.active_map.can_move(player.position, approach, player.radius)):
            return False
        if interact:
            current_quest.update(player.position, destination, interact=True, reachable=True, **context)
        return True

    def contextual_interaction():
        nonlocal service_notice
        if quest_interaction(interact=True):
            return True
        point = scenes.nearby_service_point()
        if point is None:
            return False
        service_notice = (scenes.scene, point.id)
        return True

    running = True
    clock = pygame.time.Clock()
    while running:
        dt = clock.tick(60) / 1000
        scenes.begin_frame()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.WINDOWFOCUSGAINED:
                pygame.key.stop_text_input()
            elif event.type == pygame.WINDOWFOCUSLOST:
                scenes.focus_lost()
            elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                scenes.release_space()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if scenes.floor_menu_open:
                        scenes.cancel_floor_selection()
                    else:
                        running = False
                elif event.key == pygame.K_r:
                    scenes.reset()
                    service_notice = None
                    for quest in quests:
                        quest.reset()
                    active_quest = 0
                elif scenes.floor_menu_open:
                    if event.key in (pygame.K_w, pygame.K_UP):
                        scenes.move_floor_selection(-1)
                    elif event.key in (pygame.K_s, pygame.K_DOWN):
                        scenes.move_floor_selection(1)
                    elif event.key == pygame.K_SPACE and not getattr(event, "repeat", False):
                        scenes.press_space()
                elif event.key == pygame.K_m:
                    scenes.camera.toggle()
                elif event.key in (pygame.K_1, pygame.K_KP1):
                    active_quest = 0
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    active_quest = 1
                elif event.key in (pygame.K_3, pygame.K_KP3):
                    active_quest = 2
                elif event.key == pygame.K_SPACE and not getattr(event, "repeat", False):
                    scenes.press_space(contextual_interaction)
        keys = pygame.key.get_pressed()
        before = player.position.copy()
        direction = (0, 0)
        sprint = keys[pygame.K_SPACE]
        if pygame.key.get_focused() and not scenes.transitioned and not scenes.floor_menu_open:
            direction = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                         int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]))
            player.move(direction, dt, scenes.active_map, sprint)
        player_art.update(direction, dt, moving=player.position.distance_squared_to(before) > 1e-8, sprint=sprint)
        quest = quests[active_quest]
        target_scene, target, target_name = quest_target()
        nearby = scenes.nearby_checkpoint()
        service = scenes.nearby_service_point()
        if service is None or service_notice != (scenes.scene, service.id):
            service_notice = None
        reachable = nearby is None and quest_interaction()
        if not scenes.indoors and active_quest != 2:
            quest.update(player.position, target, reachable=reachable)
        screen.fill("#172b28")
        viewport = pygame.Rect(0, 112, 880, 660)
        camera = scenes.camera
        camera.update(dt)
        active_renderer = indoor_renderers[scenes.scene] if scenes.indoors else renderer
        zoom, origin = active_renderer.draw(screen, camera, player.position, viewport, player_art.render())
        screen.set_clip(viewport)

        def project(point):
            return pygame.Vector2(point) * zoom + origin

        markers = [] if scenes.indoors else [("新齋 · 出發點", start, "#234c48")]
        if target_scene == scenes.scene:
            markers.append((target_name, target, "#ffe59a"))
        for name, point in scenes.action_points.get(scenes.scene, {}).items():
            if active_quest != 2 or name != notebook.target_name:
                markers.append((name, point.center, "#c9f5bf" if point is service else "#73cbb2"))
        for point in scenes.checkpoints:
            markers.append((point.name if scenes.indoors or zoom >= 2 else None, point.center,
                            "#c9f5bf" if point is nearby else "#73cbb2"))
        marker_labels = []
        if scenes.indoors and camera.blend > 0:
            for _, point, _ in markers:
                projected = project(point)
                if viewport.collidepoint(projected):
                    marker_labels.append(pygame.Rect(round(projected.x)-12, round(projected.y)-12, 24, 24))
            actor_image = player_art.render()
            factor = max(zoom/2, 12/actor_image.get_height())
            actor_box = pygame.Rect(0, 0, max(1, round(actor_image.get_width()*factor)),
                                   max(1, round(actor_image.get_height()*factor)))
            actor_box.midbottom = tuple(map(round, project(player.position)))
            marker_labels.append(actor_box)
        label_draws = []
        for name, point, color in markers:
            p = project(point)
            pygame.draw.circle(screen, color, p, 12 if name else 6, 3)
            if name is None:
                continue
            label = small_font.render(name, True, "#ffffff")
            actor = project(player.position)
            label_height = max(17, player_art.render().get_height()*zoom/2+12) if p.distance_to(actor) < 100 else 17
            box = label.get_rect(midbottom=(p.x, p.y-label_height)).inflate(12, 6)
            if scenes.indoors and camera.blend > 0 and viewport.collidepoint(p):
                preferred = box.copy()
                box = place_marker_label(box, viewport, marker_labels)
                marker_labels.append(box)
                if box != preferred:
                    endpoint = (max(box.left+4, min(p.x, box.right-4)),
                                max(box.top+4, min(p.y, box.bottom-4)))
                    pygame.draw.line(screen, color, p, endpoint, 1)
            label_draws.append((label, box))
        for label, box in label_draws:
            pygame.draw.rect(screen, "#243c36", box, border_radius=5)
            screen.blit(label, label.get_rect(center=box.center))
        if not scenes.indoors:
            if zoom < 2:
                for title, points in scenes.campus_groups:
                    if not points:
                        continue
                    center = sum((point.center for point in points), pygame.Vector2())/len(points)
                    label = small_font.render(f"{title} · {len(points)}處出入口", True, "#ffffff")
                    box = label.get_rect(midbottom=project(center)+(0, -18)).inflate(12, 6)
                    pygame.draw.rect(screen, "#243c36", box, border_radius=5)
                    screen.blit(label, label.get_rect(center=box.center))
            renderer.apply_construction(screen, zoom, origin, viewport)
        # Compass remains visible when the destination lies outside the camera.
        vector = target - player.position if target_scene == scenes.scene else pygame.Vector2()
        if vector.length_squared() > 1 and not quest.completed:
            heading = vector.normalize()
            center = pygame.Vector2(820, 160)
            side = pygame.Vector2(-heading.y, heading.x)
            pygame.draw.circle(screen, "#243c36", center, 26)
            pygame.draw.polygon(screen, "#ffe59a", [center+heading*19, center-heading*10+side*9,
                                                       center-heading*10-side*9])
        prompt_message = scenes.prompt if nearby else None
        if prompt_message is None and reachable:
            prompt_message = quest.action_prompt
        if prompt_message is None and service is not None:
            prompt_message = (SERVICE_POINTS[scenes.scene][service.name] if service_notice else
                              f"空白鍵：查看{service.name}")
        if prompt_message and not scenes.floor_menu_open:
            prompt = font.render(prompt_message, True, "#ffe59a")
            box = prompt.get_rect(midbottom=(viewport.centerx, viewport.bottom-18)).inflate(28, 14)
            pygame.draw.rect(screen, "#203a34", box, border_radius=5)
            screen.blit(prompt, prompt.get_rect(center=box.center))
        screen.set_clip(None)
        pygame.draw.rect(screen, "#203a34", (880, 112, 320, 660))
        text("NTHU / CAMPUS QUEST", (26, 16), "#c6d3b9", small=True)
        text("清大冒險島", (24, 43), large=True)
        for index, item in enumerate(quests):
            selected = index == active_quest
            if selected:
                pygame.draw.rect(screen, "#365248", (896, 132+index*38, 296, 34), border_radius=5)
            status = " · 完成" if item.completed else ""
            text(f"[{index+1}]  {item.title}{status}", (904, 138+index*38),
                 "#ffe59a" if selected else "#c6d3b9")
        if scenes.indoors and active_quest != 2:
            text(scenes.scene_title, (904, 260), "#ffe59a", large=True)
            text("目前位於室內", (904, 310))
            text("靠近綠色互動點", (904, 344), "#c6d3b9", small=True)
            text("空白鍵：進出／換層／互動", (904, 382))
            text("校園任務進度已保留", (904, 418), small=True)
            text("M 可查看本層全圖", (904, 451), small=True)
            text("電梯：W / S 選擇，空白鍵確認" if scenes.scene in scenes.elevators else
                 "各出入口返回對應位置", (904, 478), "#c6d3b9", small=True)
        else:
            text(f"{active_quest+1:02}  {quest.title}", (904, 260), "#ffe59a", large=True)
            text(quest.objective, (904, 310))
            text(quest.hint, (904, 344), "#c6d3b9", small=True)
            text("任務完成！" if quest.completed else quest.ready_message if reachable else "任務進行中", (904, 382),
                 "#ffe59a" if quest.completed else "#edf2e8", large=True)
            text(quest.completion_message if quest.completed else quest.interaction_hint if reachable else
                 "跟隨右上方箭頭尋找互動點" if active_quest == 2 and target_scene == scenes.scene else
                 "請前往風雲樓一樓水木書苑" if active_quest == 2 else "跟隨右上方箭頭探索校園",
                 (904, 418), small=True)
            text(f"與目標直線距離：{vector.length():.0f}" if target_scene == scenes.scene else scenes.scene_title,
                 (904, 451), small=True)
            text(("進度：已結帳" if quest.completed else "進度：已拿取，尚未結帳" if notebook.has_notebook else
                  "進度：尚未拿取筆記本") if active_quest == 2 else "距離單位為遊戲座標",
                 (904, 478), "#c6d3b9", small=True)
        for index, line in enumerate(("操作方式", "WASD / 方向鍵  移動", "空白鍵  進出 / 換層 / 互動", "按住空白鍵＋移動  加速",
                                      "1 / 2 / 3  切換任務", "M  平滑拉遠 / 拉近",
                                      "R  回新齋並重置全部任務", "Esc  離開遊戲")):
            text(line, (904, 522+index*27), small=True)
        text("桌椅與櫃檯不可穿越 · 靠近互動點，按空白鍵操作" if scenes.indoors else
             "施工區與圍欄禁止穿越 · 只能在校地範圍內活動 · 道路可穿越建築、水域、山壁與樹木",
             (24, 787), "#c6d3b9", small=True)
        if scenes.floor_menu_open:
            shade = pygame.Surface(viewport.size, pygame.SRCALPHA)
            shade.fill((13, 29, 25, 200))
            screen.blit(shade, viewport.topleft)
            dialog = pygame.Rect(0, 0, 570, 179+57*len(scenes.floor_choices))
            dialog.center = viewport.center
            pygame.draw.rect(screen, "#203a34", dialog, border_radius=12)
            pygame.draw.rect(screen, "#799b81", dialog, width=2, border_radius=12)
            text(scenes.floor_menu_title, (dialog.x+28, dialog.y+24), "#ffe59a", large=True)
            for index, (scene_id, label) in enumerate(scenes.floor_choices):
                option = pygame.Rect(dialog.x+28, dialog.y+85+index*57, dialog.w-56, 46)
                selected = index == scenes.selected_floor
                if selected:
                    pygame.draw.rect(screen, "#42634f", option, border_radius=6)
                suffix = "（目前樓層）" if scene_id == scenes.scene else ""
                text(label+suffix, (option.x+16, option.y+12),
                     "#ffe59a" if selected else "#edf2e8")
            text("W / S 選擇 · 空白鍵確認 · Esc 返回",
                 (dialog.x+28, dialog.bottom-40), "#c6d3b9", small=True)
        pygame.display.flip()
        if args.smoke_test:
            running = False
    if args.screenshot:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(screen, str(args.screenshot))
    pygame.quit()


if __name__ == "__main__":
    main()
