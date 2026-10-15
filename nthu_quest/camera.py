"""Zoom only the visible map region, keeping player/UI sizes in screen pixels."""
import pygame

FOLLOW_ZOOM = 2


def draw_follow_map(screen, campus, position, viewport):
    view_size = (viewport.width // FOLLOW_ZOOM, viewport.height // FOLLOW_ZOOM)
    camera = pygame.Vector2(position) - pygame.Vector2(view_size) / 2
    camera.x = round(max(0, min(camera.x, campus.size[0] - view_size[0])))
    camera.y = round(max(0, min(camera.y, campus.size[1] - view_size[1])))
    source = pygame.Rect(camera, view_size)
    screen.blit(pygame.transform.scale(campus.surface.subsurface(source), viewport.size), viewport)
    return FOLLOW_ZOOM, pygame.Vector2(viewport.topleft) - camera * FOLLOW_ZOOM
