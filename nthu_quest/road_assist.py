"""Keeps a scooter on the road when the eight key directions cannot point along it."""
from .road_navigation import BRIDGE_PATH


class RoadAssist:
    REACH = 15  # How far from a centre line, in map units, it still guides the rider.
    # Keys come in steps of 45 degrees, so any road is within 22.5 of one of
    # them. Pressing further away than this means turning off or leaving.
    CONE = 40
    BRANCH = 60  # The sharpest bend followed at a junction.
    MAX_BEND = 65

    def __init__(self, network):
        self.network = network

    def steer(self, position, wish, lookahead, level="ground", clear=lambda start, end: True):
        """The heading towards the centre line ahead, or `wish` when no road runs that way.

        `clear` tells whether the straight way to a point stays on the road. Aim
        closer when it does not, rather than at the corner of a bend or a fork.
        Already wedged against such a corner, go round it.
        """
        best = None
        for index, t, _, distance in self.network.near(position, self.REACH):
            edge = self.network.edges[index]
            if (edge.path_id == BRIDGE_PATH) != (level == "bridge"):
                continue
            for sign in (1, -1):
                angle = abs(turn(edge.heading(t)*sign, wish))
                if angle <= self.CONE:
                    score = distance+angle*.15
                    if best is None or score < best[0]:
                        best = score, index, t, sign
        if best is None:
            return wish
        for share in (1, .5, .25, 0):
            aim = self._ahead(*best[1:], lookahead*share, wish)
            towards = aim-position
            if towards.length_squared() >= 1 and abs(turn(towards, wish)) <= self.MAX_BEND and clear(position, aim):
                return towards.normalize()
        for angle in (0, 20, -20, 40, -40, 60, -60, 80, -80):
            way = wish.rotate(angle)
            if clear(position, position+way*3):
                return way
        return wish

    def _ahead(self, index, t, sign, distance, wish):
        """Follow the centre lines, taking the branch nearest the pressed direction."""
        network, edge = self.network, self.network.edges[index]
        while True:
            left = edge.length*(1-t if sign > 0 else t)
            if distance <= left:
                return edge.point(t+sign*distance/edge.length)
            distance -= left
            node = edge.end if sign > 0 else edge.start
            branches = []
            for _, other in network.adjacency[node]:
                if other != index:
                    branch = network.edges[other]
                    forward = branch.start == node
                    way = branch.heading(0) if forward else -branch.heading(1)
                    branches.append((abs(turn(way, wish)), other, 1 if forward else -1))
            angle, index, sign = min(branches, default=(180, index, sign))
            if angle > self.BRANCH:
                return network.nodes[node]
            edge, t = network.edges[index], 0.0 if sign > 0 else 1.0


def turn(a, b):
    """Signed degrees from one heading to another, the short way round."""
    return (a.angle_to(b)+180) % 360-180
