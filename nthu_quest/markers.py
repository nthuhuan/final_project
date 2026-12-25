"""World-space markers: interaction circles, target ring and their labels."""
import pygame

from .course import CLASS_SCENE
from .dorm import ROOM_SCENE
from .marker_labels import place_marker_label
from .place_names import door_label, labelled_door
from .portals import box_touches
from .strings import tr, label as display_name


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
    door = labelled_door(scenes) if not scenes.indoors and zoom >= 2 else None
    for point in scenes.checkpoints:
        if target_anchor is None or (not point.touches(target[1], scenes.player.radius) and pygame.Vector2(point.center).distance_to(target_anchor) > near_thresh):
            markers.append((door_label(scenes, scenes.scene, point) if scenes.indoors or point is door else None, point.center,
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
        full_size = name or not scenes.indoors and zoom >= 2
        pygame.draw.circle(canvas, color, draw_p, dot_r if full_size else small_r, ring_w)
        if name is None:
            continue
        label = font.render(display_name(name), True, "#ffffff")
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
                    label = font.render(tr('markers.format_01', title=(title), value=(len(points))), True, "#ffffff")
                    box = label.get_rect(midbottom=project(center)+(0, -round(18 * scale))).inflate(pad_x, pad_y)
                    pygame.draw.rect(screen, "#243c36", box, border_radius=radius)
                    screen.blit(label, label.get_rect(center=box.center))
    screen.set_clip(None)
