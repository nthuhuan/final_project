"""Achievement list: which badge belongs to which accomplishment."""
from .strings import tr
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Achievement:
    id: str  # also the file prefix in assets/achievements/png
    name: str
    condition: str
    earned: Callable | None = None  # One-off events award their badges directly.


TWO_ONE_SLOPE = Achievement("two_one_slope", tr('achievements.two_one_slope_01'), tr('achievements.two_one_slope_02'))
WOOF_WOOF = Achievement("woof_woof", tr('achievements.woof_woof_01'), tr('achievements.woof_woof_02'))
STRONG_WIND = Achievement("strong_wind", tr('achievements.strong_wind_01'), tr('achievements.strong_wind_02'))
HAWAII_JET = Achievement("hawaii_jet", tr('achievements.hawaii_jet_01'), tr('achievements.hawaii_jet_02'))
OLOO_SCOOTER = Achievement("oloo_scooter", tr('achievements.oloo_scooter_01'), tr('achievements.oloo_scooter_02'))
POTHOLE = Achievement("pothole", tr('achievements.pothole_01'), tr('achievements.pothole_02'))
RED_LIGHT_WAIT = Achievement("red_light_wait", tr('achievements.red_light_wait_01'), tr('achievements.red_light_wait_02'))
NOTEBOOK_THIEF = Achievement("notebook_thief", tr('achievements.notebook_thief_01'), tr('achievements.notebook_thief_02'))


# Display order on the phone's achievement page.
ACHIEVEMENTS = (
    Achievement("chinese_genius", tr('achievements.achievements_01'), tr('achievements.achievements_02'), lambda p: p.is_complete("campus")),
    Achievement("course_add_master", tr('achievements.achievements_03'), tr('achievements.achievements_04'), lambda p: p.is_complete("enrollment")),
    Achievement("money_lover", tr('achievements.achievements_05'), tr('achievements.achievements_06'), lambda p: p.is_complete("atm")),
    Achievement("wordless_book", tr('achievements.achievements_07'), tr('achievements.achievements_08'), lambda p: p.is_complete("notebook")),
    NOTEBOOK_THIEF,
    # The parcel is one step of the English waiver rather than a task of its own.
    Achievement("value_parcel", tr('achievements.achievements_09'), tr('achievements.achievements_10'), lambda p: p.english.family == "collected"),
    Achievement("wow_damn", tr('achievements.wow_damn_name'), tr('achievements.achievements_11'), lambda p: p.is_complete("english")),
    Achievement("edison", tr('achievements.achievements_12'), tr('achievements.achievements_13'), lambda p: p.is_complete("repair")),
    Achievement("six_seven", tr('achievements.six_seven_name'), tr('achievements.achievements_14'), lambda p: p.is_complete("card")),
    Achievement("construction_ruins", tr('achievements.achievements_15'), tr('achievements.achievements_16'), lambda p: "construction" in p.visited),
    Achievement("dyy_love", tr('achievements.achievements_17'), tr('achievements.achievements_18'), lambda p: "chenggong_lake" in p.visited),
    Achievement("mei_yiqi_expedition", tr('achievements.achievements_19'), tr('achievements.achievements_20'), lambda p: {"mei_garden", "mei_tomb"} <= p.visited),
    Achievement("sidestep_master", tr('achievements.achievements_21'), tr('achievements.achievements_22'), lambda p: p.sidesteps >= 10),
    TWO_ONE_SLOPE,
    WOOF_WOOF,
    STRONG_WIND,
    HAWAII_JET,
    OLOO_SCOOTER,
    POTHOLE,
    RED_LIGHT_WAIT,
)
ACHIEVEMENT_IDS = frozenset(achievement.id for achievement in ACHIEVEMENTS)
