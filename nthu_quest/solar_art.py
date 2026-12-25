"""A roof of solar panels on a steel frame, as on the long slabs of the west yard."""
from .plan_canvas import tone


SOLAR_EAST = "#465273"
SOLAR_WEST = "#3b4562"
SOLAR_ROW = "#2f384f"
SOLAR_GRID = "#8b9cba"
SOLAR_GLINT = "#6d7ea1"
RIDGE = "#c9c6b6"
STEEL = "#d3d3cd"
STEEL_SHADE = "#85867f"
UNDER = "#4c4d4b"


def solar_canopy(block, span, depths, base, low, high, rows):
    """Two shallow slopes of panels over ``block``'s old roof at height ``base``.

    ``span`` runs from x to x and ``depths`` from eave to ridge to eave. The
    eaves stand at height ``low`` and the ridge at ``high``.
    """
    c, rng = block.canvas, block.rng
    x0, x1 = span
    near, ridge, back = depths
    level = lambda d: low+(high-low)*(1-abs(d-ridge)/(ridge-near))
    c.face(UNDER, (x1, near, base), (x1, near, low), (x1, ridge, high), (x1, back, low), (x1, back, base))
    for d in (near, (near+ridge)/2, ridge, (ridge+back)/2, back):       # Posts under the open gable.
        c.line(STEEL, (x1, d, base), (x1, d, level(d)))
    for color, a, b in ((SOLAR_WEST, ridge, back), (SOLAR_EAST, near, ridge)):
        c.face(color, (x0, a, level(a)), (x1, a, level(a)), (x1, b, level(b)), (x0, b, level(b)))
    pitch = (x1-x0)/rows
    for k in range(1, rows):
        x = x0+k*pitch
        c.line(SOLAR_ROW, (x, near, low), (x, ridge, high))
        c.line(tone(SOLAR_ROW, .9), (x, ridge, high), (x, back, low))
    for _ in range(rows+2):                         # A panel here and there catches the sky.
        x, d = x0+(rng.randrange(rows)+.5)*pitch, rng.uniform(near+2, back-3)
        c.line(SOLAR_GLINT, (x, d, level(d)), (x, d+2, level(d+2)))
    for a, b in ((near, ridge), (back, ridge)):
        for t in (1/3, 2/3):
            d = a+(b-a)*t
            c.line(SOLAR_GRID, (x0, d, level(d)), (x1, d, level(d)))
    c.line(RIDGE, (x0, ridge, high), (x1, ridge, high), 2)
    c.line(STEEL, (x1, near, low), (x1, ridge, high))
    c.line(STEEL, (x1, ridge, high), (x1, back, low))
    c.line(STEEL, (x0, back, low), (x1, back, low))
    c.line(STEEL, (x0, near, low), (x0, ridge, high))
    c.line(STEEL, (x0, near, low), (x1, near, low))
    c.line(STEEL_SHADE, (x0, near, low-1), (x1, near, low-1))
    block.emit(c.flush_roof, low)
