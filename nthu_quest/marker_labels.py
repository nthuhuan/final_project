"""Keep overview marker labels readable inside the map viewport."""
import pygame
 

def place_marker_label(preferred: pygame.Rect, viewport: pygame.Rect,
                       occupied: list[pygame.Rect]) -> pygame.Rect:
    """Return the closest available label position without changing its size.

    Labels keep a four-pixel viewport inset and avoid the occupied boxes
    inflated by four pixels. Obstacle edges provide every possible free
    interval, so a distant free position is still found when nearby ones are
    crowded. If no position fits, choose the least overlapping position.
    """
    bounds = viewport.inflate(-8, -8)
    if bounds.width <= 0 or bounds.height <= 0:
        bounds = viewport.copy()
    initial = preferred.clamp(bounds)
    obstacles = [box.inflate(4, 4) for box in occupied
                 if box.width > 0 and box.height > 0]
    if not any(initial.colliderect(box) for box in obstacles):
        return initial

    # Overlap changes only at these edges. Their Cartesian product includes
    # the nearest free rectangle, and also the minimum-overlap fallback.
    xs = {initial.left, bounds.left, bounds.right - preferred.width}
    ys = {initial.top, bounds.top, bounds.bottom - preferred.height}
    for box in obstacles:
        xs.update((box.left - preferred.width, box.left,
                   box.right - preferred.width, box.right))
        ys.update((box.top - preferred.height, box.top,
                   box.bottom - preferred.height, box.bottom))

    candidates = {tuple(pygame.Rect(x, y, *preferred.size).clamp(bounds))
                  for x in xs for y in ys}

    def score(values):
        candidate = pygame.Rect(values)
        overlap = sum(candidate.clip(box).width * candidate.clip(box).height
                      for box in obstacles)
        dx = candidate.left - preferred.left
        dy = candidate.top - preferred.top
        return overlap, dx * dx + dy * dy, abs(dx), abs(dy), candidate.top, candidate.left

    return pygame.Rect(min(candidates, key=score))
