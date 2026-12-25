"""What the doors say: where they lead, not the number they carry on the map."""
import math

from .strings import tr

# What is behind a door, by the scene it leads into.
PLACES = {
    "foodcourt-1f": "小吃部", "fengyun-1f": "風雲樓", "fengyun-3f": "風雲樓", "fengyun-bookshop": "水木書苑",
    "learning-center-1f": "學習資源中心", "library-1f": "圖書館", "li-dorm-1f": "禮齋",
    "li-dorm-103": tr('place_names.room_103'), "campus-security-1f": "駐警隊",
    "administration-1f-main": tr('place_names.administration'), "general-2-1f": "第二綜合大樓",
    "ee-1f": "劉炯朗館", "ee-125": tr('place_names.classroom_125'),
}
# Rooms inside a building: the way back to the hall leaves the room.
HALLS = {"fengyun-bookshop": "fengyun-1f", "library-1f": "learning-center-1f",
         "li-dorm-103": "li-dorm-1f", "ee-125": "ee-1f"}
DOOR_REACH = 40  # Out of doors only the nearest door within this distance says what it does.


def door_label(scenes, scene, point):
    """What a door does. Lifts, counters and machines keep the name of their marker."""
    there = scenes.portal_links.get((scene, point.id), (None,))[0]
    if there == "campus" or there is not None and there == HALLS.get(scene):
        return tr('place_names.leave', place=PLACES[scene]) if scene in PLACES else point.name
    return tr('place_names.enter', place=PLACES[there]) if there in PLACES else point.name


def labelled_door(scenes):
    """The one campus door whose label shows, or None."""
    here = scenes.player.position
    near = [(point.center.distance_to(here), index) for index, point in enumerate(scenes.checkpoints)]
    distance, index = min(near, default=(math.inf, None))
    return scenes.checkpoints[index] if distance <= DOOR_REACH else None
