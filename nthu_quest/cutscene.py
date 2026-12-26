"""Short scenes that play instead of the game: waking up in room 103, and going back to bed."""
from .strings import label, pace, tr
from collections.abc import Callable
from dataclasses import dataclass
import functools
import math

import pygame

from . import room_art as art
from .achievements import ACHIEVEMENTS
from .audio import duck_music, play_sfx
from .player_art import character_frame
from .portraits import portrait_image
from .progress import TASK_IDS
from .ui_common import cjk_font_path

CHARS_PER_SECOND = 20*pace()
READING_SECONDS = 1.6  # A line stays at least this long after its last character.


@dataclass(frozen=True)
class Line:
    """Words on top of the picture, written out from `start` on."""
    start: float
    text: str
    kind: str = "caption"  # Or "bubble" for a message, "thought", "title" and "small".
    who: str = ""
    at: tuple = (.5, .5)  # Where a bubble points, or the middle of a title, as shares of the picture.

    @property
    def end(self):
        return self.start+(len(self.text)/CHARS_PER_SECOND if self.kind in ("bubble", "thought") else .5)


@dataclass(frozen=True)
class Beat:
    """One shot. `paint` draws it on a rectangle of the screen at a time from 0 to `seconds`."""
    seconds: float
    paint: Callable
    lines: tuple = ()
    sounds: tuple = ()  # (time, name)
    music: tuple = (1.0, 1.0)  # Share of the usual volume at the beginning and at the end.
    fade: float = 0.0  # Seconds in which picture and words go black at the end.

    @property
    def length(self):
        return max([self.seconds, *(line.end+READING_SECONDS for line in self.lines)])


def ease(value):
    value = max(0.0, min(1.0, value))
    return value*value*(3-2*value)


def span(time, start, end):
    """How far `time` has come between two moments, eased, from 0 to 1."""
    return ease((time-start)/(end-start))


class Fonts:
    """Fonts of one scene by height. They must not outlive it: a new game starts pygame afresh."""

    def __init__(self):
        self._sizes = {}

    def __call__(self, size):
        size = max(10, round(size))
        if size not in self._sizes:
            self._sizes[size] = pygame.font.Font(cjk_font_path(), size)
        return self._sizes[size]


def _band(screen, rect, strength=1.0):
    """A dark strip that keeps words readable on a bright picture."""
    band = pygame.Surface(rect.inflate(40, 14).size, pygame.SRCALPHA)
    pygame.draw.rect(band, (10, 18, 22, round(170*strength)), band.get_rect(), border_radius=10)
    screen.blit(band, band.get_rect(center=rect.center))


class Cutscene:
    """Plays beats one after the other. Space or a click goes on, Esc ends the whole scene."""

    SETTLE = .4  # Keys from the loading screen or the last dialogue do not skip anything.

    def __init__(self, beats):
        self.beats = list(beats)
        self.index = 0
        self.time = 0.0
        self.over = not self.beats
        self.font = Fonts()
        self._cue = 0
        self._spoken = 0

    @property
    def beat(self):
        return self.beats[self.index]

    @property
    def length(self):
        return sum(beat.length for beat in self.beats)

    def seek(self, seconds):
        """Jump to a moment, for previews."""
        while not self.over and seconds >= self.beat.length:
            seconds -= self.beat.length
            self.next()
        self.time = seconds

    def next(self):
        if self.index+1 == len(self.beats):
            self.finish()
        else:
            self.index += 1
            self.time, self._cue, self._spoken = 0.0, 0, 0

    def finish(self):
        self.over = True
        duck_music(1.0)

    def handle(self, event):
        if self.index == 0 and self.time < self.SETTLE:
            return
        if event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                self.next()
            elif event.key == pygame.K_ESCAPE:
                self.finish()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.next()

    def update(self, dt):
        if self.over:
            return
        self.time += min(max(0.0, dt), .1)
        beat = self.beat
        while self._cue < len(beat.sounds) and beat.sounds[self._cue][0] <= self.time:
            play_sfx(beat.sounds[self._cue][1])
            self._cue += 1
        for line in beat.lines:
            if line.kind == "thought":
                spoken = min(len(line.text), int(max(0, self.time-line.start)*CHARS_PER_SECOND))
                if spoken > self._spoken:
                    # As in the game's conversations, quick letters do not get a note each.
                    due = spoken//round(pace()) > self._spoken//round(pace())
                    self._spoken = spoken
                    if due and line.text[spoken-1].isalnum():
                        play_sfx(f"voice_{2+ord(line.text[spoken-1]) % 2}")
        first, last = beat.music
        duck_music(first+(last-first)*min(1, self.time/beat.length))
        if self.time >= beat.length:
            self.next()

    def draw(self, screen):
        screen.fill("black")
        w, h = screen.get_size()
        view = pygame.Rect(0, 0, min(w, round(h*16/9)), 0)
        view.h = round(view.w*9/16)
        view.center = w//2, h//2
        old_clip = screen.get_clip()
        screen.set_clip(view)
        self.beat.paint(screen, view, min(self.time, self.beat.length))
        screen.set_clip(old_clip)
        for line in self.beat.lines:
            if self.time >= line.start:
                getattr(self, f"_draw_{line.kind}")(screen, view, line, self.time-line.start)
        if self.beat.fade:
            art.shade(screen, "black", span(self.time, self.beat.length-self.beat.fade, self.beat.length-.05))
        hint = self.font(view.h*.024).render(tr('cutscene.hint'), True, "#a3afb5")
        place = hint.get_rect(topright=(w-round(view.h*.05), round(view.h*.025)))
        if place.colliderect(view):
            _band(screen, place)
        screen.blit(hint, place)

    def _draw_caption(self, screen, view, line, age):
        face = self.font(view.h*.043).render(line.text, True, "#f3f1e6")
        bar = screen.get_height()-view.bottom
        middle = view.bottom+bar//2 if bar > face.get_height()*1.3 else view.bottom-face.get_height()
        place = face.get_rect(center=(view.centerx, middle))
        if middle < view.bottom:
            _band(screen, place, ease(age/.4))
        face.set_alpha(round(255*ease(age/.4)))
        screen.blit(face, place)

    def _draw_bubble(self, screen, view, line, age):
        """A chat message that pops up beside whoever reads it."""
        name, words = self.font(view.h*.034), self.font(view.h*.044)
        pad = round(view.h*.024)
        box = pygame.Rect(0, 0, max(name.size(line.who)[0], words.size(line.text)[0])+2*pad,
                          name.get_height()+words.get_height()+round(1.5*pad))
        tip = view.x+round(view.w*line.at[0]), view.y+round(view.h*line.at[1])
        box.midleft = tip[0]+round(view.w*.05), tip[1]-round(view.h*.08)
        box.clamp_ip(view.inflate(-20, -20))
        grow = ease(age/.18)
        if grow < 1:
            shown = box.copy()
            shown.w, shown.h = round(box.w*grow), round(box.h*grow)
            shown.bottomleft = box.bottomleft
            pygame.draw.rect(screen, "#fffdf3", shown, border_radius=14)
            return
        pygame.draw.polygon(screen, "#fffdf3", [tip, (box.x+pad//2, box.centery), (box.x+2*pad, box.bottom-4)])
        pygame.draw.rect(screen, "#fffdf3", box, border_radius=16)
        pygame.draw.rect(screen, "#789d86", box, 3, border_radius=16)
        screen.blit(name.render(line.who, True, "#5a7364"), (box.x+pad, box.y+round(pad*.6)))
        said = line.text[:int((age-.18)*CHARS_PER_SECOND)+1]
        screen.blit(words.render(said, True, "#183c34"), (box.x+pad, box.y+round(pad*.8)+name.get_height()))

    def _draw_thought(self, screen, view, line, age):
        """The box of the game's own conversations, at the foot of the picture."""
        height = round(view.h*.2)
        box = pygame.Rect(view.x+round(view.w*.05), view.bottom-height-round(view.h*.05), round(view.w*.9), height)
        pygame.draw.rect(screen, "#160c07", box.inflate(6, 6), border_radius=4)
        pygame.draw.rect(screen, "#361c0c", box, border_radius=3)
        pygame.draw.rect(screen, "#c8964c", box, 3, border_radius=3)
        side = height-round(height*.2)
        frame = pygame.Rect(box.x+(height-side)//2, box.y+(height-side)//2, side, side)
        screen.blit(portrait_image("protagonist", (side-6, side-6)), frame.inflate(-6, -6))
        pygame.draw.rect(screen, "#c8964c", frame, 2)
        x = frame.right+round(height*.16)
        screen.blit(self.font(view.h*.03).render(line.who, True, "#f2cc77"), (x, box.y+round(height*.13)))
        words = self.font(view.h*.046)
        while words.size(line.text)[0] > box.right-x-12 and words.get_height() > 14:
            words = self.font(words.get_height()*2//3)
        said = line.text[:int(age*CHARS_PER_SECOND)+1]
        screen.blit(words.render(said, True, "#faf4e8"), (x, box.y+round(height*.45)))

    def _draw_title(self, screen, view, line, age, *, size=.13, color="#ffe9a8", around=8):
        font = self.font(view.h*size)
        middle = view.x+round(view.w*line.at[0]), view.y+round(view.h*line.at[1])
        face, edge = font.render(line.text, True, color), font.render(line.text, True, "#1b2c38")
        reach = max(1, round(view.h*size*.035))
        image = pygame.Surface((face.get_width()+4*reach, face.get_height()+4*reach), pygame.SRCALPHA)
        sides = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1))
        for dx, dy in (*sides[:around], (0, 2)):
            image.blit(edge, (2*reach+dx*reach, 2*reach+dy*reach))
        image.blit(face, (2*reach, 2*reach))
        image.set_alpha(round(255*ease(age/.6)))
        screen.blit(image, image.get_rect(center=(middle[0], middle[1]-round((1-ease(age/.6))*view.h*.02))))

    def _draw_small(self, screen, view, line, age):
        self._draw_title(screen, view, line, age, size=.05, color="#f4f7f4", around=0)


def on_stage(picture):
    """Turn a function that gives 640 x 360 pixels into one that paints them on the screen."""
    def paint(screen, view, time):
        screen.blit(pygame.transform.scale(picture(time), view.size), view)
    return paint


# ------------------------------------------------------------------ opening

def _flicker(time, start, seconds):
    """Whether a worn-out tube is dark at the moment."""
    age = time-start
    return 0 <= age < seconds and int(age*17) % 5 in (0, 1, 3)


def opening():
    """The third alarm, a tube that already gives up, and a reminder of the first class."""
    def alarm(time):
        stage = art.room(tube=False).copy()
        art.sleeper(stage, breath=int(time*1.2) % 2)
        art.shade(stage, "#0b1226", .78)
        ringing = .3 < time < 1.1 or 1.7 < time < 2.5
        shake = (int(time*40) % 2) if ringing else 0
        pygame.draw.rect(stage, "#e9fbff", (22+shake, 38, 4, 2))
        art.glow(stage, (24, 38), 28, "#7fc4e8", .8 if ringing else .45)
        view = art.camera(stage, (30, 36), 2.4)
        art.eyelids(view, .5*span(time, .8, 1.4)*(1-span(time, 2.0, 2.3))+.62*span(time, 2.6, 3.3))
        return view

    def wake(time):
        dark = _flicker(time, 1.7, .9)
        stage = art.room(tube=not dark).copy()
        art.sleeper(stage, awake=True)
        art.shade(stage, "#0b1226", .5*(1-span(time, 0, 1.4))+(.14 if dark else 0))
        if not dark:
            art.glow(stage, art.TUBE, 46, "#fff3b8", .5)
        view = art.camera(stage, (30, 36), 2.4-1.4*span(time, .1, 1.6))
        art.eyelids(view, .62+.5*span(time, 0, 1.2))
        return view

    def message(time):
        stage = art.room().copy()
        if time < .25:
            art.sleeper(stage, awake=True)
        else:
            art.sitting_up(stage, lift=round(4*math.sin(math.pi*min(1, (time-.25)/.25))))
            if .4 < time < 1.5:  # An exclamation mark over the head.
                pygame.draw.rect(stage, "#d9482b", (26, 10, 2, 6))
                pygame.draw.rect(stage, "#d9482b", (26, 17, 2, 2))
        art.glow(stage, art.TUBE, 40, "#fff3b8", .25)
        return art.camera(stage, (0, 0), 1)

    def climb(time):
        stage = art.room().copy()
        art.empty_bed(stage)
        down = span(time, .2, 1.7)
        if time < 1.8:
            step = int(time*7) % 4 if .2 < time < 1.7 else 0
            art.stand(stage, art.casual("player", step, 2), art.LADDER+1, art.MATTRESS+(art.FLOOR-art.MATTRESS)*down)
        elif time < 2.5:
            art.stand(stage, art.casual("player", int(time*8) % 4, 1, flip=True), art.LADDER+1-14*span(time, 1.8, 2.5))
        else:  # The backpack was waiting beside the desk.
            art.stand(stage, character_frame("player"), art.LADDER-13)
        art.glow(stage, art.TUBE, 40, "#fff3b8", .25)
        return art.camera(stage, (60, 56), 1+.35*span(time, 1.4, 3))

    def ready(time, zoom=1.35):
        stage = art.room().copy()
        art.empty_bed(stage)
        art.stand(stage, character_frame("player"), art.LADDER-13)
        art.glow(stage, art.TUBE, 40, "#fff3b8", .25)
        return art.camera(stage, (60, 56), zoom)

    def title(time):
        view = ready(time, 1.35-.35*span(time, 0, 1.6))
        art.shade(view, "#0b1a22", .5*span(time, 0, .8))
        return view

    return Cutscene((
        Beat(3.5, on_stage(alarm), (Line(.9, tr('cutscene.alarm')),), ((.3, "buzz"), (1.7, "buzz")), (.0, .25)),
        Beat(3.6, on_stage(wake), (Line(1.9, tr('cutscene.tube')),), ((1.7, "switch"), (2.1, "switch"), (2.5, "switch")), (.25, .7)),
        Beat(3.6, on_stage(message), (Line(.7, tr('cutscene.reminder'), "bubble", label("室友阿翰"), (.215, .36)),),
             ((.6, "message"),), (.7, 1)),
        Beat(3.0, on_stage(climb)),
        Beat(3.4, on_stage(ready), (Line(.3, tr('cutscene.plan'), "thought", tr('cutscene.inner_voice')),)),
        Beat(3.8, on_stage(title), (Line(.4, tr('cutscene.title'), "title", at=(.5, .3)),
                                    Line(1.0, tr('progress.init_world_01'), "small", at=(.5, .45))), fade=.8),
    ))


# ------------------------------------------------------------------- ending

class Album:
    """The notebook bought for the Chinese class, now with a photograph for every errand."""
    PER_PAGE = 2
    TILTS = 4, -5, -3, 5

    def __init__(self, photos, note):
        self.photos = photos  # (title, time, picture or None), in the order they happened.
        self.note = note  # Lines for the empty half of the last page.
        self.font = Fonts()
        self._cards = {}
        self._paper = pygame.Surface((0, 0))

    def _card(self, number, width):
        key = number, width
        if key not in self._cards:
            title, when, picture = self.photos[number]
            picture = picture() if callable(picture) else picture
            edge = round(width*.05)
            shot = pygame.Rect(edge, edge, width-2*edge, round((width-2*edge)*2/3))
            card = pygame.Surface((width, shot.bottom+round(width*.21)), pygame.SRCALPHA)
            card.fill("#fffdf6")
            card.fill("#c9d4c6", shot)
            if picture is not None:
                card.blit(pygame.transform.scale(picture, shot.size), shot)
            pygame.draw.rect(card, "#cdc6b2", card.get_rect(), max(1, width//160))
            card.blit(self.font(width*.075).render(title, True, "#3a4b44"), (edge, shot.bottom+round(width*.025)))
            card.blit(self.font(width*.052).render(when, True, "#84918a"), (edge, shot.bottom+round(width*.125)))
            self._cards[key] = pygame.transform.rotozoom(card, self.TILTS[number % len(self.TILTS)], 1)
        return self._cards[key]

    def _page(self, size):
        if self._paper.get_size() == size:
            return self._paper
        w, h = size
        self._paper = page = pygame.Surface(size)
        page.fill("#6b4a33")
        for y in range(0, h, max(8, h//15)):
            pygame.draw.line(page, "#5f412c", (0, y), (w, y), 3)
        paper = pygame.Rect(round(w*.05), round(h*.05), round(w*.9), round(h*.9))
        pygame.draw.rect(page, "#4d3423", paper.move(6, 8), border_radius=12)
        pygame.draw.rect(page, "#f7f1de", paper, border_radius=12)
        for y in range(paper.y+round(h*.09), paper.bottom-10, max(8, round(h*.07))):
            pygame.draw.line(page, "#cfd9d6", (paper.x+round(w*.02), y), (paper.right-round(w*.02), y), 2)
        pygame.draw.line(page, "#d8a2a0", (w//2, paper.y), (w//2, paper.bottom-1), 3)
        for y in range(paper.y+round(h*.05), paper.bottom-10, max(10, round(h*.085))):
            pygame.draw.circle(page, "#8a8f8c", (w//2, y), max(3, round(h*.009)))
        return page

    def beat(self, number):
        """Add one photograph, on a fresh page when the last one is full."""
        first = number-number % self.PER_PAGE

        def paint(screen, view, time):
            turn = span(time, 0, .35) if number == first else 1.0
            if number and turn < 1:
                self._spread(screen, view, first-self.PER_PAGE, first-1, 0, 1)
            self._spread(screen, view, first, number, round((1-turn)*view.w), span(time, .15, .5))
        return Beat(1.5 if number < len(self.photos)-1 else 2.4, paint, sounds=((.35, "action"),), music=(.75, .75))

    def _spread(self, screen, view, first, last, shift, landing):
        """One page with its photographs; the newest is still coming down."""
        screen.blit(self._page(view.size), view.move(shift, 0))
        for number in range(max(0, first), last+1):
            card = self._card(number, round(view.w*.38))
            middle = view.x+shift+round(view.w*(.275 if number % 2 == 0 else .725)), view.y+round(view.h*(.47 if number % 2 == 0 else .53))
            if number == last and landing < 1:
                card = pygame.transform.rotozoom(card, 0, 1.25-.25*landing)
                card.set_alpha(round(255*landing))
            screen.blit(card, card.get_rect(center=middle))
        if last == len(self.photos)-1 and last % self.PER_PAGE == 0:
            for i, text in enumerate(self.note):
                ink = self.font(view.h*.05).render(text, True, "#4a5f86")
                ink.set_alpha(round(255*landing))
                screen.blit(ink, (view.x+shift+round(view.w*.56), view.y+round(view.h*(.33+.14*i))))


def ending(progress, take_photo):
    """The same room in the evening. `take_photo(task)` gives a picture of the place, or None."""
    done = sorted((task for task in TASK_IDS if task in progress.completed_at),
                  key=lambda task: (progress.completed_at[task], TASK_IDS.index(task)))
    album = Album([(progress.task(task).title, progress.clock_label(progress.completed_at[task]),
                    functools.partial(take_photo, task)) for task in done],
                  (tr('cutscene.note_01'), tr('cutscene.note_02', count=len(progress.achievements), total=len(ACHIEVEMENTS)),
                   tr('cutscene.note_04') if len(progress.achievements) == len(ACHIEVEMENTS) else tr('cutscene.note_03')))
    day = progress.minutes//1440+1

    def evening(stage, lamp=.8, dark=.46):
        art.shade(stage, "#0d1630", dark)
        art.glow(stage, art.DESK_LAMP, 32, "#ffcf7a", lamp)

    def desk(time):
        stage = art.room(night=True, tube=False).copy()
        art.empty_bed(stage)
        art.chair(stage)
        nod = int(time*2.2) % 4 == 3
        art.stand(stage, art.casual("classroom", 3, 1, flip=True), 46, art.FLOOR-2+nod)
        pygame.draw.rect(stage, "#ffffff", (32, 59, 8, 1))
        evening(stage)
        view = art.camera(stage, (44, 58), 1.25-.25*span(time, .2, 2.6))
        art.shade(view, "black", 1-span(time, 0, 1.0))
        return view

    def lamp(time):
        dark = time < 1.0 or _flicker(time, 1.0, .8)
        stage = art.room(night=True, tube=not dark).copy()
        art.empty_bed(stage)
        art.chair(stage)
        if time < 1.9:
            art.stand(stage, art.casual("classroom", 3, 1, flip=True), 46, art.FLOOR-2)
        else:
            art.stand(stage, art.casual("player", 0, 1), 55, art.FLOOR-round(3*math.sin(math.pi*min(1, (time-1.9)/.25))))
        evening(stage, lamp=.8 if dark else .3, dark=.46 if dark else .06)
        if not dark:
            art.glow(stage, art.TUBE, 80, "#fff0b0", .4)
        return art.camera(stage, (0, 0), 1)

    def to_bed(time):
        stage = art.room(night=True).copy()
        art.empty_bed(stage)
        art.chair(stage)
        up = span(time, .8, 2.3)
        if time < .8:
            art.stand(stage, art.casual("player", int(time*8) % 4, 1), 55+(art.LADDER-54)*span(time, 0, .8))
        elif time < 2.5:
            step = int(time*7) % 4 if time < 2.3 else 0
            art.stand(stage, art.casual("player", step, 2), art.LADDER+1, art.FLOOR-(art.FLOOR-art.MATTRESS)*up)
        else:
            art.sitting_up(stage)
        evening(stage, lamp=.3, dark=.06)
        art.glow(stage, art.TUBE, 80, "#fff0b0", .4)
        return art.camera(stage, (0, 0), 1)

    def sleep(time):
        stage = art.room(night=True, tube=False).copy()
        art.chair(stage)
        art.sleeper(stage, awake=time < 1.1, breath=int(time*.9) % 2)
        art.shade(stage, "#0a1128", .68)
        art.glow(stage, (98, 32), 44, "#5f7fc4", .5)
        if time > 1.6:
            art.snore(stage, time-1.6)
        view = art.camera(stage, (40, 40), 1+.7*span(time, .4, 5.2))
        art.eyelids(view, 1.1-1.1*span(time, 3.0, 4.6))
        return view

    def black(screen, view, time):
        screen.fill("#05080e", view)

    return Cutscene((
        Beat(3.8, on_stage(desk), (Line(1.0, tr('cutscene.evening', day=day)),), music=(1, .75)),
        *(album.beat(number) for number in range(len(album.photos))),
        Beat(4.0, on_stage(lamp), (Line(2.1, tr('cutscene.repaired'), "bubble", label("室友小凱"), (.38, .62)),),
             ((1.0, "switch"), (1.35, "switch"), (1.8, "switch"), (2.0, "message")), (.75, .75)),
        Beat(3.1, on_stage(to_bed), music=(.75, .5)),
        Beat(6.2, on_stage(sleep), (Line(4.0, tr('cutscene.good_night'), "small"),), ((.0, "switch"),), (.5, .2), fade=.5),
        Beat(6.0, black, (Line(.3, tr('cutscene.title'), "title", at=(.5, .32)),
                          Line(1.0, tr('cutscene.made_by'), "small", at=(.5, .54)),
                          Line(1.4, tr('cutscene.course'), "small", at=(.5, .64)),
                          Line(1.8, tr('cutscene.thanks'), "small", at=(.5, .74))), music=(.2, .8), fade=.6),
    ))
