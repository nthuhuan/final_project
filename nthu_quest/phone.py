"""Keyboard-operated, persistent in-game apps; no network access is needed."""
from .strings import tr, listed, label as display_name
from dataclasses import dataclass, field, replace
from .course import COURSE_ID, COURSE_NAME, TEACHER, MAIL_FIELDS, MailDraft
from .achievements import ACHIEVEMENTS
from .card_phone import card_page
from .phone_form import Form, FormFocus, Question, form_view
from .repair_phone import repair_page
from .dorm import RepairDraft
from .profile import PROTAGONIST


# Indices into the home options, shared by keyboard navigation and hitboxes.
HOME_ROWS = ((0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10))
MAIL_TEMPLATE_PAGES = ("compose", "mail_field", "mail_preview")
# The English form offers the scores each test can give.
EXAMS = {"ielts": ("IELTS", ("5.5", "6.0", "6.5", "7.0")), "toeic": ("TOEIC", ("650", "750", "800", "900")),
         "toefl": ("TOEFL", ("72", "85", "95", "105"))}


ARTICLES = {
    "repair": (tr('phone.articles_01'), tr('phone.articles_02'),
               tr('phone.articles_03')),
    "card": (tr('phone.articles_04'), tr('phone.articles_05'),
             tr('phone.articles_06')),
    "english": (tr('phone.articles_07'), tr('phone.articles_08'),
                tr('phone.articles_09')),
    "parcel": (tr('phone.articles_10'), tr('phone.articles_11'),
               tr('phone.articles_12')),
    "printing": (tr('phone.articles_13'), tr('phone.articles_14'),
                 tr('phone.articles_15')),
    "atm": (tr('phone.articles_16'), tr('phone.articles_17'),
            tr('phone.articles_18')),
    "chinese": (tr('phone.articles_19'), tr('phone.articles_20'),
                tr('phone.articles_21')),
}


@dataclass
class Option:
    label: str
    action: object
    detail: str = ""
    icon: str = ""
    badge: int = 0
    unread: bool = False

    def __post_init__(self):
        self.label = display_name(self.label)
        self.detail = display_name(self.detail)


@dataclass
class PhoneView:
    title: str
    subtitle: str = ""
    body: str = ""
    options: list = field(default_factory=list)
    latest: bool = False
    form: Form | None = None

    def __post_init__(self):
        self.title = display_name(self.title)
        self.subtitle = display_name(self.subtitle)
        self.body = display_name(self.body)


class Phone(FormFocus):
    def __init__(self, progress, *, user_settings=None, on_open_settings=None,
                 on_open_chat_input=None, on_open_free_email=None, is_room_busy=None):
        self.progress = progress
        self.user_settings = user_settings
        self._on_open_settings = on_open_settings
        self._on_open_chat_input = on_open_chat_input
        self._on_open_free_email = on_open_free_email
        self._is_room_busy = is_room_busy
        self.opened = False
        self.path = [("home", None)]
        self.indices = {}
        self._dock_center_column = 1
        self.list_offsets = {}
        self.scroll = 0
        self.exam = self.exam_score = self.exam_confirmed = None
        self.form_problems = {}
        self.result = ("", "")
        self.result_help = None
        self.wait_feedback = ""
        self.mail_draft = MailDraft()
        self.application_course = ""
        self.application_reason = ""
        self.card_reason = self.card_details = False
        self.card_immediate = None
        self.card_refund = "none"
        self.repair_draft = RepairDraft()

    @property
    def llm_configured(self):
        return bool(self.user_settings is not None and self.user_settings.llm_configured)

    @property
    def llm_enabled(self):
        return bool(self.user_settings is not None and self.user_settings.llm_enabled)

    @property
    def llm_notice(self):
        status = self.user_settings.llm_status if self.user_settings is not None else "offline"
        if status in ("untested", "testing"):
            return tr('phone.llm_notice_01')
        if status == "failed":
            return tr('phone.llm_notice_02')
        return ""

    def _open_settings(self):
        if self._on_open_settings is not None:
            self._on_open_settings()

    def _open_chat_input(self, room):
        if self._on_open_chat_input is not None:
            self._on_open_chat_input(room)

    def _compose_option(self, verdict=None):
        """Offer exactly one writing mode, including when replying to a rejection."""
        if not self.llm_configured:
            label = tr('phone.label_01') if verdict else tr('phone.label_02')
            detail = tr('phone.detail_01') if verdict else tr('phone.detail_02')
            return Option(label, lambda: self.go("compose"), detail, "郵")
        if not self.llm_enabled:
            failed = self.user_settings.llm_status == "failed"
            detail = tr('phone.detail_03') if failed else tr('phone.detail_04')
            return Option(tr('phone.label_02'), self._open_settings, detail, "郵")
        label, detail = {
            "impolite": (tr('phone.label_detail_01'), tr('phone.label_detail_02')),
            "incomplete": (tr('phone.label_detail_03'), tr('phone.label_detail_04')),
        }.get(verdict, (tr('phone.label_02'), tr('phone.label_detail_05')))
        return Option(label, self._on_open_free_email or self._open_settings, detail, "郵")

    def _room_busy(self, room):
        return bool(self._is_room_busy is not None and self._is_room_busy(room))

    @property
    def page(self):
        return self.path[-1][0]

    @property
    def index(self):
        options = self.view().options
        return min(self.indices.get(self.path[-1], 0), max(0, len(options)-1))

    def option_window(self, total, visible):
        """Return the visible start index with 1-item lookahead so upcoming items appear early."""
        if total <= 0 or visible <= 0 or total <= visible:
            self.list_offsets[self.path[-1]] = 0
            return 0
        key = self.path[-1]
        idx = min(self.indices.get(key, 0), total - 1)
        offset = self.list_offsets.get(key, 0)
        margin = 1 if visible >= 3 else 0
        if idx > offset + visible - 1 - margin:
            offset = idx - (visible - 1 - margin)
        elif idx < offset + margin:
            offset = idx - margin
        offset = max(0, min(total - visible, offset))
        self.list_offsets[key] = offset
        return offset

    def scroll_options_to(self, target_offset, visible):
        """Scroll option list window directly to target_offset while keeping selection in lookahead bounds."""
        options = self.view().options
        total = len(options)
        if total <= 0 or visible <= 0 or total <= visible:
            self.list_offsets[self.path[-1]] = 0
            return 0
        key = self.path[-1]
        max_offset = total - visible
        new_offset = max(0, min(max_offset, int(target_offset)))
        self.list_offsets[key] = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        idx = self.index
        if idx < lo:
            idx = lo
        elif idx > hi:
            idx = hi
        self.indices[key] = idx
        return new_offset

    def scroll_options(self, delta, visible):
        """Shift option list window by delta rows and move selection along with it."""
        options = self.view().options
        total = len(options)
        if total <= 0 or visible <= 0 or total <= visible:
            return 0
        key = self.path[-1]
        current = self.option_window(total, visible)
        max_offset = total - visible
        new_offset = max(0, min(max_offset, current + delta))
        self.list_offsets[key] = new_offset
        margin = 1 if visible >= 3 else 0
        lo = new_offset + (margin if new_offset > 0 else 0)
        hi = new_offset + visible - 1 - (margin if new_offset < max_offset else 0)
        idx = max(0, min(total - 1, self.index + delta))
        self.indices[key] = max(lo, min(hi, idx))
        return new_offset

    def sync_email_mode(self):
        # Closing the phone with T preserves the page stack. Leave any old
        # template open in the background only while the player is offline.
        if self.llm_configured:
            for i, (page, _) in enumerate(self.path):
                if page in MAIL_TEMPLATE_PAGES:
                    del self.path[i:]
                    if self.page not in ("email", "mail_reply"):
                        self.go("email")
                    self.scroll = 0
                    break

    def go(self, page, key=None):
        if self.llm_configured and page in MAIL_TEMPLATE_PAGES:
            page, key = "email", None
        if page == "article" and key in ARTICLES:
            self._mark_read(key)
        if page == "wait":
            self.wait_feedback = ""
        if page == "notifications":
            self.indices[(page, key)] = 0
            self.list_offsets[(page, key)] = 0
        self.path.append((page, key))
        self.scroll = 100000 if page == "chat_room" else 0
        if self.form and self.form.rows:
            self.form_problems = {}
            self.next_question()
        if page == "chat_room" and self.llm_enabled:
            opts = self.view().options
            if opts and opts[-1].icon in ("聊", "…"):
                self.indices[(page, key)] = len(opts) - 1

    def back(self):
        if len(self.path) > 1:
            self.path.pop()
            self.scroll = 100000 if self.page == "chat_room" else 0
        else:
            self.opened = False

    def go_home(self):
        self.path = [("home", None)]
        self.scroll = 0

    @property
    def left_goes_back(self):
        if self.page == "home":
            return self.index in (row[0] for row in HOME_ROWS)
        return not self.form or self.form_left_goes_back

    def move_home(self, dx, dy):
        index = self.index
        row = next(i for i, items in enumerate(HOME_ROWS) if index in items)
        col = HOME_ROWS[row].index(index)
        if dx:
            col = max(0, min(col + dx, len(HOME_ROWS[row]) - 1))
        elif 0 <= row + dy < len(HOME_ROWS):
            # The two inner columns share the middle dock icon. Up should
            # return to the same column that Down came from.
            if row == 1 and dy > 0:
                self._dock_center_column = 1 if col < 2 else 2
                col = (0, 1, 1, 2)[col]
            elif row == 2 and dy < 0:
                col = (0, self._dock_center_column, 3)[col]
            row += dy
        self.indices[self.path[-1]] = HOME_ROWS[row][col]

    def move(self, delta):
        options = self.view().options
        if options:
            self.indices[self.path[-1]] = max(0, min(len(options) - 1, self.index + delta))
        elif self.page == "achievements":
            self.scroll = max(0, self.scroll + delta * 3)  # the badge wall has nothing to select

    def choose(self):
        options = self.view().options
        if options:
            options[self.index].action()
        return True

    def show_result(self, title, text, help_topic=None):
        self.result = (title, text)
        self.result_help = help_topic
        self.go("result")

    def _track(self, task):
        self.progress.track(task)
        self.show_result(tr('phone.track_01'), tr('phone.track_02'))

    def _stop_guiding(self):
        self.progress.navigation_on = False
        self.show_result(tr('phone.stop_guiding_01'), tr('phone.stop_guiding_02'))

    def _mark_read(self, topic):
        if topic == "repair":
            self.progress.repair.known = True
        elif topic == "card":
            self.progress.card.known = True
        elif topic == "chinese":
            self.progress.enrollment.course_known = True
        else:
            self.progress.english.read(topic)

    def _read(self, topic):
        self._mark_read(topic)
        self.show_result(tr('phone.read_01'), ARTICLES[topic][2])

    def knows(self, topic):
        if topic == "repair":
            return self.progress.repair.known
        if topic == "card":
            return self.progress.card.known
        return self.progress.enrollment.course_known if topic == "chinese" else topic in self.progress.english.known

    def _mail_field(self, field, value):
        self.mail_draft = replace(self.mail_draft, **{field: value})
        self.back()

    def _read_reply(self, index):
        self.progress.enrollment.read_reply(index)
        self.go("mail_reply", index)

    def _select_course(self):
        self.application_course = COURSE_ID

    def _application_reason(self, reason):
        self.application_reason = reason
        self.back()

    def _wait(self, minutes=60, label=tr('phone.wait_01')):
        before = len(self.progress.notifications)
        self.progress.advance(minutes)
        new_notes = self.progress.notifications[before:]
        if new_notes:
            titles = listed(n.title for n in new_notes)
            self.wait_feedback = tr('phone.self_wait_feedback_01', label=(label), time_label=(self.progress.time_label), value=(len(new_notes)), titles=(titles))
        else:
            self.wait_feedback = tr('phone.self_wait_feedback_02', label=(label), time_label=(self.progress.time_label))

    def _notification(self, index):
        notification = self.progress.notifications[index]
        notification.read = True
        self.show_result(notification.title, notification.body)

    def _mark_all_notifications_read(self):
        for notification in self.progress.notifications:
            notification.read = True
        self.indices[("notifications", None)] = 0
        self.list_offsets[("notifications", None)] = 0

    def _exam_form(self):
        """The online half of the English waiver, on one page."""
        e = self.progress.english
        if e.form_filed:
            return PhoneView(tr('phone.view_123'), tr('phone.view_124'),
                             form=Form(banner=(tr('phone.exam_filed'), tr('phone.view_125')), steps=e.steps()))

        def choose(exam):
            if exam != self.exam:
                self.exam, self.exam_score = exam, None

        return form_view(
            self, tr('phone.view_123'), tr('phone.view_126'),
            (tr('phone.exam_card_01', name=PROTAGONIST.name, department_grade=PROTAGONIST.department_grade),
             tr('phone.exam_card_02', student_id=PROTAGONIST.student_id)),
            [Question("exam", tr('phone.exam_question'), tuple((name, key) for key, (name, _) in EXAMS.items()),
                      self.exam, choose),
             Question("score", tr('phone.score_question'),
                      tuple((score, score) for score in EXAMS[self.exam][1]) if self.exam else (),
                      self.exam_score, lambda score: setattr(self, "exam_score", score)),
             Question("same", "", ((tr('phone.exam_confirm'), True),), self.exam_confirmed,
                      lambda value: setattr(self, "exam_confirmed", value))],
            tr('phone.view_131'), lambda: e.problems(self.exam, self.exam_score, self.exam_confirmed),
            e.file_form, steps=e.steps())

    def _chat_quick_reply(self, fn):
        fn()
        self.scroll = 100000

    def view(self):
        repair_view = repair_page(self)
        if repair_view is not None:
            return repair_view
        card_view = card_page(self)
        if card_view is not None:
            return card_view
        p, e, enrollment = self.progress, self.progress.english, self.progress.enrollment
        page, key = self.path[-1]
        if page == "home":
            unread = sum(not n.read for n in p.notifications)
            unread_mail = sum(not reply.read for reply in enrollment.replies)
            return PhoneView(tr('phone.view_01'), p.time_label,
                             tr('phone.view_02', name=(PROTAGONIST.name), department_grade=(PROTAGONIST.department_grade), student_id=(PROTAGONIST.student_id), cash=(p.cash), transit=(p.transit)), [
                Option(tr('phone.view_03'), lambda: self.go("tasks"), tr('phone.view_04'), "任"),
                Option(tr('phone.view_05'), lambda: self.go("chat"), tr('phone.view_06'), "訊"),
                Option(tr('phone.email_title'), lambda: self.go("email"), tr('phone.view_07', unread_mail=(unread_mail)), "郵", badge=unread_mail),
                Option(tr('phone.view_08'), lambda: self.go("enrollment"), tr('phone.view_09'), "課"),
                Option(tr('phone.view_10'), lambda: self.go("browser"), tr('phone.view_11'), "網"),
                Option(tr('phone.view_12'), lambda: self.go("achievements"), tr('phone.view_13', value=(len(p.achievements)), value_2=(len(ACHIEVEMENTS))), "獎"),
                Option(tr('phone.view_14'), lambda: self.go("profile"), tr('phone.view_15', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id)), "資"),
                Option(tr('phone.view_16'), lambda: self.go("notifications"), tr('phone.view_17', unread=(unread)), "鈴", badge=unread),
                Option(tr('phone.view_18'), lambda: self.go("wait"), tr('phone.view_19'), "時"),
                Option(tr('phone.view_20'), lambda: self.go("guide"), tr('phone.view_21'), "說"),
                Option(tr('phone.view_22'), self._open_settings, tr('phone.view_23'), "設"),
            ])
        if page == "profile":
            return PhoneView(
                tr('phone.view_14'),
                tr('phone.view_24', school_name=(PROTAGONIST.school_name)),
                tr('phone.view_25', value=(PROTAGONIST.detail_text())),
            )
        if page == "achievements":
            # The HUD draws the badge wall itself; there is nothing to choose.
            return PhoneView(tr('phone.view_12'), tr('phone.view_13', value=(len(p.achievements)), value_2=(len(ACHIEVEMENTS))), "")
        if page == "tasks":
            tasks = p.tasks()
            complete = sum(t.status.value == "已完成" for t in tasks)
            summary = tr('phone.summary_01', complete=(complete), value=(len(tasks)))
            if p.ending_available:
                summary += tr('phone.view_26')
            elif p.ready_to_return_home:
                summary += tr('phone.view_27')
            else:
                summary += tr('phone.view_28')
            return PhoneView(tr('phone.view_03'), tr('phone.view_29'), summary, [
                Option(t.title, lambda task=t.id: self.go("task", task),
                       display_name(t.status.value)+(tr('phone.view_30') if p.navigation_on and p.tracked == t.id else ""), "完" if t.status.value == "已完成" else "任")
                for t in tasks])
        if page == "task":
            task = p.task(key)
            options = ([] if task.status.value == "已完成" else
                       [Option(tr('phone.options_05'), self._stop_guiding, tr('phone.options_06'))]
                       if p.navigation_on and p.tracked == key else
                       [Option(tr('phone.options_01'), lambda: self._track(key), tr('phone.options_02'))])
            if key == "card" and not p.card.completed:
                options.append(Option(tr('phone.view_31'), lambda: self.go("card_system"), tr('phone.view_32')))
                options.append(Option(tr('phone.view_33'), lambda: self.go("article", "card"), tr('phone.view_34')))
            if key == "repair":
                if p.repair.completed:
                    options.append(Option(tr('phone.view_35'), lambda: self.go("repair_record")))
                else:
                    options.append(Option(tr('phone.view_36'), lambda: self.go("repair_form"), tr('phone.view_37')))
                    options.append(Option(tr('phone.view_38'), lambda: self.go("article", "repair"), tr('phone.view_34')))
            return PhoneView(task.title, task.status.value, task.objective+"\n\n"+task.detail, options)
        if page == "email":
            if "enrollment" not in p.started:
                return PhoneView(tr('phone.email_title'), tr('phone.view_39'), tr('phone.view_40'))
            options = []
            if not enrollment.consent and enrollment.pending_mail is None:
                options.append(self._compose_option())
            options.extend([
                Option(tr('phone.view_41'), lambda: self.go("mail_inbox"), tr('phone.view_42', value=(len(enrollment.replies))), "訊"),
                Option(tr('phone.view_43'), lambda: self.go("mail_outbox"), tr('phone.view_44', value=(len(enrollment.sent))), "郵"),
                Option(tr('phone.view_45'), lambda: self.go("article", "chinese"), tr('phone.view_46'), "網"),
            ])
            if enrollment.consent_read:
                options.append(Option(tr('phone.view_47'), lambda: self.go("enrollment"), tr('phone.view_48'), "課"))
            return PhoneView(tr('phone.email_title'), tr('phone.view_49'), enrollment.objective(), options)
        if page == "compose":
            if "enrollment" not in p.started:
                return PhoneView(tr('phone.label_02'), "", tr('phone.view_50'))
            options = [Option(label, lambda name=name: self.go("mail_field", name), self.mail_draft.text(name))
                       for name, (label, _) in MAIL_FIELDS.items()]
            options.append(Option(tr('phone.view_51'), lambda: self.go("mail_preview"), tr('phone.view_52')))
            return PhoneView(tr('phone.label_02'), tr('phone.view_53'), tr('phone.view_54'), options)
        if page == "mail_field":
            label, choices = MAIL_FIELDS[key]
            return PhoneView(label, tr('phone.view_55'), tr('phone.view_56'), [
                Option(text, lambda value=value: self._mail_field(key, value))
                for value, text in p.arrange("mail:"+key, choices)])
        if page == "mail_preview":
            if enrollment.consent or enrollment.pending_mail is not None:
                return PhoneView(tr('phone.view_55'), tr('phone.view_57'), tr('phone.view_58'))
            def send_now():
                before = len(enrollment.sent)
                msg = enrollment.send_mail(p, self.mail_draft)
                self.show_result(tr('phone.email_title'), msg, help_topic=None if len(enrollment.sent) > before else "chinese")
            return PhoneView(tr('phone.view_59'), tr('phone.view_60'), self.mail_draft.render(), [
                Option(tr('phone.view_61'), send_now, tr('phone.view_62'))])
        if page == "mail_outbox":
            return PhoneView(tr('phone.view_43'), tr('phone.view_63'), tr('phone.view_64') if not enrollment.sent else tr('phone.view_65'), [
                Option(mail.draft.text("subject"), lambda index=index: self.go("mail_sent", index),
                       tr('phone.view_66', value=(mail.time//1440+1), value_2=(mail.time%1440//60), value_3=(mail.time%60)), "郵")
                for index, mail in reversed(list(enumerate(enrollment.sent)))])
        if page == "mail_sent":
            return PhoneView(tr('phone.view_67'), TEACHER, enrollment.sent[key].draft.render())
        if page == "mail_inbox":
            def reply_title(rep):
                if rep.approved:
                    return tr('phone.reply_title_01')
                if rep.verdict == "impolite":
                    return tr('phone.reply_title_02')
                return tr('phone.reply_title_03')
            return PhoneView(tr('phone.view_41'), TEACHER, tr('phone.view_68') if not enrollment.replies else tr('phone.view_69'), [
                Option(reply_title(reply), lambda index=index: self._read_reply(index),
                       tr('phone.view_70') if reply.read else tr('phone.view_71'), "訊")
                for index, reply in reversed(list(enumerate(enrollment.replies)))])
        if page == "mail_reply":
            reply = enrollment.replies[key]
            verdict = reply.verdict or ("approved" if reply.approved else "incomplete")
            if reply.approved:
                options = [Option(tr('phone.view_47'), lambda: self.go("enrollment"), tr('phone.view_48'))]
                title = tr('phone.title_01')
            else:
                options = []
                if not enrollment.consent and enrollment.pending_mail is None:
                    options.append(self._compose_option(verdict))
                options.append(Option(tr('phone.view_72'), lambda: self.go("article", "chinese"), tr('phone.view_73')))
                title = tr('phone.title_02') if verdict == "impolite" else tr('phone.title_03')
            return PhoneView(title, TEACHER, reply.body, options)
        if page == "enrollment":
            if "enrollment" not in p.started:
                return PhoneView(tr('phone.view_08'), tr('phone.view_74'), tr('phone.view_75'))
            if not enrollment.consent_read:
                return PhoneView(tr('phone.view_08'), tr('phone.view_74'), tr('phone.view_76'), [
                    Option(tr('phone.view_77'), lambda: self.go("email"), tr('phone.view_78'))])
            if enrollment.submitted:
                body = (tr('phone.body_01', summary_line=(PROTAGONIST.summary_line))+enrollment.reason+"\n\n"+
                        (tr('phone.body_02') if enrollment.confirmed else
                         tr('phone.body_03') if enrollment.approved else
                         tr('phone.body_04')))
                options = ([Option(tr('phone.options_03'), lambda: self.show_result(tr('phone.options_04'), enrollment.confirm_timetable(p)))]
                           if enrollment.approved and not enrollment.confirmed else [])
                return PhoneView(tr('phone.view_79'), "已完成" if enrollment.confirmed else tr('phone.view_80') if enrollment.approved else tr('phone.view_81'), body, options)
            return PhoneView(tr('phone.view_82'), tr('phone.view_83'), tr('phone.view_84', summary_line=(PROTAGONIST.summary_line)), [
                Option(tr('phone.view_85'), self._select_course, tr('phone.view_86') if self.application_course == COURSE_ID else tr('phone.view_87')),
                Option(tr('phone.view_88'), lambda: self.go("enrollment_reason"), self.application_reason or tr('phone.view_89')),
                Option(tr('phone.view_90'), lambda: self.go("enrollment_preview"), tr('phone.view_91')),
            ])
        if page == "enrollment_reason":
            reasons = (tr('phone.reasons_01'), tr('phone.reasons_02'))
            return PhoneView(tr('phone.view_92'), tr('phone.view_74'), tr('phone.view_93'), [
                *[Option(reason, lambda reason=reason: self._application_reason(reason))
                  for reason in p.arrange("enrollment_reason", reasons)],
                Option(tr('phone.view_94'), lambda: self._application_reason("")),
            ])
        if page == "enrollment_preview":
            if enrollment.submitted:
                return PhoneView(tr('phone.view_82'), tr('phone.view_95'),
                                 tr('phone.view_96', summary_line=(PROTAGONIST.summary_line), COURSE_NAME=(COURSE_NAME), reason=(enrollment.reason)))
            return PhoneView(tr('phone.view_97'), tr('phone.view_98'),
                             tr('phone.view_99', summary_line=(PROTAGONIST.summary_line))+(display_name(COURSE_NAME) if self.application_course == COURSE_ID else tr('phone.view_87'))+
                             tr('phone.view_100')+TEACHER+tr('phone.view_101')+(self.application_reason or tr('phone.view_89')), [
                Option(tr('phone.view_102'), lambda: self.show_result(tr('phone.view_82'), enrollment.apply(p, self.application_course, self.application_reason)))])
        if page == "chat":
            chats = p.chats
            contacts = (
                ("roommates", tr('phone.contacts_01'), chats.messages["roommates"][-1][1], "室"),
                ("senior", "直屬學長", chats.messages["senior"][-1][1], "學"),
                ("family", "家人", e.messages[-1][1], "家"),
                ("campus_group", tr('phone.contacts_02'), chats.messages["campus_group"][-1][1], "群"),
            )
            return PhoneView(tr('phone.view_05'), tr('phone.view_103'), tr('phone.view_104'), [
                Option(name, lambda room=room: self.go("chat_room", room), preview, icon)
                for room, name, preview, icon in contacts
            ])
        if page == "chat_room":
            llm_chat_option = []
            if self.llm_enabled and self._on_open_chat_input is not None:
                if self._room_busy(key):
                    llm_chat_option.append(Option(tr('phone.view_105'), lambda: None, tr('phone.view_106'), "…"))
                else:
                    llm_chat_option.append(Option(tr('phone.view_107'), lambda room=key: self._open_chat_input(room), tr('phone.view_108'), "聊"))
            if key == "family":
                options = []
                if not e.greeted:
                    options.append(Option(tr('phone.view_109'), lambda: self._chat_quick_reply(e.greet_family)))
                if e.family == "new":
                    options.extend(p.arrange("family:new", [
                        Option(tr('phone.view_110'), lambda: self._chat_quick_reply(e.request_original), tr('phone.view_111')),
                        Option(tr('phone.view_112'), lambda: self._chat_quick_reply(e.request_photo)),
                    ]))
                elif e.family == "address":
                    options.extend(p.arrange("family:address", [
                        Option(tr('phone.view_113'), lambda: self._chat_quick_reply(lambda: e.send_address(p)),
                               tr('phone.format_04', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id), shipping_address=(PROTAGONIST.shipping_address))),
                        Option(tr('phone.view_114'), lambda: self._chat_quick_reply(lambda: e.send_address(p, complete=False))),
                    ]))
                else:
                    states = {"packing": tr('phone.states_01'), "shipped": tr('phone.states_02'),
                              "arrived": tr('phone.states_03'), "collected": tr('phone.states_04')}
                    options.append(Option(tr('phone.view_115'), lambda: self.show_result(tr('phone.view_116'), states[e.family])))
                options.extend(llm_chat_option)
                return PhoneView("家人", tr('phone.view_117'), "\n\n".join(tr('phone.format_03', speaker=(speaker), body=(body)) for speaker, body in e.messages), options, True)
            titles = {
                "roommates": (tr('phone.contacts_01'), tr('phone.titles_01')),
                "senior": ("直屬學長", tr('phone.titles_02')),
                "campus_group": (tr('phone.contacts_02'), tr('phone.titles_03')),
            }
            if key not in titles:
                raise ValueError(tr('phone.view_118', value=(key)))
            title, subtitle = titles[key]
            messages = p.chats.messages[key]
            options = [
                Option(question, lambda r=key, tid=tid: self._chat_quick_reply(lambda r=r, tid=tid: p.chats.reply(r, tid)))
                for tid, question in p.chats.available_topics(key)
            ] + list(llm_chat_option)
            return PhoneView(title, subtitle, "\n\n".join(tr('phone.format_02', speaker=(speaker), body=(body)) for speaker, body in messages), options, True)
        if page == "browser":
            system_options = [
                Option(tr('phone.system_options_01'), lambda: self.go("form"), tr('phone.system_options_02'), "表"),
                Option(tr('phone.system_options_03'), lambda: self.go("card_system"), tr('phone.system_options_04'), "校"),
                Option(tr('phone.system_options_05'), lambda: self.go("repair_home"), tr('phone.system_options_06'), "修"),
            ]
            article_options = [
                Option(title, lambda topic=topic: self.go("article", topic),
                       tr('phone.article_options_01') if self.knows(topic) else tr('phone.article_options_02', subtitle=(subtitle)), "網")
                for topic, (title, subtitle, _) in ARTICLES.items()
            ]
            return PhoneView(tr('phone.view_10'), tr('phone.view_119'), tr('phone.view_120'),
                             system_options + article_options)
        if page == "article":
            title, subtitle, body = ARTICLES[key]
            options = []
            if key == "english":
                options.append(Option(tr('phone.view_121'), lambda: self.go("form"), tr('phone.view_122')))
            elif key == "card":
                options.append(Option(tr('phone.view_31'), lambda: self.go("card_system")))
            elif key == "repair":
                options.append(Option(tr('phone.view_36'), lambda: self.go("repair_home")))
            return PhoneView(title, subtitle, body, options)
        if page == "form":
            return self._exam_form()
        if page == "notifications":
            unread = sum(not n.read for n in p.notifications)
            opts = []
            if unread:
                opts.append(Option(tr('phone.view_132', unread=(unread)), self._mark_all_notifications_read, tr('phone.view_133'), "讀"))
            opts.extend(
                Option(n.title, lambda index=index: self._notification(index),
                       (tr('phone.view_70') if n.read else tr('phone.view_71')) + tr('phone.view_134', value=(n.time // 1440 + 1), value_2=(n.time % 1440 // 60), value_3=(n.time % 60)),
                       "獎" if n.badge else "鈴", unread=not n.read)
                for index, n in reversed(list(enumerate(p.notifications)))
            )
            return PhoneView(tr('phone.view_16'), tr('phone.view_135', unread=(unread)) if unread else tr('phone.view_136'), tr('phone.view_137'), opts)
        if page == "wait":
            unread = sum(not n.read for n in p.notifications)
            wait_options = [
                Option(tr('phone.wait_options_01'), lambda: self._wait(60, tr('phone.wait_01')), tr('phone.wait_options_02')),
                Option(tr('phone.wait_options_03'), lambda: self._wait(180, tr('phone.wait_options_04')), tr('phone.wait_options_05')),
            ]
            if p.card.paid and not p.card.ready:
                def until_card():
                    before = len(p.notifications)
                    p.advance(max(0, p.card.ready_at - p.minutes))
                    new_notes = p.notifications[before:]
                    extra = tr('phone.extra_01', value=(len(new_notes))) if new_notes else ""
                    self.wait_feedback = tr('phone.self_wait_feedback_03', time_label=(p.time_label), extra=(extra))
                wait_options.append(Option(tr('phone.view_138'), until_card, tr('phone.view_139')))
            if unread:
                wait_options.append(Option(tr('phone.view_140', unread=(unread)), lambda: self.go("notifications"), tr('phone.view_141'), "鈴"))
            base_body = tr('phone.base_body_01')
            body = tr('phone.format_01', wait_feedback=(self.wait_feedback), base_body=(base_body)) if self.wait_feedback else (
                tr('phone.body_05', base_body=(base_body))
            )
            return PhoneView(tr('phone.view_18'), p.time_label, body, wait_options)
        if page == "guide":
            return PhoneView(tr('phone.view_20'), tr('phone.view_142'),
                             tr('phone.view_143'))
        if page == "result":
            options = []
            if self.result_help in ARTICLES:
                topic = self.result_help
                options.append(Option(tr('phone.view_144'), lambda topic=topic: self.go("article", topic), ARTICLES[topic][0]))
            options.append(Option(tr('phone.view_145'), self.back))
            return PhoneView(self.result[0], "", self.result[1], options)
        raise ValueError(tr('phone.view_146', page=(page)))
