"""Chinese-class story and the separate Email / formal enrollment workflow."""
from dataclasses import dataclass

import pygame

from .player_art import npc_sprite


COURSE_ID = "chinese"
COURSE_NAME = "中文"
TEACHER = "中文課授課教師"
CLASS_SCENE = "ee-125"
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


def classroom_seat(scenes):
    """Return (standable_approach, chair_visual_pos) for the protagonist's empty seat."""
    room = scenes.maps.get(CLASS_SCENE)
    if room is None:
        return None, None
    bounds = next((b for identifier, b in room.geometry_bounds if identifier == SEAT_ID), None)
    if bounds is None:
        raise ValueError("劉炯朗館 125 室找不到上課空座位。")
    x0, y0, x1, y1 = bounds
    chair_pos = pygame.Vector2((x0 + x1) / 2 + 1, y1 + 1)
    radius = scenes.player.radius
    candidates = [
        pygame.Vector2(x0 - radius - 4, (y0 + y1) / 2),
        pygame.Vector2((x0 + x1) / 2, y0 - radius - 4),
    ]
    for offset in range(18):
        candidates.append(pygame.Vector2(x0 - radius - 4 - offset, (y0 + y1) / 2))
        candidates.append(pygame.Vector2((x0 + x1) / 2, y0 - radius - 4 - offset))
    for point in candidates:
        if room.can_stand(point, radius):
            return point, chair_pos
    raise ValueError("劉炯朗館 125 室空座位旁沒有安全站立位置。")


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
        npcs.append((pos, npc_sprite("right", variant, seated=True, role="student")))
    board = next((el for el in room.root.iter() if el.get("data-kind") == "chalkboard"), None)
    screen = next((el for el in room.root.iter() if el.get("data-kind") == "projection-screen"), None)
    if board is not None:
        bx = float(board.get("x"))
        by = float(board.get("y"))
        bh = float(board.get("height"))
        sy_end = float(screen.get("y")) + float(screen.get("height")) if screen is not None else by + bh
        teacher_pos = pygame.Vector2(bx - 28, (by + sy_end) / 2)
        npcs.append((teacher_pos, npc_sprite("left", 0, seated=False, role="teacher")))
    return npcs
LECTURE = (
    ("第一堂課說明", "老師：歡迎來到第一堂中文課。今天先說明上課規則、作業評量與加簽方式。還沒選上、想要加簽的同學，也可以先旁聽今天的說明，再依程序提出申請。"),
    ("上課規則", "老師：請準時到課，先準備好指定的閱讀材料。討論時輪流發言，尊重不同觀點；有疑問可以在課堂提出。作業要依公告的期限與格式繳交，也請隨時留意課程通知。"),
    ("作業、評量與筆記", "老師：這學期會有閱讀、討論與短文作業，課堂參與、作業及期末成果都會納入評量。每次上課請記下閱讀重點、討論觀點和作業要求，建議準備筆記本，方便整理與複習。"),
    ("加簽方式", "老師：還沒選上中文課的同學，可以先寄 Email 給我，介紹自己、說明想加簽的課程與修課動機。收到同意回信後，仍要進加簽系統正式申請，最後確認中文課已加入課表。今天的說明到這裡，下課！"),
)
AFTER_CLASS_STORY = (
    "今天的規則與作業要求都說明完了。如果加簽成功，下次上中文課就要抄筆記，先去水木書苑買筆記本吧！"
    "\n\n我還沒選上這門課，今天是先來旁聽說明。接著查好老師的聯絡方式，寄 Email 提出加簽請求，再完成正式加簽。"
)

MAIL_FIELDS = {
    "recipient": ("收件人", (("teacher", TEACHER), ("office", "英文免修承辦人"))),
    "subject": ("主旨", (("clear", "中文課加簽申請"), ("vague", "老師你好"))),
    "introduction": ("自我介紹", (("full", "老師您好，我是想選修中文的新生，附上我的姓名與學號。"),
                                    ("missing", "老師，我有事情想問。"))),
    "course": ("課程資料", (("chinese", "我希望加簽中文課（劉炯朗館 125 教室）。"),
                              ("unspecified", "我想上你的課。"))),
    "motivation": ("修課動機", (("study", "希望加強閱讀理解與中文表達，願意完成課堂及作業要求。"),
                                 ("casual", "沒有特別的修課原因。"))),
    "request": ("加簽請求", (("request", "懇請老師同意讓我加簽中文課。"), ("greeting", "先跟老師打聲招呼。"))),
    "closing": ("信件結尾", (("polite", "謝謝老師撥空閱讀，敬祝教安。"), ("rude", "快點幫我加簽。"))),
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

    def text(self, field):
        return dict(MAIL_FIELDS[field][1]).get(getattr(self, field), "（尚未填寫）")

    def render(self):
        return (f"收件人：{self.text('recipient')}\n主旨：{self.text('subject')}\n\n"+
                "\n\n".join(self.text(field) for field in ("introduction", "course", "motivation", "request", "closing")))


@dataclass(frozen=True)
class SentMail:
    time: int
    draft: MailDraft
    missing: tuple


@dataclass
class TeacherReply:
    time: int
    mail_index: int
    approved: bool
    body: str
    read: bool = False


class EnrollmentMission:
    def __init__(self):
        self.course_known = False
        self.sent = []
        self.replies = []
        self.pending_mail = None
        self.reply_at = None
        self.consent = False
        self.consent_read = False
        self.submitted = False
        self.reason = ""
        self.review_at = None
        self.approved = False
        self.confirmed = False

    def send_mail(self, progress, draft):
        if not progress.first.completed or "enrollment" not in progress.started:
            return "先到劉炯朗館 125 教室聽完中文課說明，再向授課教師提出加簽。"
        if draft.recipient != "teacher":
            return "收件人不符，尚未寄出。請選擇中文課授課教師（不確定聯絡資訊可查瀏覽器的「中文課與加簽資訊」）。"
        if self.consent:
            return "老師已同意加簽，請閱讀回信並前往加簽系統正式申請。"
        if self.pending_mail is not None:
            return "已有一封信等待老師回覆，這次沒有重複寄出。"
        missing = tuple(MAIL_FIELDS[field][0] for field, value in GOOD_MAIL.items()
                        if getattr(draft, field) != value)
        self.sent.append(SentMail(progress.minutes, draft, missing))
        self.pending_mail = len(self.sent)-1
        self.reply_at = progress.minutes+30
        progress.advance(5)
        progress.notify("加簽 Email 已寄出", "中文課老師稍後會回覆，可以先處理其他待辦，或在手機休息。")
        return "Email 已寄出。寄件紀錄已保留，請等待老師回覆。"

    def tick(self, progress):
        if self.pending_mail is not None and progress.minutes >= self.reply_at:
            index = self.pending_mail
            mail = self.sent[index]
            approved = not mail.missing
            if approved:
                body = ("同學你好，謝謝你完整說明。我同意你加簽中文課。"
                        "\n\n請再到加簽系統選擇「中文」，填寫理由並正式送出。審核完成後，記得確認課程已加入課表。")
                self.consent = True
            else:
                body = "同學你好，請補充或調整以下資料後再寄一次："+"、".join(mail.missing)+"。\n\n我需要完整的課程與個人資料，以及清楚、禮貌的加簽請求。"
            self.replies.append(TeacherReply(progress.minutes, index, approved, body))
            self.pending_mail = None
            self.reply_at = None
            progress.notify("中文課老師回覆", "請打開 Email 閱讀老師的同意回信。" if approved else "信件需要補充資料，請打開 Email 查看回覆。")
        if self.submitted and not self.approved and progress.minutes >= self.review_at:
            self.approved = True
            progress.notify("中文課加簽審核完成", "請打開加簽系統，查看結果並確認中文課已加入課表。")

    def read_reply(self, index):
        reply = self.replies[index]
        reply.read = True
        if reply.approved:
            self.consent_read = True
        return reply.body

    def apply(self, progress, course, reason):
        if not progress.first.completed or "enrollment" not in progress.started:
            return "請先聽完中文課說明。"
        if not self.consent or not self.consent_read:
            return "需要先收到並閱讀老師同意加簽的 Email。"
        if self.submitted:
            return "正式申請已送出，不會重複送件。可以在這裡查看審核進度。"
        if course != COURSE_ID:
            return "請先選擇老師同意加簽的「中文」課程。"
        if not reason.strip():
            return "請先填寫加簽理由，再確認送出。"
        self.submitted = True
        self.reason = reason
        self.review_at = progress.minutes+60
        progress.advance(5)
        progress.notify("中文課正式加簽已送出", "等待教師審核，稍後請回加簽系統確認結果。")
        return "正式申請已送出，等待教師審核。老師的同意 Email 與申請紀錄都已保留。"

    def confirm_timetable(self, progress):
        if self.confirmed:
            return "已確認中文課加入課表，加簽任務已完成。"
        if not self.submitted or not self.approved:
            return "審核尚未完成，還不能確認正式選課結果。"
        self.confirmed = True
        progress.notify("中文課加簽完成", "已確認「中文」正式加入課表，上課地點為劉炯朗館 125 教室。")
        return "已確認中文課加入正式課表！加簽任務完成。記得帶筆記本來上課。"

    @property
    def waiting(self):
        return self.pending_mail is not None or (self.submitted and not self.approved)

    def objective(self):
        if self.confirmed:
            return "已確認中文課正式加入課表。"
        if self.approved:
            return "加簽審核完成，打開加簽系統確認中文課已加入課表。"
        if self.submitted:
            return "正式加簽已送出，等待審核；可以先處理其他待辦。"
        if self.consent:
            return ("打開加簽系統，選擇中文課、填寫理由並正式送出。" if self.consent_read else
                    "老師已回覆，請打開 Email 閱讀同意加簽的回信。")
        if self.pending_mail is not None:
            return "等待中文課老師回覆 Email；可先買筆記本或休息。"
        if self.replies:
            return "依老師回信補齊資料，再寄出加簽 Email。"
        return "寄 Email 向中文課老師申請加簽（不確定細節可查瀏覽器）。"
