"""Continuous map zoom; player and interface sizes remain in screen pixels."""
import math
import pygame

from .settings import load_follow_zoom


class Camera:
    def __init__(self, follow_zoom=None):
        self.follow_zoom = load_follow_zoom() if follow_zoom is None else follow_zoom
        self.overview = False
        self.blend = 0.0
        self.velocity = 0.0

    def toggle(self):
        self.overview = not self.overview

    def toggle_instant(self):
        """Switch immediately between follow and overview without zoom animation."""
        self.overview = not self.overview
        self.blend = float(self.overview)
        self.velocity = 0.0

    def update(self, dt):
        # Exact critically damped spring: smooth reversals, no overshoot and
        # consistent animation timing at different frame rates.
        target = float(self.overview)
        dt = max(0, dt)
        offset = self.blend - target
        rate = 12.0
        term = self.velocity + rate * offset
        decay = math.exp(-rate * dt)
        self.blend = target + (offset + term * dt) * decay
        self.velocity = (self.velocity - rate * term * dt) * decay
        if abs(self.blend-target) < 0.0001 and abs(self.velocity) < 0.001:
            self.blend, self.velocity = target, 0.0

    def transform(self, size, position, viewport, overview_bounds=None):
        bounds = pygame.Rect((0, 0), size) if overview_bounds is None else pygame.Rect(overview_bounds)
        if bounds.w <= 0 or bounds.h <= 0:
            raise ValueError("全圖範圍必須有正數寬高。")
        far_zoom = min(max(1, viewport.width-40)/bounds.w, max(1, viewport.height-40)/bounds.h)
        # Log interpolation gives a steady perceived zoom across a large range.
        zoom = math.exp(math.log(self.follow_zoom)*(1-self.blend) + math.log(far_zoom)*self.blend)
        overview_center = pygame.Vector2(bounds.topleft)+pygame.Vector2(bounds.size)/2
        center = pygame.Vector2(position).lerp(overview_center, self.blend)
        raw_center = center.copy()
        for axis, extent in ((0, viewport.width), (1, viewport.height)):
            half = extent / zoom / 2
            center[axis] = size[axis]/2 if half >= size[axis]/2 else max(half, min(center[axis], size[axis]-half))
        if overview_bounds is not None:
            # Release the canvas clamp continuously as the floor's own full-map
            # framing takes over. The final center may differ from paper center.
            center = center.lerp(raw_center, self.blend)
        return zoom, pygame.Vector2(viewport.center) - center*zoom

    def draw(self, screen, campus, position, viewport):
        zoom, origin = self.transform(campus.size, position, viewport)
        corner = (pygame.Vector2(viewport.topleft)-origin)/zoom
        source = pygame.Rect(math.floor(corner.x), math.floor(corner.y),
                             math.ceil(viewport.width/zoom)+2, math.ceil(viewport.height/zoom)+2)
        source = source.clip(pygame.Rect((0, 0), campus.size))
        previous_clip = screen.get_clip()
        screen.set_clip(viewport)
        screen.fill("#172b28", viewport)
        if source.width and source.height:
            destination = origin + pygame.Vector2(source.topleft)*zoom
            image = pygame.transform.scale(campus.surface.subsurface(source),
                                           (max(1, round(source.width*zoom)), max(1, round(source.height*zoom))))
            screen.blit(image, (round(destination.x), round(destination.y)))
        screen.set_clip(previous_clip)
        return zoom, origin
