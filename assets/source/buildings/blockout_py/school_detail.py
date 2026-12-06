# POOPVILLE ELEMENTARY, detail pass (Task 5). Run from school.py after the blockout pieces exist
# (start(..., detail=True)): the collision is already final; this file paints the visible shells
# and adds visual-only detail. Godot world coordinates (lib.py). Names used from school.py: T, TOP,
# GT, YH, LA, LB, S0, S1, north_open.

# ---------------------------------------------------------------- shells: cut, then paint
WING_IN = (-0.7, 18.7, 0.3, 9.7, 12.0)  # x0, x1, z0, z1, ceiling top (roof)
GYM_IN = (9.3, 18.7, 10.0, 19.7, 8.0)


def _zone(p):
    for (x0, x1, z0, z1, ytop), zn in ((WING_IN, "wing"), (GYM_IN, "gym")):
        if x0 < p.x < x1 and z0 < p.z < z1 and p.y < ytop:
            return zn
    return None


def _inside_wall(y, zone):
    rel = y if zone == "gym" else y - 4.0 * math.floor(y / 4.0)
    return "plaster_green" if rel < 1.0 else "plaster"


def _rule(shell, base, c, n):
    if shell == "ramp":
        return None  # the visible steps replace the smooth ramp
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallRail":  # on the roof the stair-hole rail reads as a little concrete parapet
        return "city_concrete" if c.y > 11.9 else "city_wood"
    if base == "YardShed":
        return "rust" if n.y > 0.5 else "city_boards"
    if shell in ("wall", "yard"):
        if n.y > 0.9:
            return "city_concrete"
        zn = _zone(c + n * 0.05)
        return "city_brick" if zn is None else "city_" + _inside_wall(c.y, zn)
    if shell == "inner":
        if n.y > 0.9:
            return "city_plaster"
        return "city_" + _inside_wall(c.y, "wing")
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            if shell == "roof":
                return "city_roof_tar"
            return "city_wood" if (c.z < 7.15 and c.x > 3.45) else "city_lino"
        if n.y < -0.9:
            return "city_plaster"
        return "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner", "yard")]
cut_levels(_walls, (1.0, 4.0, 5.0, 8.0, 9.0, 12.0))
_floors = [o for o in shells() if o["shell"] == "floor"]
cut_shells(_floors, (3.45, 0, 0), (1, 0, 0))
cut_shells(_floors, (0, 0, 7.15), (0, 0, 1))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("school")

# Ground-floor finishes (1.5 cm plates on the ground): lino in the stairwell and corridor, boards
# in the classrooms and the gym.
box("FloorPlate", -0.7, 3.3, 0.0, 0.015, 0.3, 9.7, "city_lino", collide=False)
box("FloorPlate", 3.3, 18.7, 0.0, 0.015, 7.3, 9.7, "city_lino", collide=False)
for (x0, x1) in ((3.6, 8.6), (8.9, 13.6), (13.9, 18.7)):
    box("FloorPlate", x0, x1, 0.0, 0.015, 0.3, 7.0, "city_wood", collide=False)
box("FloorPlate", 9.3, 18.7, 0.0, 0.015, 10.0, 19.7, "city_wood", collide=False)

# ---------------------------------------------------------------- stairs
stairs("z", LA[0], LA[1], S0, S1, 0.0, 4.0)
stairs("z", LB[0], LB[1], S1, S0, 4.0, 8.0)
stairs("z", LA[0], LA[1], S0, S1, 8.0, 12.0)
box("RailCoping", 1.22, 1.38, 13.0, 13.04, S0 - 0.03, S1 + 0.03, "city_concrete", collide=False)
for y in (5.0, 9.0):  # handrail caps on the balustrades
    box("Handrail", 1.21, 1.39, y, y + 0.05, S0 - 0.02, S1 + 0.02, "city_wood_dark", collide=False)
    for z in (S0 + 0.1, S1 - 0.1):
        # Foot 1 cm into the floor slab: flush, its hidden bottom shared the plane of the steps' and
        # the balustrade's bottoms, and the z-fight pass lifted it 3 cm off the floor.
        box("Newel", 1.2, 1.4, y - 1.01, y + 0.12, z - 0.1, z + 0.1, "city_wood_dark", collide=False)
# Roof hatch: a low curb round the stair hole's open sides, a hatch lid flung open on the roof.
box("HatchCurb", -0.7, 1.21, 12.0, 12.14, S0 - 0.14, S0, "city_concrete", collide=False)
obox("HatchLid", (-0.2, 12.06, S0 - 0.75), (0.6, 0.03, 0.5), "rust", yaw=8)

# ---------------------------------------------------------------- facades
WS = WF("x", 0.0, -1)      # street (south)
WN = WF("x", 10.0, 1)      # yard / gym side (north)
WW = WF("z", -1.0, -1)     # west street
WE = WF("z", 19.0, 1)      # east alley
GE = WF("z", 19.0, 1)
GN = WF("x", 20.0, 1)
GW = WF("z", 9.0, -1)      # gym onto the yard
YW = WF("z", -1.0, -1)
YN = WF("x", 20.0, 1)

DOOR_S = (-0.5, 1.1, 0.0, 2.4)
DOOR_W = (7.6, 9.2, 0.0, 2.4)
DOOR_YARD = (5.0, 6.5, 0.0, 2.4)
DOOR_GYM_N = (15.0, 16.6, 0.0, 2.6)
GYM_HOLE = [(12.0, 16.0, 0.0, 2.8), (12.8, 15.2, 2.8, 3.6)]


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def facade(W, a0, a1, top, holes, grow, plinth=True, courses=(4.0, 8.0), mk="city_concrete", ridge=True):
    if plinth:
        band(W, a0 - grow, a1 + grow, 0.0, 0.5, 0.045, mk, _grow(holes))
    for y in courses:
        if y < top - 1.0:
            band(W, a0 - grow, a1 + grow, y - 0.15, y + 0.05, 0.05, mk, _grow(holes))
    cornice(W, a0, a1, top, T, mk, grow=grow, ridge=ridge)


facade(WS, -1.0, 19.0, TOP, [DOOR_S], 0.05)
facade(WN, -1.0, 9.0, TOP, [o for o in north_open if o[0] < 9.0], 0.05)
cornice(WN, 9.0, 19.0, TOP, T, grow=0.0, ridge=True)
band(WN, 9.0, 19.05, 8.6, 8.8, 0.05, "city_concrete", _grow([o for o in north_open if o[2] > 8.0]))
facade(WW, 0.0, 10.0, TOP, [DOOR_W], 0.0)
facade(WE, 0.0, 10.0, TOP, [], 0.0, ridge=False)
facade(GE, 10.0, 20.0, GT, [], 0.0, courses=(4.0,))
facade(GN, 9.0, 19.0, GT, [DOOR_GYM_N], 0.05, courses=(4.0,))
facade(GW, 10.0, 20.0, GT, GYM_HOLE, 0.0, courses=(4.0,))
# Pilasters between the street bays and on the corners (6 cm proud, plinth to cornice).
for a in (3.3, 8.4, 13.5):
    WS.box("Pilaster", a, a + 0.5, 0.5, TOP - 0.55, 0.0, 0.065, "city_brick")
for (W, a0, a1, top) in ((WS, -1.06, -0.5, TOP), (WS, 18.5, 19.06, TOP), (WN, -1.06, -0.5, TOP), (GN, 18.5, 19.06, GT)):
    W.box("Pilaster", a0, a1, 0.5, top - 0.55, 0.0, 0.065, "city_brick")
for (W, a0, a1, top) in ((WW, 0.0, 0.5, TOP), (WW, 9.5, 10.0, TOP), (WE, 0.0, 0.5, TOP), (GE, 19.5, 20.0, GT)):
    W.box("Pilaster", a0, a1, 0.5, top - 0.55, 0.0, 0.065, "city_brick")
# The entrance bay (stairwell): a stone surround stepping out of the brick, a date stone, a clock.
WS.box("Portal", -0.85, -0.5, 0.0, 2.95, 0.0, 0.1, "city_stone")
WS.box("Portal", 1.1, 1.45, 0.0, 2.95, 0.0, 0.1, "city_stone")
WS.box("Portal", -0.95, 1.55, 2.95, 3.35, 0.0, 0.14, "city_stone")
WS.box("Portal", -0.6, 1.2, 3.35, 3.5, 0.0, 0.09, "city_stone")
plaque(WS, 0.3, 3.15, 0.8, 0.2, "gold", d=0.14)
WS.box("Canopy", -1.0, 1.6, 3.5, 3.62, 0.0, 0.75, "city_concrete")
for a in (-0.8, 1.4):
    WS.pts("CanopyBracket", [(a - 0.05, 3.5, 0.0), (a + 0.05, 3.5, 0.0), (a - 0.05, 3.5, 0.6), (a + 0.05, 3.5, 0.6), (a - 0.05, 2.9, 0.0), (a + 0.05, 2.9, 0.0)], "city_concrete")
WS.box("CanopyGutter", -1.0, 1.6, 3.42, 3.52, 0.75, 0.83, "pipe")
WS.tube("CanopyPipe", (1.55, 3.45, 0.79), (1.55, 0.06, 0.79), 0.035, "pipe")
clock(WS, 0.3, 6.2, d=0.0)
doorway(WS, *DOOR_S[:2], 2.4, T, mk="frame_green", outer=False, step=1.1, state="broken")
# Double doors (the working door's leaf, 0.8 m each, red): one off its hinges flat on the wall, the
# other swung in off the west jamb and hanging off its top hinge, its free end lifted.
door_leaf(WS.inner(T), 1.24, 2.04, 2.4, "doorpaint_red", damage=1)  # flat on the wall past the inner architrave (1.1-1.21)
deco_door((-0.47, 0.02, 0.36), 0.8, 2.395, "doorpaint_red", yaw=-96, roll=3, solid=True, damage=3)  # solid (Q1 solid_look)
WS.box("Doormat", -0.3, 0.9, 0.06, 0.075, 0.2, 0.75, "cardboard")
# Flagpole on brackets over the entrance, a torn flag hanging limp.
WS.tube("Flagpole", (2.2, 4.6, 0.05), (2.2, 6.0, 1.45), 0.03, "steel", sides=6)
WS.box("FlagBracket", 2.12, 2.28, 4.5, 4.75, 0.0, 0.12, "steel_dk")
WS.obox("Flag", 2.2, 5.15, 1.3, 0.012, 0.42, 0.3, "flag", tilt=0, lean=-8)
# Side doors: frames, a step, a leaf flat against the wall; a security light over each.
doorway(WW, *DOOR_W[:2], 2.4, T, mk="frame_green", step=0.6, state="broken")
# Both leaves of the double door (0.8 m each, the school's green) lean on the wall beside it, one
# against the other, their tops on the brick (knobless seeds: no knob between them).
deco_door(WW.P(6.55, 0.03, 0.36), 0.8, 2.395, "doorpaint_green", yaw=-90, pitch=-8, solid=True, damage=5)  # solid (Q1 solid_look)
deco_door(WW.P(6.67, 0.03, 0.45), 0.8, 2.395, "doorpaint_green", yaw=-90, pitch=-8, solid=True, damage=7)
WW.box("SecLight", 8.2, 8.6, 2.75, 3.0, 0.0, 0.16, "steel_dk")
WW.box("SecLens", 8.24, 8.56, 2.77, 2.83, 0.16, 0.175, "sec_light")
# Uplights on the sidewalk (top y 0.15) in front of the monument sign: school.tscn's SignUplightL
# / R sit 2 cm over their lenses (Q1 light_source: the spots stood inside the sidewalk's
# collision with no lamp at all).
for x in (6.8, 8.4):
    tube("UplightCan", (x, 0.15, -2.5), (x, 0.24, -2.5), 0.075, "steel_dk", 8)
    tube("UplightLens", (x, 0.24, -2.5), (x, 0.25, -2.5), 0.06, "sec_light", 8)
doorway(WN, *DOOR_YARD[:2], 2.4, T, mk="frame_green", step=0.6, state="working", paint="paintwood_green")
doorway(GN, *DOOR_GYM_N[:2], 2.6, T, mk="frame_green", step=0.6, state="broken")
GN.box("SecLight", 15.6, 16.0, 2.95, 3.2, 0.0, 0.16, "steel_dk")
GN.box("SecLens", 15.64, 15.96, 2.97, 3.03, 0.16, 0.175, "bulb_dead")
# Both leaves of the double door, flat in the dirt side by side (one alone read too narrow for it).
deco_door(None, 0.8, 2.595, "doorpaint_green", yaw=5, pitch=90, centre=GN.P(17.4, 0.057, 1.4), damage=2)
deco_door(None, 0.8, 2.595, "doorpaint_green", yaw=-8, pitch=90, centre=GN.P(16.2, 0.057, 2.1), damage=6)

# ---------------------------------------------------------------- windows
# Boarded (recorded by boards_x / boards_z): some get window air conditioners (upper floors, out
# of reach), one glows from inside (the lit window, school.tscn adds its light).
LIT = ("x", 0.0, 10.4, 1.0)
# (Task CC: the floor-2 unit moved from the street front, x 5.3, to the west street window: its
# solid top saw SpawnE within 20 m.)
AC_ON = {("z", -1.0, 3.8, 5.0), ("x", 0.0, 15.5, 9.0), ("z", 19.0, 3.5, 5.0)}
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    W = WF(ax, face, out)
    key = (ax, face, round(a0, 2), round(y0, 2))
    lit = key == LIT
    inside = _zone(Vector(W.inner(T).P((a0 + a1) / 2, (y0 + y1) / 2, 0.1))) is not None
    window_boarded(W, a0, a1, y0, y1, T, 100 + i, lit=lit, inside=inside)
    if key in AC_ON:
        ac_unit(W, (a0 + a1) / 2, y0 + 0.15, 200 + i, d0=0.06)
    W.decal("Streak", a0 + 0.05, a0 + 0.35, max(0.5, y0 - 1.6), y0 - 0.13, "city_grime")
# Open (broken) windows: the yard side and the floor-3 windows out onto the gym roof; inside the
# gym the overlook and the corridor door get frames on both faces.
# Q3: the street and alley windows broken open, the empty blind boxes left over them.
for i, (W, (a0, a1, y0, y1)) in enumerate([(WS, o) for o in S_OPEN] + [(WE, o) for o in E_OPEN] + [(WW, o) for o in W_OPEN]):
    window_open(W, a0, a1, y0, y1, T, 340 + i)
    W.decal("Streak", a0 + 0.05, a0 + 0.35, max(0.5, y0 - 1.6), y0 - 0.13, "city_grime")
    Wi = W.inner(T)
    Wi.box("BlindBox", a0 - 0.05, a1 + 0.05, y1 + 0.02, y1 + 0.12, 0.0, 0.08, "frame")
for i, (a0, a1, y0, y1) in enumerate(north_open):
    if (a0, a1) in ((DOOR_YARD[0], DOOR_YARD[1]),):
        continue
    if a0 >= 9.0 and y0 < 8.0:
        if y0 == 0.0:
            doorway(WN, a0, a1, y1, T, mk="frame_green")
        else:
            WN.box("Overlook", a0 - 0.08, a1 + 0.08, y0 - 0.06, y0, 0.0, 0.1, "city_wood")
            doorway(WN, a0, a1, y1 - y0, T, mk="frame", y=y0, door=False)  # GPF: a window frame, not a door
        continue
    window_open(WN, a0, a1, y0, y1, T, 300 + i)
    WN.decal("Streak", a0 + 0.1, a0 + 0.45, max(0.5, y0 - 1.3), y0 - 0.13, "city_grime")

# ---------------------------------------------------------------- the blown-out gym wall
# Jagged brick round the hole (chunks proud of both faces, never into the gap more than 12 cm),
# rebar, a rubble heap on both sides kept under 0.3 m, crack overlays fanning out.
r = rnd(41)
for k in range(26):
    side = r.choice(("l", "r", "t"))
    if side == "t":
        a, y = r.uniform(12.8, 15.2), 3.6 + r.uniform(-0.05, 0.1)
    elif side == "l":
        a, y = 12.0 + r.uniform(-0.05, 0.08), r.uniform(0.3, 3.5) if r.random() < 0.5 else r.uniform(0.3, 2.8)
        if y > 2.8:
            a = 12.8
    else:
        a, y = 16.0 - r.uniform(-0.05, 0.08), r.uniform(0.3, 2.8)
    d = r.uniform(-0.32, 0.02)
    GW.obox("BrokenBrick", a, y, d, r.uniform(0.08, 0.13), r.uniform(0.03, 0.05), r.uniform(0.05, 0.07),
            r.choice(("brick", "brick_dk")), tilt=r.uniform(-20, 20))
for k in range(6):
    a = r.uniform(12.9, 15.1)
    GW.tube("Rebar", (a, 3.6, -0.15), (a + r.uniform(-0.1, 0.1), 3.6 - r.uniform(0.2, 0.45), -0.15 + r.uniform(-0.15, 0.15)), 0.012, "rust", sides=4)
rubble((8.3, 0.0, 14.0), 1.3, 42, n=14, h=0.28)
rubble((10.0, 0.0, 14.2), 1.0, 43, n=10, h=0.25)
for (a, y, w, h) in ((11.4, 1.6, 1.0, 1.4), (16.6, 2.0, 1.1, 1.6), (13.9, 4.3, 1.6, 0.8)):
    GW.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks")
    GW.inner(T).decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks")

# ---------------------------------------------------------------- pipes, chimney, vines, weeds
downpipe(WS, 2.85, TOP - 0.55)
downpipe(WS, 18.2, TOP - 0.55)
downpipe(WN, -0.25, TOP - 0.55)
downpipe(WW, 6.0, TOP - 0.55)
downpipe(GN, 9.6, GT - 0.55)
downpipe(GW, 10.6, GT - 0.55)
# Boiler chimney corbelled out of the gym's east wall (above head height), past the wing roof.
# Solid pieces (task CC): the chimney, the condenser, the parapet AC, the dish, the water tank
# and the rubble heaps; the thin bits on them (brackets, pipes, ducts, the flue) stay walk-through.
with clutter("Chimney", col=("hull", ("Chimney", "ChimneyCap")), separate=False):  # the stack and its cap
    for k in range(4):
        GE.box("Corbel", 13.15 - 0.05 * k, 14.35 + 0.05 * k, 2.5 + 0.15 * k, 2.65 + 0.15 * k, 0.0, 0.15 + 0.13 * k, "city_brick")
    # Above the gym parapet (8.6) nothing stands behind the stack: there it reaches back 0.25 m
    # over the parapet so its back face is built (a box flush on the wall loses its back face).
    GE.box("Chimney", 13.15, 14.35, 3.1, GT, 0.0, 0.62, "city_brick")
    GE.box("Chimney", 13.15, 14.35, GT, 10.6, -0.25, 0.62, "city_brick")
    GE.box("ChimneyBand", 13.1, 14.4, 9.9, 10.1, 0.0, 0.67, "city_concrete")
    GE.box("ChimneyCap", 13.05, 14.45, 10.6, 10.75, -0.05, 0.72, "city_concrete")
    GE.box("Flue", 13.5, 14.0, 10.75, 11.1, 0.15, 0.47, "dark")
GE.decal("Soot", 13.2, 14.3, 8.6, 10.55, "city_grime", d=0.63)
# Window and wall AC condensers on the alley and on the parapet (hung outside: no roof clutter to
# walk through).
with clutter("Condenser", col=("box", ("Condenser", "CondenserFan")), separate=False):
    GE.box("Condenser", 16.6, 17.6, 3.3, 4.1, 0.05, 0.75, "ac")
    GE.box("CondenserFan", 16.75, 17.45, 3.42, 3.98, 0.75, 0.77, "steel_dk")
for a in (16.7, 17.5):
    GE.box("CondenserBracket", a - 0.03, a + 0.03, 3.0, 3.3, 0.0, 0.7, "rust")
GE.tube("CondenserPipe", (17.1, 4.1, 0.2), (17.1, 7.6, 0.08), 0.025, "steel_dk", sides=5)
with clutter("RoofAC", col=("box", ("RoofAC", "RoofACGrille")), separate=False):
    WE.box("RoofAC", 6.0, 7.6, 11.5, 12.55, 0.05, 0.95, "ac")
    WE.box("RoofACGrille", 6.15, 7.45, 11.62, 12.4, 0.95, 0.97, "steel_dk")
for a in (6.2, 7.4):
    WE.box("RoofACBracket", a - 0.04, a + 0.04, 11.2, 11.5, 0.0, 0.9, "rust")
WE.tube("RoofACDuct", (6.8, 12.55, 0.4), (6.8, 12.75, 0.4), 0.09, "steel")
vine(WW, 2.2, 0.1, 7.5, 51, spread=1.0)
vine(WW, 5.9, 0.1, 4.5, 52, spread=0.7)
vine(WS, 18.0, 0.5, 6.0, 53, spread=0.8)
vine(GW, 18.3, 0.1, 6.5, 54, spread=1.0)
vine(YW.inner(T), 11.5, 0.0, 2.1, 55, spread=0.8, leaves=2)
vine(YN, 7.5, 0.0, 2.1, 56, spread=0.9, leaves=2)
for (W, a0, a1, s) in ((WS, -1, 19, 61), (WW, 0, 10, 62), (WE, 0, 10, 63), (GE, 10, 20, 64), (GN, 9, 19, 65),
                       (WN, -1, 9, 66), (GW, 10, 20, 67), (YW, 10, 20, 68), (YN, -1, 9, 69)):
    weeds_along(W, a0, a1, s)
# Grime: rain streaks under the cornices, soot by the doors.
r = rnd(71)
for (W, a0, a1, top) in ((WS, -1, 19, TOP), (WN, -1, 9, TOP), (WW, 0, 10, TOP), (WE, 0, 10, TOP), (GE, 10, 20, GT), (GN, 9, 19, GT), (GW, 10, 20, GT)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.9)
        streak(W, a, a + w, top - 0.55 - r.uniform(1.0, 2.6), top - 0.56, 0.07)
        a += w + r.uniform(0.6, 2.2)

# ---------------------------------------------------------------- roofs
# Classroom wing (12 m, the TagSpot roof): only low clutter -- mushroom vents, drains, a pipe run on
# sleepers, a skylight curb, puddle stains -- nothing to walk into above shin height.
for (x, z) in ((4.5, 2.0), (9.5, 8.0), (14.5, 2.5), (17.5, 8.5)):
    tube("Vent", (x, 12.0, z), (x, 12.3, z), 0.08, "steel", 8)
    obox("VentCap", (x, 12.34, z), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((18.2, 0.8), (-0.2, 9.2), (9.0, 9.2)):
    box("Drain", x - 0.15, x + 0.15, 12.0, 12.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for x in range(4, 18, 2):
    box("Sleeper", x - 0.1, x + 0.1, 12.0, 12.08, 1.0, 1.4, "city_wood_dark", collide=False)
tube("RoofPipe", (3.6, 12.15, 1.2), (18.0, 12.15, 1.2), 0.07, "pipe", 8)  # on the sleepers (Q1: 3.5 cm over them)
tube("RoofPipe", (18.0, 12.15, 1.2), (18.35, 12.15, 1.2), 0.07, "pipe", 8)
# A working skylight over the floor-3 middle classroom (art audit, 2026-12-06: the pane was flat
# paint on a solid roof): a 6 cm curb ring (Q1, as the library's) round a real pane, the roof cut
# under it; the collision roof stays whole (see-through, solid). z 2.9..4.7 keeps it clear of the
# room's two ceiling tubes (z 2.2 and 5.0).
SKY_S = (11.0, 13.0, 2.9, 4.7)
for (a0, a1, b0, b1) in ((SKY_S[0], SKY_S[1], SKY_S[2], SKY_S[2] + 0.08), (SKY_S[0], SKY_S[1], SKY_S[3] - 0.08, SKY_S[3]),
                         (SKY_S[0], SKY_S[0] + 0.08, SKY_S[2] + 0.08, SKY_S[3] - 0.08), (SKY_S[1] - 0.08, SKY_S[1], SKY_S[2] + 0.08, SKY_S[3] - 0.08)):
    box("SkyCurb", a0, a1, 12.0, 12.06, b0, b1, "city_concrete", collide=False)
skylight([(SKY_S[0] + 0.08, SKY_S[1] - 0.08, SKY_S[2] + 0.08, SKY_S[3] - 0.08)], 12.0, 0.3, 12.035, 12.05)
for (x0, x1, z0, z1) in ((5.0, 7.5, 5.5, 7.0), (14.5, 16.0, 6.5, 8.5), (2.5, 3.6, 8.0, 9.4)):
    box("Puddle", x0, x1, 12.008, 12.01, z0, z1, "city_grime", collide=False)
obox("Antenna", (8.0, 12.06, 4.5), (1.2, 0.03, 0.03), "steel", yaw=30)
for k in range(5):
    obox("AntennaRod", (7.6 + 0.2 * k, 12.04, 4.5 + 0.12 * k), (0.02, 0.02, 0.4), "steel", yaw=30)
# A satellite dish on the west parapet's outer face (street side), pointing up at the sky (task CC:
# moved off the south parapet, where its solid top saw SpawnE within 20 m).
# (Fix round 1: a real dish -- a faceted bowl of eight petals round a hub, a feed arm with the LNB at
# its focus, a pivot and a mount arm down to a bolted wall plate under the cornice.)
def sat_dish(c, n, R=0.4, depth=0.08, petals=8):
    n = Vector(n).normalized()
    u = Vector((0.0, 0.0, 1.0))
    v = n.cross(u).normalized()
    c = Vector(c)

    def at(r, t, off=0.0):
        return tuple(c + (u * math.cos(t) + v * math.sin(t)) * r + n * (depth * (r / R) ** 2 + off))
    for k in range(petals):
        t0, t1 = 2 * math.pi * k / petals, 2 * math.pi * (k + 1) / petals
        pts = []
        for r in (0.07, R):
            for t in (t0, t1):
                pts += [at(r, t), at(r, t, -0.018)]
        _hull("DishPetal", pts, "white", False)
    tube("DishHub", tuple(c - n * 0.03), tuple(c + n * 0.004), 0.085, "white", 10)
    foot = at(R * 0.95, -math.pi / 2)
    focus = c + n * 0.3
    tube("DishFeedArm", foot, tuple(focus - n * 0.02), 0.012, "steel", 5)
    tube("DishLNB", tuple(focus - n * 0.04), tuple(focus + n * 0.05), 0.035, "dark", 8)
    return c - n * 0.13


with clutter("Dish", col=("hull", ("DishPetal", "DishHub")), separate=False):  # the bowl; arms are thin
    pivot = sat_dish((-1.55, 12.35, 3.0), (-math.sin(math.radians(35)), math.cos(math.radians(35)), 0.0))
    tube("DishPivot", tuple(pivot + Vector((-0.574, 0.819, 0.0)) * 0.1), tuple(pivot), 0.035, "steel", 8)
    WW.box("DishPlate", 2.85, 3.15, 11.6, 11.95, 0.0, 0.025, "steel_dk")
    for (a, y) in ((2.9, 11.65), (3.1, 11.65), (2.9, 11.9), (3.1, 11.9)):
        WW.box("DishBolt", a - 0.015, a + 0.015, y - 0.015, y + 0.015, 0.025, 0.04, "steel")
    tube("DishMountArm", (-1.02, 11.78, 3.0), tuple(pivot), 0.025, "steel", 6)
# Gym roof (8 m): drains, a vent run, a water tank high on steel legs against the wing wall (the tank
# is above head height; it stands by the east parapet, clear of the floor-3 windows).
for (x, z) in ((10.0, 19.3), (18.3, 19.3)):
    box("Drain", x - 0.15, x + 0.15, 8.0, 8.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for (x, z) in ((12.0, 15.0), (15.0, 12.5)):
    tube("Vent", (x, 8.0, z), (x, 8.35, z), 0.1, "steel", 8)
    obox("VentCap", (x, 8.4, z), (0.2, 0.05, 0.2), "steel")
# (Task CC: the tank stands against the classroom wing, not in the NE corner: there its solid top
# saw SpawnA 8 m off over the north parapet; here that parapet hides it.)
TX, TZ = 17.9, 11.3
# One convex hull round the tank and its legs (a player walks into the tank, not under it).
with clutter("WaterTank", col=("hull", ("TankLeg", "Tank", "TankRoof", "TankHoop")), separate=False):
    for (dx, dz) in ((-0.65, -0.65), (0.65, -0.65), (-0.65, 0.65), (0.65, 0.65)):
        tube("TankLeg", (TX + dx * 0.9, 8.0, TZ + dz * 0.9), (TX + dx * 0.7, 10.7, TZ + dz * 0.7), 0.04, "rust", 6)
    tube("Tank", (TX, 10.7, TZ), (TX, 12.2, TZ), 0.75, "tank", 12)
    cyl_cap = [(TX + 0.8 * math.cos(2 * math.pi * i / 12), 12.2, TZ + 0.8 * math.sin(2 * math.pi * i / 12)) for i in range(12)] + [(TX, 12.55, TZ)]
    _hull("TankRoof", cyl_cap, "rust", False)
    for y in (11.1, 11.7):
        tube("TankHoop", (TX, y, TZ), (TX, y + 0.05, TZ), 0.77, "steel_dk", 12)
tube("TankPipe", (TX - 0.3, 10.7, TZ), (TX - 0.3, 8.0, TZ), 0.04, "pipe", 6)

# ---------------------------------------------------------------- interiors: classrooms
ROOMS = ((3.6, 8.6), (8.9, 13.6), (13.9, 18.7))
HOLE = (14.6, 17.8, 1.2, 5.6)  # the floor-3 slab's collapsed hole (x0, x1, z0, z1)


def _in_hole(x, z, m=0.0):
    return HOLE[0] - m < x < HOLE[1] + m and HOLE[2] - m < z < HOLE[3] + m


for f in range(3):
    y0 = 4.0 * f
    ceil = y0 + 3.7 if f < 2 else 11.7
    for k, (x0, x1) in enumerate(ROOMS):
        seed = 1000 + 10 * f + k
        rr = rnd(seed)
        Wb = WF("z", x0, 1)  # the room's west wall: the chalkboard wall
        Wb.box("BoardFrame", 2.0, 5.2, y0 + 0.9, y0 + 2.2, 0.0, 0.035, "city_oak")
        Wb.box("Chalkboard", 2.06, 5.14, y0 + 0.96, y0 + 2.14, 0.035, 0.045, "chalk")
        Wb.box("ChalkTray", 2.06, 5.14, y0 + 0.9, y0 + 0.94, 0.035, 0.1, "city_oak")
        for s in range(rr.randint(3, 6)):  # scribbles
            Wb.obox("Chalk", rr.uniform(2.4, 4.8), rr.uniform(y0 + 1.15, y0 + 2.0), 0.052, rr.uniform(0.1, 0.4), 0.008, 0.002, "white", tilt=rr.uniform(-15, 15))
        if not (f >= 1 and k == 0):  # ClassA1/A2: the stair links' door gaps are there
            Wb.box("Map", 0.8, 1.7, y0 + 1.3, y0 + 2.3, 0.008, 0.012, "poster2")
        Wc = WF("x", 7.0, -1)  # the corridor wall, inside the room
        clock(Wc, (x0 + x1) / 2 + 0.6, y0 + 2.9, r=0.18)
        Wc.box("Corkboard", x0 + 0.3, x0 + 1.5, y0 + 1.1, y0 + 2.0, 0.0, 0.025, "cork")
        We = WF("z", x1, -1)  # the room's east wall: posters
        for p in range(3):
            a = 1.4 + p * 1.6 + rr.uniform(-0.2, 0.2)
            py, pk, pt = y0 + 1.7 + rr.uniform(-0.15, 0.15), rr.choice(("poster1", "poster2", "poster3", "paper")), rr.uniform(-6, 6)
            if x1 > 18.0 and any(o[0] - 0.4 < a < o[1] + 0.4 and o[2] - 0.5 < py < o[3] + 0.5 for o in E_OPEN):
                continue  # (Q3: not over the broken-open alley window)
            We.obox("Poster", a, py, 0.009 + 0.004 * p, 0.25, 0.33, 0.001, pk, tilt=pt)
        # Radiators under the south windows.
        Wr = WF("x", 0.3, 1)
        for (ax, face, out, a0, a1, wy0, wy1) in S["boarded"]:
            if ax == "x" and face == 0.0 and x0 < a0 < x1 and abs(wy0 - (y0 + 1.0)) < 0.01:
                # 3 cm off the wall (backed by it within the prop audit's reach; no clutter body).
                Wr.box("Radiator", a0 - 0.1, a1 + 0.1, y0 + 0.15, y0 + 0.75, 0.03, 0.13, "city_plaster")
                for q in range(int((a1 - a0 + 0.2) / 0.08)):
                    a = a0 - 0.08 + q * 0.08
                    Wr.box("RadFin", a, a + 0.03, y0 + 0.12, y0 + 0.78, 0.02, 0.14, "fixture")
                Wr.tube("RadPipe", (a1 + 0.12, y0 + 0.25, 0.08), (a1 + 0.12, y0 + 0.015, 0.08), 0.02, "steel_dk", 5)
        # Ceiling lights (one dead, one come loose in some rooms); none over the collapsed hole.
        # V2: one light per room over its live tubes; a room with a dead tube flickers, one with a
        # tube come loose blinks; the ground floor's middle room casts shadows (out through the glass).
        live, loose = [], False
        for j, z in enumerate((2.2, 5.0)):
            cx = (x0 + x1) / 2
            if f == 2 and k == 2:
                if j == 0:
                    tube_light((15.7, ceil - 0.005, 6.3), 1.0, "x", seed, dead=True, hang=25)
                continue
            dead, hang = rr.random() < 0.35, rr.choice((0, 0, 0, 18))
            if f == 1 and _in_hole(cx, z):  # (Q1 grounding: two hung under the hole, on no ceiling)
                continue
            tube_light((cx, ceil - 0.005, z), 1.4, "x", seed + j, dead=dead, hang=hang)
            if not dead:
                live.append((cx, ceil, z))
                loose = loose or hang > 0
        light_over("tube", live, "blink" if loose else ("flicker" if len(live) == 1 else "on"), rng=6.0,
                   shadow=(f, k) == (0, 1))
        # Paper litter on the floor.
        for p in range(5):
            px, pz, yaw = rr.uniform(x0 + 0.5, x1 - 0.5), rr.uniform(0.8, 6.5), rr.uniform(0, 180)
            if clear_of(SPOTS, px, y0, pz) and not (f == 2 and _in_hole(px, pz, 0.25)):  # (Q1: three lay over the hole)
                obox("Paper", (px, y0 + (0.023 if y0 == 0.0 else 0.008), pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)
        # Classroom doors: frames both sides; most hold a working door (2026-12-01), the rest lie
        # fallen in the room. (Drawn here, before the doorway: the same draw that once chose
        # leaf open flat / fallen, so the room's later rolls are unchanged.)
        da = {0: (5.5, 6.7), 1: (10.6, 11.8), 2: (15.6, 16.8)}[k]
        working = rr.random() < 0.85
        doorway(WF("x", 7.3, 1), da[0], da[1], 2.2, T, mk="city_wood_dark", y=y0, state="working" if working else "broken")
        if f >= 1 and k == 0:
            # The stair links: flight 2's top pocket (floor 3, school.py LINK) and the pocket under
            # it (floor 2, LINK2) open east through WallStair into ClassA2 / ClassA1, frames on both
            # faces, no leaf (the door is gone).
            L = LINK if f == 2 else LINK2
            doorway(WF("z", 3.6, 1), L[0], L[1], L[3] - L[2], T, mk="city_wood_dark", y=y0, state="empty")
        if not working:
            deco_door(None, da[1] - da[0], 2.2 - DOOR_HEAD_GAP, "doorpaint", yaw=80, pitch=90, damage=4,
                      centre=((da[0] + da[1]) / 2, y0 + 0.105, 6.3))  # the classroom's own door, fallen: on its knob, every face 7 mm+ off the lino and paper

# ---------------------------------------------------------------- the collapsed floor (3 -> 2)
HX0, HX1, HZ0, HZ1 = HOLE
r = rnd(77)
edges = [("x", HZ0, HX0, HX1, -1), ("x", HZ1, HX0, HX1, 1), ("z", HX0, HZ0, HZ1, -1), ("z", HX1, HZ0, HZ1, 1)]
for (ax, e, u0, u1, s) in edges:
    u = u0 + 0.1
    while u < u1 - 0.1:
        L = r.uniform(0.25, 0.6)
        jut = r.uniform(0.04, 0.2)
        mid = u + L / 2
        c = (mid, 7.86, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, 7.86, mid)
        h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
        tip = r.uniform(8, 26) * (1 if s < 0 else -1)
        obox("SlabEdge", c, h, "concrete", pitch=tip if ax == "x" else 0, roll=-tip if ax == "z" else 0)
        if r.random() < 0.6:
            p = (mid, 7.8, e) if ax == "x" else (e, 7.8, mid)
            q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), 7.8 - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
            tube("Rebar", p, q, 0.012, "rust", 4)
        u += L
obox("HangingSlab", (16.2, 7.85, HZ1 - 0.33), (0.6, 0.1, 0.33), "city_concrete", pitch=-50, pivot=(16.2, 7.85, HZ1))
rubble((16.2, 4.0, 3.4), 1.5, 78, n=16, h=0.35)
rubble((15.2, 4.0, 2.1), 0.8, 79, n=8, h=0.25)
WF("x", 7.0, -1).decal("Cracks", 14.2, 18.2, 6.4, 7.75, "city_cracks")  # GPF: under the floor-3 slab (it hung across ClassC2's doorway)

# ---------------------------------------------------------------- corridor and stairwell
for f in range(3):
    y0 = 4.0 * f
    ceil = y0 + 3.7 if f < 2 else 11.7
    rr = rnd(2000 + f)
    live = []
    for x in (5.0, 9.5, 14.0, 17.5):
        dead = rr.random() < 0.4
        tube_light((x, ceil - 0.005, 8.5), 1.2, "x", 2000 + f * 10 + int(x), dead=dead)
        if not dead:
            live.append((x, ceil, 8.5))
    tube_light((1.3, ceil - 0.005, 8.6), 1.2, "z", 2100 + f, dead=f == 1)
    if f != 1:
        live.append((1.3, ceil, 8.6))
    # V2: the corridor lit in two halves over its live tubes.
    light_over("tube", [p for p in live if p[0] < 10.0], "on" if f != 1 else "flicker", rng=6.0)
    light_over("tube", [p for p in live if p[0] >= 10.0], "on", rng=6.0)
    Wn = WF("x", 9.7, -1)  # the corridor's north wall (lockers stand on the south side)
    Wn.box("NoticeBoard", 16.9, 18.4, y0 + 1.2, y0 + 2.1, 0.0, 0.025, "cork")
    for p in range(4):
        Wn.obox("Notice", 17.1 + p * 0.37, y0 + 1.65 + rr.uniform(-0.2, 0.2), 0.033 + 0.003 * p, 0.12, 0.16, 0.001, rr.choice(("paper", "poster1", "poster3")), tilt=rr.uniform(-10, 10))
    Wn.box("ExtBox", 9.3, 9.6, y0 + 0.9, y0 + 1.6, 0.0, 0.18, "sign_red")
    # Painted floor number on the stairwell landing wall.
    WF("x", 9.7, -1).box("FloorNo", -0.4, 0.2, y0 + 2.6, y0 + 3.2, 0.008, 0.01, "frame_green")
    for p in range(4):
        px, pz, yaw = rr.uniform(4.0, 18.0), rr.uniform(7.6, 9.4), rr.uniform(0, 180)
        if clear_of(SPOTS, px, y0, pz):
            obox("Paper", (px, y0 + (0.023 if y0 == 0.0 else 0.008), pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)
# Exit signs over the street door and the west door (school.tscn lights the street one).
WS.inner(T).box("ExitSign", 0.0, 0.6, 2.62, 2.84, 0.0, 0.08, "exit")
WW.inner(T).box("ExitSign", 8.1, 8.7, 2.62, 2.84, 0.0, 0.08, "exit")

# ---------------------------------------------------------------- gym
# Court lines 7 mm over the boards, hoops on both end walls, roof beams with cage lamps, wall pads,
# a dead scoreboard.
LY0, LY1 = 0.015, 0.022
def _line(x0, x1, z0, z1, mk="court"):
    box("CourtLine", x0, x1, LY0, LY1, z0, z1, mk, collide=False)
_line(9.8, 18.2, 10.5, 10.56); _line(9.8, 18.2, 19.14, 19.2)
_line(9.8, 9.86, 10.56, 19.14); _line(18.14, 18.2, 10.56, 19.14)
_line(9.86, 18.14, 14.82, 14.88)
ring("CourtCircle", (14.0, 14.85), 1.27, 1.33, LY0, 0.029, "court")  # 7 mm over the center line
for (zk0, zk1) in ((10.56, 13.0), (16.7, 19.14)):
    _line(12.9, 12.96, zk0, zk1); _line(15.04, 15.1, zk0, zk1)
    zz = zk1 if zk0 < 12 else zk0
    _line(12.96, 15.04, zz - 0.03, zz + 0.03)
for (W, a) in ((WF("x", 19.7, -1), 12.0), (WF("x", 10.0, 1), 16.6)):
    W.box("HoopMount", a - 0.1, a + 0.1, 2.9, 3.9, 0.0, 0.9, "steel_dk")
    W.box("Backboard", a - 0.9, a + 0.9, 2.85, 3.95, 0.9, 0.93, "white")
    W.box("BoardSquare", a - 0.3, a + 0.3, 3.05, 3.5, 0.93, 0.94, "hoop")
    rim = [(a + 0.23 * math.cos(2 * math.pi * i / 12), 3.05, 1.16 + 0.23 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    for i in range(12):
        W.tube("Rim", rim[i], rim[(i + 1) % 12], 0.012, "hoop", 4)
    W.tube("Net", rim[7], (a + 0.05, 2.7, 1.2), 0.006, "net", 3)  # tied to the rim (Q1: 7 cm inside it)
    W.tube("Net", rim[11], (a - 0.03, 2.72, 1.15), 0.006, "net", 3)
GYM_LIVE = []
for z in (12.0, 14.5, 17.0):
    box("Beam", 9.3, 18.7, 7.62, 7.69, z - 0.12, z + 0.12, "steel_dk", collide=False)
    box("Beam", 9.3, 18.7, 7.31, 7.62, z - 0.025, z + 0.025, "steel_dk", collide=False)
    box("Beam", 9.3, 18.7, 7.24, 7.31, z - 0.12, z + 0.12, "steel_dk", collide=False)
    for x in (11.5, 14.0, 16.5):
        dead = (x, z) in ((14.0, 14.5), (16.5, 17.0))
        tube("LampRod", (x, 7.24, z), (x, 6.4, z), 0.012, "steel_dk", 4)
        obox("LampCage", (x, 6.25, z), (0.22, 0.15, 0.22), "steel_dk")
        obox("LampBulb", (x, 6.2, z), (0.15, 0.08, 0.15), "bulb_dead" if dead else "tube")
        if not dead:
            GYM_LIVE.append((x, 6.2, z))
# V2: the gym's caged lamps lit in two banks; desk lamps on two teachers' desks.
light_over("tube", [p for p in GYM_LIVE if p[0] < 13.0], "on", drop=0.3, rng=9.0, energy=1.5)
light_over("tube", [p for p in GYM_LIVE if p[0] >= 13.0], "flicker", drop=0.3, rng=9.0, energy=1.5)
desk_lamp(furniture_xf("school", "TeacherDeskB0"), -0.35, -0.3)
desk_lamp(furniture_xf("school", "TeacherDeskC1"), -0.35, -0.3, shade="sign_red", state="flicker")
GNi = WF("x", 19.7, -1)
for a0 in (9.6, 11.1, 12.6, 17.0):
    GNi.box("WallPad", a0, a0 + 1.4, 0.3, 2.0, 0.0, 0.06, "pad_blue")
Wsb = WF("x", 10.0, 1)
Wsb.box("Scoreboard", 9.7, 11.9, 4.9, 6.2, 0.0, 0.15, "black")
for k, a in enumerate((10.0, 10.35, 11.25, 11.6)):
    Wsb.box("ScoreDigit", a, a + 0.25, 5.25, 5.8, 0.15, 0.16, "score" if k == 1 else "dark")
Wsb.box("ScoreTitle", 10.1, 11.5, 5.95, 6.1, 0.15, 0.16, "white")
box("Dust", 9.4, 12.2, 0.022, 0.03, 11.0, 17.5, "city_grime", collide=False)

# ---------------------------------------------------------------- the schoolyard
# Brick yard walls with a concrete cap and pier caps by the gaps, hopscotch on the ground, a
# tetherball pole, the cover dressed as a planter, the shed as a lean-to bike shed.
for (W, a0, a1) in ((YW, 10.0, 13.0), (YW, 16.0, 20.0), (YN, -1.0, 3.0), (YN, 6.0, 9.0)):
    # (Final fix wave: the yard walls are crests now (ground on both sides: a symmetric ridge keeps
    # both edges highest); the cap is a saddleback over the ridge.)
    a0c, a1c = a0 - (0.06 if W is YN else 0.0), a1 + (0.06 if W is YN else 0.0)
    hull("WallCap", [W.P(a, YH - 0.28, d) for a in (a0c, a1c) for d in (-T - 0.05, 0.06)] + [W.P(a, YH + 0.01, -T / 2) for a in (a0c, a1c)], "city_concrete", collide=False)
for (W, a) in ((YW, 13.0), (YW, 16.0), (YN, 3.0), (YN, 6.0)):
    s = 1 if a in (13.0, 3.0) else -1  # the pier stands on the wall's end, beside the gap
    W.box("Pier", min(a, a - s * 0.4), max(a, a - s * 0.4), 0.0, YH + 0.3, -T - 0.06, 0.06, "city_brick")
    W.box("PierCap", min(a, a - s * 0.4) - 0.04, max(a, a - s * 0.4) + 0.04, YH + 0.3, YH + 0.38, -T - 0.1, 0.1, "city_concrete")
for k in range(8):  # hopscotch, painted 7 mm over the ground
    x, z = 1.0 + (0.45 if k in (3, 6) else 0.0) - (0.45 if k in (2, 5) else 0.0), 16.2 + 0.5 * k - (0.5 if k in (3, 6) else 0.0)
    if k in (2, 5):
        x = 0.55
    for (a0, a1, b0, b1) in ((x - 0.22, x + 0.22, z - 0.22, z - 0.18), (x - 0.22, x + 0.22, z + 0.18, z + 0.22),
                             (x - 0.22, x - 0.18, z - 0.18, z + 0.18), (x + 0.18, x + 0.22, z - 0.18, z + 0.18)):
        box("Hopscotch", a0, a1, 0.003, 0.01, b0, b1, "court_w", collide=False)
tube("TetherPole", (3.5, 0.0, 17.5), (3.5, 2.6, 17.5), 0.035, "steel", 6)
tube("TetherRope", (3.5, 2.5, 17.5), (3.9, 1.3, 17.7), 0.008, "white", 3)
ball("Tetherball", (3.95, 1.2, 17.72), 0.12, "yellow")
# Cover (1.5..4.5 x, 13..13.6 z, 1.2 m): a brick planter, coping, a dead shrub kept low.
box("PlanterCap", 1.44, 4.56, 1.2, 1.27, 12.94, 13.66, "city_concrete", collide=False)
box("PlanterSoil", 1.6, 4.4, 1.27, 1.29, 13.1, 13.5, "dirt", collide=False)
for (x, sd) in ((2.1, 81), (3.2, 82), (4.0, 83)):
    tuft("Shrub", (x, 1.29, 13.3), 0.35, sd)
# Shed (5.6..7.6, 16.4..18.4): an A-frame (final fix wave: ridge 2.5 m along z, eaves 1.3 m),
# boards, corner posts, corrugated roof sheets with an overhang, eave gutters, a narrow door.
for (x, z) in ((5.6, 16.4), (7.6, 16.4), (5.6, 18.4), (7.6, 18.4)):
    box("ShedPost", x - 0.06, x + 0.06, 0.0, SHED_EAVE, z - 0.06, z + 0.06, "city_wood_dark", collide=False)
_sk = (2.5 - SHED_EAVE) / 1.0
for s_ in (-1, 1):
    pts = []
    for (dx, yy) in ((0.0, 2.5 + 0.03), (1.15, 2.5 + 0.03 - _sk * 1.15)):
        for dy in (0.0, -0.025):
            for z in (16.25, 18.55):
                pts.append((6.6 + s_ * dx, yy + dy, z))
    hull("ShedRoof", pts, "rust", collide=False)
    box("ShedGutter", *((7.75, 7.87) if s_ > 0 else (5.33, 5.45)), 2.5 + 0.03 - _sk * 1.15 - 0.12, 2.5 + 0.03 - _sk * 1.15 - 0.02, 16.25, 18.55, "pipe", collide=False)
box("ShedDoor", 6.3, 6.9, 0.05, 2.1, 16.36, 16.4, "door_blue", collide=False)
box("ShedHasp", 6.8, 6.86, 1.0, 1.15, 16.33, 16.36, "rust", collide=False)
rubble((2.5, 0.0, 11.0), 0.6, 85, n=5, h=0.18, bricks=3)
for (x, z, sd) in ((0.0, 19.0, 86), (8.4, 11.0, 87), (4.8, 15.0, 88), (2.0, 19.4, 89), (8.6, 19.0, 90)):
    tuft("Weeds", (x, 0.0, z), 0.35, sd)
