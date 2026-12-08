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


def _g(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def disc(W, a, y, r, d0, d1, mk, base="Disc", n=20):
    return W.pts(base, [(a + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), d)
                        for i in range(n) for d in (d0, d1)], mk)


def lathe(base, cx, cz, prof, mk, n=16):
    """A stack of cones: one hull per step of the profile [(y, r), ...]."""
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        _hull(base, [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n))
                     for (y, r) in ((y0, r0), (y1, r1)) for i in range(n)], mk, False)


def fluted(cx, cz, rings, flutes=16, depth=0.1):
    """A fluted shaft (one open mesh: its ends sit in the base and the capital). rings [(y, r)]."""
    bm = bmesh.new()
    m = flutes * 2
    vs = [[bm.verts.new(g2b((cx + r * (1.0 if i % 2 == 0 else 1.0 - depth) * math.cos(2 * math.pi * i / m), y,
                             cz + r * (1.0 if i % 2 == 0 else 1.0 - depth) * math.sin(2 * math.pi * i / m)))) for i in range(m)]
          for (y, r) in rings]
    for k in range(len(rings) - 1):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((vs[k][i], vs[k + 1][i], vs[k + 1][j], vs[k][j]))
    bm.normal_update()
    f = next(iter(bm.faces))
    ctr = g2b((cx, 0.0, cz))
    v = f.calc_center_median() - ctr
    if f.normal.x * v.x + f.normal.y * v.y < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    nm = _name("Shaft")
    me = bpy.data.meshes.new(nm)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat("city_marble"))
    ob_ = bpy.data.objects.new(nm, me)
    S["coll"].objects.link(ob_)
    return ob_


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
for (k, z) in enumerate(COLUMNS):
    cx = -19.9
    box("Plinth", cx - 0.55, cx + 0.55, 0.0, 0.16, z - 0.55, z + 0.55, "city_marble", collide=False)
    lathe("Torus", cx, z, [(0.16, 0.5), (0.2, 0.54), (0.28, 0.54), (0.32, 0.5)], "city_marble", 20)
    lathe("Torus", cx, z, [(0.32, 0.465), (0.4, 0.465)], "city_marble", 20)
    lathe("Torus", cx, z, [(0.4, 0.48), (0.43, 0.5), (0.48, 0.5), (0.51, 0.47)], "city_marble", 20)
    fluted(cx, z, [(0.5, 0.455), (2.6, 0.452), (4.8, 0.432), (6.72, 0.395)])
    lathe("Necking", cx, z, [(6.68, 0.43), (6.76, 0.43)], "city_marble", 20)
    lathe("Necking", cx, z, [(6.76, 0.39), (6.92, 0.39)], "city_marble", 20)
    lathe("Echinus", cx, z, [(6.92, 0.4), (7.0, 0.5), (7.08, 0.54), (7.2, 0.54)], "city_marble", 20)
    for s in (-1, 1):  # the scrolls, front to back
        zc = z + s * 0.46
        tube("Volute", (cx - 0.5, 7.03, zc), (cx + 0.5, 7.03, zc), 0.175, "city_marble", 16)
        for e in (-1, 1):
            tube("VoluteRim", (cx + e * 0.5, 7.03, zc), (cx + e * 0.53, 7.03, zc), 0.125, "city_stone", 14)
            tube("VoluteEye", (cx + e * 0.53, 7.03, zc), (cx + e * 0.56, 7.03, zc), 0.055, "gold", 10)
    box("Abacus", cx - 0.6, cx + 0.6, 7.2, 7.31, z - 0.6, z + 0.6, "city_marble", collide=False)
    box("Abacus", cx - 0.65, cx + 0.65, 7.31, 7.4, z - 0.65, z + 0.65, "city_marble", collide=False)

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
    for k in range(4):  # the rusticated base
        d = 0.05 + (0.025 if k % 2 else 0.0)
        band(W, a0 - g * d, a1 + g * d, 0.25 * k + (0.02 if k else 0.0), 0.25 * k + 0.25, d, "city_stone", holes)
    band(W, a0 - g * 0.09, a1 + g * 0.09, 1.0, 1.09, 0.09, "city_stone", holes)
    band(W, a0 - g * 0.05, a1 + g * 0.05, 3.98, 4.16, 0.05, "city_stone", holes)
    for (y0, y1, d) in ((H - 0.55, H - 0.42, 0.05), (H - 0.42, H - 0.22, 0.11), (H - 0.22, H - 0.07, 0.17)):
        W.box("Cornice", a0 - g * d, (a1 if W is FW else FX) + g * d, y0, y1, 0.0, d, "city_stone")
    a = a0 + 0.1
    while a + 0.14 < (a1 if W is FW else FX):
        W.box("Dentil", a, a + 0.14, H - 0.64, H - 0.55, 0.0, 0.09, "city_stone")
        a += 0.32
    for a in PIL[key]:
        top = 7.4 if a > FX - 0.5 and W is not FW else 7.7
        W.box("Pilaster", a, a + 0.6, 1.09, top - 0.3, 0.0, 0.075, "city_stone")
        W.box("PilasterBase", a - 0.05, a + 0.65, 1.09, 1.32, 0.0, 0.115, "city_stone")
        W.box("PilasterCap", a - 0.04, a + 0.64, top - 0.3, top - 0.2, 0.0, 0.1, "city_stone")
        W.box("PilasterCap", a - 0.08, a + 0.68, top - 0.2, top, 0.0, 0.135, "city_stone")
saddle(FW, Z0 - 0.17, Z1 + 0.17, H, -T - 0.03, 0.19, 0, "city_stone")
for W in (FS, FN):
    saddle(W, X0 + 0.02, FX, H, -T - 0.03, 0.19, 0, "city_stone")


def relief(W, a0, a1, y0, y1, coin):
    """A framed stone panel; coin: a carved penny in it."""
    for (p0, p1, q0, q1) in ((a0, a1, y0, y0 + 0.09), (a0, a1, y1 - 0.09, y1), (a0, a0 + 0.09, y0 + 0.09, y1 - 0.09), (a1 - 0.09, a1, y0 + 0.09, y1 - 0.09)):
        W.box("PanelMould", p0, p1, q0, q1, 0.0, 0.045, "city_marble")
    W.box("PanelField", a0 + 0.09, a1 - 0.09, y0 + 0.09, y1 - 0.09, 0.0, 0.015, "city_marble")
    if coin:
        a, y = (a0 + a1) / 2, (y0 + y1) / 2
        disc(W, a, y, 0.52, 0.015, 0.05, "city_stone", "Coin", 24)
        disc(W, a, y, 0.43, 0.05, 0.065, "city_marble", "CoinField", 24)
        W.box("CoinP", a - 0.14, a - 0.05, y - 0.26, y + 0.26, 0.065, 0.09, "city_stone")
        for (p0, p1, q0, q1) in ((-0.05, 0.16, 0.17, 0.26), (-0.05, 0.16, -0.04, 0.05), (0.09, 0.17, 0.05, 0.17)):
            W.box("CoinP", a + p0, a + p1, y + q0, y + q1, 0.065, 0.09, "city_stone")


relief(FS, -25.2, -22.9, 4.75, 7.1, True)
relief(FS, -28.05, -26.45, 4.75, 7.1, False)
relief(FS, -25.2, -22.9, 1.5, 3.6, False)
relief(FS, -28.05, -26.45, 1.5, 3.6, False)
relief(FN, -28.05, -26.75, 4.75, 7.1, False)
relief(FN, -25.4, -22.6, 1.5, 3.6, True)
relief(FN, -28.05, -26.75, 1.5, 3.6, False)
relief(FW, -38.05, -35.8, 4.75, 7.1, True)
relief(FW, -38.05, -35.8, 1.5, 3.6, False)
relief(FW, -34.4, -31.2, 4.75, 7.1, False)

# ---------------------------------------------------------------- windows
for (i, (ax, face_, out, a0, a1, y0, y1)) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face_, out), a0, a1, y0, y1, T, 820 + i, frame="frame_green", planks=2)
for (i, (W, r_)) in enumerate([(FE, q) for q in E_OPEN] + [(FN, q) for q in N_OPEN]):
    window_open(W, r_[0], r_[1], r_[2], r_[3], T, 830 + i, frame="frame_green")

# ---------------------------------------------------------------- the entrance
doorway(FE, DOOR[0], DOOR[1], DOOR[3], T, mk="city_walnut", state="working", paint="paintwood_green")
for s in (-1, 1):
    a = MC + s * 1.36
    FE.box("DoorPilaster", a - 0.17, a + 0.17, 0.3, 3.02, 0.0, 0.1, "city_marble")
    FE.box("DoorPilBase", a - 0.21, a + 0.21, 0.03, 0.3, 0.0, 0.14, "city_marble")
    FE.box("DoorPilCap", a - 0.21, a + 0.21, 3.02, 3.14, 0.0, 0.14, "city_marble")
    # A bronze wall lamp either side (one dead).
    b = MC + s * 2.0
    FE.box("SconcePlate", b - 0.07, b + 0.07, 2.05, 2.45, 0.0, 0.03, "brass")
    FE.box("SconceArm", b - 0.02, b + 0.02, 2.16, 2.2, 0.03, 0.2, "brass")
    ball("SconceGlobe", FE.P(b, 2.32, 0.2), 0.12, "lit" if s < 0 else "bulb_dead", 6, 12)
FE.box("DoorEntab", MC - 1.62, MC + 1.62, 3.14, 3.42, 0.0, 0.12, "city_marble")
FE.box("DoorGeison", MC - 1.74, MC + 1.74, 3.42, 3.52, 0.0, 0.2, "city_marble")
FE.pts("DoorTympanum", [(a, y, d) for (a, y) in ((MC - 1.6, 3.52), (MC + 1.6, 3.52), (MC, 4.14)) for d in (0.0, 0.1)], "city_marble_green")
for s in (-1, 1):
    FE.pts("DoorRaking", [(a, y, d) for (a, y) in ((MC + s * 1.76, 3.52), (MC + s * 1.76, 3.63), (MC, 4.18), (MC, 4.32)) for d in (0.0, 0.18)], "city_marble")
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


def low_rubble(c, rad, seed, n, bricks, mk="city_stone"):
    """Walk-through rubble: chunks small and low enough to need no collision (under 0.4 m across)."""
    q = rnd(seed)
    for _k in range(n):
        t, d = q.uniform(0, 2 * math.pi), rad * math.sqrt(q.random())
        x, z = c[0] + d * math.cos(t), c[2] + d * math.sin(t)
        if clear_of(SPOTS, x, c[1], z):
            blob("Rubble", (x, c[1], z), q.uniform(0.06, 0.16), q.choice((mk, mk, "concrete")), q.randint(0, 99999), squash=0.8)
    for _k in range(bricks):
        t, d = q.uniform(0, 2 * math.pi), rad * 1.2 * math.sqrt(q.random())
        x, z = c[0] + d * math.cos(t), c[2] + d * math.sin(t)
        if clear_of(SPOTS, x, c[1], z):
            obox("Brick", (x, c[1] + 0.04, z), (0.11, 0.035, 0.055), q.choice(("brick", "brick_dk")), yaw=q.uniform(0, 180), roll=q.uniform(-12, 12))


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
    W.box("PortraitFrame", a - w / 2, a + w / 2, y - h / 2, y + h / 2, 0.0, 0.045, "gold")
    W.box("Portrait", a - w / 2 + 0.08, a + w / 2 - 0.08, y - h / 2 + 0.08, y + h / 2 - 0.08, 0.045, 0.055, r.choice(("book_br", "book_g")))
    W.box("PortraitCoat", a - 0.19, a + 0.19, y - h / 2 + 0.08, y - 0.08, 0.055, 0.064, "black")
    disc(W, a, y + 0.08, 0.13, 0.055, 0.067, "beige", "PortraitFace", 14)
    W.box("PortraitHat", a - 0.15, a + 0.15, y + 0.17, y + 0.2, 0.067, 0.076, "black")
IE.box("ExitSign", MC - 0.34, MC + 0.34, 3.07, 3.35, 0.0, 0.07, "black")
IE.box("ExitSignLit", MC - 0.3, MC + 0.3, 3.1, 3.32, 0.07, 0.08, "exit")
for (k, rows) in enumerate(("111 100 110 100 111", "101 101 010 101 101", "111 010 010 010 111", "111 010 010 010 010")):
    for (j, row) in enumerate(rows.split()):
        for run in {"111": [(0, 3)], "110": [(0, 2)], "100": [(0, 1)], "010": [(1, 2)], "101": [(0, 1), (2, 3)]}[row]:
            e0, e1 = (MC - 0.245 + 0.13 * k + 0.033 * e for e in run)
            IE.box("ExitLetter", e0, e1, 3.265 - 0.033 * j, 3.298 - 0.033 * j, 0.08, 0.086, "black")

# ---------------------------------------------------------------- the caved-in roof over the hall
CX0, CX1, CZ0, CZ1 = -24.5, -22.5, -31.0, -29.0
r = rnd(880)
for k in range(4):
    z = CZ0 + 0.28 + k * 0.48
    for (e, s) in ((CX0, 1), (CX1, -1)):
        L = r.uniform(0.18, 0.65)
        x0, x1 = sorted((e - s * 0.02, e + s * L))
        box("Joist", x0, x1, 7.74, 7.92, z - 0.05, z + 0.05, "city_wood_dark", collide=False)
for (ax, e, u0, u1, s) in (("x", CZ0, CX0, CX1, -1), ("x", CZ1, CX0, CX1, 1), ("z", CX0, CZ0, CZ1, -1), ("z", CX1, CZ0, CZ1, 1)):
    u = u0
    while u < u1 - 0.15:
        Lf = min(r.uniform(0.3, 0.6), u1 - u)
        tip = r.uniform(14, 34)
        c = (u + Lf / 2, 7.95, e - s * 0.1) if ax == "x" else (e - s * 0.1, 7.95, u + Lf / 2)
        h = (Lf / 2, 0.012, 0.12) if ax == "x" else (0.12, 0.012, Lf / 2)
        obox("Flap", c, h, "roof", pitch=(tip * s if ax == "x" else 0), roll=(-tip * s if ax == "z" else 0),
             pivot=((u + Lf / 2, 7.97, e) if ax == "x" else (e, 7.97, u + Lf / 2)))
        u += Lf + r.uniform(0.02, 0.2)
low_rubble((-23.5, 0.02, -30.4), 0.85, 881, 16, 5, "city_plaster_cream")
for (x, z) in ((-28.0, -37.9), (-22.4, -37.5), (-27.9, -28.2)):  # vents, low
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, 8.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)
box("Drain", -28.6, -28.3, 8.0, 8.02, -33.2, -32.9, "steel_dk", collide=False)

# ---------------------------------------------------------------- lights, each in its fitting
CH = (-23.35, 5.5, -34.3)  # the chandelier
tube("ChandRod", (CH[0], 7.7, CH[2]), (CH[0], CH[1], CH[2]), 0.018, "brass", 8)
lathe("ChandRose", CH[0], CH[2], [(7.6, 0.1), (7.7, 0.24)], "brass", 14)
lathe("ChandHub", CH[0], CH[2], [(CH[1] - 0.18, 0.05), (CH[1] - 0.06, 0.15), (CH[1] + 0.1, 0.12), (CH[1] + 0.22, 0.04)], "brass", 14)
for k in range(8):
    t = 2 * math.pi * k / 8 + 0.2
    ex, ez = CH[0] + 0.72 * math.cos(t), CH[2] + 0.72 * math.sin(t)
    mx, mz = CH[0] + 0.4 * math.cos(t), CH[2] + 0.4 * math.sin(t)
    tube("ChandArm", (CH[0], CH[1], CH[2]), (mx, CH[1] - 0.14, mz), 0.018, "brass", 6)
    tube("ChandArm", (mx, CH[1] - 0.14, mz), (ex, CH[1] + 0.02, ez), 0.018, "brass", 6)
    lathe("ChandCup", ex, ez, [(CH[1] + 0.0, 0.03), (CH[1] + 0.06, 0.08)], "brass", 10)
    ball("ChandBulb", (ex, CH[1] + 0.15, ez), 0.095, "bulb_dead" if k in (2, 5) else "bulb", 5, 10)
ball("ChandBulb", (CH[0], CH[1] - 0.27, CH[2]), 0.11, "bulb", 5, 12)
fixture_light("bulb", (CH[0], CH[1] - 0.42, CH[2]), energy=1.9, rng=8.0)
tube_light((-27.0, 3.695, -31.0), 1.4, "z", 5)
fixture_light("tube", (-27.0, 3.45, -31.0), "flicker", rng=6.0)
tube_light((-26.9, 3.695, -35.4), 1.2, "x", 6)
fixture_light("tube", (-26.9, 3.45, -35.4), rng=4.5)
for (x, z, live) in ((-27.0, -34.2, True), (-27.0, -30.2, True)):  # the mezzanine's pendants
    tube("PendantRod", (x, 7.7, z), (x, 6.75, z), 0.012, "brass", 6)
    lathe("PendantShade", x, z, [(6.5, 0.3), (6.7, 0.12), (6.78, 0.06)], "green_paint", 14)
    ball("PendantBulb", (x, 6.49, z), 0.09, "bulb" if live else "bulb_dead", 5, 10)
    fixture_light("bulb", (x, 6.34, z), energy=1.2, rng=5.5)
fixture_light("lamp", FE.P(MC - 2.0, 2.32, 0.36), energy=0.9, rng=3.5)
# The portico's lantern.
LX, LZ = -20.4, MC
tube("LanternChain", (LX, 7.4, LZ), (LX, 5.62, LZ), 0.014, "steel_dk", 6)
lathe("LanternCap", LX, LZ, [(5.4, 0.26), (5.62, 0.05)], "brass", 8)
lathe("LanternGlobe", LX, LZ, [(4.98, 0.14), (5.1, 0.19), (5.4, 0.19)], "lit", 12)
lathe("LanternFoot", LX, LZ, [(4.86, 0.05), (4.98, 0.18)], "brass", 8)
for k in range(6):
    t = 2 * math.pi * k / 6
    tube("LanternBar", (LX + 0.205 * math.cos(t), 4.97, LZ + 0.205 * math.sin(t)), (LX + 0.205 * math.cos(t), 5.42, LZ + 0.205 * math.sin(t)), 0.012, "brass", 6)
fixture_light("bulb", (LX, 4.76, LZ), energy=1.5, rng=6.5)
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
