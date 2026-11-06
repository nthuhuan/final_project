"""Paint the SVG footprints as a low-resolution, three-quarter campus scene."""
from dataclasses import dataclass
from random import Random

import pygame


# Each texture is a repeatable hand-sized patch in world pixels.
PALETTES = {
    "terrain": ("#83a358", "#73924e", "#95b662"),
    "lawn": ("#9db85e", "#87a653", "#b4c976"),
    "road": ("#d6bd95", "#c5a782", "#e4cda8"),
    "cliff": ("#789153", "#687d4b", "#9ba769"),
    "water": ("#4ba1aa", "#3b8799", "#79c4bc"),
    "roof": ("#617fa0", "#53708e", "#7794b2"),
    "slate": ("#73839a", "#647187", "#889db0"),
    "tile": ("#a06f5d", "#8c5f55", "#b28067"),
    "purple": ("#77649a", "#665285", "#9885b3"),
}


def make_texture(kind, colors):
    rng = Random(kind)
    base, dark, light = colors
    tile = pygame.Surface((96, 96), pygame.SRCALPHA)
    tile.fill(base)
    if kind in ("roof", "slate", "tile", "purple"):
        for y in range(0, 96, 6):
            pygame.draw.line(tile, dark, (0, y), (95, y))
            for x in range((y // 6 % 2) * 6, 96, 12):
                pygame.draw.line(tile, dark, (x, y), (x, y + 5))
                pygame.draw.line(tile, light, (x + 1, y + 1), (x + 7, y + 1))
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
            "trail": ("#827551", "#ead0a1"),
            "tread": ("#a08867", "#bea580"),
            "rack": ("#375f61", "#83a8a2"),
        }
        border, light = colors[kind]
        for color, thickness in ((border, width + 2), (light, width)):
            pygame.draw.lines(self.surface, color, False, points, thickness)
            for point in points:
                pygame.draw.circle(self.surface, color, point, max(1, thickness // 2))

    def building(self, mask, bounds, name, identifier):
        rng = Random(identifier)
        height = max(7, min(24, round(min(bounds.size) * 0.35)))
        slant = height // 5
        roof_bounds = bounds.move(-slant, -height)
        rect = bounds.union(roof_bounds)
        silhouette = pygame.Mask(rect.size)
        for y in range(height + 1):
            silhouette.draw(mask, (round(slant * y / height), y))
        shadow = tint(silhouette, (42, 55, 52, 78))
        self.surface.blit(shadow, rect.move(height // 2 + 4, height // 2 + 3))

        walls = pygame.Surface(rect.size, pygame.SRCALPHA)
        walls.fill("#dbd3b6")
        for y in range(2, rect.height, 7):
            pygame.draw.line(walls, "#b9b298", (0, y + 5), (rect.width, y + 5))
            for x in range(2, rect.width, 7):
                pygame.draw.rect(walls, "#526f7d", (x, y, 4, 4))
                pygame.draw.line(walls, "#92b5b4", (x, y), (x + 3, y))
        image = masked(walls, silhouette)
        shade = silhouette.copy()
        shade.erase(silhouette, (-4, 0))
        image.blit(tint(shade, (55, 64, 83, 72)), (0, 0))
        base_trim = silhouette.copy()
        base_trim.erase(silhouette, (0, -2))
        image.blit(tint(base_trim, "#687775"), (0, 0))

        roof = ("purple" if name == "第四綜合大樓" else
                "slate" if name == "新齋" else rng.choice(("roof", "roof", "slate", "tile")))
        image.blit(self.texture(roof, mask, roof_bounds.topleft), (0, 0))
        for offset, color in (((1, 1), "#b6c6c9"), ((-1, -1), "#374f69")):
            edge = mask.copy()
            edge.erase(mask, offset)
            image.blit(tint(edge, color), (0, 0))
        # Rooftop utility boxes, only where their full rectangle fits.
        if min(bounds.size) >= 24:
            fixture = pygame.Mask((9, 7), fill=True)
            for _ in range(min(6, bounds.width * bounds.height // 1100)):
                x, y = rng.randrange(4, bounds.width - 13), rng.randrange(4, bounds.height - 11)
                if mask.overlap_area(fixture, (x, y)) == fixture.count():
                    pygame.draw.rect(image, "#455b70", (x, y + 1, 9, 6))
                    pygame.draw.rect(image, "#b8c5c3", (x, y, 8, 4))
                    pygame.draw.line(image, "#839998", (x + 1, y + 2), (x + 6, y + 2))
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
        pygame.draw.ellipse(image, outline, (0, 1, width, crown + 2))
        pygame.draw.ellipse(image, shade, (1, 1, width - 2, crown))
        pygame.draw.ellipse(image, mid, (1, 0, width * 2 // 3, crown * 3 // 4))
        pygame.draw.ellipse(image, mid, (width // 3, crown // 6, width * 2 // 3 - 1, crown // 2))
        pygame.draw.ellipse(image, highlight, (width // 7, crown // 7, width // 3, max(2, crown // 4)))
        for _ in range(width * crown // 50):
            px, py = rng.randrange(1, width - 1), rng.randrange(crown)
            if image.get_at((px, py)) in (pygame.Color(shade), pygame.Color(mid)):
                image.set_at((px, py), highlight if py < crown // 2 else mid)
        self.props.append(Prop(image, rect, y))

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
