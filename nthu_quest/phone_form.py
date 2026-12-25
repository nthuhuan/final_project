"""Forms on the phone: every question on one page, answered and corrected in place."""
from .strings import tr
from collections.abc import Callable
from dataclasses import dataclass, field

import pygame

from .text_input import DIGIT_KEYS


@dataclass
class Question:
    """`answers` pairs a text with the value it stands for. A single one makes a check box."""
    id: str
    label: str
    answers: tuple
    value: object  # None while there is no answer.
    answer: Callable  # Stores a new value.
    code: str = ""  # Digits shown as a picture, to be typed into boxes of their own.
    stacked: bool = False  # Long answers go below each other.
    link: tuple = ()  # (text, action) beside a check box.

    @property
    def answered(self):
        return len(self.value) == len(self.code) if self.code else self.value is not None

    @property
    def check_box(self):
        return len(self.answers) == 1


@dataclass
class Row:
    question: Question | None  # None for the button at the end.
    first: int  # Index of its first option on the page.
    count: int
    problem: str = ""

    @property
    def open(self):
        return self.question is not None and bool(self.problem or not self.question.answered) and self.count > 0


@dataclass
class Form:
    card: tuple = ()  # Lines about the applicant, which nobody has to fill in.
    rows: list = field(default_factory=list)
    steps: tuple = ()  # (text, "done", "now" or "later") for what follows the form.
    banner: tuple = ()  # (title, text) once there is nothing left to fill in.

    @property
    def missing(self):
        return sum(row.question is not None and not row.question.answered for row in self.rows)

    @property
    def problems(self):
        return sum(bool(row.problem) for row in self.rows)

    def row_at(self, index):
        return next((row for row in self.rows if row.first <= index < row.first+row.count), None)

    def code_row(self, index=None):
        """The row with the code to type, provided that `index` is one of its boxes."""
        return next((row for row in self.rows if row.question is not None and row.question.code
                     and (index is None or row.first <= index < row.first+row.count)), None)


def form_view(phone, title, subtitle, card, questions, button, check, send, steps=()):
    """One page with all questions. `check` gives what is wrong by question id, `send` files the form."""
    from .phone import Option, PhoneView
    options, rows = [], []
    for question in questions:
        first = len(options)
        if question.code:
            options.extend(Option("", lambda question=question: phone.leave_code(question)) for _ in question.code)
        for text, value in question.answers:
            options.append(Option(text, lambda question=question, value=value: phone.answer(question, value)))
        if question.link:
            options.append(Option(*question.link))
        rows.append(Row(question, first, len(options)-first, phone.form_problems.get(question.id, "")))

    def submit():
        blank = {q.id: tr('phone_form.missing') for q in questions if not q.answered and (q.answers or q.code)}
        phone.form_problems = {**check(), **blank}
        if phone.form_problems:
            phone.next_question()
        else:
            send()

    rows.append(Row(None, len(options), 1))
    options.append(Option(button, submit))
    return PhoneView(title, subtitle, "", options, form=Form(tuple(card), rows, tuple(steps)))


class FormFocus:
    """The part of the phone that moves through a form. Expects `view()`, `path` and `indices`."""
    form_problems = {}

    @property
    def form(self):
        return self.view().form

    def _focus(self, row):
        """Enter a row at its present answer or first empty box, or else at the beginning."""
        column = 0
        if row.question is not None and row.question.answers:
            values = [value for _, value in row.question.answers]
            column = values.index(row.question.value) if row.question.value in values else 0
        elif row.question is not None and row.question.code and not row.question.answered:
            column = len(row.question.value)
        self.indices[self.path[-1]] = row.first+column

    def answer(self, question, value):
        """Store an answer and go on to the next open question. A check box can be cleared again."""
        if question.check_box and question.value == value:
            question.answer(None)
            return
        question.answer(value)
        self.form_problems = {key: text for key, text in self.form_problems.items() if key != question.id}
        self.next_question(question.id)

    def next_question(self, after=None):
        """Focus the next question without a good answer, going round, or else the button."""
        rows = self.form.rows
        start = next((i+1 for i, row in enumerate(rows) if row.question is not None and row.question.id == after), 0)
        self._focus(next((row for row in rows[start:]+rows[:start] if row.open), rows[-1]))

    def move_form(self, dx, dy):
        """Left and right within a row, up and down between rows. Stacked answers count as rows."""
        rows = [row for row in self.form.rows if row.count]
        index = self.index
        place = next(i for i, row in enumerate(rows) if row.first <= index < row.first+row.count)
        row = rows[place]
        stacked = row.question is not None and row.question.stacked
        if dx and not stacked:
            self.indices[self.path[-1]] = max(row.first, min(index+dx, row.first+row.count-1))
        elif dy and stacked and row.first <= index+dy < row.first+row.count:
            self.indices[self.path[-1]] = index+dy
        elif dy and 0 <= place+dy < len(rows):
            row = rows[place+dy]
            if row.question is not None and row.question.stacked and not row.question.answered and dy < 0:
                self.indices[self.path[-1]] = row.first+row.count-1
            else:
                self._focus(row)

    @property
    def form_left_goes_back(self):
        if self.form.code_row(self.index):
            return False  # Whoever corrects the first digit should not fall out of the form.
        row = self.form.row_at(self.index)
        return row is None or self.index == row.first or row.question is not None and row.question.stacked

    def leave_code(self, question):
        if question.answered:
            self.next_question(question.id)

    def type_code(self, key):
        """A number key goes to the code wherever the focus is. Returns whether it was taken.

        In a box that is already filled it replaces that digit. From elsewhere it goes on
        with the code, and once that is full it writes over it from the beginning."""
        if key not in DIGIT_KEYS and key not in (pygame.K_BACKSPACE, pygame.K_DELETE):
            return False
        row = self.form.code_row() if self.form else None
        if row is None:
            return False
        question, code = row.question, row.question.value
        if key in DIGIT_KEYS:
            box = self.index-row.first if self.form.code_row(self.index) else 0 if question.answered else len(code)
            code = code[:box]+DIGIT_KEYS[key]+code[box+1:]
            box = min(box, len(code)-1)+1  # Empty boxes fill up from the left.
        else:
            code = code[:-1] if key == pygame.K_BACKSPACE else ""
            box = len(code)
        question.answer(code)
        self.form_problems = {key: text for key, text in self.form_problems.items() if key != question.id}
        self.indices[self.path[-1]] = row.first+min(box, row.count-1)
        if box == row.count:
            self.next_question(question.id)
        return True
