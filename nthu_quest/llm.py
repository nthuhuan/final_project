"""Non-blocking OpenAI API client and campus-aware prompt builders."""
from .strings import language, tr, listed
import json
import queue
import re
import threading
import urllib.error
import urllib.request

from .course import ENROLLMENT_INFO_FIELDS, IMPOLITE_REPLY
from .profile import PROTAGONIST

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_TIMEOUT = 30.0

ROOM_PERSONAS = {
    "roommates": {
        "speakers": ("室友阿翰", "室友小凱"),
        "prompt": (
            "你正在扮演清華大學禮齋 103 室的兩位大學新鮮人室友之一（「室友阿翰」或「室友小凱」），"
            "在宿舍群組裡跟剛搬進 2 床的主角聊天。"
            "阿翰個性熱心爽朗、喜歡約吃小吃部或夜市宵夜；小凱比較細心。"
            "背景知識（只有當主角明確問到該問題時才能簡短回答，沒問到絕對不要主動提）：\n"
            "- 如果主角問包裹怎麼領：禮齋一樓二區服務中心，要帶學生證核對。\n"
            "- 如果主角問燈壞了怎麼辦：可以用手機的學生宿舍修繕系統報修（禮齋 103 室 2 床）。\n"
            "- 如果主角問路：不要虛構手機地圖搜尋 App，可提醒按 M 看校園全圖或在手機「任務」看金色箭頭導航。\n"
            "【重要防爆雷原則】絕對不要主動指導主角接下來要做什麼、不要把沒被問到的任務流程講出來，像真實室友一樣自然簡短聊天即可（1~2句台灣大學生繁體中文）。\n"
            '必須只回傳 JSON：{"speaker": "室友阿翰" 或 "室友小凱", "reply": "回覆內容"}。'
        ),
    },
    "senior": {
        "speakers": ("直屬學長",),
        "prompt": (
            "你正在扮演清華大學的「直屬學長」，在通訊軟體裡跟大一新生（主角）聊天。\n"
            "【重要防爆雷原則】\n"
            "- 絕對不要主動把遊戲待辦事項或完整攻略講出來！\n"
            "- 如果主角只是打招呼或泛泛問候，就輕鬆寒暄鼓勵即可，不要主動列出一堆該做的事。\n"
            "- 只有當主角『明確問到特定主題』時，才針對他問的那一件事給簡短、自然的方向提示（不要一次講完後面所有關卡細節）。\n"
            "你懂的校園常識（僅在被明確問到對應主題時簡答）：\n"
            "- 中文課加簽：先旁聽劉炯朗館 125 第一堂課，再禮貌寫信給老師，收到同意回信後再去加簽系統送出申請。\n"
            "- 買筆記本／領錢：風雲樓 1F 水木書苑有文具，郵局旁有 ATM。\n"
            "- 圖書館印東西：旺宏館進館刷學生證，1F 有自助影列印機可用電子票證付費。\n"
            "- 英文免修／學生證遺失／宿舍報修：被問到才簡短指路（也可提醒看手機瀏覽器說明）。\n"
            "- 找路／館舍位置：本遊戲手機裡「沒有」地圖搜尋 App 或 Google Maps，絕對不要叫主角用手機地圖搜尋！被問到某館舍怎麼走時，請提醒他按鍵盤 M 鍵切換校園全圖，或在手機「任務」切換導航目標、跟著畫面上的金色箭頭走。\n"
            "語氣友善輕鬆像真學長（1~3句繁體中文）。\n"
            '必須只回傳 JSON：{"speaker": "直屬學長", "reply": "回覆內容"}。'
        ),
    },
    "campus_group": {
        "speakers": ("系學會幹部",),
        "prompt": (
            "你正在扮演清華大學的「系學會幹部」，在「系上新生通知群」裡回覆新生訊息。"
            "【重要防爆雷原則】不要主動列出任務步驟或指導主角接下來要做什麼；只簡短自然回應主角講的話（1~2句繁體中文），有具體校務疑問可提醒查看手機瀏覽器說明；也不要虛構不存在的手機地圖搜尋 App（找路請按 M 看全圖或用手機任務導航）。"
            '必須只回傳 JSON：{"speaker": "系學會幹部", "reply": "回覆內容"}。'
        ),
    },
    "family": {
        "speakers": ("家人",),
        "prompt": (
            "你正在扮演主角的「家人」（爸媽），在手機通訊軟體裡跟剛上清大、搬進宿舍的主角聊天。"
            "語氣溫暖自然，像真實台灣父母傳 LINE（1~2句簡短繁體中文，不要長篇大論）。\n"
            "【最高原則：嚴禁爆雷、嚴禁主動講出要做什麼！】\n"
            "- 你是一般家長，不知道學校內的任務流程，也絕對不能代替主角說出他要辦什麼事或要寄什麼東西。\n"
            "- 如果主角只說「可以寄東西來嗎」「有東西忘記帶」「幫我寄個東西」等沒講品項的話：\n"
            "  絕對『不可』主動猜或說出「成績單」「英檢」「IELTS」「英文免修」「收件姓名學號宿舍」「服務中心」等字眼！只能自然反問：「好啊，你需要我們幫你寄什麼東西過去？」（action 必為 \"none\"）。\n"
            "- 絕對『不可』在任何回覆中提及校內後續手續（例如填表單、圖書館影印、領包裹流程、交件地點等）。\n"
            "- 只有當主角自己先明確說出要寄「成績單 / 英檢成績單 / IELTS 成績單」時，家人才回應有看到正本，並自然問要寄到哪裡（需要收件人資料與宿舍房號）。\n"
            "- 如果主角問能不能先拍照，不要主動展開寄件流程，只自然回覆可以拍、但正式用途可能還是會需要正本就好。\n\n"
            "根據主角『最新這則訊息』與『目前寄件狀態（family_stage）』決定 action：\n"
            "- \"none\"：一般閒聊、只問能不能寄東西但還沒說要寄什麼、只問拍照，或還沒給足夠收件資訊。\n"
            "- \"greet\"：主角向家人報平安、說已經搬進宿舍／安頓好了（不涉及寄件）。\n"
            "- \"request_original\"：僅當 family_stage == \"new\" 且主角『自己明確提到』要寄「成績單／英檢成績單／IELTS」但還沒給宿舍收件資料時使用；簡短確認並問要寄到哪裡（收件資料）。\n"
            "- \"send_address\"：僅當 family_stage == \"address\" 且主角提供了明確的宿舍收件資訊（例如禮齋、103 室，或明確表示給了姓名/學號/宿舍房號）時使用；簡短回覆收到資料、整理好就會寄出。\n"
            "- \"request_original_and_address\"：僅當 family_stage == \"new\" 且主角在同一則訊息裡『自己明確說要寄成績單』且『同時給了禮齋 103 室等宿舍收件資料』時使用；簡短回覆收到、整理好就寄出。\n"
            "注意：\n"
            "1. 如果 family_stage == \"address\" 但主角只說「寄到清華大學」沒給宿舍與房號，action 必須是 \"none\"，只簡單提醒還需要宿舍跟房號（別提其他流程）。\n"
            "2. 如果 family_stage 已經是 packing / shipped / arrived / collected，不可再觸發寄件動作（只能用 \"none\" 或未報平安時的 \"greet\"），也不要催促或指導主角去做其他校園任務。\n"
            "3. 如果主角問「什麼時候會寄到／多久會到」，絕對不要回答「3~5個工作日」等現實郵局天數！本遊戲寄件很快，請自然回覆「整理好寄出後大概一兩個小時就會送到，到貨時手機會通知」即可。\n"
            '必須只回傳 JSON：{"speaker": "家人", "reply": "回覆內容", "action": "none"|"greet"|"request_original"|"send_address"|"request_original_and_address"}。'
        ),
    },
}

EMAIL_REVIEW_SYSTEM_PROMPT = (
    "你正在扮演清華大學的「中文課授課教師」（上課地點：劉炯朗館 125 教室），負責審核學生寄來的『中文課加簽申請 Email』。\n"
    f"這位來信的主角學籍資料為：{PROTAGONIST.name}（{PROTAGONIST.gender}）、{PROTAGONIST.department_grade}、學號 {PROTAGONIST.student_id}。\n"
    "這門課需要學生在往來信件中累計提供 5 項資訊：「年級」、「科系」、「學號」、「姓名」、「理由」（想修中文課的原因）。\n"
    f"請寬鬆且合理地理解自然語意，不需要死板的表格或格式，只要大致意思有表達出來就算提供該項資訊（例如「我是{PROTAGONIST.department_grade}{PROTAGONIST.name}，學號 {PROTAGONIST.student_id}，想提升寫作能力」即涵蓋全部 5 項）。\n\n"
    "請嚴格依以下三種情況之一（verdict）審核「這封最新信件」：\n"
    "1. verdict = \"impolite\"（不禮貌）：\n"
    "   - 只有當學生這封信明顯無禮、傲慢、命令催促、嗆聲、罵人或態度極度敷衍挑釁（例如「快點幫我加簽」、「給不給簽啦」、「廢話少說」）時使用。\n"
    "   - 只是簡短、口語但基本尊重老師的信件，屬於禮貌範圍，不可判為 impolite。\n"
    "   - 若學生先前曾因不禮貌被拒，但這封最新信件態度轉為誠懇道歉或有禮貌，則不可再判為 impolite，請依資訊完整性審核（允許補救）。\n"
    "   - 判為 impolite 時，reply 必須完全固定為：「我不需要你這種態度的學生」。\n"
    "2. verdict = \"approved\"（同意加簽）：\n"
    "   - 學生態度大致上禮貌，且「先前已提供的資訊（already_provided）」加上「這封新信件提供的資訊（newly_provided）」已經涵蓋全部 5 項（年級、科系、學號、姓名、理由）。\n"
    "   - reply 用親切自然的中文課教授口吻同意加簽，並提醒學生接下來到「加簽系統」選擇中文課、填寫理由送出正式申請，審核通過後確認課表。\n"
    "3. verdict = \"incomplete\"（資訊不完整）：\n"
    "   - 學生態度大致上禮貌，但累計後仍缺少部分項目。\n"
    "   - 請在 newly_provided 陣列中列出這封信件新提供的項目（只能從「年級」「科系」「學號」「姓名」「理由」挑選），並在 missing 陣列列出累計後仍然缺少的項目。\n"
    "   - reply 請溫和告知已經收到對方的來信，並「只需要請學生補充漏掉的項目」，明確告訴對方已經提供過的資訊不用再重寫。\n\n"
    "請只回傳合法 JSON：\n"
    '{"verdict": "approved"|"incomplete"|"impolite", "newly_provided": ["年級", ...], "missing": ["學號", ...], "reply": "老師的繁體中文回信內容"}'
)


def build_room_context(progress, room):
    """Minimal, spoiler-free context containing only what this specific contact would naturally know."""
    profile_line = (
        f"主角基本資料：{PROTAGONIST.name}（{PROTAGONIST.gender}）、{PROTAGONIST.department_grade}、"
        f"學號 {PROTAGONIST.student_id}、住址 {PROTAGONIST.shipping_address}（{PROTAGONIST.dorm_bed} 床）"
    )
    if room == "family":
        e = progress.english
        stage_desc = {
            "new": "new（主角尚未明確說要寄什麼）",
            "address": "address（主角已說要寄成績單，正在等收件資料）",
            "packing": "packing（家裡正在整理準備寄出）",
            "shipped": "shipped（已寄出）",
            "arrived": "arrived（包裹已送達宿舍）",
            "collected": "collected（主角已領到包裹）",
        }.get(e.family, e.family)
        return (
            f"{profile_line}\n"
            f"目前時間：{progress.time_label}\n"
            f"主角是否已報平安：{'是' if e.greeted else '否'}\n"
            f"目前寄件狀態（family_stage）：{stage_desc}"
        )
    if room == "roommates":
        r = progress.repair
        lamp = "已報修" if r.completed else ("故障未報修" if r.broken else "正常")
        return f"{profile_line}\n目前時間：{progress.time_label}\n禮齋 103 寢室日光燈狀態：{lamp}"
    return f"{profile_line}\n目前時間：{progress.time_label}"


def build_progress_context(progress):
    """Compact Traditional Chinese summary of current game progress for LLM context."""
    e = progress.english
    en = progress.enrollment
    c = progress.card
    r = progress.repair
    lines = [
        f"主角個人資料：{PROTAGONIST.summary_line}，信箱 {PROTAGONIST.email}，住址 {PROTAGONIST.shipping_address}（{PROTAGONIST.dorm_bed} 床）",
        f"目前遊戲時間：{progress.time_label}",
        f"中文課旁聽：{'已完成' if progress.first.completed else f'進行中（第 {progress.first.lesson_index} 段）'}",
        f"中文課加簽：{'已完成' if en.confirmed else '審核通過待確認' if en.approved else '已送出正式申請' if en.submitted else '老師已同意' if en.consent else '等待回信' if en.pending_mail is not None else '尚未同意'}",
        f"英文免修寄件階段（family_stage）：{e.family}（已報平安：{'是' if e.greeted else '否'}，已填線上表單：{'是' if e.form_filed else '否'}，已影列印：{'是' if e.printed else '否'}，已交件受理：{'是' if e.accepted else '否'}）",
        f"學生證狀態：{'正常' if progress.has_student_card else '遺失補發中'}（掛失：{'是' if c.reported else '否'}，繳費：{'是' if c.paid else '否'}，可領卡：{'是' if c.ready else '否'}）",
        f"禮齋 103 日光燈：{'已報修' if r.completed else '故障未報修' if r.broken else '正常'}",
        f"水木書苑筆記本：{'已購買' if progress.notebook.completed else '手中未結帳' if progress.notebook.has_notebook else '尚未購買'}",
    ]
    return "\n".join(lines)


def _extract_json(text):
    raw = str(text or "").strip()
    if not raw:
        raise ValueError(tr('llm.extract_json_01'))
    try:
        return json.loads(raw)
    except ValueError:
        pass
    match = re.search(r"\{[\s\S]*\}", raw)
    if match:
        return json.loads(match.group(0))
    raise ValueError(tr('llm.extract_json_02'))


# Emoji, which the game's font has no glyphs for, and the marks that combine with them.
_PICTURES = "[\u200d\u20e3\u2300-\u23ff\u2600-\u27bf\u2b00-\u2bff\ufe00-\ufe0f\U0001f000-\U0001ffff]+"
# A Chinese font draws curly quotes as wide as a character, which tears "you’ve" apart.
_NARROW = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2011": "-", "\u00a0": " ", "\u2009": " ", "\u202f": " "})


_HAN = re.compile("[\u3400-\u9fff]")
# "Best regards," without a name after it.
_OPEN_SIGN_OFF = re.compile(r"\n+[ \t]*(?:(?:best|kind|warm) (?:regards|wishes)|regards|best|(?:yours )?sincerely)[,.]?\s*$", re.IGNORECASE)


def _drawable(text):
    """An AI's words in characters that the game can show."""
    text = str(text or "")
    # An emoji often stands where the full stop would be.
    text = re.sub(rf"(?<=[A-Za-z0-9])[ \t]*{_PICTURES}(?=\s*(?:[A-Z]|$))", ".", text)
    text = re.sub(rf"(?<=[\u3400-\u9fff])[ \t]*{_PICTURES}[ \t]*(?=[\u3400-\u9fff]|\s*$)", "\u3002", text)
    text = re.sub(rf"[ \t]*{_PICTURES}", "", text)
    if _HAN.search(text):
        text = re.sub(r"(?<=[A-Za-z])\u2019(?=[A-Za-z])", "'", text)
    else:
        text = _OPEN_SIGN_OFF.sub("", text.translate(_NARROW))
    return text.strip()


def _ask(caller, api_key, model, messages, parse):
    """One parsed answer. The instructions are Chinese, and now and then a phrase of them slips into an
    English reply; asking once more is enough to get a clean one."""
    result = parse(caller(api_key, model, messages, json_mode=True))
    if language() != "zh" and _HAN.search(result["reply"]):
        try:
            again = parse(caller(api_key, model, messages, json_mode=True))
        except Exception:
            return result  # The first answer is still a good one.
        if not _HAN.search(again["reply"]):
            return again
    return result


def call_openai_chat(api_key, model, messages, *, json_mode=True, timeout=DEFAULT_TIMEOUT, url=OPENAI_CHAT_URL):
    """Blocking HTTPS call to OpenAI Chat Completions API using stdlib urllib."""
    key = str(api_key or "").strip()
    if not key:
        raise ValueError(tr('llm.call_openai_chat_01'))
    payload = {
        "model": str(model or "gpt-4o-mini").strip() or "gpt-4o-mini",
        "messages": messages,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        detail = ""
        error_code = ""
        try:
            err_body = json.loads(err.read().decode("utf-8", errors="ignore"))
            detail = err_body.get("error", {}).get("message", "")
            error_code = err_body.get("error", {}).get("code", "")
        except Exception:
            detail = ""
        if err.code == 401:
            raise RuntimeError(tr('llm.call_openai_chat_02')) from err
        if err.code == 404 or error_code == "model_not_found":
            raise RuntimeError(tr('llm.call_openai_chat_03')) from err
        if err.code == 429:
            raise RuntimeError(tr('llm.call_openai_chat_04')) from err
        raise RuntimeError(tr('llm.call_openai_chat_05', code=(err.code), value=(('：' + detail) if detail else ''))) from err
    except urllib.error.URLError as err:
        raise RuntimeError(tr('llm.call_openai_chat_06', reason=(err.reason))) from err
    except TimeoutError as err:
        raise RuntimeError(tr('llm.call_openai_chat_07')) from err

    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(tr('llm.call_openai_chat_08'))
    content = choices[0].get("message", {}).get("content", "")
    if not content:
        raise RuntimeError(tr('llm.call_openai_chat_09'))
    return str(content)


def build_chat_messages(room, history, user_text, context_summary):
    persona = ROOM_PERSONAS[room]
    messages = [
        {"role": "system", "content": f"{persona['prompt']}\n\n【目前校園狀態】\n{context_summary}{tr('llm.chat_language')}"
                                      f"{tr('llm.family_language') if room == 'family' else ''}"},
    ]
    for speaker, text in history[-12:]:
        role = "user" if speaker == "我" else "assistant"
        prefix = "" if speaker == "我" else f"{speaker}："
        messages.append({"role": role, "content": f"{prefix}{text}"})
    messages.append({"role": "user", "content": user_text})
    return messages


def parse_chat_response(room, raw_text):
    persona = ROOM_PERSONAS[room]
    valid_speakers = persona["speakers"]
    data = _extract_json(raw_text)
    if not isinstance(data, dict):
        raise ValueError(tr('llm.parse_chat_response_01'))
    speaker = str(data.get("speaker", "")).strip()
    if speaker not in valid_speakers:
        speaker = valid_speakers[0]
    reply = _drawable(data.get("reply", ""))
    if not reply:
        raise ValueError(tr('llm.parse_chat_response_02'))
    action = str(data.get("action", "none")).strip() if room == "family" else "none"
    if action not in {"none", "greet", "request_original", "send_address", "request_original_and_address"}:
        action = "none"
    return {"speaker": speaker, "reply": reply, "action": action}


def build_email_review_messages(subject, body, context_summary, *, already_provided=(), history=()):
    provided_list = [f for f in ENROLLMENT_INFO_FIELDS if f in already_provided]
    missing_before = [f for f in ENROLLMENT_INFO_FIELDS if f not in already_provided]
    history_block = ""
    if history:
        turns = []
        for idx, (sent_text, reply_text) in enumerate(history[-4:], 1):
            turns.append(f"--- 第 {idx} 封往來 ---\n[學生來信]\n{sent_text}\n[教授回覆]\n{reply_text}")
        history_block = "\n\n【先前信件往來紀錄】\n" + "\n\n".join(turns)
    user_content = (
        f"【目前校園狀態】\n{context_summary}\n\n"
        f"【先前已提供過的資訊（不用再要）】\n{'、'.join(provided_list) if provided_list else '（尚未提供任何項目）'}\n"
        f"【本次寄信前仍缺少的資訊】\n{'、'.join(missing_before) if missing_before else '（已全數提供）'}"
        f"{history_block}\n\n"
        f"【學生最新寄來的加簽 Email】\n"
        f"主旨：{subject.strip() or '（未填主旨）'}\n\n"
        f"{body.strip()}"
    )
    return [
        {"role": "system", "content": EMAIL_REVIEW_SYSTEM_PROMPT+tr('llm.email_language')},
        {"role": "user", "content": user_content},
    ]


def _words(text):
    """Words, numbers and single Chinese characters, to compare a quote with the text it comes from."""
    return set(re.findall(r"[a-z0-9]{2,}|[\u3400-\u9fff]", str(text or "").casefold()))


def parse_email_review_response(raw_text, *, already_provided=(), email=""):
    data = _extract_json(raw_text)
    if not isinstance(data, dict):
        raise ValueError(tr('llm.parse_email_review_response_01'))

    raw_verdict = str(data.get("verdict", "")).strip().lower()
    if raw_verdict not in ("approved", "incomplete", "impolite"):
        raw_verdict = "approved" if bool(data.get("approved", False)) else "incomplete"

    already = {f for f in already_provided if f in ENROLLMENT_INFO_FIELDS}
    newly_raw = data.get("newly_provided")
    has_explicit_newly = isinstance(newly_raw, list)
    quotes = data.get("quotes")
    if has_explicit_newly and isinstance(quotes, dict):
        # The English instructions ask for the student's own words first. The AI also knows the student record,
        # so it may count an item that it found no words for or that it copied from there.
        written = _words(email)
        newly_raw = [item for item in map(str.strip, map(str, newly_raw)) if item not in quotes or _words(quotes[item]) & written]
    newly_provided = tuple(
        dict.fromkeys(str(item).strip() for item in (newly_raw or ()) if str(item).strip() in ENROLLMENT_INFO_FIELDS)
    )
    missing_raw = data.get("missing", [])
    raw_missing = tuple(str(item).strip() for item in missing_raw if str(item).strip()) if isinstance(missing_raw, list) else ()
    reply = _drawable(data.get("reply", ""))

    if raw_verdict == "impolite":
        remaining = tuple(f for f in ENROLLMENT_INFO_FIELDS if f not in already)
        return {
            "verdict": "impolite",
            "approved": False,
            "newly_provided": (),
            "missing": remaining,
            "reply": IMPOLITE_REPLY,
        }

    if has_explicit_newly:
        combined = already | set(newly_provided)
        remaining = tuple(f for f in ENROLLMENT_INFO_FIELDS if f not in combined)
        if not remaining:
            verdict = "approved"
            approved = True
            missing = ()
            if not reply or raw_verdict == "incomplete":
                reply = (
                    tr('llm.reply_01')
                )
        else:
            verdict = "incomplete"
            approved = False
            missing = remaining
            if not reply or raw_verdict == "approved":
                reply = (
                    tr('llm.reply_02', value=(listed(remaining)))
                )
    else:
        approved = (raw_verdict == "approved")
        verdict = "approved" if approved else "incomplete"
        if approved:
            newly_provided = tuple(f for f in ENROLLMENT_INFO_FIELDS if f not in already)
            missing = ()
        else:
            filtered_missing = tuple(f for f in raw_missing if f not in already)
            missing = filtered_missing or tuple(f for f in ENROLLMENT_INFO_FIELDS if f not in already)
        if not reply:
            if approved:
                reply = tr('llm.reply_03')
            else:
                reply = tr('llm.reply_04', value=(listed(missing)))

    return {
        "verdict": verdict,
        "approved": approved,
        "newly_provided": newly_provided,
        "missing": missing,
        "reply": reply,
    }


class LLMManager:
    """Runs OpenAI requests on daemon threads and delivers results on the main thread via poll()."""

    def __init__(self, caller=call_openai_chat):
        self._caller = caller
        self._results = queue.Queue()
        self.busy_rooms = set()
        self.testing_connection = False
        self.pending_email_reviews = set()

    def _spawn(self, worker, on_done):
        def run():
            try:
                value = worker()
                self._results.put((on_done, value, None))
            except Exception as error:
                self._results.put((on_done, None, error))

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        return thread

    def poll(self):
        """Invoke completed callbacks on the main thread; returns count processed."""
        processed = 0
        while True:
            try:
                on_done, value, error = self._results.get_nowait()
            except queue.Empty:
                break
            processed += 1
            on_done(value, error)
        return processed

    def test_connection(self, api_key, model, on_done):
        if self.testing_connection:
            return False
        self.testing_connection = True

        def worker():
            raw = self._caller(
                api_key,
                model,
                [
                    {"role": "system", "content": tr('llm.raw_01')},
                    {"role": "user", "content": "ping"},
                ],
                json_mode=True,
                timeout=30.0,
            )
            result = _extract_json(raw)
            if not isinstance(result, dict) or result.get("ok") is not True:
                raise ValueError(tr('llm.worker_01'))
            return tr('llm.worker_02', model=(model))

        def finish(value, error):
            self.testing_connection = False
            on_done(value, error)

        self._spawn(worker, finish)
        return True

    def send_chat(self, room, history, user_text, context_summary, api_key, model, on_done):
        if room in self.busy_rooms:
            return False
        self.busy_rooms.add(room)
        messages = build_chat_messages(room, history, user_text, context_summary)

        def worker():
            return _ask(self._caller, api_key, model, messages, lambda raw: parse_chat_response(room, raw))

        def finish(value, error):
            self.busy_rooms.discard(room)
            on_done(value, error)

        self._spawn(worker, finish)
        return True

    def review_email(self, mail_index, subject, body, context_summary, api_key, model, on_done, *,
                     already_provided=(), history=()):
        self.pending_email_reviews.add(mail_index)
        provided_snapshot = tuple(already_provided)
        messages = build_email_review_messages(
            subject, body, context_summary,
            already_provided=provided_snapshot, history=history,
        )

        def worker():
            return _ask(self._caller, api_key, model, messages,
                        lambda raw: parse_email_review_response(raw, already_provided=provided_snapshot, email=f"{subject}\n{body}"))

        def finish(value, error):
            self.pending_email_reviews.discard(mail_index)
            on_done(value, error)

        self._spawn(worker, finish)
        return True
