"""Named, paired campus entrances with explicit per-keypress scene changes."""
import pygame

from .camera import Camera
from .portals import pair_checkpoints, safe_spawn


class SceneManager:
    def __init__(self, campus, interior, player, camera):
        self.campus = campus
        self.interior = interior
        self.player = player
        self.campus_camera = camera
        self.interior_camera = Camera(camera.follow_zoom)
        self.scene = "campus"
        self.start = campus.landmarks["新齋"].entrance.copy()
        self.links = pair_checkpoints(campus.checkpoints, interior.checkpoints)
        if not self.links:
            raise ValueError("小吃部缺少可對應的內外互動點。")
        self.campus_spawns = {
            identifier: safe_spawn(campus, campus.checkpoints[identifier], player.radius)
            for identifier in self.links.values()
        }
        self.indoor_spawns = {
            identifier: safe_spawn(interior, interior.checkpoints[identifier], player.radius)
            for identifier in self.links
        }
        self._space_down = False
        self._acted = False
        self._transitioned = False

    @property
    def indoors(self):
        return self.scene == "foodcourt-1f"

    @property
    def active_map(self):
        return self.interior if self.indoors else self.campus

    @property
    def camera(self):
        return self.interior_camera if self.indoors else self.campus_camera

    @property
    def checkpoints(self):
        identifiers = self.indoor_spawns if self.indoors else self.campus_spawns
        return [self.active_map.checkpoints[identifier] for identifier in identifiers]

    @property
    def transitioned(self):
        return self._transitioned

    def nearby_checkpoint(self):
        spawns = self.indoor_spawns if self.indoors else self.campus_spawns
        nearby = [point for point in self.checkpoints
                  if point.touches(self.player.position, self.player.radius)
                  and self.active_map.can_stand(self.player.position, self.player.radius)
                  and self.active_map.can_move(self.player.position, spawns[point.id], self.player.radius)]
        return min(nearby, key=lambda point: point.center.distance_squared_to(self.player.position), default=None)

    @property
    def prompt(self):
        if self.nearby_checkpoint() is None:
            return None
        return "空白鍵：返回校園" if self.indoors else "空白鍵：進入小吃部"

    def begin_frame(self):
        self._acted = False
        self._transitioned = False

    def release_space(self):
        self._space_down = False

    def focus_lost(self):
        self.release_space()
        self._acted = True
        self._transitioned = True

    def enter(self, interior_id):
        """Use the same safe entrance for runtime transitions and previews."""
        self.player.position.update(self.indoor_spawns[interior_id])
        self.interior_camera = Camera(self.campus_camera.follow_zoom)
        self.scene = "foodcourt-1f"
        self._acted = True
        self._transitioned = True

    def press_space(self, on_interact=None):
        """One fresh press: use a portal first, otherwise a contextual action."""
        if self._space_down:
            return False
        self._space_down = True
        if self._acted or self._transitioned:
            return False
        point = self.nearby_checkpoint()
        if point is None:
            if on_interact is not None and on_interact():
                self._acted = True
                return True
            return False
        if self.indoors:
            self.player.position.update(self.campus_spawns[self.links[point.id]])
            self.scene = "campus"
            self._acted = True
            self._transitioned = True
        else:
            interior_id = next(identifier for identifier, target in self.links.items() if target == point.id)
            self.enter(interior_id)
        return True

    def reset(self):
        self.scene = "campus"
        self.player.position.update(self.start)
        self._acted = True
        self._transitioned = True
