"""Chinese-class story and the separate Email / formal enrollment workflow."""
from .strings import tr, listed
from dataclasses import dataclass, replace
import re

import pygame

from .player_art import npc_sprite
from .profile import PROTAGONIST


COURSE_ID = "chinese"
COURSE_NAME = "中文"
TEACHER = tr('course.teacher_01')
CLASS_SCENE = "ee-125"
ENROLLMENT_INFO_FIELDS = ("年級", "科系", "學號", "姓名", "理由")
IMPOLITE_REPLY = tr('course.impolite_reply_01')
SEAT_ID = "ee-125-r06-g02-chair-1"
CLASSMATE_CHAIRS = (
    ("ee-125-r08-g01-chair-2", 0),
    ("ee-125-r07-g01-chair-1", 1),
    ("ee-125-r06-g01-chair-2", 2),
    ("ee-125-r05-g01-chair-1", 3),
    ("ee-125-r04-g01-chair-2", 4),
    ("ee-125-r02-g01-chair-1", 5),
    ("ee-125-r08-g02-chair-1", 2),
    ("ee-125-r07-g02-chair-1", 4),
    ("ee-125-r07-g02-chair-2", 0),
    ("ee-125-r06-g02-chair-2", 1),
    ("ee-125-r05-g02-chair-1", 5),
    ("ee-125-r04-g02-chair-2", 3),
    ("ee-125-r03-g02-chair-1", 0),
    ("ee-125-r07-g03-chair-1", 3),
    ("ee-125-r06-g03-chair-1", 5),
    ("ee-125-r05-g03-chair-2", 2),
    ("ee-125-r03-g03-chair-2", 1),
)


@dataclass(frozen=True)
class ClassroomSeat:
    chair_id: str
    approach: pygame.Vector2
    chair_pos: pygame.Vector2
    bounds: tuple
    box: tuple


def _seat_from_bounds(room, chair_id, bounds, radius):
    x0, y0, x1, y1 = bounds
    chair_pos = pygame.Vector2((x0 + x1) / 2 + 1, y1 + 1)
    candidates = [
        pygame.Vector2(x0 - radius - 4, (y0 + y1) / 2),
        pygame.Vector2((x0 + x1) / 2, y0 - radius - 4),
    ]
    for offset in range(18):
        candidates.append(pygame.Vector2(x0 - radius - 4 - offset, (y0 + y1) / 2))
        candidates.append(pygame.Vector2((x0 + x1) / 2, y0 - radius - 4 - offset))
    approach = next((point for point in candidates if room.can_stand(point, radius)), None)
    if approach is None:
        return None
    # Rectangular trigger box covers both the chair and the aisle directly behind it
    # without overlapping neighboring rows or the paired seat beside it.
    left = min(x0 - 18.0, approach.x - 6.0)
    top = y0 - 4.0
    right = x1 + 4.0
    bottom = y1 + 4.0
    box = (left, top, right - left, bottom - top)
    return ClassroomSeat(chair_id, approach, chair_pos, bounds, box)


def classroom_seats(scenes):
    """Return all unoccupied student chairs in R125 that have a standable approach."""
    room = scenes.maps.get(CLASS_SCENE)
    if room is None:
        return []
    occupied = {chair_id for chair_id, _ in CLASSMATE_CHAIRS}
    bounds_by_id = dict(room.geometry_bounds)
    chair_ids = [
        el.get("id") for el in room.root.iter()
        if el.get("data-kind") == "student-chair" and el.get("id") and el.get("id") not in occupied
    ]
    if not chair_ids:
        chair_ids = [
            identifier for identifier, _ in room.geometry_bounds
            if identifier.endswith(("-chair-1", "-chair-2")) and identifier not in occupied
        ]
    radius = scenes.player.radius
    seats = []
    for chair_id in chair_ids:
        bounds = bounds_by_id.get(chair_id)
        if bounds is None:
            continue
        seat = _seat_from_bounds(room, chair_id, bounds, radius)
        if seat is not None:
            seats.append(seat)
    return seats


def classroom_seat(scenes):
    """Return (standable_approach, chair_visual_pos) for the default empty seat."""
    room = scenes.maps.get(CLASS_SCENE)
    if room is None:
        return None, None
    seats = classroom_seats(scenes)
    chosen = next((seat for seat in seats if seat.chair_id == SEAT_ID), seats[0] if seats else None)
    if chosen is None:
        raise ValueError(tr('course.classroom_seat_01'))
    return chosen.approach, chosen.chair_pos


def classroom_npcs(scenes):
    """Return seated classmates and the teacher for R125 while class is in session."""
    room = scenes.maps.get(CLASS_SCENE)
    if room is None:
        return []
    bounds_by_id = dict(room.geometry_bounds)
    npcs = []
    for chair_id, variant in CLASSMATE_CHAIRS:
        bounds = bounds_by_id.get(chair_id)
        if bounds is None:
            continue
        x0, y0, x1, y1 = bounds
        pos = pygame.Vector2((x0 + x1) / 2 + 1, y1 + 1)
        npcs.append((pos, npc_sprite("right", variant)))
    board = next((el for el in room.root.iter() if el.get("data-kind") == "chalkboard"), None)
    screen = next((el for el in room.root.iter() if el.get("data-kind") == "projection-screen"), None)
    if board is not None:
        bx = float(board.get("x"))
        by = float(board.get("y"))
        bh = float(board.get("height"))
        sy_end = float(screen.get("y")) + float(screen.get("height")) if screen is not None else by + bh
        teacher_pos = pygame.Vector2(bx - 28, (by + sy_end) / 2)
        npcs.append((teacher_pos, npc_sprite("left", role="teacher")))
    return npcs
LECTURE = (
    (tr('course.lecture_01'), tr('course.lecture_02')),
    (tr('course.lecture_03'), tr('course.lecture_04')),
    (tr('course.lecture_05'), tr('course.lecture_06')),
    (tr('course.lecture_07'), tr('course.lecture_08')),
)
AFTER_CLASS_STORY = (
    tr('course.after_class_story_01')
)

MAIL_FIELDS = {
    "recipient": (tr('course.mail_fields_01'), (("teacher", TEACHER), ("office", tr('course.mail_fields_02')))),
    "subject": (tr('course.mail_fields_03'), (("clear", tr('course.mail_fields_04')), ("vague", tr('course.mail_fields_05')))),
    "introduction": (tr('course.mail_fields_06'), (("full", tr('course.mail_fields_07', department_grade=(PROTAGONIST.department_grade), name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id))),
                                    ("missing", tr('course.mail_fields_08')))),
    "course": (tr('course.mail_fields_09'), (("chinese", tr('course.mail_fields_10')),
                              ("unspecified", tr('course.mail_fields_11')))),
    "motivation": (tr('course.mail_fields_12'), (("study", tr('course.mail_fields_13')),
                                 ("casual", tr('course.mail_fields_14')))),
    "request": (tr('course.mail_fields_15'), (("request", tr('course.mail_fields_16')), ("greeting", tr('course.mail_fields_17')))),
    "closing": (tr('course.mail_fields_18'), (("polite", tr('course.mail_fields_19')), ("rude", tr('course.mail_fields_20')))),
}
GOOD_MAIL = {key: choices[0][0] for key, (_, choices) in MAIL_FIELDS.items()}


@dataclass(frozen=True)
class MailDraft:
    recipient: str = ""
    subject: str = ""
    introduction: str = ""
    course: str = ""
    motivation: str = ""
    request: str = ""
    closing: str = ""
    free_subject: str = ""
    free_body: str = ""

    @property
    def is_freeform(self):
        return bool(self.free_body.strip())

    def text(self, field):
        if field == "subject" and self.free_subject.strip():
            return self.free_subject.strip()
        return dict(MAIL_FIELDS[field][1]).get(getattr(self, field), tr('course.text_01'))

    def render(self):
        header = tr('course.header_01', email_sender=(PROTAGONIST.email_sender), value=(self.text('recipient')), value_2=(self.text('subject')))
        if self.is_freeform:
            return tr('course.format_01', header=(header), value=(self.free_body.strip()))
        return (header + "\n\n" +
                "\n\n".join(self.text(field) for field in ("introduction", "course", "motivation", "request", "closing")))


@dataclass(frozen=True)
class SentMail:
    time: int
    draft: MailDraft
    missing: tuple
    llm_approved: object = None
    llm_verdict: str = ""
    llm_newly_provided: tuple = ()
    llm_reply: str = ""
    llm_pending: bool = False


@dataclass
class TeacherReply:
    time: int
    mail_index: int
    approved: bool
    body: str
    read: bool = False
    verdict: str = ""


def _asks_to_add(text):
    """Whether an email names the course and the wish to get in, for when no AI can judge it."""
    words = text.casefold()
    return "中文" in text and "加簽" in text or "chinese" in words and bool(re.search(r"\b(add|enrol|join|take)", words))


class EnrollmentMission:
    def __init__(self):
        self.course_known = False
        self.sent = []
        self.replies = []
        self.provided_info = set()
        self.pending_mail = None
        self.reply_at = None
        self.consent = False
        self.consent_read = False
        self.submitted = False
        self.reason = ""
        self.review_at = None
        self.approved = False
        self.confirmed = False

    def missing_info(self):
        return tuple(field for field in ENROLLMENT_INFO_FIELDS if field not in self.provided_info)

    def send_mail(self, progress, draft):
        if not progress.first.completed or "enrollment" not in progress.started:
            return tr('course.send_mail_01')
        if draft.recipient != "teacher":
            return tr('course.send_mail_02')
        if self.consent:
            return tr('course.send_mail_03')
        if self.pending_mail is not None:
            return tr('course.send_mail_04')
        missing = tuple(MAIL_FIELDS[field][0] for field, value in GOOD_MAIL.items()
                        if getattr(draft, field) != value)
        self.sent.append(SentMail(progress.minutes, draft, missing))
        self.pending_mail = len(self.sent)-1
        self.reply_at = progress.minutes+30
        progress.notify(tr('course.send_mail_05'), tr('course.send_mail_06'))
        return tr('course.send_mail_07')

    def send_free_mail(self, progress, subject, body, *, wait_for_llm=True):
        """Send a player-written free-text enrollment email for LLM review."""
        if not progress.first.completed or "enrollment" not in progress.started:
            return None, tr('course.send_mail_01')
        if self.consent:
            return None, tr('course.send_mail_03')
        if self.pending_mail is not None:
            return None, tr('course.send_mail_04')
        clean_body = str(body or "").strip()
        if not clean_body:
            return None, tr('course.send_free_mail_01')
        clean_subject = str(subject or "").strip() or tr('course.mail_fields_04')
        draft = MailDraft(recipient="teacher", free_subject=clean_subject, free_body=clean_body)
        self.sent.append(SentMail(progress.minutes, draft, (), llm_pending=bool(wait_for_llm)))
        mail_index = len(self.sent) - 1
        self.pending_mail = mail_index
        self.reply_at = progress.minutes + 30
        progress.notify(tr('course.send_mail_05'), tr('course.send_mail_06'))
        return mail_index, tr('course.send_mail_07')

    def apply_llm_review(self, progress, mail_index, approved, reply_body, missing=(), *, verdict="", newly_provided=()):
        """Attach an asynchronous 3-state LLM review result to a sent email."""
        if not (0 <= mail_index < len(self.sent)):
            return
        mail = self.sent[mail_index]
        clean_verdict = str(verdict or "").strip()
        clean_new = tuple(f for f in newly_provided if f in ENROLLMENT_INFO_FIELDS)
        clean_reply = str(reply_body or "").strip()
        clean_missing = tuple(missing)

        if clean_verdict == "impolite":
            approved = False
            clean_new = ()
            clean_reply = IMPOLITE_REPLY
            clean_missing = self.missing_info()
        elif clean_verdict in ("approved", "incomplete"):
            if clean_new:
                combined = set(self.provided_info) | set(clean_new)
                remaining = tuple(f for f in ENROLLMENT_INFO_FIELDS if f not in combined)
                if not remaining:
                    clean_verdict = "approved"
                    approved = True
                    clean_missing = ()
                    if not clean_reply:
                        clean_reply = (
                            tr('course.clean_reply_01')
                        )
                else:
                    clean_verdict = "incomplete"
                    approved = False
                    clean_missing = remaining
                    if not clean_reply:
                        clean_reply = (
                            tr('course.clean_reply_02', value=(listed(remaining)))
                        )
            elif clean_verdict == "approved":
                approved = True
                clean_new = ENROLLMENT_INFO_FIELDS
                clean_missing = ()
            else:
                approved = False
                clean_missing = tuple(f for f in clean_missing if f not in self.provided_info) or self.missing_info()
        elif approved is not None:
            clean_verdict = "approved" if approved else "incomplete"
            if approved:
                clean_new = ENROLLMENT_INFO_FIELDS

        self.sent[mail_index] = replace(
            mail,
            missing=clean_missing,
            llm_approved=approved,
            llm_verdict=clean_verdict,
            llm_newly_provided=clean_new,
            llm_reply=clean_reply,
            llm_pending=False,
        )
        self.tick(progress)

    def tick(self, progress):
        if self.pending_mail is not None and progress.minutes >= self.reply_at:
            index = self.pending_mail
            mail = self.sent[index]
            if mail.llm_pending:
                return
            verdict = ""
            if mail.llm_approved is not None:
                verdict = mail.llm_verdict or ("approved" if mail.llm_approved else "incomplete")
                approved = (verdict == "approved")
                if verdict == "impolite":
                    body = IMPOLITE_REPLY
                else:
                    if mail.llm_newly_provided:
                        self.provided_info.update(f for f in mail.llm_newly_provided if f in ENROLLMENT_INFO_FIELDS)
                    if approved:
                        self.provided_info.update(ENROLLMENT_INFO_FIELDS)
                    body = mail.llm_reply or (
                        tr('course.body_01')
                        if approved else
                        tr('course.body_02', value=(listed(self.missing_info())))
                    )
            elif mail.draft.is_freeform:
                text = f"{mail.draft.free_subject}\n{mail.draft.free_body}"
                approved = _asks_to_add(text) and (len(mail.draft.free_body.strip()) >= 20)
                verdict = "approved" if approved else "incomplete"
                if approved:
                    self.provided_info.update(ENROLLMENT_INFO_FIELDS)
                    body = (tr('course.body_03'))
                else:
                    body = tr('course.body_04')
            else:
                approved = not mail.missing
                verdict = "approved" if approved else "incomplete"
                if approved:
                    body = (tr('course.body_03'))
                else:
                    body = tr('course.body_05')+listed(mail.missing)+tr('course.body_06')
            if approved:
                self.consent = True
            self.replies.append(TeacherReply(progress.minutes, index, approved, body, verdict=verdict))
            self.pending_mail = None
            self.reply_at = None
            note_body = (
                tr('course.note_body_01') if approved else
                tr('course.note_body_02') if verdict == "impolite" else
                tr('course.note_body_03')
            )
            progress.notify(tr('course.tick_01'), note_body, incoming=True)
        if self.submitted and not self.approved and progress.minutes >= self.review_at:
            self.approved = True
            progress.notify(tr('course.tick_02'), tr('course.tick_03'), incoming=True)

    def read_reply(self, index):
        reply = self.replies[index]
        reply.read = True
        if reply.approved:
            self.consent_read = True
        return reply.body

    def apply(self, progress, course, reason):
        if not progress.first.completed or "enrollment" not in progress.started:
            return tr('course.apply_01')
        if not self.consent or not self.consent_read:
            return tr('course.apply_02')
        if self.submitted:
            return tr('course.apply_03')
        if course != COURSE_ID:
            return tr('course.apply_04')
        if not reason.strip():
            return tr('course.apply_05')
        self.submitted = True
        self.reason = reason
        self.review_at = progress.minutes+60
        progress.notify(tr('course.apply_06'), tr('course.apply_07'))
        return tr('course.apply_08')

    def confirm_timetable(self, progress):
        if self.confirmed:
            return tr('course.confirm_timetable_01')
        if not self.submitted or not self.approved:
            return tr('course.confirm_timetable_02')
        self.confirmed = True
        progress.notify(tr('course.confirm_timetable_03'), tr('course.confirm_timetable_04'))
        return tr('course.confirm_timetable_05')

    @property
    def waiting(self):
        return self.pending_mail is not None or (self.submitted and not self.approved)

    def objective(self):
        if self.confirmed:
            return tr('course.objective_01')
        if self.approved:
            return tr('course.objective_02')
        if self.submitted:
            return tr('course.objective_03')
        if self.consent:
            return (tr('course.objective_04') if self.consent_read else
                    tr('course.objective_05'))
        if self.pending_mail is not None:
            return tr('course.objective_06')
        if self.replies:
            return tr('course.objective_07')
        return tr('course.objective_08')
