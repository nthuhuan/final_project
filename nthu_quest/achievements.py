"""Achievement list: which badge belongs to which accomplishment."""
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Achievement:
    id: str  # also the file prefix in assets/achievements/png
    name: str
    condition: str
    earned: Callable | None = None  # One-off events award their badges directly.


TWO_ONE_SLOPE = Achievement("two_one_slope", "唉呦我去", "從二一坡滑下來")
WOOF_WOOF = Achievement("woof_woof", "汪汪汪", "在校園遇到小狗")
STRONG_WIND = Achievement("strong_wind", "(風)好大受不了啦", "被風吹走")
HAWAII_JET = Achievement("hawaii_jet", "校長夏威夷專機", "看到高為元的飛機")
OLOO_SCOOTER = Achievement("oloo_scooter", "我阿嬤都比你快", "騎上 oloo 滑板車")


# Display order on the phone's achievement page.
ACHIEVEMENTS = (
    Achievement("chinese_genius", "中文小天才", "上完中文課", lambda p: p.is_complete("campus")),
    Achievement("course_add_master", "加簽小達人", "成功加簽中文課", lambda p: p.is_complete("enrollment")),
    Achievement("money_lover", "貪財貪財", "成功領錢", lambda p: p.is_complete("atm")),
    Achievement("wordless_book", "無字天書", "成功買到筆記本", lambda p: p.is_complete("notebook")),
    # The parcel is one step of the English waiver rather than a task of its own.
    Achievement("value_parcel", "又 value 到啦！", "成功領取包裹", lambda p: p.english.family == "collected"),
    Achievement("wow_damn", "Wow Damn!", "成功免修英文", lambda p: p.is_complete("english")),
    Achievement("edison", "愛迪生", "成功報修宿舍電燈", lambda p: p.is_complete("repair")),
    Achievement("six_seven", "67", "成功領到新的學生證", lambda p: p.is_complete("card")),
    Achievement("construction_ruins", "開發廢墟", "靠近打造未來的清華施工區", lambda p: "construction" in p.visited),
    Achievement("dyy_love", "dyy 的愛", "靠近成功湖", lambda p: "chenggong_lake" in p.visited),
    Achievement("mei_yiqi_expedition", "貽琦探險", "探索梅園與校長墳墓", lambda p: {"mei_garden", "mei_tomb"} <= p.visited),
    Achievement("sidestep_master", "閃身步達人", "用十次閃身步", lambda p: p.sidesteps >= 10),
    TWO_ONE_SLOPE,
    WOOF_WOOF,
    STRONG_WIND,
    HAWAII_JET,
    OLOO_SCOOTER,
)
ACHIEVEMENT_IDS = frozenset(achievement.id for achievement in ACHIEVEMENTS)
