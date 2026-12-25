"""One module for each campus building, or for a few of one type, and the tables that find
it by its name in map.svg.

To give a building artwork of its own, add its module here and its painter to the table
with the arguments it needs. A painter returns nothing for an outline it does not know;
building_art then falls back on the general artwork.
"""
from .accelerator_art import accelerator_props
from .administration_art import administration_props
from .alloy_lab_art import alloy_lab_props
from .alumni_gymnasium_art import alumni_gymnasium_props
from .arts_college_art import arts_college_props
from .ballpark_art import ballpark_props
from .bamboo_house_art import bamboo_house_props
from .biotechnology_art import biotechnology_props
from .bmes_art import bmes_props
from .campus_security_art import campus_security_props
from .che_art import che_props
from .chemistry_art import chemistry_props
from .cheng_dorm_art import cheng_dorm_props
from .club_office_art import club_office_props
from .delta_art import delta_props
from .drying_shed_art import drying_shed_props
from .education_art import education_props
from .education_hall_art import education_hall_props
from .electric_shop_art import electric_shop_props
from .engineering_1_art import engineering_1_props
from .engineering_3_art import engineering_3_props
from .ess_annex_art import ess_annex_props
from .ess_hall_art import ess_hall_props
from .faculty_dorm_art import faculty_dorm_props
from .fengyun_art import fengyun_props
from .foodcourt_art import foodcourt_props
from .general_4_art import general_4_props
from .green_energy_art import green_energy_props
from .guest_house_art import guest_house_props
from .gymnasium_art import gymnasium_props
from .hall_of_fame_art import hall_of_fame_props
from .health_center_art import health_center_props
from .hsin_dorm_art import hsin_dorm_props
from .hong_dorm_art import hong_dorm_props
from .hongliang_art import hongliang_props
from .hua_dorm_art import hua_dorm_props
from .hui_dorm_art import hui_dorm_props
from .humanities_art import humanities_props
from .incubation_art import incubation_props
from .indoor_tennis_art import indoor_tennis_props
from .instrument_center_art import instrument_center_props
from .isotope_art import isotope_props
from .jimei_pavilion_art import jimei_pavilion_props
from .jing_dorm_art import jing_dorm_props
from .junshan_art import junshan_props
from .li_dorm_art import li_dorm_props
from .life_science_art import life_science_props
from .literature_art import literature_props
from .liu_art import liu_props
from .macronix_art import macronix_props
from .materials_art import materials_props
from .materials_lab_art import materials_lab_props
from .ming_dorm_art import ming_dorm_props
from .mong_art import mong_props
from .motorcycle_tower_art import motorcycle_tower_props
from .old_incubation_art import old_incubation_props
from .photonics_art import photonics_props
from .physics_art import physics_props
from .ping_dorm_art import ping_dorm_props
from .pme_chemistry_art import pme_chemistry_props
from .qing_dorm_art import qing_dorm_props
from .reactor_art import reactor_props
from .reading_room_art import reading_room_props
from .ren_dorm_art import ren_dorm_props
from .reservoir_art import reservoir_props
from .ru_dorm_art import ru_dorm_props
from .second_guest_house_art import second_guest_house_props
from .shan_dorm_art import shan_dorm_props
from .shi_dorm_art import shi_dorm_props
from .shuimu_art import shuimu_props
from .shuo_dorm_art import shuo_dorm_props
from .site_office_art import site_office_props
from .south_substation_art import south_substation_props
from .storehouse_art import storehouse_props
from .swimming_pool_art import swimming_pool_props
from .table_tennis_art import table_tennis_props
from .tsing_hua_lab_art import tsing_hua_lab_props
from .tsmc_art import tsmc_props
from .wastewater_art import wastewater_props
from .water_tower_art import water_tower_props
from .wen_dorm_art import wen_dorm_props
from .west_house_art import west_house_props
from .west_row_art import west_row_props
from .west_slab_art import west_slab_props
from .west_tower_art import west_tower_props
from .west_walkup_art import west_walkup_props
from .xin_dorm_art import xin_dorm_props
from .xue_dorm_art import xue_dorm_props
from .ya_dorm_art import ya_dorm_props
from .yi_dorm_art import yi_dorm_props
from .zhuangjing_art import zhuangjing_props
from .ziqiang_art import ziqiang_props
from .zyxel_hall_art import zyxel_hall_props


FROM_OUTLINE = {  # painter(shape, rings)
    "台達館": delta_props,
    "小吃部": foodcourt_props,
    "體育館": gymnasium_props,
    "游泳池": swimming_pool_props,
    "人文社會學院": humanities_props,
    "物理館": physics_props,
    "風雲樓": fengyun_props,
    "第一綜合大樓": administration_props,
    "合勤演藝聽": zyxel_hall_props,
    "南校區變電站": south_substation_props,
}
FROM_MASK = {  # painter(shape, mask)
    "第四綜合大樓": general_4_props,
    "學習資源中心": macronix_props,
    "水木生活中心": shuimu_props,
}
FROM_BOTH = {  # painter(shape, rings, mask)
    "劉炯朗館": liu_props,
    "校友體育館": alumni_gymnasium_props,
    "駐警隊": campus_security_props,
    "桌球館": table_tennis_props,
    "誠齋": cheng_dorm_props,
    **dict.fromkeys(("實齋", "實齋交誼廳"), shi_dorm_props),
    "義齋": yi_dorm_props,
    "學齋": xue_dorm_props,
    "新齋": hsin_dorm_props,
    "清齋": qing_dorm_props,
    "鴻齋": hong_dorm_props,
    "化工館": che_props,
    "化學館": chemistry_props,
    "華齋": hua_dorm_props,
    "明齋": ming_dorm_props,
    "蒙民偉樓": mong_props,
    "儒齋": ru_dorm_props,
    "善齋": shan_dorm_props,
    "平齋": ping_dorm_props,
    "文齋": wen_dorm_props,
    "慧齋": hui_dorm_props,
    "靜齋": jing_dorm_props,
    "雅齋": ya_dorm_props,
    "碩齋": shuo_dorm_props,
    "學人宿舍": faculty_dorm_props,
    "莊敬樓": zhuangjing_props,
    "台積館：科技管理學院": tsmc_props,
    "竹師教育學院大樓": education_props,
    "教育館": education_hall_props,
    "電工房": electric_shop_props,
    "學生閱讀活動室": reading_room_props,
    "材料科技館": materials_props,
    "材料實驗室": materials_lab_props,
    "合金實驗室": alloy_lab_props,
    "工程三館": engineering_3_props,
    "創新育成中心（新）": incubation_props,
    "創新育成中心（舊）": old_incubation_props,
    "工科新館": ess_annex_props,
    "生醫工程與環境科學館": bmes_props,
    "綠色低碳能源教學研究大樓（李存敏館）": green_energy_props,
    "工科館": ess_hall_props,
    "清華實驗室": tsing_hua_lab_props,
    "醫輔大樓": health_center_props,
    "清華名人堂、餐廳": hall_of_fame_props,
    **dict.fromkeys(("生命科學一館", "生命科學二館"), life_science_props),
    "原子爐": reactor_props,
    "宏亮美術館": hongliang_props,
    "工程一館": engineering_1_props,
    "科儀中心": instrument_center_props,
    "加速器館": accelerator_props,
    "君山音樂廳（聯電館）": junshan_props,
    "高能光電實驗室": photonics_props,
    "同位素館": isotope_props,
    "生物科技館": biotechnology_props,
    "王默人周安儀文學館": literature_props,
    "總務處庫房": storehouse_props,
    "社團辦公室": club_office_props,
    "室內網球場": indoor_tennis_props,
    "動機化學實驗館": pme_chemistry_props,
    "自強樓": ziqiang_props,
    "立體機車停車場": motorcycle_tower_props,
    "廢水處理場": wastewater_props,
    "寄梅亭": jimei_pavilion_props,
    "清華會館": guest_house_props,
    "藝術學院大樓": arts_college_props,
    "棒球場休息區與打擊練習場": ballpark_props,
    "原住民族科學發展中心（竹屋）": bamboo_house_props,
    "義齋曬衣場": drying_shed_props,
    **dict.fromkeys(("清華大學配水池", "齋區配水池", "儒齋蓄水池"), reservoir_props),
    **dict.fromkeys(("藝術學院工務所", "宏亮美術館工務所"), site_office_props),
    "學齋水塔": water_tower_props,
    **dict.fromkeys(("西院宿舍35", "教職員單身宿舍32-34"), west_house_props),
    **dict.fromkeys(("西院宿舍1-16", "西院宿舍26-32"), west_row_props),
    **dict.fromkeys(("西院宿舍17-20", "西院宿舍59-62", "西院宿舍63-66"), west_tower_props),
    "西院宿舍45-50": west_slab_props,
    **dict.fromkeys(("西院宿舍51-57", "西院宿舍52-58"), west_walkup_props),
    "第二招待所": second_guest_house_props,
    "仁齋": ren_dorm_props,
    "信齋": xin_dorm_props,
    "禮齋": li_dorm_props,
}


def own_artwork(shape, rings, mask):
    """The props made for this very building, or nothing."""
    name = shape.name
    if name in FROM_OUTLINE:
        return FROM_OUTLINE[name](shape, rings)
    if name in FROM_MASK:
        return FROM_MASK[name](shape, mask)
    if name in FROM_BOTH:
        return FROM_BOTH[name](shape, rings, mask)
    return None
