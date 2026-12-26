"""Draws a form of the phone: radio buttons, check boxes, a code to copy and what comes next."""
from .strings import tr
from functools import lru_cache
from random import Random

import pygame

from .phone_art import GOLD, INK, MUTED, NAVY, scrollbar

TEAL, DONE, BAD, FOCUS = "#15746f", "#1d7a5a", "#b3392c", "#ce862b"
# Five by seven pixels each. A 1 stands on a base and a 7 leans, so nobody mixes them up.
DIGITS = {digit: rows.split() for digit, rows in {
    "0": "01110 11011 11011 11011 11011 11011 01110", "1": "00110 01110 11110 00110 00110 00110 11111",
    "2": "11110 00011 00011 01110 11000 11000 11111", "3": "11110 00011 00011 01110 00011 00011 11110",
    "4": "00011 00111 01111 11011 11111 00011 00011", "5": "11111 11000 11110 00011 00011 11011 01110",
    "6": "01110 11000 11000 11110 11011 11011 01110", "7": "11111 00011 00011 00110 00110 01100 01100",
    "8": "01110 11011 11011 01110 11011 11011 01110", "9": "01110 11011 11011 01111 00011 00011 01110",
}.items()}
CHIP, STACKED, BOX, CODE = 33, 31, 34, 38  # Heights of the four kinds of answers.
GAP = 7


def _tick(screen, center, color, size=5):
    x, y = center
    pygame.draw.lines(screen, color, False, [(x-size, y), (x-1, y+size-1), (x+size, y-size+1)], 2)


def _answer(screen, t, rect, text, chosen, focused, hovered, *, box=False):
    fill = "#d6efe6" if chosen and not box else "#fff0c9" if focused else "#e1f3f6" if hovered else "#ffffff"
    edge = FOCUS if focused else TEAL if chosen and not box else "#4e9da3" if hovered else "#cedae3"
    pygame.draw.rect(screen, fill, rect, border_radius=10)
    pygame.draw.rect(screen, edge, rect, 2 if focused or chosen and not box else 1, border_radius=10)
    mark = rect.x+17, rect.centery
    if box:
        square = pygame.Rect(0, 0, 16, 16)
        square.center = mark
        pygame.draw.rect(screen, TEAL if chosen else "#ffffff", square, border_radius=4)
        pygame.draw.rect(screen, TEAL if chosen else "#8fa2b1", square, 2, border_radius=4)
        if chosen:
            _tick(screen, mark, "white")
    else:
        pygame.draw.circle(screen, TEAL if chosen else "#8fa2b1", mark, 7, 2)
        if chosen:
            pygame.draw.circle(screen, TEAL, mark, 4)
    size = next((size for size in (14, 13, 12) if t.font(size).size(text)[0] <= rect.w-36), 11)
    image = t.image(t.fit(text, rect.w-36, size), size, INK)
    screen.blit(image, image.get_rect(midleft=(rect.x+30, rect.centery)))


@lru_cache(maxsize=8)
def _code_picture(code, width, height):
    """Slightly crooked digits on scribbled paper, as if a machine were not supposed to read them."""
    rng = Random(code)
    picture = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(picture, "#dfe7d8", picture.get_rect(), border_radius=6)
    for _ in range(6):
        ends = [(rng.randint(3, width-4), rng.randint(3, height-4)) for _ in range(2)]
        pygame.draw.line(picture, "#c3d0bd", *ends)
    dot = max(2, height*3//5//7)
    for i, digit in enumerate(code):
        image = pygame.Surface((5*dot, 7*dot), pygame.SRCALPHA)
        for y, row in enumerate(DIGITS[digit]):
            for x, ink in enumerate(row):
                if ink == "1":
                    image.fill("#35555f", (x*dot, y*dot, dot, dot))
        image = pygame.transform.rotate(image, rng.randint(-7, 7))
        picture.blit(image, image.get_rect(center=(round((i+.6)*width/(len(code)+.2)), height//2+rng.randint(-2, 2))))
    return picture


def _row_height(row, t):
    question = row.question
    if question is None:
        return 48
    note = t.scaled_size(11)+4 if row.problem and not question.label else 0
    if question.code:
        return CODE+12+note
    if question.check_box:
        return BOX+12+note
    count = len(question.answers)
    return 27+(count*(STACKED+GAP) if question.stacked else CHIP+GAP)+3


def draw_form(screen, content, t, view, index, hovered, pulse):
    """Draw the page, keeping the focused row in sight.

    Returns ((rect, option index) for the mouse, whether the page scrolls)."""
    form, options = view.form, view.options
    card_h = 23+len(form.card)*21 if form.card else 0
    banner = t.wrap(form.banner[1], content.w-24, 14) if form.banner else ()
    banner_h = 100+len(banner)*t.line_height(14) if form.banner else 0
    steps_h = 30+len(form.steps)*27 if form.steps else 0
    tops, needed = [], card_h+banner_h
    for row in form.rows:
        needed += steps_h if row.question is None else 0  # What comes next stands above the button.
        tops.append(needed)
        needed += _row_height(row, t)
    if not form.rows:
        needed += steps_h
    # With room to spare the button sits at the bottom of the screen.
    spare = max(0, content.h-needed)
    offset = 0
    if needed > content.h:
        focused = form.row_at(index)
        middle = tops[form.rows.index(focused)]+_row_height(focused, t)//2 if focused is not None else 0
        offset = max(0, min(needed-content.h, middle-content.h//2))
    old_clip = screen.get_clip()
    screen.set_clip(content.inflate(8, 4).clip(old_clip))
    width = content.w-(12 if needed > content.h else 0)
    x, y = content.x, content.y-offset
    hitboxes = []

    def option(rect, number):
        visible = rect.clip(content)
        if visible.h > 6:
            hitboxes.append((visible, number))

    if form.card:
        card = pygame.Rect(x, y, width, card_h-9)
        pygame.draw.rect(screen, "#e3ebe6", card, border_radius=11)
        pygame.draw.rect(screen, "#c3d3ca", card, 1, border_radius=11)
        tag = t.image(tr('phone_form.filled_in'), 11, DONE)
        screen.blit(tag, tag.get_rect(midright=(card.right-12, card.centery)))
        room = card.w-tag.get_width()-54
        _tick(screen, (card.right-tag.get_width()-24, card.centery), DONE)
        for i, line in enumerate(form.card):
            size = t.shrink(line, room, 13, 11)
            t.draw(screen, t.fit(line, room, size), (card.x+12, card.y+6+i*21), size, INK)
        y += card_h
    if form.banner:
        middle = content.x+width//2, y+34
        pygame.draw.circle(screen, "#d6efe6", middle, 28)
        pygame.draw.circle(screen, TEAL, middle, 21)
        pygame.draw.lines(screen, "white", False, [(middle[0]-10, middle[1]), (middle[0]-2, middle[1]+8), (middle[0]+11, middle[1]-7)], 4)
        title = t.image(form.banner[0], 17, INK)
        screen.blit(title, title.get_rect(midtop=(middle[0], y+68)))
        for i, line in enumerate(banner):
            t.draw(screen, line, (x+12, y+98+i*t.line_height(14)), 14, INK)
        y += banner_h

    number, focused = 0, form.row_at(index)
    for row in form.rows:
        question = row.question
        if question is None:
            continue
        height = _row_height(row, t)
        number += bool(question.label)
        top = y
        if question.label:
            badge = x+10, y+10
            color = BAD if row.problem else DONE if question.answered else FOCUS if row is focused else "#9aa9b5"
            pygame.draw.circle(screen, color, badge, 10)
            if question.answered and not row.problem:
                _tick(screen, badge, "white")
            else:
                digit = t.image(str(number), 11, "white")
                screen.blit(digit, digit.get_rect(center=badge))
            title = t.image(question.label, 14, INK)
            screen.blit(title, title.get_rect(midleft=(x+27, y+10)))
            if row.problem:
                image = t.image(t.fit(row.problem, width-title.get_width()-40, 11), 11, BAD)
                screen.blit(image, image.get_rect(midright=(x+width, y+10)))
            top += 27
        if question.code:
            screen.blit(_code_picture(question.code, 92, CODE), (x, top))
            for i in range(len(question.code)):
                cell = pygame.Rect(x+108+i*41, top, 35, CODE)
                current = index == row.first+i
                pygame.draw.rect(screen, "#fff0c9" if current else "#e1f3f6" if hovered(cell) else "#ffffff", cell, border_radius=8)
                pygame.draw.rect(screen, FOCUS if current else BAD if row.problem else "#cedae3", cell,
                                 2 if current or row.problem else 1, border_radius=8)
                if i < len(question.value):
                    digit = t.image(question.value[i], 18, INK)
                    screen.blit(digit, digit.get_rect(center=cell.center))
                elif current and int(pulse*2) % 2 == 0:
                    screen.fill(INK, (cell.centerx-1, cell.y+9, 2, 20))
                option(cell, row.first+i)
        elif question.check_box:
            box = pygame.Rect(x, top, width, BOX)
            _answer(screen, t, box, question.answers[0][0], question.answered, index == row.first, hovered(box), box=True)
            if question.link:
                focus = index == row.first+1
                link = t.image(question.link[0], 11, NAVY if focus else TEAL)
                place = link.get_rect(midright=(box.right-13, box.centery))
                if focus:
                    pygame.draw.rect(screen, GOLD, place.inflate(12, 8), border_radius=7)
                pygame.draw.line(screen, TEAL, place.bottomleft, place.bottomright)
                screen.blit(link, place)
                option(place.inflate(16, 14), row.first+1)
            option(box, row.first)
        elif not question.answers:
            blank = pygame.Rect(x, top, width, CHIP)
            pygame.draw.rect(screen, "#e6ecf0", blank, border_radius=10)
            hint = t.image(tr('phone_form.earlier'), 12, MUTED)
            screen.blit(hint, hint.get_rect(midleft=(blank.x+13, blank.centery)))
        else:
            count = len(question.answers)
            cell_w = width if question.stacked else (width-GAP*(count-1))//count
            for i, (text, value) in enumerate(question.answers):
                rect = (pygame.Rect(x, top+i*(STACKED+GAP), cell_w, STACKED) if question.stacked
                        else pygame.Rect(x+i*(cell_w+GAP), top, cell_w, CHIP))
                _answer(screen, t, rect, text, question.value == value, index == row.first+i, hovered(rect))
                option(rect, row.first+i)
        if row.problem and not question.label:
            t.draw(screen, t.fit(row.problem, width-8, 11), (x+4, y+height-12-t.scaled_size(11)), 11, BAD)
        y += height

    if form.steps:
        t.draw(screen, tr('phone_form.steps'), (x, y+2), 13, MUTED)
        y += 30
        for i, (text, state) in enumerate(form.steps):
            dot = x+10, y+9
            if i < len(form.steps)-1:
                pygame.draw.line(screen, "#b9c8d3", dot, (dot[0], dot[1]+27), 2)
            pygame.draw.circle(screen, {"done": DONE, "now": FOCUS}.get(state, "#ffffff"), dot, 7)
            pygame.draw.circle(screen, {"done": DONE, "now": FOCUS}.get(state, "#9aa9b5"), dot, 7, 2)
            t.draw(screen, t.fit(text, width-30, 13), (x+27, y-2), 13, INK if state == "now" else MUTED)
            y += 27
    if form.rows:
        row = form.rows[-1]
        button = pygame.Rect(x, y+spare, width, 42)
        ready = not form.missing
        pygame.draw.rect(screen, "#0f544f" if ready else "#97a8b3", button.move(0, 3), border_radius=12)
        pygame.draw.rect(screen, ("#1b8a83" if hovered(button) else TEAL) if ready else "#b6c4cd", button, border_radius=12)
        if index == row.first:
            pygame.draw.rect(screen, GOLD, button, 3, border_radius=12)
        label = t.image(options[row.first].label, 16, "white")
        screen.blit(label, label.get_rect(center=button.center))
        option(button.inflate(0, 6), row.first)
    screen.set_clip(old_clip)
    if needed > content.h:
        scrollbar(screen, pygame.Rect(content.right-5, content.y, 5, content.h), offset, content.h, needed)
    return hitboxes, needed > content.h


def draw_count(screen, header, t, form):
    """How much is left, in the corner of the app header."""
    if form.problems:
        text = tr('phone_form.to_fix', count=form.problems)
    elif form.missing:
        text = tr('phone_form.left', count=form.missing)
    elif form.rows:
        text = tr('phone_form.ready')
    else:
        return
    label = t.image(text, 11, NAVY)
    pill = label.get_rect().inflate(16, 8)
    pill.topright = header.right-12, header.y+8
    pygame.draw.rect(screen, GOLD, pill, border_radius=9)
    screen.blit(label, label.get_rect(center=pill.center))
