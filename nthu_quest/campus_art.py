"""Paint the SVG footprints as a low-resolution, three-quarter campus scene."""
from dataclasses import dataclass
from random import Random

import pygame

from .building_art import draw_building


# Each texture is a repeatable hand-sized patch in world pixels.
PALETTES = {
    "terrain": ("#83a358", "#73924e", "#95b662"),
    "lawn": ("#9db85e", "#87a653", "#b4c976"),
    "road": ("#d6bd95", "#c5a782", "#e4cda8"),
    "cliff": ("#5e794b", "#506640", "#788f54"),
    "water": ("#4ba1aa", "#3b8799", "#79c4bc"),
    "deck": ("#c69a68", "#9c734e", "#dbb280"),
}


def make_texture(kind, colors):
    rng = Random(kind)
    base, dark, light = colors
    tile = pygame.Surface((96, 96), pygame.SRCALPHA)
    tile.fill(base)
    if kind == "deck":
        for y in range(0, 96, 3):
            pygame.draw.line(tile, dark, (0, y), (95, y))
            pygame.draw.line(tile, light, (0, y + 1), (95, y + 1))
    else:
        for _ in range(65):
            x, y = rng.randrange(88), rng.randrange(91)
            if kind in ("terrain", "lawn"):
                pygame.draw.lines(tile, dark, False, [(x, y), (x + 2, y + 2), (x + 3, y - 1)])
                tile.set_at((x + 1, y + 2), light)
            else:
                width = rng.randint(2, 8)
                pygame.draw.line(tile, rng.choice((dark, light)), (x, y), (x + width, y))
                if kind == "cliff":
                    pygame.draw.line(tile, dark, (x + 1, y + 1), (x + width + 1, y + 1))
        if kind == "cliff":
            for _ in range(12):
                x, y = rng.randrange(2, 85), rng.randrange(2, 88)
                pygame.draw.ellipse(tile, dark, (x, y, 10, 6))
                pygame.draw.ellipse(tile, "#88a05b", (x + 1, y, 7, 4))
                pygame.draw.line(tile, light, (x + 3, y + 1), (x + 5, y + 1))
        if kind in ("terrain", "lawn"):
            for _ in range(6):
                x, y = rng.randrange(3, 92), rng.randrange(3, 92)
                pygame.draw.line(tile, dark, (x, y), (x, y + 3))
                tile.set_at((x, y - 1), rng.choice(("#fae39d", "#f3bdaf", light)))
        elif kind == "water":
            for x, y in ((16, 21), (59, 53), (40, 81)):
                pygame.draw.line(tile, "#94d2c8", (x, y), (x + 8, y))
                pygame.draw.line(tile, light, (x + 3, y + 2), (x + 13, y + 2))
    return tile


def tint(mask, color):
    return mask.to_surface(setcolor=pygame.Color(color), unsetcolor=(0, 0, 0, 0))


def masked(image, mask):
    image.blit(tint(mask, "white"), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def rounded_stroke(image, points, color, width):
    pygame.draw.lines(image, color, False, points, width)
    for point in points:
        pygame.draw.circle(image, color, point, max(1, width // 2))


@dataclass
class Prop:
    image: pygame.Surface
    rect: pygame.Rect
    depth: int


class CampusArt:
    def __init__(self, size):
        self.surface = pygame.Surface(size)
        self.surface.fill("#304d46")
        self.textures = {kind: make_texture(kind, colors) for kind, colors in PALETTES.items()}
        self.props = []

    def texture(self, kind, mask, origin):
        tile = self.textures[kind]
        image = pygame.Surface(mask.get_size(), pygame.SRCALPHA)
        for y in range(-origin[1] % 96 - 96, image.get_height(), 96):
            for x in range(-origin[0] % 96 - 96, image.get_width(), 96):
                image.blit(tile, (x, y))
        return masked(image, mask)

    def ground(self, kind, mask, bounds):
        if kind == "terrain":
            shadow = tint(mask, "#233c3a")
            self.surface.blit(shadow, bounds.move(4, 13))
            self.surface.blit(tint(mask, "#52684b"), bounds.move(2, 8))
        image = self.texture(kind, mask, bounds.topleft)
        rims = {
            "cliff": ((0, 2), "#a0ad6b", (0, -2), "#645c57"),
            "water": ((0, 3), "#337786", (0, -3), "#8fcbad"),
            "road": ((0, 1), "#ead6b0", (0, -2), "#a8966a"),
            "lawn": ((0, 1), "#b8ca77", (0, -1), "#78944e"),
        }
        if kind == "cliff":
            for height, color in ((9, "#a8977d"), (6, "#988572"), (3, "#7e6f64")):
                face = mask.copy()
                face.erase(mask, (0, -height))
                image.blit(tint(face, color), (0, 0))
        if kind in rims:
            top, top_color, bottom, bottom_color = rims[kind]
            for offset, color in ((top, top_color), (bottom, bottom_color)):
                edge = mask.copy()
                edge.erase(mask, offset)
                image.blit(tint(edge, color), (0, 0))
        self.surface.blit(image, bounds)

    def parking(self, mask, bounds):
        self.surface.blit(tint(mask, "#647b75"), bounds)
        inset = mask.copy()
        for offset in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            inset = inset.overlap_mask(mask, offset)
        self.surface.blit(tint(inset, "#9aa89b"), bounds)

    def trail(self, points, width, water):
        # Use the outer visible edge for collision. The minimum width leaves
        # room for the player's feet even on diagonal sections of a boardwalk.
        width = max(7, width)
        xs, ys = zip(*points)
        bounds = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
        bounds.inflate_ip(width + 4, width + 4)
        local = [(x - bounds.x, y - bounds.y) for x, y in points]
        image = pygame.Surface(bounds.size, pygame.SRCALPHA)
        rounded_stroke(image, local, "#827551", width + 2)
        footprint = pygame.mask.from_surface(image)
        rounded_stroke(image, local, "#ead0a1", width)
        wet = footprint.overlap_mask(water, (-bounds.x, -bounds.y))
        if wet.count():
            deck = pygame.Surface(bounds.size, pygame.SRCALPHA)
            rounded_stroke(deck, local, "white", width)
            boards = wet.overlap_mask(pygame.mask.from_surface(deck), (0, 0))
            image.blit(tint(wet, "#634d3c"), (0, 0))
            image.blit(self.texture("deck", boards, bounds.topleft), (0, 0))
        self.surface.blit(image, bounds)
        return footprint, bounds

    def stroke(self, kind, points, width, fill=None):
        if kind == "planned":
            # Carry the dash phase across corners so the perimeter reads as one outline.
            phase = 0.0
            for start, end in zip(points, points[1:]):
                origin = pygame.Vector2(start)
                segment = pygame.Vector2(end) - origin
                distance = segment.length()
                offset = 0.0
                while offset < distance:
                    boundary = width if phase < width else width * 4
                    span = min(distance - offset, boundary - phase)
                    if phase < width:
                        pygame.draw.line(self.surface, "#f1cf82", origin + segment * (offset / distance),
                                         origin + segment * ((offset + span) / distance), 2)
                    offset += span
                    phase = (phase + span) % (width * 4)
            return
        if fill and len(points) >= 3:
            pygame.draw.polygon(self.surface, fill, points)
        colors = {
            "tread": ("#a08867", "#bea580"),
            "rack": ("#375f61", "#83a8a2"),
        }
        border, light = colors[kind]
        rounded_stroke(self.surface, points, border, width + 2)
        rounded_stroke(self.surface, points, light, width)

    def building(self, mask, bounds, polygons, name, identifier):
        image, rect = draw_building(mask, bounds, polygons, name, identifier)
        height = bounds.y - rect.y
        shadow = tint(mask, (42, 55, 52, 82))
        self.surface.blit(shadow, bounds.move(height // 2 + 3, height // 3 + 2))
        self.props.append(Prop(image, rect, bounds.bottom))

    def tree(self, bounds, identifier):
        rng = Random(identifier)
        x, y = bounds.center
        width = max(9, bounds.width)
        crown = max(8, bounds.height)
        trunk = max(3, min(12, width // 4))
        rect = pygame.Rect(x - width // 2, y - crown - trunk, width, crown + trunk + 2)
        shadow = pygame.Surface((width, max(4, crown // 3)), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (38, 65, 45, 95), shadow.get_rect())
        self.surface.blit(shadow, shadow.get_rect(center=(x + width // 5, y)))
        image = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(image, "#5b493d", (width // 2 - 1, crown - 1, 3, trunk + 2))
        pygame.draw.line(image, "#94754f", (width // 2 - 1, crown), (width // 2 - 1, rect.height - 3))
        outline, shade, mid, highlight = rng.choice((
            ("#31594a", "#3d7351", "#579757", "#89b860"),
            ("#335c47", "#487d4a", "#689c4e", "#9dbf63"),
            ("#365d51", "#498365", "#63a473", "#98c686"),
        ))
        pygame.draw.ellipse(image, outline, (0, 2, width, crown))
        pygame.draw.ellipse(image, shade, (1, 1, width - 2, crown))
        for leaf_x, leaf_y, w, h in ((1, crown // 8, width * 3 // 5, crown * 3 // 5),
                                     (width // 4, 0, width * 2 // 3, crown * 2 // 3),
                                     (width // 2, crown // 4, width // 2 - 1, crown // 2)):
            pygame.draw.ellipse(image, mid, (leaf_x, leaf_y, w, h))
            pygame.draw.ellipse(image, highlight, (leaf_x + 1, leaf_y + 1, max(2, w // 2), max(2, h // 3)))
        for _ in range(width * crown // 50):
            px, py = rng.randrange(1, width - 1), rng.randrange(crown)
            if image.get_at((px, py)) in (pygame.Color(shade), pygame.Color(mid)):
                image.set_at((px, py), highlight if py < crown // 2 else mid)
        self.props.append(Prop(image, rect, y))

    def forest(self, mask, bounds, excluded):
        rng = Random(str(bounds.topleft))
        campus = self.surface.get_rect()
        for row in range(0, bounds.height, 13):
            for column in range(0, bounds.width, 13):
                x = column + rng.randrange(13)
                y = row + rng.randrange(13)
                if x >= bounds.width or y >= bounds.height or not mask.get_at((x, y)):
                    continue
                root = (bounds.x + x, bounds.y + y)
                if not campus.collidepoint(root) or excluded.get_at(root):
                    continue
                width = rng.choice((9, 12, 16, 19, 23, 29))
                tree = pygame.Rect(0, 0, width, rng.randint(width * 2 // 3, width))
                tree.center = root
                self.tree(tree, f"forest-{root}")

    def finish(self):
        self.props.sort(key=lambda prop: prop.depth)
        for prop in self.props:
            self.surface.blit(prop.image, prop.rect)

    def with_actor(self, source, actor):
        """Paint the actor and restore foreground pixels over their silhouette."""
        image = self.surface.subsurface(source).copy()
        rect = actor.rect.move(-source.x, -source.y)
        image.set_clip(rect)
        image.blit(actor.image, rect)
        for prop in self.props:
            if prop.depth > actor.depth and prop.rect.colliderect(actor.rect):
                image.blit(prop.image, prop.rect.move(-source.x, -source.y))
        return image
