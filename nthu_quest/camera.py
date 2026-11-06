"""Continuous map zoom with nearest-neighbor scaling of world pixels."""
import math
import pygame

FOLLOW_ZOOM = 3.0
SPRITE_ZOOM = 0.7


class Camera:
    def __init__(self):
        self.overview = False
        self.blend = 0.0
        self.velocity = 0.0

    def toggle(self):
        self.overview = not self.overview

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

    def transform(self, size, position, viewport):
        far_zoom = min((viewport.width-40)/size[0], (viewport.height-40)/size[1])
        # Log interpolation gives a steady perceived zoom across a large range.
        zoom = math.exp(math.log(FOLLOW_ZOOM)*(1-self.blend) + math.log(far_zoom)*self.blend)
        center = pygame.Vector2(position).lerp(pygame.Vector2(size)/2, self.blend)
        for axis, extent in ((0, viewport.width), (1, viewport.height)):
            half = extent / zoom / 2
            center[axis] = size[axis]/2 if half >= size[axis]/2 else max(half, min(center[axis], size[axis]-half))
        return zoom, pygame.Vector2(viewport.center) - center*zoom

    def draw(self, screen, campus, position, viewport, actor=None):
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
            region = (campus.art.with_actor(source, actor) if actor is not None and zoom >= SPRITE_ZOOM
                      else campus.surface.subsurface(source))
            image = pygame.transform.scale(region,
                                           (max(1, round(source.width*zoom)), max(1, round(source.height*zoom))))
            screen.blit(image, (round(destination.x), round(destination.y)))
        screen.set_clip(previous_clip)
        return zoom, origin
