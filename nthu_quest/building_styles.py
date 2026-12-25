"""Campus building profiles, keyed by the labels on the traced footprints."""
from dataclasses import dataclass


@dataclass(frozen=True)
class BuildingStyle:
    floors: int
    wall: str
    windows: str
    roof: str
    roof_color: str


# Roof forms and colors follow the 2026 campus guide. Wall colors and openings
# also use the campus map photo index and the housing/construction galleries.
# Floors are reduced where needed to read at game scale.
B = BuildingStyle
BUILDING_STYLES = {
    "南校區變電站": B(1, "gray", "blank", "ridge", "gray"),
    "立體機車停車場": B(4, "brick", "open", "metal", "charcoal"),
    "文齋": B(6, "pale", "ribbon", "ridge", "blue"),
    "慧齋": B(3, "sand", "punched", "parapet", "slate"),
    "靜齋": B(3, "pale", "balcony", "terrace", "blue"),
    "雅齋": B(3, "gray", "balcony", "parapet", "slate"),
    "清齋": B(10, "pale", "balcony", "terrace", "sand"),
    "新齋": B(7, "rose", "frame", "parapet", "blue"),
    "平齋": B(3, "pale", "punched", "parapet", "gray"),
    "明齋": B(3, "pale", "balcony", "parapet", "blue"),
    "學齋": B(6, "pale", "punched", "terrace", "slate"),
    "鴻齋": B(6, "sand", "balcony", "parapet", "blue"),
    "儒齋": B(6, "sand", "balcony", "terrace", "blue"),
    "義齋": B(5, "gray", "ribbon", "parapet", "blue"),
    "誠齋": B(4, "sand", "punched", "parapet", "blue"),
    "華齋": B(4, "gray", "punched", "parapet", "slate"),
    "實齋交誼廳": B(2, "rose", "glass", "flat", "slate"),
    "實齋": B(4, "pale", "balcony", "parapet", "blue"),
    "仁齋": B(4, "rose", "ribbon", "parapet", "blue"),
    "禮齋": B(4, "pale", "punched", "terrace", "slate"),
    "信齋": B(5, "pale", "balcony", "parapet", "blue"),
    "碩齋": B(6, "pale", "balcony", "parapet", "blue"),
    "學人宿舍": B(7, "pale", "balcony", "terrace", "blue"),
    "清華會館": B(6, "gray", "balcony", "terrace", "gray"),
    "教職員單身宿舍32-34": B(5, "pale", "punched", "parapet", "blue"),
    "第二招待所": B(5, "sand", "balcony", "terrace", "slate"),
    "莊敬樓": B(5, "pale", "punched", "parapet", "blue"),
    "西院宿舍63-66": B(6, "pale", "balcony", "parapet", "blue"),
    "西院宿舍59-62": B(6, "pale", "balcony", "parapet", "slate"),
    "西院宿舍52-58": B(6, "pale", "balcony", "parapet", "blue"),
    "西院宿舍51-57": B(5, "sand", "balcony", "parapet", "blue"),
    "西院宿舍45-50": B(5, "pale", "punched", "parapet", "blue"),
    "西院宿舍26-32": B(5, "pale", "balcony", "parapet", "blue"),
    "西院宿舍17-20": B(6, "pale", "balcony", "terrace", "blue"),
    "西院宿舍1-16": B(5, "pale", "balcony", "parapet", "slate"),
    "自強樓": B(6, "pale", "balcony", "parapet", "blue"),
    "校友體育館": B(2, "gray", "glass", "metal", "silver"),
    "駐警隊": B(2, "brick", "glass", "flat", "gray"),
    "蒙民偉樓": B(5, "gray", "ribbon", "terrace", "blue"),
    "體育館": B(3, "pale", "glass", "metal", "silver"),
    "桌球館": B(2, "pale", "glass", "barrel", "silver"),
    "游泳池": B(3, "pale", "glass", "barrel", "silver"),
    "室內網球場": B(2, "gray", "open", "barrel", "green"),
    "學生閱讀活動室": B(2, "pale", "ribbon", "flat", "blue"),
    "小吃部": B(2, "pale", "glass", "metal", "gray"),
    "風雲樓": B(4, "sand", "ribbon", "terrace", "blue"),
    "水木生活中心": B(3, "gray", "glass", "parapet", "slate"),
    "社團辦公室": B(2, "pale", "ribbon", "parapet", "blue"),
    "君山音樂廳（聯電館）": B(3, "pale", "glass", "terrace", "silver"),
    "清華名人堂、餐廳": B(2, "sand", "glass", "skylight", "slate"),
    "合勤演藝聽": B(2, "pale", "ribbon", "flat", "blue"),
    "醫輔大樓": B(3, "brick", "punched", "parapet", "blue"),
    "宏亮美術館": B(2, "stone", "lobby", "terrace", "sand"),
    "竹師教育學院大樓": B(6, "brick", "ribbon", "terrace", "slate"),
    "清華實驗室": B(6, "pale", "punched", "parapet", "blue"),
    "創新育成中心（新）": B(5, "pale", "glass", "garden", "silver"),
    "台積館：科技管理學院": B(6, "brick", "ribbon", "parapet", "blue"),
    "生命科學二館": B(6, "pale", "ribbon", "terrace", "blue"),
    "生命科學一館": B(4, "gray", "ribbon", "parapet", "blue"),
    "工科新館": B(6, "pale", "punched", "terrace", "slate"),
    "生醫工程與環境科學館": B(6, "gray", "punched", "terrace", "blue"),
    "生物科技館": B(3, "pale", "punched", "parapet", "blue"),
    "高能光電實驗室": B(3, "gray", "punched", "ridge", "blue"),
    "加速器館": B(3, "sand", "ribbon", "metal", "slate"),
    "同位素館": B(2, "rose", "punched", "flat", "blue"),
    "原子爐": B(4, "gray", "glass", "terrace", "slate"),
    "綠色低碳能源教學研究大樓（李存敏館）": B(5, "pale", "ribbon", "skylight", "blue"),
    "工科館": B(4, "pale", "glass", "parapet", "blue"),
    "物理館": B(5, "stone", "ribbon", "mechanical", "charcoal"),
    "劉炯朗館": B(6, "pale", "punched", "terrace", "blue"),
    "台達館": B(7, "pale", "glass", "garden", "gray"),
    "合金實驗室": B(2, "pale", "punched", "metal", "blue"),
    "材料實驗室": B(2, "pale", "punched", "parapet", "slate"),
    "材料科技館": B(4, "rose", "ribbon", "parapet", "blue"),
    "工程三館": B(4, "sand", "ribbon", "parapet", "blue"),
    "第三綜合大樓": B(6, "pale", "grid", "terrace", "silver"),
    "第二綜合大樓": B(8, "pale", "ribbon", "parapet", "silver"),
    "第一綜合大樓：行政大樓": B(3, "pale", "ribbon", "parapet", "blue"),
    "教育館": B(3, "sand", "ribbon", "parapet", "slate"),
    "學習資源中心": B(7, "pale", "glass", "library", "gray"),
    "化工館": B(7, "rose", "frame", "parapet", "gray"),
    "總務處庫房": B(2, "pale", "punched", "metal", "slate"),
    "動機化學實驗館": B(3, "rose", "punched", "ridge", "blue"),
    "化學館": B(6, "brick", "ribbon", "terrace", "slate"),
    "科儀中心": B(4, "pale", "ribbon", "parapet", "blue"),
    "工程一館": B(6, "sand", "ribbon", "terrace", "blue"),
    "創新育成中心（舊）": B(2, "rose", "ribbon", "flat", "blue"),
    "第四綜合大樓": B(2, "pale", "ribbon", "parapet", "blue"),
}

UNKNOWN_BUILDING = BuildingStyle(2, "stone", "punched", "flat", "gray")
