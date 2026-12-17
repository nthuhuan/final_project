"""Persistent save/load for campus progress, player location, drafts, and offline waiting."""
from dataclasses import asdict
import json
import math
import os
from pathlib import Path
import tempfile
import time

import pygame

from .achievements import ACHIEVEMENT_IDS
from .course import ENROLLMENT_INFO_FIELDS, MailDraft, SentMail, TeacherReply
from .dorm import RepairDraft, RepairReceipt
from .places import PLACES
from .progress import ITEMS, TASK_IDS, Notification

SAVE_PATH = Path(__file__).resolve().parents[1] / "savegame.json"
SAVE_VERSION = 1
# Scheme A: 1 real second offline = 1 in-game minute.
OFFLINE_MINUTES_PER_SECOND = 1.0
VALID_TASKS = frozenset(TASK_IDS)
VALID_FACINGS = frozenset({"up", "down", "left", "right"})


def _repair_draft_to_dict(draft):
    data = asdict(draft)
    data["location"] = list(draft.location)
    return data


def _repair_draft_from_dict(data):
    if not isinstance(data, dict):
        return RepairDraft()
    return RepairDraft(
        applicant=bool(data.get("applicant", False)),
        area=str(data.get("area", "")),
        dorm=str(data.get("dorm", "")),
        building=str(data.get("building", "")),
        room=str(data.get("room", "")),
        bed=str(data.get("bed", "")),
        location=tuple(str(v) for v in data.get("location", ())),
        category=str(data.get("category", "")),
        equipment=str(data.get("equipment", "")),
        description=str(data.get("description", "")),
        agreed=bool(data.get("agreed", False)),
        captcha=str(data.get("captcha", "")),
    )


def _mail_draft_from_dict(data):
    if not isinstance(data, dict):
        return MailDraft()
    return MailDraft(
        recipient=str(data.get("recipient", "")),
        subject=str(data.get("subject", "")),
        introduction=str(data.get("introduction", "")),
        course=str(data.get("course", "")),
        motivation=str(data.get("motivation", "")),
        request=str(data.get("request", "")),
        closing=str(data.get("closing", "")),
        free_subject=str(data.get("free_subject", "")),
        free_body=str(data.get("free_body", "")),
    )


def _opt_int(value):
    if value is None or isinstance(value, bool):
        return None
    return int(value)


def dump_state(scenes, progress, phone, player_art, *, saved_at=None, remainder_seconds=0.0):
    """Serialize all mutable player, mission, phone draft, and clock state."""
    e = progress.english
    en = progress.enrollment
    c = progress.card
    r = progress.repair
    return {
        "version": SAVE_VERSION,
        "saved_at": float(time.time() if saved_at is None else saved_at),
        "remainder_seconds": max(0.0, float(remainder_seconds)),
        "player": {
            "scene": scenes.scene,
            "position": [float(scenes.player.position.x), float(scenes.player.position.y)],
            "facing": player_art.facing,
            "elevation": getattr(scenes.active_map, "elevation", "ground") if scenes.scene == "campus" else "ground",
        },
        "progress": {
            "minutes": int(progress.minutes),
            "cash": int(progress.cash),
            "bank": int(progress.bank),
            "transit": int(progress.transit),
            "started": sorted(progress.started),
            "tracked": progress.tracked,
            "resume_after_atm": progress.resume_after_atm,
            "resume_after_card": progress.resume_after_card,
            "ending_available": bool(progress.ending_available),
            "return_home_notified": bool(progress.return_home_notified),
            "finished": bool(progress.finished),
            "guide_seen": bool(progress.guide_seen),
            "choice_seed": int(progress.choice_seed),
            "completed_at": {task: int(minute) for task, minute in progress.completed_at.items()},
            "achievements": sorted(progress.achievements),
            "visited": sorted(progress.visited),
            "sidesteps": int(progress.sidesteps),
            "inventory": {
                "items": list(progress.inventory.items),
                "index": int(progress.inventory.index),
            },
            "notifications": [
                {"time": int(n.time), "title": n.title, "body": n.body, "read": bool(n.read), "badge": n.badge}
                for n in progress.notifications
            ],
            "first": {
                "completed": bool(progress.first.completed),
                "lesson_index": int(progress.first.lesson_index),
            },
            "atm": {"completed": bool(progress.atm.completed)},
            "notebook": {
                "completed": bool(progress.notebook.completed),
                "has_notebook": bool(progress.notebook.has_notebook),
            },
            "english": {
                "known": sorted(e.known),
                "family": e.family,
                "dispatch_at": _opt_int(e.dispatch_at),
                "arrival_at": _opt_int(e.arrival_at),
                "form_filed": bool(e.form_filed),
                "printer_loaded": bool(e.printer_loaded),
                "printed": bool(e.printed),
                "checked": sorted(e.checked),
                "accepted": bool(e.accepted),
                "greeted": bool(e.greeted),
                "messages": [[str(speaker), str(body)] for speaker, body in e.messages],
            },
            "chats": {
                "messages": {
                    room: [[str(speaker), str(body)] for speaker, body in msgs]
                    for room, msgs in progress.chats.messages.items()
                },
                "used": sorted(progress.chats.used),
                "lamp_noted": bool(progress.chats.lamp_noted),
                "repair_noted": bool(progress.chats.repair_noted),
            },
            "enrollment": {
                "course_known": bool(en.course_known),
                "provided_info": sorted(en.provided_info),
                "sent": [
                    {
                        "time": int(m.time),
                        "draft": asdict(m.draft),
                        "missing": list(m.missing),
                        "llm_approved": m.llm_approved if isinstance(m.llm_approved, bool) else None,
                        "llm_verdict": str(m.llm_verdict),
                        "llm_newly_provided": list(m.llm_newly_provided),
                        "llm_reply": str(m.llm_reply),
                    }
                    for m in en.sent
                ],
                "replies": [
                    {
                        "time": int(rep.time),
                        "mail_index": int(rep.mail_index),
                        "approved": bool(rep.approved),
                        "body": rep.body,
                        "read": bool(rep.read),
                        "verdict": str(rep.verdict),
                    }
                    for rep in en.replies
                ],
                "pending_mail": _opt_int(en.pending_mail),
                "reply_at": _opt_int(en.reply_at),
                "consent": bool(en.consent),
                "consent_read": bool(en.consent_read),
                "submitted": bool(en.submitted),
                "reason": en.reason,
                "review_at": _opt_int(en.review_at),
                "approved": bool(en.approved),
                "confirmed": bool(en.confirmed),
            },
            "card": {
                "loss_at": _opt_int(c.loss_at),
                "lost": bool(c.lost),
                "known": bool(c.known),
                "reported": bool(c.reported),
                "paid": bool(c.paid),
                "ready_at": _opt_int(c.ready_at),
                "ready": bool(c.ready),
                "completed": bool(c.completed),
                "blocked": {str(k): str(v) for k, v in c.blocked.items()},
            },
            "repair": {
                "left_room": bool(r.left_room),
                "broken": bool(r.broken),
                "known": bool(r.known),
                "receipt": None if r.receipt is None else {
                    "number": r.receipt.number,
                    "time": int(r.receipt.time),
                    "draft": _repair_draft_to_dict(r.receipt.draft),
                },
            },
        },
        "phone": {
            "exam": phone.exam,
            "mail_draft": asdict(phone.mail_draft),
            "application_course": phone.application_course,
            "application_reason": phone.application_reason,
            "card_reason": bool(phone.card_reason),
            "card_details": bool(phone.card_details),
            "card_immediate": phone.card_immediate,
            "card_refund": phone.card_refund,
            "repair_draft": _repair_draft_to_dict(phone.repair_draft),
        },
    }


def _advance_offline_chronologically(progress, advance_minutes):
    """Advance game minutes step-by-step through due events so notification timestamps stay in order."""
    if advance_minutes <= 0:
        return
    target = progress.minutes + advance_minutes
    while progress.minutes < target:
        candidates = []
        e, en, c = progress.english, progress.enrollment, progress.card
        if e.family == "packing" and e.dispatch_at is not None and progress.minutes < e.dispatch_at <= target:
            candidates.append(e.dispatch_at)
        if e.family in {"packing", "shipped"} and e.arrival_at is not None and progress.minutes < e.arrival_at <= target:
            candidates.append(e.arrival_at)
        if en.pending_mail is not None and en.reply_at is not None and progress.minutes < en.reply_at <= target:
            candidates.append(en.reply_at)
        if en.submitted and not en.approved and en.review_at is not None and progress.minutes < en.review_at <= target:
            candidates.append(en.review_at)
        if c.loss_at is not None and not c.lost and progress.minutes < c.loss_at <= target:
            candidates.append(c.loss_at)
        if c.paid and not c.ready and c.ready_at is not None and progress.minutes < c.ready_at <= target:
            candidates.append(c.ready_at)
        next_step = min(candidates) if candidates else target
        progress.advance(next_step - progress.minutes)


def apply_state(data, scenes, progress, phone, player_art, *, now=None):
    """Restore saved state and advance any offline elapsed waiting time.

    Returns (remainder_seconds, pre_offline_notification_count).
    """
    if not isinstance(data, dict) or data.get("version") != SAVE_VERSION:
        raise ValueError("存檔格式不符或版本不相容。")
    pdata = data.get("progress")
    player_data = data.get("player")
    if not isinstance(pdata, dict) or not isinstance(player_data, dict):
        raise ValueError("存檔缺少必要欄位。")

    # Reset to a clean baseline before applying fields.
    progress.reset()

    progress.minutes = max(0, int(pdata.get("minutes", progress.minutes)))
    progress.cash = max(0, int(pdata.get("cash", 0)))
    progress.bank = max(0, int(pdata.get("bank", 1000)))
    progress.transit = max(0, int(pdata.get("transit", 10)))

    started = [t for t in pdata.get("started", ("campus", "english")) if t in VALID_TASKS]
    progress.started = set(started) or {"campus", "english"}
    tracked = pdata.get("tracked", "campus")
    progress.tracked = tracked if tracked in progress.started else next(iter(progress.started))
    resume_atm = pdata.get("resume_after_atm")
    progress.resume_after_atm = resume_atm if resume_atm in VALID_TASKS else None
    resume_card = pdata.get("resume_after_card")
    progress.resume_after_card = resume_card if resume_card in VALID_TASKS else None
    progress.ending_available = bool(pdata.get("ending_available", False))
    progress.return_home_notified = bool(pdata.get("return_home_notified", False))
    progress.finished = bool(pdata.get("finished", False))
    progress.guide_seen = bool(pdata.get("guide_seen", True))
    progress.choice_seed = max(0, int(pdata.get("choice_seed", 0)))
    progress.completed_at = {task: max(0, int(minute))
                             for task, minute in (pdata.get("completed_at") or {}).items()
                             if task in VALID_TASKS}
    progress.visited = {place for place in pdata.get("visited", ()) if place in PLACES}
    progress.sidesteps = max(0, int(pdata.get("sidesteps", 0)))

    inv = pdata.get("inventory") or {}
    raw_items = [item for item in inv.get("items", ()) if item in ITEMS]
    progress.inventory.items = []
    for item in raw_items:
        progress.inventory.add(item)
    inv_index = int(inv.get("index", 0))
    progress.inventory.index = min(max(0, inv_index), max(0, len(progress.inventory.items) - 1))

    progress.notifications = [
        Notification(
            time=int(n.get("time", 0)),
            title=str(n.get("title", "")),
            body=str(n.get("body", "")),
            read=bool(n.get("read", False)),
            badge=n.get("badge") if n.get("badge") in ACHIEVEMENT_IDS else "",
        )
        for n in pdata.get("notifications", ())
        if isinstance(n, dict)
    ]

    first = pdata.get("first") or {}
    progress.first.completed = bool(first.get("completed", False))
    progress.first.lesson_index = max(0, int(first.get("lesson_index", 0)))
    atm = pdata.get("atm") or {}
    progress.atm.completed = bool(atm.get("completed", False))
    nb = pdata.get("notebook") or {}
    progress.notebook.completed = bool(nb.get("completed", False))
    progress.notebook.has_notebook = bool(nb.get("has_notebook", False))

    ed = pdata.get("english") or {}
    e = progress.english
    e.known = {str(x) for x in ed.get("known", ())}
    e.family = str(ed.get("family", "new"))
    e.dispatch_at = _opt_int(ed.get("dispatch_at"))
    e.arrival_at = _opt_int(ed.get("arrival_at"))
    e.form_filed = bool(ed.get("form_filed", False))
    e.printer_loaded = bool(ed.get("printer_loaded", False))
    e.printed = bool(ed.get("printed", False))
    e.checked = {str(x) for x in ed.get("checked", ())}
    e.accepted = bool(ed.get("accepted", False))
    e.greeted = bool(ed.get("greeted", False))
    raw_msgs = ed.get("messages")
    if isinstance(raw_msgs, list) and raw_msgs:
        e.messages = [(str(pair[0]), str(pair[1])) for pair in raw_msgs if isinstance(pair, (list, tuple)) and len(pair) == 2]

    ch = pdata.get("chats") or {}
    if isinstance(ch, dict):
        saved_rooms = ch.get("messages")
        if isinstance(saved_rooms, dict):
            for room in list(progress.chats.messages):
                raw_room = saved_rooms.get(room)
                if isinstance(raw_room, list) and raw_room:
                    progress.chats.messages[room] = [
                        (str(pair[0]), str(pair[1]))
                        for pair in raw_room if isinstance(pair, (list, tuple)) and len(pair) == 2
                    ]
        progress.chats.used = {str(x) for x in ch.get("used", ())}
        progress.chats.lamp_noted = bool(ch.get("lamp_noted", False))
        progress.chats.repair_noted = bool(ch.get("repair_noted", False))

    end = pdata.get("enrollment") or {}
    en = progress.enrollment
    en.course_known = bool(end.get("course_known", False))
    en.provided_info = {str(x) for x in end.get("provided_info", ()) if str(x) in ENROLLMENT_INFO_FIELDS}
    en.sent = [
        SentMail(
            time=int(m.get("time", 0)),
            draft=_mail_draft_from_dict(m.get("draft")),
            missing=tuple(str(x) for x in m.get("missing", ())),
            llm_approved=m.get("llm_approved") if isinstance(m.get("llm_approved"), bool) else None,
            llm_verdict=str(m.get("llm_verdict", "")),
            llm_newly_provided=tuple(str(x) for x in m.get("llm_newly_provided", ()) if str(x) in ENROLLMENT_INFO_FIELDS),
            llm_reply=str(m.get("llm_reply", "")),
            llm_pending=False,
        )
        for m in end.get("sent", ())
        if isinstance(m, dict)
    ]
    en.replies = [
        TeacherReply(
            time=int(rep.get("time", 0)),
            mail_index=int(rep.get("mail_index", 0)),
            approved=bool(rep.get("approved", False)),
            body=str(rep.get("body", "")),
            read=bool(rep.get("read", False)),
            verdict=str(rep.get("verdict", "")),
        )
        for rep in end.get("replies", ())
        if isinstance(rep, dict)
    ]
    en.pending_mail = _opt_int(end.get("pending_mail"))
    if en.pending_mail is not None and not (0 <= en.pending_mail < len(en.sent)):
        en.pending_mail = None
    en.reply_at = _opt_int(end.get("reply_at"))
    en.consent = bool(end.get("consent", False))
    en.consent_read = bool(end.get("consent_read", False))
    en.submitted = bool(end.get("submitted", False))
    en.reason = str(end.get("reason", ""))
    en.review_at = _opt_int(end.get("review_at"))
    en.approved = bool(end.get("approved", False))
    en.confirmed = bool(end.get("confirmed", False))

    cd = pdata.get("card") or {}
    c = progress.card
    c.loss_at = _opt_int(cd.get("loss_at"))
    c.lost = bool(cd.get("lost", False))
    c.known = bool(cd.get("known", False))
    c.reported = bool(cd.get("reported", False))
    c.paid = bool(cd.get("paid", False))
    c.ready_at = _opt_int(cd.get("ready_at"))
    c.ready = bool(cd.get("ready", False))
    c.completed = bool(cd.get("completed", False))
    c.blocked = {str(k): str(v) for k, v in (cd.get("blocked") or {}).items()}

    rd = pdata.get("repair") or {}
    r = progress.repair
    r.left_room = bool(rd.get("left_room", False))
    r.broken = bool(rd.get("broken", False))
    r.known = bool(rd.get("known", False))
    rec = rd.get("receipt")
    if isinstance(rec, dict):
        r.receipt = RepairReceipt(
            number=str(rec.get("number", "")),
            time=int(rec.get("time", 0)),
            draft=_repair_draft_from_dict(rec.get("draft")),
        )
    else:
        r.receipt = None

    saved_achievements = pdata.get("achievements")
    if isinstance(saved_achievements, list):
        progress.achievements = {a for a in saved_achievements if a in ACHIEVEMENT_IDS}
    else:
        # Saves from before achievements existed: light up what was already
        # earned without announcing it all over again.
        progress.unlock_achievements(announce=False)

    ph = data.get("phone") or {}
    exam = ph.get("exam")
    phone.exam = exam if exam in (None, "ielts", "toeic") else None
    phone.mail_draft = _mail_draft_from_dict(ph.get("mail_draft"))
    phone.application_course = str(ph.get("application_course", ""))
    phone.application_reason = str(ph.get("application_reason", ""))
    phone.card_reason = bool(ph.get("card_reason", False))
    phone.card_details = bool(ph.get("card_details", False))
    card_immediate = ph.get("card_immediate")
    phone.card_immediate = card_immediate if isinstance(card_immediate, bool) else None
    card_refund = ph.get("card_refund")
    phone.card_refund = card_refund if card_refund in ("none", "refund") else "none"
    phone.repair_draft = _repair_draft_from_dict(ph.get("repair_draft"))

    # Restore scene and player position safely.
    scene = player_data.get("scene")
    if scene in scenes.maps:
        scenes.enter_scene(scene)
        pos = player_data.get("position")
        if (isinstance(pos, (list, tuple)) and len(pos) == 2
                and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in pos)):
            candidate = pygame.Vector2(float(pos[0]), float(pos[1]))
            floor = scenes.active_map
            previous_level = getattr(floor, "elevation", "ground")
            if scene == "campus" and hasattr(floor, "elevation"):
                floor.elevation = "bridge" if player_data.get("elevation") == "bridge" else "ground"
            if scenes.active_map.can_stand(candidate, scenes.player.radius):
                scenes.player.position.update(candidate)
                scenes.player.elevation = getattr(floor, "elevation", "ground")
            elif hasattr(floor, "elevation"):
                floor.elevation = previous_level
            scenes.player._contact_normal = None
            scenes.player._contact_map = None
        scenes.begin_frame()
    facing = player_data.get("facing")
    if facing in VALID_FACINGS:
        player_art.facing = facing

    pre_offline_notifications = len(progress.notifications)

    # Advance offline waiting time (1 real second = 1 game minute).
    remainder = max(0.0, float(data.get("remainder_seconds", 0.0)))
    saved_at = data.get("saved_at")
    now_ts = time.time() if now is None else float(now)
    if (not progress.finished
            and isinstance(saved_at, (int, float))
            and not isinstance(saved_at, bool)
            and math.isfinite(saved_at)):
        elapsed_seconds = max(0.0, now_ts - float(saved_at)) + remainder
        total_minutes = elapsed_seconds * OFFLINE_MINUTES_PER_SECOND
        advance_minutes = int(math.floor(total_minutes))
        remainder = (total_minutes - advance_minutes) / OFFLINE_MINUTES_PER_SECOND
        if advance_minutes > 0:
            _advance_offline_chronologically(progress, advance_minutes)
        else:
            # Ensure any event already due at the exact saved minute still triggers.
            progress.english.tick(progress)
            progress.enrollment.tick(progress)
            progress.card.tick(progress)

    return remainder, pre_offline_notifications


def save_game(path, scenes, progress, phone, player_art, *, saved_at=None, remainder_seconds=0.0):
    """Atomically write the game save file to disk."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = dump_state(
        scenes, progress, phone, player_art,
        saved_at=saved_at, remainder_seconds=remainder_seconds,
    )
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".savegame-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_game(path, scenes, progress, phone, player_art, *, now=None):
    """Load saved state if present and valid.

    Returns (loaded: bool, remainder_seconds: float, pre_offline_notification_count: int).
    """
    target = Path(path)
    if not target.is_file():
        return False, 0.0, len(progress.notifications)
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        remainder, pre_count = apply_state(data, scenes, progress, phone, player_art, now=now)
        return True, remainder, pre_count
    except (OSError, ValueError, TypeError, KeyError):
        _keep_unreadable_save(target)
        return False, 0.0, len(progress.notifications)


def _keep_unreadable_save(target):
    """A new game autosaves within seconds; keep the unreadable file instead of losing it."""
    backup = target.with_name(target.stem + ".unreadable" + target.suffix)
    try:
        os.replace(target, backup)
    except OSError:
        pass
