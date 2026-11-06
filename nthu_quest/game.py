import argparse
import math
import os
from pathlib import Path

import pygame

from .map_manager import CampusMap
from .player import Player
from .player_art import StudentSprite
from .quest import FirstQuest
from .camera import FOLLOW_ZOOM, SPRITE_ZOOM, Camera


def main():
    parser = argparse.ArgumentParser(description="清大冒險島：校園探索原型")
    parser.add_argument("--smoke-test", action="store_true", help="離屏渲染一幀並結束")
    parser.add_argument("--screenshot", type=Path, help="儲存畫面到指定 PNG 路徑")
    args = parser.parse_args()
    if args.smoke_test:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    screen = pygame.display.set_mode((1200, 820))
    # Gameplay has no text field. IME composition can consume Shift and later
    # movement/Escape events, so opt out of SDL's default text-input mode.
    pygame.key.stop_text_input()
    pygame.display.set_caption("清大冒險島 · 校園探索")
    font_name = pygame.font.match_font("microsoftjhenghei,notosanscjk,arialunicode,dejavusans")
    font = pygame.font.Font(font_name, 19)
    title_font = pygame.font.Font(font_name, 28)
    title_font.set_bold(True)
    small_font = pygame.font.Font(font_name, 16)

    def text(message, xy, color="#edf2e8", small=False, large=False):
        face = title_font if large else small_font if small else font
        screen.blit(face.render(message, True, color), xy)

    screen.fill("#172b28")
    text("正在解析 SVG 校園地圖…", (50, 50), large=True)
    pygame.display.flip()
    try:
        campus = CampusMap()
    except (ValueError, OSError, KeyError) as error:
        pygame.quit()
        raise SystemExit(f"無法載入校園地圖：{error}") from error
    start = campus.landmarks["新齋"].entrance
    target = campus.landmarks["第四綜合大樓"].entrance
    player = Player(start, radius=math.ceil(Player.RADIUS / FOLLOW_ZOOM))
    student = StudentSprite()
    quest = FirstQuest()
    camera = Camera()
    running = True
    clock = pygame.time.Clock()
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.WINDOWFOCUSGAINED:
                pygame.key.stop_text_input()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_m:
                    camera.toggle()
                elif event.key == pygame.K_r:
                    player.position.update(start)
                    player.facing = "down"
                    player.stride = 0.0
                    quest.reset()
        keys = pygame.key.get_pressed()
        if pygame.key.get_focused():
            direction = (int(keys[pygame.K_d] or keys[pygame.K_RIGHT])-int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                         int(keys[pygame.K_s] or keys[pygame.K_DOWN])-int(keys[pygame.K_w] or keys[pygame.K_UP]))
            player.move(direction, dt, campus, keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        else:
            player.stride = 0.0
        quest.update(player.position, target)
        screen.fill("#172b28")
        viewport = pygame.Rect(0, 112, 880, 660)
        camera.update(dt)
        zoom, origin = camera.draw(screen, campus, player.position, viewport, student.place(player))
        screen.set_clip(viewport)

        def project(point):
            return pygame.Vector2(point) * zoom + origin

        for name, point, color in (("新齋 · 出發點", start, "#234c48"),
                                   ("第四綜合大樓 · 目的地", target, "#ffe59a")):
            p = project(point)
            is_start = point is start
            pygame.draw.circle(screen, color, p, 12, 2 if is_start else 3)
            label = small_font.render(name, True, "#ffffff")
            height = max(17, round(20 * zoom) + 4) if is_start else 17
            box = label.get_rect(midbottom=(p.x, p.y-height)).inflate(12, 6)
            pygame.draw.rect(screen, "#243c36", box, border_radius=5)
            screen.blit(label, label.get_rect(center=box.center))
        if zoom < SPRITE_ZOOM:
            p = project(player.position)
            pygame.draw.circle(screen, "#30273d", p, 8)
            pygame.draw.circle(screen, "#eedbc4", p, 6)
            pygame.draw.circle(screen, "#a984c7", p, 4)
        # Compass remains visible when the destination lies outside the camera.
        vector = target - player.position
        if vector.length_squared() > 1 and not quest.completed:
            heading = vector.normalize()
            center = pygame.Vector2(820, 160)
            side = pygame.Vector2(-heading.y, heading.x)
            pygame.draw.circle(screen, "#243c36", center, 26)
            pygame.draw.polygon(screen, "#ffe59a", [center+heading*19, center-heading*10+side*9,
                                                       center-heading*10-side*9])
        screen.set_clip(None)
        pygame.draw.rect(screen, "#203a34", (880, 112, 320, 660))
        pygame.draw.rect(screen, "#736349", (880, 112, 4, 660))
        pygame.draw.rect(screen, "#b89a61", (0, 108, 1200, 4))
        pygame.draw.rect(screen, "#496051", (0, 772, 1200, 2))
        pygame.draw.rect(screen, "#a98bc3", (24, 46, 5, 35))
        text("NTHU / CAMPUS QUEST", (24, 16), "#cfba8a", small=True)
        text("清大冒險島", (40, 44), "#fff1d0", large=True)
        text("校園全圖" if camera.overview else "校園探索", (1083, 55), "#cfba8a", small=True)
        text("01  校園初探", (904, 137), "#ffe59a", large=True)
        text("從新齋出發", (904, 193))
        text("走到第四綜合大樓", (904, 225))
        text("在黃色圓圈附近即可完成", (904, 265), "#c6d3b9", small=True)
        status = pygame.Rect(904, 310, 272, 159)
        pygame.draw.rect(screen, "#172d29", status)
        pygame.draw.rect(screen, "#596d55", status, 2)
        pygame.draw.rect(screen, "#c8a369", (status.x, status.y, 4, 23))
        text("任務完成！" if quest.completed else "任務進行中", (918, 322),
             "#ffe59a" if quest.completed else "#edf2e8", large=True)
        text("已抵達第四綜合大樓" if quest.completed else "跟隨右上方箭頭探索校園", (918, 371), small=True)
        text(f"與目標直線距離：{vector.length():.0f}", (918, 407), small=True)
        text("距離單位為遊戲座標", (918, 434), "#c6d3b9", small=True)
        for index, line in enumerate(("操作方式", "WASD / 方向鍵  移動", "Shift  加速", "M  平滑拉遠 / 拉近", "R  回新齋並重新開始", "Esc  離開遊戲")):
            text(line, (904, 506+index*34), small=True)
        text("建築、山壁與樹木不可穿越  ·  水上步道可走  ·  黃圈為任務抵達點", (24, 787), "#c6d3b9", small=True)
        pygame.display.flip()
        if args.smoke_test:
            running = False
    if args.screenshot:
        args.screenshot.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(screen, str(args.screenshot))
    pygame.quit()


if __name__ == "__main__":
    main()
