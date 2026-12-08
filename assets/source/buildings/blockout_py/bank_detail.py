# FIRST BANK OF POOPVILLE, detail pass. Run from bank.py after the blockout pieces exist
# (start(..., detail=True)). A little Roman temple to money: fluted columns under a broken pediment,
# ashlar walls on a rusticated base, a marble banking hall with a brass chandelier and a caved-in
# roof, a steel vault whose round door hangs open and whose alley wall somebody blew out.
# Detail adds no collision (the blockout's bodies stay as they are); the solid furniture is the kit's,
# placed in props/buildings/bank.tscn. Godot world coordinates.
# Names from bank.py: T, X0, X1, Z0, Z1, FX, H, LANE, COLUMNS, E_OPEN, N_OPEN, W_BREACH.

PX = X1 - 0.2  # the portico's front plane
IX0, IX1, IZ0, IZ1 = X0 + T, FX - T, Z0 + T, Z1 - T  # the rooms' inner faces
VX, VZ = -25.0, -34.3  # the vault's hall face and its south face
DADO = 1.2
exec(open(PY + "roman.py").read())


def _in(p):
    return IX0 - 0.01 < p.x < IX1 + 0.01 and IZ0 - 0.01 < p.z < IZ1 + 0.01 and p.y < 8.0


def _in_vault(p):
    return p.x < -25.28 and p.z > -34.02 and p.y < 3.72


def _rule(shell, base, c, n):
    if shell == "ramp" or base == "WallColumn":
        return None  # drawn as steps / as fluted shafts below
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "WallRail":
        return "city_marble"
    if shell == "steel":
        return "city_vault_steel"
    if base == "WallPortico":
        return "city_roof_tar" if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_marble")
    q = c + n * 0.05
    if shell == "stone":
        if n.y > 0.3:
            return "city_stone"
        if _in(q):
            if _in_vault(q):
                return "city_vault_steel"
            if c.y < DADO:
                return "city_marble_green"
            if 4.0 < c.y < 5.0 and q.x < VX:
                return "city_walnut"
            return "city_plaster_cream"
        return "city_stone"
    if shell == "floor":
        if n.y > 0.9:
            return "city_wood"
        return "city_vault_steel" if n.y < -0.9 and _in_vault(q) else "city_plaster_cream"
    if shell == "roof":
        return "city_roof_tar" if n.y > 0.9 else ("city_plaster_cream" if n.y < -0.9 else "city_concrete")
    return "city_plaster_cream"


_stone = [o for o in shells() if o["shell"] == "stone"]
cut_levels(_stone, (DADO, 3.7, 4.0, 5.0, 8.0))
cut_shells(_stone, (-25.3, 0.0, 0.0), (1.0, 0.0, 0.0))
cut_shells(_stone, (VX, 0.0, 0.0), (1.0, 0.0, 0.0))
cut_shells(_stone, (0.0, 0.0, -34.0), (0.0, 0.0, 1.0))
cut_shells([o for o in shells() if o["shell"] == "floor"], (0.0, 0.0, -34.0), (0.0, 0.0, 1.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("bank")

FE = WF("z", FX, 1)      # the front wall, behind the columns
FP = WF("z", PX, 1)      # the portico's front
FW = WF("z", X0, -1)
FS = WF("x", Z0, -1)
FN = WF("x", Z1, 1)
IE, IW, IS, IN = FE.inner(T), FW.inner(T), FS.inner(T), FN.inner(T)
HV = WF("z", VX, 1)      # the vault wall's hall face
VE = WF("z", -25.3, -1)  # ...its inside
VS = WF("x", -34.0, 1)   # the vault's south wall, inside
AV = WF("x", VZ, -1)     # ...the waiting corner's side
MC = -33.0               # the facade's middle
DOOR = (-34.0, -32.0, 0.0, 2.8)
VDOOR = (-32.6, -30.9, 0.0, 2.45)
BREACH = W_BREACH[0]


# ---------------------------------------------------------------- floors
box("FloorPlate", IX0, IX1, 0.0, 0.015, IZ0, IZ1, "city_marble", collide=False)
box("PorticoPlate", FX, PX + 0.1, 0.0, 0.03, Z0, Z1, "city_marble", collide=False)
box("DoorSill", FX - T, FX, 0.0, 0.02, -33.99, -32.01, "city_marble_green", collide=False)
# The hall's checkerboard: green slabs let into the white (each 8 mm proud, so none is flush).
TS = 0.66
for i in range(5):
    for j in range(14):
        x, z = VX + TS * i, -36.7 + TS * j
        if (i + j) % 2 == 0 and x + TS < IX1 + 0.01 and z + TS < IZ1 + 0.01 and not (i == 2 and j == 5):
            box("Checker", x + 0.012, x + TS - 0.012, 0.0, 0.023, z + 0.012, z + TS - 0.012, "city_marble_green", collide=False)
for k in range(5):  # the portico's paving bands
    z = Z0 + 1.7 + 2.15 * k
    box("PorticoBand", FX + 0.2, PX - 0.1, 0.0, 0.038, z - 0.12, z + 0.12, "city_marble_green", collide=False)
box("VaultPlate", IX0 + 0.05, -25.35, 0.0, 0.024, -33.95, IZ1 - 0.05, "city_vault_steel", collide=False)
box("Rug", -28.3, -25.6, 0.0, 0.026, -36.4, -35.35, "book_r", collide=False)
box("RugField", -28.15, -25.75, 0.0, 0.034, -36.27, -35.48, "book_br", collide=False)

# ---------------------------------------------------------------- the columns
for z in COLUMNS:
    ionic_column(-19.9, z, 0.45, 7.4, "x")

# ---------------------------------------------------------------- entablature and broken pediment
for (y0, y1, d) in ((7.4, 7.52, 0.03), (7.52, 7.66, 0.055)):
    FP.box("Architrave", Z0 - d, Z1 + d, y0, y1, 0.0, d, "city_marble")
    for W in (FS, FN):
        W.box("Architrave", FX, PX, y0, y1, 0.0, d, "city_marble")
SW = 3.62  # half the sign carrier's width: the pediment breaks round it
for s in (-1, 1):
    a_out, a_in = MC + s * 6.0, MC + s * SW
    # (the pediment lies on the beam's face: nothing rises over the blockout's top)
    lo, hi = sorted((a_out + s * 0.14, a_in))
    FP.box("Geison", lo, hi, 7.74, 7.84, 0.0, 0.14, "city_marble")
    a = lo + 0.1
    while a + 0.13 < hi:
        FP.box("Dentil", a, a + 0.13, 7.67, 7.74, 0.0, 0.095, "city_marble")
        a += 0.27
    for (w, d, up) in ((0.15, 0.2, 0.0), (0.07, 0.25, 0.15)):
        y_o, y_i = 7.84 + up, 8.36 + up
        FP.pts("Raking", [(a_, y_ + h_, d_) for (a_, y_) in ((a_out + s * 0.14, y_o), (a_in, y_i)) for h_ in (0.0, w) for d_ in (0.0, d)], "city_marble")
    disc(FP, MC + s * 4.15, 8.06, 0.13, 0.0, 0.05, "gold", "Rosette", 14)
FP.box("Crown", Z0 - 0.1, Z1 + 0.1, 8.585, 8.612, -0.28, 0.1, "city_marble")
# Coffers under the portico roof.
for k in range(7):
    z = Z0 + 0.3 + k * 1.86
    box("CofferRib", FX, PX - 0.05, 7.3, 7.4, z, z + 0.2, "city_marble", collide=False)
for x in (FX + 0.02, FX + 1.0):
    box("CofferRib", x, x + 0.16, 7.31, 7.4, Z0 + T, Z1 - T, "city_marble", collide=False)
# The side walls' ends (antae): a base and a cap.
for (a0, a1) in ((Z0, Z0 + T), (Z1 - T, Z1)):
    FP.box("AntaBase", a0 - 0.04, a1 + 0.04, 0.03, 0.4, 0.0, 0.06, "city_marble")
    FP.box("AntaCap", a0 - 0.04, a1 + 0.04, 7.05, 7.4, 0.0, 0.045, "city_marble")

# ---------------------------------------------------------------- side and back walls
PIL = {"S": (-28.94, -26.1, -22.6, -19.84), "N": (-28.94, -26.4, -22.2, -19.84), "W": (-38.94, -35.5, -27.66)}
for (W, a0, a1, g, key, holes) in ((FS, X0, PX, 0.0, "S", []), (FN, X0, PX, 0.0, "N", []), (FW, Z0, Z1, 1.0, "W", [(BREACH[0] - 0.62, BREACH[1] + 0.62, 0.0, 4.0)])):
    ashlar(W, a0, a1, a0, a1 if W is FW else FX, g, [(a, 7.4 if a > FX - 0.5 and W is not FW else 7.7) for a in PIL[key]], holes)
saddle(FW, Z0 - 0.17, Z1 + 0.17, H, -T - 0.03, 0.19, 0, "city_stone")
for W in (FS, FN):
    saddle(W, X0 + 0.02, FX, H, -T - 0.03, 0.19, 0, "city_stone")


relief(FS, -25.2, -22.9, 4.75, 7.1, "coin")
relief(FS, -28.05, -26.45, 4.75, 7.1)
relief(FS, -25.2, -22.9, 1.5, 3.6)
relief(FS, -28.05, -26.45, 1.5, 3.6)
relief(FN, -28.05, -26.75, 4.75, 7.1)
relief(FN, -25.4, -22.6, 1.5, 3.6, "coin")
relief(FN, -28.05, -26.75, 1.5, 3.6)
relief(FW, -38.05, -35.8, 4.75, 7.1, "coin")
relief(FW, -38.05, -35.8, 1.5, 3.6)
relief(FW, -34.4, -31.2, 4.75, 7.1)

# ---------------------------------------------------------------- windows
for (i, (ax, face_, out, a0, a1, y0, y1)) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face_, out), a0, a1, y0, y1, T, 820 + i, frame="frame_green", planks=2)
for (i, (W, r_)) in enumerate([(FE, q) for q in E_OPEN] + [(FN, q) for q in N_OPEN]):
    window_open(W, r_[0], r_[1], r_[2], r_[3], T, 830 + i, frame="frame_green")

# ---------------------------------------------------------------- the entrance
doorway(FE, DOOR[0], DOOR[1], DOOR[3], T, mk="city_walnut", state="working", paint="paintwood_green")
aedicule(FE, MC, "city_marble_green")
disc(FE, MC, 3.76, 0.17, 0.1, 0.14, "gold", "DoorCoin", 18)
plaque(FE, MC - 2.0, 1.5, 0.42, 0.56, "brass")  # opening hours
for k in range(4):
    FE.box("HoursLine", MC - 2.13, MC - 1.87 + (0.04 if k % 2 else 0.0), 1.66 - 0.1 * k, 1.69 - 0.1 * k, 0.02, 0.03, "black")
# The cash machine: out of order, still humming.
A = -29.75
FE.box("AtmBody", A - 0.42, A + 0.42, 0.75, 2.1, 0.0, 0.1, "steel_dk")
FE.box("AtmHood", A - 0.46, A + 0.46, 2.1, 2.3, 0.0, 0.22, "book_r")
FE.box("AtmFace", A - 0.36, A + 0.36, 0.82, 2.04, 0.1, 0.12, "steel")
FE.box("AtmScreen", A - 0.24, A + 0.24, 1.5, 1.86, 0.12, 0.135, "screen")
FE.box("AtmShelf", A - 0.34, A + 0.34, 1.16, 1.22, 0.12, 0.2, "steel_dk")
for i in range(3):
    for j in range(3):
        FE.box("AtmKey", A - 0.22 + 0.09 * i, A - 0.15 + 0.09 * i, 1.26 + 0.07 * j, 1.31 + 0.07 * j, 0.12, 0.135, "cream")
FE.box("AtmSlot", A + 0.08, A + 0.26, 1.34, 1.38, 0.12, 0.13, "black")
FE.box("AtmBill", A + 0.1, A + 0.24, 1.35, 1.365, 0.13, 0.2, "green")
FE.obox("AtmNote", A - 0.02, 1.66, 0.15, 0.13, 0.08, 0.002, "paper", tilt=-9)

# ---------------------------------------------------------------- the blown-out alley wall
glass_record(FW, BREACH[0], BREACH[1], BREACH[2], BREACH[3], T, "hole")
ragged_breach(FW, ragged_rects([BREACH], 841), 842, "brick", "city_stone")
r = rnd(845)
# The vault's steel lining, burst outward: torn plates round the hole's inner edge.
for (e, s) in ((BREACH[0], -1), (BREACH[1], 1)):
    y = 0.5
    while y < 2.8:
        h = r.uniform(0.28, 0.5)
        w = r.uniform(0.08, 0.26)
        IW.pts("TornSteel", [(e + s * 0.02, y, 0.0), (e + s * 0.02, y + h, 0.0), (e + s * w, y + h * r.uniform(0.3, 0.7), 0.012),
                             (e + s * 0.02, y, 0.03), (e + s * 0.02, y + h, 0.03)], "steel")
        y += h * 0.9
a = BREACH[0] + 0.1
while a < BREACH[1] - 0.3:  # ...and peeled down from its head, out into the alley (overhead)
    w, L = r.uniform(0.25, 0.45), r.uniform(0.12, 0.34)
    FW.pts("TornSteel", [(a, 3.0, -0.16), (a + w, 3.0, -0.16), (a, 3.02, -0.14), (a + w, 3.02, -0.14), (a + w * r.uniform(0.2, 0.8), 3.0 - L, 0.1)], "steel")
    a += w + r.uniform(0.0, 0.15)
for (a, y, s) in ((BREACH[0], 1.1, 1), (BREACH[0], 1.9, 1), (BREACH[1], 0.8, -1), (BREACH[1], 2.2, -1)):  # bent bars
    FW.tube("Rebar", (a - s * 0.03, y, -0.15), (a + s * 0.13, y + 0.03, -0.1), 0.012, "rust", 6)
    FW.tube("Rebar", (a + s * 0.13, y + 0.03, -0.1), (a + s * 0.17, y + 0.12, 0.03), 0.012, "rust", 6)
FW.decal("Scorch", BREACH[0] - 0.9, BREACH[1] + 0.9, 3.5, 3.96, "city_grime", d=0.032)


low_rubble((-29.9, 0.0, -31.5), 1.1, 851, 24, 14)
low_rubble((-28.0, 0.02, -31.4), 0.9, 852, 12, 7)

# ---------------------------------------------------------------- the vault
for (a0, a1, y0, y1) in ((VDOOR[0] - 0.26, VDOOR[0], 0.02, 2.71), (VDOOR[1], VDOOR[1] + 0.26, 0.02, 2.71), (VDOOR[0], VDOOR[1], 2.45, 2.71)):
    HV.box("VaultFrame", a0, a1, y0, y1, 0.0, 0.07, "steel_dk")
for (a, ys) in ((VDOOR[0] - 0.13, 7), (VDOOR[1] + 0.13, 7)):
    for k in range(ys):
        disc(HV, a, 0.3 + 0.36 * k, 0.04, 0.07, 0.095, "brass", "FrameBolt", 8)
for k in range(4):
    disc(HV, VDOOR[0] + 0.25 + 0.4 * k, 2.58, 0.04, 0.07, 0.095, "brass", "FrameBolt", 8)
# Riveted seams over the steel wall, both sides.
for (W, seams) in ((HV, (-33.6, -28.6)), (VE, (-33.2, -30.5)), (AV, (-28.0, -26.4))):
    for a in seams:
        W.box("Seam", a - 0.06, a + 0.06, 0.03, 3.66, 0.0, 0.015, "steel")
        for k in range(9):
            disc(W, a, 0.25 + 0.4 * k, 0.022, 0.015, 0.03, "steel_dk", "Rivet", 6)
HV.box("VaultCap", -34.0, IZ1, 3.5, 3.68, 0.0, 0.05, "brass")
# The round door, swung right back against the wall beside its opening.
DA, DY, DR = -29.79, 1.28, 0.83
disc(HV, DA, DY, DR, 0.0, 0.1, "city_vault_steel", "VaultDoor", 32)
disc(HV, DA, DY, DR - 0.1, 0.1, 0.14, "steel", "VaultDoorRim", 32)
disc(HV, DA, DY, DR - 0.2, 0.14, 0.16, "city_vault_steel", "VaultDoorFace", 32)
disc(HV, DA, DY, 0.15, 0.16, 0.22, "brass", "VaultHub", 16)
for k in range(10):
    t = 2 * math.pi * k / 10 + 0.15
    HV.tube("VaultBolt", (DA + 0.5 * math.cos(t), DY + 0.5 * math.sin(t), 0.165), (DA + 0.7 * math.cos(t), DY + 0.7 * math.sin(t), 0.165), 0.032, "chrome", 8)
for k in range(5):
    t = 2 * math.pi * k / 5 + 0.3
    HV.tube("VaultSpoke", (DA, DY, 0.2), (DA + 0.34 * math.cos(t), DY + 0.34 * math.sin(t), 0.2), 0.018, "brass", 8)
    ball("VaultGrip", HV.P(DA + 0.34 * math.cos(t), DY + 0.34 * math.sin(t), 0.2), 0.036, "red", 4, 8)
for y in (0.85, 1.7):
    HV.box("VaultHinge", VDOOR[1] + 0.02, VDOOR[1] + 0.5, y - 0.07, y + 0.07, 0.07, 0.13, "steel_dk")


def deposit_boxes(W, a0, a1, y0, y1, seed):
    """A wall of little numbered doors, some forced."""
    q = rnd(seed)
    na, ny = int((a1 - a0) / 0.4), int((y1 - y0) / 0.36)
    W.box("BoxWall", a0 - 0.05, a1 + 0.05, y0 - 0.05, y1 + 0.05, 0.0, 0.018, "steel_dk")
    for i in range(na):
        for j in range(ny):
            p0, p1 = a0 + (a1 - a0) * i / na + 0.015, a0 + (a1 - a0) * (i + 1) / na - 0.015
            q0, q1 = y0 + (y1 - y0) * j / ny + 0.015, y0 + (y1 - y0) * (j + 1) / ny - 0.015
            roll_ = q.random()
            if roll_ < 0.1:  # emptied: its dark back
                W.box("BoxEmpty", p0 + 0.02, p1 - 0.02, q0 + 0.02, q1 - 0.02, 0.018, 0.027, "dark")
                continue
            if roll_ < 0.2:  # hanging open on its side hinge
                W.box("BoxEmpty", p0 + 0.04, p1 - 0.02, q0 + 0.02, q1 - 0.02, 0.018, 0.027, "dark")
                W.box("BoxDoor", p0, p0 + 0.02, q0, q1, 0.018, 0.2, "city_vault_steel")
                continue
            W.box("BoxDoor", p0, p1, q0, q1, 0.018, 0.045, "city_vault_steel")
            W.box("BoxPlate", (p0 + p1) / 2 - 0.05, (p0 + p1) / 2 + 0.05, q1 - 0.09, q1 - 0.05, 0.045, 0.054, "brass")
            disc(W, (p0 + p1) / 2, (q0 + q1) / 2 - 0.04, 0.025, 0.045, 0.065, "brass", "BoxKnob", 8)


deposit_boxes(IN, -28.4, -25.6, 0.45, 2.97, 861)
deposit_boxes(VE, -30.35, -27.6, 0.45, 2.97, 862)
r = rnd(866)
for k in range(26):  # bills blown about
    x, z = r.uniform(-28.3, -25.6), r.uniform(-33.2, -27.8)
    if k > 18:
        x, z = r.uniform(-30.6, -29.2), r.uniform(-33.0, -30.0)
    yaw = r.uniform(0, 180)
    if clear_of(SPOTS, x, 0.0, z):
        obox("Bill", (x, (0.034 if x > X0 else 0.012) + 0.0005 * (k % 3), z), (0.075, 0.002, 0.034), "green", yaw=yaw)
for (x, z, yaw) in ((-26.1, -28.3, 20), (-25.95, -28.5, 75), (-26.25, -28.55, 130)):
    R = _rot(yaw)
    _hull("GoldBar", [tuple(Vector((x, 0.024, z)) + R @ Vector((sx * a_, h_, sz * b_))) for (a_, b_, h_) in ((0.1, 0.042, 0.0), (0.085, 0.028, 0.05)) for sx in (-1, 1) for sz in (-1, 1)], "gold_bar", False)

# ---------------------------------------------------------------- stair, mezzanine, hall
stairs("x", LANE[0], LANE[1], -22.4, -27.4, 0.0, 4.0, mk="city_marble", nose="brass")
WALLTOP = 5.0
box("Handrail", -25.15, -24.95, WALLTOP, WALLTOP + 0.06, LANE[1] - 0.04, IZ1, "city_walnut", collide=False)
R0 = WF("z", VX, 1)
a = LANE[1] + 0.15
while a + 0.62 < IZ1:  # panels and gilt rosettes along the balcony's hall face
    R0.box("RailPanel", a, a + 0.6, 4.18, 4.82, 0.0, 0.025, "city_marble_green")
    disc(R0, a + 0.3, 4.5, 0.11, 0.025, 0.05, "gold", "RailRosette", 12)
    a += 0.78
R0.box("BalconyFascia", LANE[1], IZ1, 3.72, 3.98, 0.0, 0.075, "city_marble")
a = LANE[1] + 0.1
while a + 0.12 < IZ1:
    R0.box("FasciaDentil", a, a + 0.12, 3.8, 3.9, 0.075, 0.11, "city_marble")
    a += 0.3
# Dado cap, skirting and ceiling moulding round the rooms.
E_IN = _g([DOOR], 0.16) + [(a0 - 0.12, a1 + 0.12, y0 - 0.12, y1 + 0.12) for (ax, f_, o_, a0, a1, y0, y1) in S["boarded"] if ax == "z" and f_ == FX] + _g(E_OPEN, 0.1)
W_IN = [(a0 - 0.12, a1 + 0.12, y0 - 0.12, y1 + 0.12) for (ax, f_, o_, a0, a1, y0, y1) in S["boarded"] if ax == "z" and f_ == X0]
for (W, a0, a1, holes) in ((IE, LANE[1], IZ1, E_IN), (IN, VX, IX1, _g(N_OPEN, 0.1)), (IW, LANE[1], VZ, []), (AV, IX0, VX - T, [])):  # the vault's side wall stops T short of its front
    if W is not AV:  # no dado on the steel, so no cap
        band(W, a0, a1, DADO - 0.04, DADO + 0.05, 0.05, "city_marble", holes)
    band(W, a0, a1, 0.008, 0.2, 0.03, "city_marble", holes)
for (W, a0, a1, holes) in ((IW, IZ0, IZ1, W_IN), (IN, IX0, VX - 0.1, [])):
    band(W, a0, a1, 4.96, 5.04, 0.04, "city_wood_dark", holes)
    band(W, a0, a1, 4.0, 4.14, 0.02, "city_wood_dark", holes)
for (W, a0, a1) in ((IE, IZ0, IZ1), (IW, IZ0, IZ1), (IS, IX0 + 0.12, IX1 - 0.12), (IN, IX0 + 0.12, IX1 - 0.12)):
    W.box("CeilMould", a0, a1, 7.46, 7.58, 0.0, 0.06, "city_marble")
    W.box("CeilMould", a0, a1, 7.58, 7.7, 0.0, 0.12, "city_marble")
for a in (-31.7 + 0.35, -28.35):  # pilasters up the hall's street wall
    IE.box("HallPilaster", a, a + 0.4, DADO + 0.05, 7.46, 0.0, 0.04, "city_marble")
clock(IN, -23.35, 4.2, r=0.36)
IN.box("RateBoard", -24.3, -22.4, 2.0, 3.3, 0.0, 0.04, "city_walnut")
IN.box("RateField", -24.2, -22.5, 2.1, 3.2, 0.04, 0.052, "chalk")
for k in range(5):
    IN.box("RateLine", -24.1, -23.5 + 0.12 * (k % 2), 3.0 - 0.18 * k, 3.05 - 0.18 * k, 0.052, 0.062, "cream")
    IN.box("RateLine", -22.95, -22.65, 3.0 - 0.18 * k, 3.05 - 0.18 * k, 0.052, 0.062, "poster1")
r = rnd(871)
for (W, a, y, w, h) in ((IW, -35.5, 2.1, 0.8, 1.0), (AV, -27.2, 2.3, 0.7, 0.9), (IW, -32.2, 6.65, 1.0, 1.2), (IN, -27.6, 6.0, 0.8, 1.0)):  # past presidents
    portrait(W, a, y, w, h, r.choice(("book_br", "book_g")))
exit_sign(IE, MC, 3.21, 1)

# ---------------------------------------------------------------- the caved-in roof over the hall
caved_roof(-24.5, -22.5, -31.0, -29.0, 880)
low_rubble((-23.5, 0.02, -30.4), 0.85, 881, 16, 5, "city_plaster_cream")
for (x, z) in ((-28.0, -37.9), (-22.4, -37.5), (-27.9, -28.2)):  # vents, low
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
box("Drain", -28.6, -28.3, 8.0, 8.02, -33.2, -32.9, "steel_dk", collide=False)

# ---------------------------------------------------------------- lights, each in its fitting
chandelier((-23.35, 5.5, -34.3), 7.7, dead=(2, 5), energy=1.9, rng=8.0)
tube_light((-27.0, 3.695, -31.0), 1.4, "z", 5)
fixture_light("tube", (-27.0, 3.45, -31.0), "flicker", rng=6.0)
tube_light((-26.9, 3.695, -35.4), 1.2, "x", 6)
fixture_light("tube", (-26.9, 3.45, -35.4), rng=4.5)
for z in (-34.2, -30.2):  # the mezzanine's pendants
    pendant(-27.0, z, 7.7, 0.95, energy=1.2, rng=5.5)
fixture_light("lamp", FE.P(MC - 2.0, 2.32, 0.36), energy=0.9, rng=3.5)
# The portico's lantern.
lantern(-20.4, MC, 7.4, 4.86)
desk_lamp(furniture_xf("bank", "ManagerDesk"), -0.35, -0.3)

# ---------------------------------------------------------------- pipes, plants, grime
downpipe(FN, -21.75, H - 0.7)
downpipe(FW, -34.75, H - 0.7)
vine(FS, -21.2, 0.1, 5.5, 891, spread=0.7)
vine(FW, -38.2, 0.1, 6.0, 892, spread=0.7)
vine(FN, -28.5, 0.1, 4.5, 893, spread=0.5)
for (W, a0, a1, s) in ((FS, X0, PX, 894), (FN, X0, PX, 895), (FW, Z0, BREACH[0] - 0.5, 896)):
    weeds_along(W, a0, a1, s)
for (W, a, y, w, h) in ((FW, -33.6, 3.4, 1.4, 0.9), (FS, -27.2, 4.45, 1.2, 0.5), (FE, -30.6, 3.6, 1.2, 1.4), (IW, -36.6, 6.3, 1.2, 1.4), (IE, -29.0, 3.4, 0.9, 1.4)):
    W.decal("Cracks", a - w / 2, a + w / 2, y - h / 2, y + h / 2, "city_cracks", d=0.012)
r = rnd(898)
for (W, a0, a1) in ((FE, Z0 + 0.5, Z1 - 0.8), (FS, X0 + 0.5, FX - 0.8), (FN, X0 + 0.5, FX - 0.8)):
    a = a0
    while a < a1:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, 7.25 - r.uniform(0.5, 1.3), 7.25, 0.018)
        a += w + r.uniform(0.9, 2.0)
