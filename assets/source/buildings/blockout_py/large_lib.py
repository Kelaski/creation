# Blockout parts shared by the large arena's buildings (2026-12-07-medium-large-cities.md): run by each
# generator after lib.py / detail.py and start(). Godot world coordinates.
FLIGHTS = []  # (axis, l0, l1, s0, s1, y0, y1): every stair flight, for the detail pass to draw as steps
WALLS = []  # (axis, base, p0, p1, a0, a1, y0, y1, openings): every wall_x / wall_z, for large_detail.py
_wall_x, _wall_z = wall_x, wall_z


def wall_x(base, z0, z1, x0, x1, y0, y1, openings=(), **kw):
    WALLS.append(("x", base, z0, z1, x0, x1, y0, y1, list(openings)))
    return _wall_x(base, z0, z1, x0, x1, y0, y1, openings, **kw)


def wall_z(base, x0, x1, z0, z1, y0, y1, openings=(), **kw):
    WALLS.append(("z", base, x0, x1, z0, z1, y0, y1, list(openings)))
    return _wall_z(base, x0, x1, z0, z1, y0, y1, openings, **kw)


def flight(axis, l0, l1, s0, s1, y0, y1):
    """One stair flight (a smooth walkable wedge) from s0 (height y0) to s1 (height y1), lane l0..l1."""
    ramp("FloorStairs", axis, l0, l1, s0, s1, y0, y1)
    FLIGHTS.append((axis, l0, l1, s0, s1, y0, y1))


def flight_hole(axis, l0, l1, s0, s1):
    """The hole (x0, x1, z0, z1) a flight needs in the slab it climbs through."""
    a, b = min(s0, s1), max(s0, s1)
    return (a, b, l0, l1) if axis == "x" else (l0, l1, a, b)


def switchback(axis, lanes, s0, s1, n, rise=4.0, land=1.1):
    """n flights up a stair core, turning back at every floor: flight i climbs lane i % 2 from floor i,
    s0 to s1 on even ones and back on odd ones. Returns (holes, route): holes[i] is the hole in the slab
    over floor i; route the points walked, each `land` past a flight's foot or top."""
    holes, route = [], []
    d = 1.0 if s1 > s0 else -1.0
    for i in range(n):
        (l0, l1) = lanes[i % 2]
        a, b = (s0, s1) if i % 2 == 0 else (s1, s0)
        e = d if i % 2 == 0 else -d
        y = rise * i
        flight(axis, l0, l1, a, b, y, y + rise)
        holes.append(flight_hole(axis, l0, l1, a, b))
        m = (l0 + l1) / 2
        for (s, h) in ((a - e * land, y), (b + e * land, y + rise)):
            route.append((s, h, m) if axis == "x" else (m, h, s))
    return holes, route


def route_markers(points, roof=None):
    """Stair0..N and, for a building whose route goes on to its roof, RoofAccess."""
    for (i, p) in enumerate(points):
        empty("Stair%d" % i, p)
    if roof is not None:
        empty("RoofAccess", roof)


def wedge(base, axis, l0, l1, pts, mkey):
    """A convex plate l0..l1 thick over the outline pts [(along, y), ...] (a gable, a slope's side)."""
    return hull(base, [((s, y, l) if axis == "x" else (l, y, s)) for l in (l0, l1) for (s, y) in pts], mkey)
