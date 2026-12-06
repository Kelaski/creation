# THE ROUND BUN, detail pass (Task 7): a run-down round diner with a giant burger on the roof. Run
# from rim.py (CX, CZ set) after the blockout hulls exist: the collision is final (Wall drum r 3.5,
# 0..8, 20 sides; WallCap r 3.8, 8..8.4; WallBunLow, WallPatty, WallBunTop); this paints the shells
# and adds visual-only detail. Godot world coordinates. Chrome kick band and a ribbon of diner
# windows (booths and lamps still glowing inside, some boarded), a checker band, cream enamel panels,
# a red fascia with a neon ring and bulbs under the roof's lip; a chrome door with a porthole and a
# half-dead OPEN sign; the kitchen door and grease round the back. On the roof: the burger -- crust,
# lettuce, a charred patty, a melting cheese slice, tomato, a sesame bun with a toothpick flag.
R, N = 3.5, 20
DOOR, MENU, OPEN_SIGN = 13, 12, 14  # chord 13's normal (243 deg) faces the arena center
KITCHEN = (3, 4)
BOARDED = (6, 9, 16)
WINDOWS = [i for i in range(N) if i not in (DOOR, MENU) + KITCHEN]
TOP = (CX, 9.5, CZ)  # the top bun's center


def W(i):
    return CF(CX, CZ, R, N, i % N)


H = W(0).h


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "Wall":
        if n.y > 0.9:
            return None
        for (y, mk) in ((0.55, "chrome"), (0.85, "diner_red"), (2.35, "diner_dark"), (2.6, "chrome"), (4.42, "city_enamel"), (5.88, "diner_red"),
                         (7.4, "city_enamel")):
            if c.y < y:
                return mk
        return "diner_red"
    if base == "WallCap":
        if n.y > 0.9:
            return "city_roof_tar"
        return "diner_red_dk" if n.y < -0.9 else "diner_red"
    if base == "WallBunLow":
        if abs(n.y) > 0.9:
            return None  # its bottom on the roof, its top under the patty
        return "bun_top" if c.y < 8.55 else "bun"
    if base == "WallPatty":
        return None if n.y < -0.9 else "patty"
    if base == "WallBunTop":
        if n.y < -0.9:
            return None
        return "bun_base" if c.y < 9.75 else ("bun_top" if c.y > 11.4 else "bun")
    return "chrome"


cut_levels(shells("Wall"), (0.55, 0.85, 2.35, 2.6, 4.42, 5.88, 7.4))
cut_levels(shells("WallBunLow"), (8.55,))
cut_levels(shells("WallBunTop"), (9.75, 11.4))
paint_shells(_rule)
settle_shells()
BUN = shell_bvh("WallBunTop")
PATTY = shell_bvh("WallPatty")


def vpost(k, y0, y1, w, dd, mk, base="Post"):
    """A strip wrapping the drum's vertex k (between chords k - 1 and k)."""
    A, B = W(k - 1), W(k)
    pts = [A.P(a, y, d) for a in (A.h - w, A.h) for y in (y0, y1) for d in (0.0, dd)]
    pts += [B.P(a, y, d) for a in (-B.h, -B.h + w) for y in (y0, y1) for d in (0.0, dd)]
    o = _hull(base, pts, mk, False)
    A.drop_back(o)
    B.drop_back(o)
    return o


# ---------------------------------------------------------------- the diner windows
r = rnd(1101)
for i in WINDOWS:
    Wi = W(i)
    ringseg("WinSill", CX, CZ, R, N, i, 0.0, 0.07, 0.85, 0.92, "chrome")
    ringseg("WinHead", CX, CZ, R, N, i, 0.0, 0.05, 2.3, 2.38, "chrome")
    Wi.proud("sill", -H + 0.08, H - 0.08, 0.85, 0.92, 0.07)
    Wi.proud("lintel", -H + 0.08, H - 0.08, 2.3, 2.38, 0.05)
    if i in BOARDED:
        window_boarded(Wi, -0.4, 0.4, 0.95, 2.25, 0.3, 1110 + i, frame="chrome", inside=False, max_half=0.5)
        continue
    # Inside, flattened onto the dark back: the lit room, booth backs and tables, pendant lamps
    # (same-facing fronts 8 mm apart: glow 0.8 cm, booths 1.6, rolls and tables 2.4, cracks 3.2).
    Wi.box("RoomGlow", -H + 0.06, H - 0.06, 1.42, 2.28, 0.0, 0.008, "diner_lit")
    for s in (-1, 1):
        Wi.box("Booth", s * 0.06 if s > 0 else -0.46, 0.46 if s > 0 else -0.06, 0.95, 1.38, 0.0, 0.016, "booth")
        Wi.box("BoothRoll", s * 0.06 if s > 0 else -0.46, 0.46 if s > 0 else -0.06, 1.38, 1.46, 0.0, 0.024, "booth")
    Wi.box("Table", -0.22, 0.22, 1.12, 1.17, 0.016, 0.024, "table_top")
    Wi.box("TableLeg", -0.03, 0.03, 0.95, 1.12, 0.016, 0.024, "chrome_dk")
    Wi.box("Pendant", -0.05, 0.05, 2.02, 2.1, 0.008, 0.016, "bulb_dead" if r.random() < 0.3 else "bulb")
    Wi.box("PendantCord", -0.005, 0.005, 2.1, 2.28, 0.008, 0.016, "black")
    if r.random() < 0.5:
        shards(Wi, -H + 0.06, H - 0.06, 0.92, 2.3, 0.032, 1120 + i, mk="city_glass")
    Wi.decal("WinGrime", -H + 0.06, H - 0.06, 0.92, 1.4, "city_grime", d=0.04)
for k in range(N):
    if (k - 1) % N in WINDOWS or k in WINDOWS:
        vpost(k, 0.92, 2.3, 0.05, 0.06, "chrome", "Mullion")  # between sill and head: fronts apart
# OPEN in neon tubes hanging in window 14 (its E dead), on chains from the head.
O = W(OPEN_SIGN)


def neon(segs, mk):
    for (a0, y0, a1, y1) in segs:
        # A chord's +a runs to the viewer's left (outside, facing in): mirror the glyphs.
        O.tube("Neon", (-a0, y0, 0.045), (-a1, y1, 0.045), 0.012, mk, 5)


x0, yb, ht = -0.36, 1.66, 0.22
neon([(x0 + 0.08 * math.cos(2 * math.pi * k / 8), yb + ht / 2 + ht / 2 * math.sin(2 * math.pi * k / 8),
       x0 + 0.08 * math.cos(2 * math.pi * (k + 1) / 8), yb + ht / 2 + ht / 2 * math.sin(2 * math.pi * (k + 1) / 8)) for k in range(8)], "neon_pink")
neon([(-0.18, yb, -0.18, yb + ht), (-0.18, yb + ht, -0.08, yb + ht * 0.8), (-0.08, yb + ht * 0.8, -0.18, yb + ht * 0.55)], "neon_pink")
neon([(0.02, yb, 0.02, yb + ht), (0.02, yb + ht, 0.12, yb + ht), (0.02, yb + ht / 2, 0.1, yb + ht / 2), (0.02, yb, 0.12, yb)], "dark")
neon([(0.2, yb, 0.2, yb + ht), (0.2, yb + ht, 0.32, yb), (0.32, yb, 0.32, yb + ht)], "neon_pink")
O.box("NeonBack", -0.4, 0.48, 1.6, 1.94, 0.028, 0.034, "black")
for a in (-0.4, 0.3):
    O.tube("NeonChain", (a, 1.94, 0.031), (a, 2.3, 0.031), 0.006, "steel_dk", 4)

# ---------------------------------------------------------------- the door (chord 13) and the menu
D = W(DOOR)
ringseg("Step", CX, CZ, R, N, DOOR, 0.0, 0.7, 0.0, 0.06, "city_concrete")
D.box("Door", -0.4, 0.4, 0.06, 2.2, 0.015, 0.05, "chrome")
D.box("KickPlate", -0.36, 0.36, 0.1, 0.4, 0.05, 0.058, "chrome_dk")
D.pts("PortholeRim", [(0.18 * math.cos(2 * math.pi * k / 14), 1.6 + 0.18 * math.sin(2 * math.pi * k / 14), d)
                      for k in range(14) for d in (0.05, 0.075)], "chrome_dk")
D.pts("Porthole", [(0.13 * math.cos(2 * math.pi * k / 14), 1.6 + 0.13 * math.sin(2 * math.pi * k / 14), d)
                   for k in range(14) for d in (0.05, 0.082)], "porthole")
D.tube("PushBar", (-0.3, 1.05, 0.11), (0.3, 1.05, 0.11), 0.018, "chrome_dk", 6)
for a in (-0.3, 0.3):
    D.box("PushBarFoot", a - 0.02, a + 0.02, 1.03, 1.07, 0.05, 0.11, "chrome_dk")
for (a0, a1, y0, y1) in ((-0.52, -0.4, 0.06, 2.3), (0.4, 0.52, 0.06, 2.3), (-0.52, 0.52, 2.2, 2.32)):
    D.box("DoorFrame", a0, a1, y0, y1, 0.0, 0.04, "chrome")
    D.proud("architrave", a0, a1, y0, y1, 0.04)
# Q3 (ruling R29): the door hood is solid, a pent hood falling 52 degrees from 3.04 m at the wall to
# 2.4 m at its lip, so it is no perch (flat at 2.5 m its top saw SpawnA 2 m off).
_ht = math.tan(math.radians(52.0))
with clutter("DoorHood", col=("hull", ("DoorHood", "DoorHoodLip")), separate=False):
    ringseg_pent("DoorHood", CX, CZ, R, N, DOOR, 0.0, 0.5, 2.4 + 0.5 * _ht, 2.4, 0.08, "diner_red")
    ringseg("DoorHoodLip", CX, CZ, R, N, DOOR, 0.5, 0.54, 2.3, 2.43, "chrome")
M = W(MENU)
M.box("Menu", -0.4, 0.4, 1.0, 2.1, 0.0, 0.04, "menu")
M.box("MenuFrame", -0.44, 0.44, 2.1, 2.16, 0.0, 0.05, "chrome")
M.box("MenuFrame", -0.44, 0.44, 0.94, 1.0, 0.0, 0.05, "chrome")
for k in range(7):
    M.box("MenuLine", -0.32, 0.12 + 0.03 * (k % 3), 1.1 + k * 0.12, 1.14 + k * 0.12, 0.04, 0.048, "menu_line")
    M.box("MenuPrice", 0.22, 0.32, 1.1 + k * 0.12, 1.14 + k * 0.12, 0.04, 0.048, "cheese")
M.box("MenuTitle", -0.3, 0.3, 1.94, 2.04, 0.04, 0.048, "diner_red")

# ---------------------------------------------------------------- the kitchen (back)
K = W(KITCHEN[1])
K.box("KitchenDoor", -0.42, 0.42, 0.06, 2.15, 0.0, 0.04, "steel_dk")
K.box("KitchenPanel", -0.34, 0.34, 1.5, 1.9, 0.04, 0.048, "galv" if "galv" in COLORS else "steel")
for (a0, a1, y0, y1) in ((-0.5, -0.42, 0.06, 2.23), (0.42, 0.5, 0.06, 2.23), (-0.5, 0.5, 2.15, 2.23)):
    K.box("KitchenFrame", a0, a1, y0, y1, 0.0, 0.05, "steel_dk")
    K.proud("architrave", a0, a1, y0, y1, 0.05)
K.box("Step", -0.6, 0.6, 0.0, 0.06, 0.0, 0.5, "city_concrete")
V = W(KITCHEN[0])
V.box("ExhaustVent", -0.22, 0.22, 2.9, 3.3, 0.0, 0.3, "galv_dk")
for k in range(5):
    V.box("ExhaustFin", -0.18, 0.18, 2.95 + k * 0.07, 2.97 + k * 0.07, 0.3, 0.31, "steel_dk")
for (Wk, a) in ((V, -0.05), (V, 0.12), (K, 0.46)):
    Wk.decal("Grease", a - 0.1, a + 0.1, 0.6, 2.85, "city_grime", d=0.008)
ground_litter(D.P(0.0, 0.0, 1.4), 1.0, 1130, n=6, kinds=("paper", "cardboard", "paper"))
cup = W(15).P(0.2, 0.0, 0.6)
obox("SodaCup", (cup[0], 0.045, cup[2]), (0.04, 0.04, 0.08), "diner_red", yaw=40)
box_ = W(11).P(-0.1, 0.0, 0.8)
obox("BurgerBox", (box_[0], 0.04, box_[2]), (0.11, 0.035, 0.11), "white", yaw=15)
r = rnd(1140)
for i in range(N):
    if i not in (DOOR,) + KITCHEN:
        weeds_along(W(i), -H + 0.1, H - 0.1, 1140 + i, n=r.randint(0, 2))

# ---------------------------------------------------------------- above the windows
for i in range(N):
    Wi = W(i)
    for row, (y0, y1) in enumerate(((2.62, 2.76), (2.76, 2.9))):
        for k in range(8):
            a0 = -H + k * (2 * H / 8)
            Wi.box("Checker", a0, a0 + 2 * H / 8, y0, y1, 0.0, 0.012, "checker_b" if (k + row) % 2 else "checker_w")
ring("Seam", CX, CZ, R, N, 0.0, 0.014, 4.38, 4.42, "chrome_dk")
ring("Seam", CX, CZ, R, N, 0.0, 0.014, 5.88, 5.92, "chrome_dk")
for k in range(N):
    vpost(k, 2.9, 7.4, 0.012, 0.014, "chrome_dk", "PanelJoint")
r = rnd(1150)
for i in range(N):
    a = r.uniform(-H + 0.15, H - 0.15)
    if r.random() < 0.6:
        W(i).decal("Streak", a - 0.06, a + 0.06, 3.0, 4.36, "city_grime", d=0.024)
    if r.random() < 0.4:
        W(i).decal("Streak", a - 0.05, a + 0.05, 4.5, 5.86, "city_grime", d=0.024)
for (k, a, y) in ((1, 0.1, 3.6), (8, -0.2, 5.1), (17, 0.0, 6.4)):
    W(k).decal("Crack", a - 0.3, a + 0.3, y - 0.35, y + 0.35, "city_cracks", d=0.024)
# EAT in big cream block letters on the red band over the door (one letter per chord).
LET = {"E": [(-0.3, -0.16, 0.0, 1.0), (-0.16, 0.28, 0.82, 1.0), (-0.16, 0.18, 0.41, 0.59), (-0.16, 0.28, 0.0, 0.18)],
       "A": [(-0.3, -0.14, 0.0, 1.0), (0.14, 0.3, 0.0, 1.0), (-0.14, 0.14, 0.82, 1.0), (-0.14, 0.14, 0.38, 0.55)],
       "T": [(-0.32, 0.32, 0.82, 1.0), (-0.08, 0.08, 0.0, 0.82)]}
# A higher chord (and a higher a in one) is further to the viewer's left: glyphs mirrored in a.
for (i, ch) in ((14, "E"), (13, "A"), (12, "T")):
    for (a0, a1, y0, y1) in LET[ch]:
        W(i).box("BigLetter", -a1, -a0, 4.62 + y0 * 1.06, 4.62 + y1 * 1.06, 0.0, 0.03, "checker_w")
ring("FasciaLip", CX, CZ, R, N, 0.0, 0.04, 7.36, 7.42, "chrome")
ring("FasciaLip", CX, CZ, R, N, 0.0, 0.04, 7.94, 8.0, "chrome")
# The neon ring round the fascia, three runs dead; brackets.
DEAD = (2, 3, 11)
for i in range(N):
    Wi = W(i)
    a, b = Wi.P(-H, 7.68, 0.09), Wi.P(H, 7.68, 0.09)
    # Mitred: the tube's ends on the vertex lines (d along each chord's normal differs at a vertex).
    k = 1.0 / math.cos(math.pi / N)
    pa = pol(CX, CZ, 2 * math.pi * i / N, (Wi.plane + 0.09) * k, 7.68)
    pb = pol(CX, CZ, 2 * math.pi * (i + 1) / N, (Wi.plane + 0.09) * k, 7.68)
    tube("NeonRing", pa, pb, 0.018, "dark" if i in DEAD else "neon_pink", 5)
    Wi.box("NeonBracket", -0.02, 0.02, 7.66, 7.7, 0.0, 0.08, "steel_dk")  # from the wall (Q1: it started 4 cm off it)
# Bulbs under the roof's lip (two per chord; some dark, some gone).
for i in range(N):
    for s in (-0.5, 0.5):
        ang = 2 * math.pi * (i + 0.5 + s * 0.5) / N
        p = pol(CX, CZ, ang, 3.66, 7.97)
        box("BulbSocket", p[0] - 0.025, p[0] + 0.025, 7.95, 8.0, p[2] - 0.025, p[2] + 0.025, "chrome_dk", collide=False)
        q = r.random()
        if q < 0.1:
            continue
        ball("CapBulb", (p[0], 7.9, p[2]), 0.04, "dark" if q < 0.3 else "bulb", 3, 6)

# ---------------------------------------------------------------- the roof (cap top at 8.4)
for k, az in enumerate((243.0, 63.0, 153.0)):
    p = pol(CX, CZ, math.radians(az), 3.55, 8.4)
    obox("FloodBase", (p[0], 8.43, p[2]), (0.1, 0.03, 0.1), "steel_dk", yaw=-az)
    obox("Flood", (p[0], 8.56, p[2]), (0.12, 0.1, 0.09), "steel_dk", yaw=-az + 90, pitch=35)
    obox("FloodLens", (p[0] - 0.08 * math.cos(math.radians(az)), 8.6, p[2] - 0.08 * math.sin(math.radians(az))), (0.09, 0.07, 0.01),
         "uplight" if k < 2 else "dark", yaw=-az + 90, pitch=35)
for az in (20.0, 200.0):
    p = pol(CX, CZ, math.radians(az), 3.1, 8.4)
    hull("Drain", cyl_pts(p[0], p[2], 0.12, 8.408, 8.418, 8), "steel_dk", collide=False)
p = pol(CX, CZ, math.radians(300.0), 3.0, 8.4)
skin("Puddle", (p[0], 8.4, p[2]), (0, 1, 0), 0.5, 0.3, 0.008, 0.01, "glass_dirty", spin=20, jag=0.3, seed=1160)
# Brackets bolting the burger down.
for k in range(8):
    az = 2 * math.pi * (k + 0.5) / 8
    a, b = pol(CX, CZ, az, 2.62, 8.4), pol(CX, CZ, az, 2.36, 8.75)
    tube("BunStay", (a[0], 8.42, a[2]), b, 0.025, "steel_dk", 5)
    obox("BunStayFoot", (a[0], 8.415, a[2]), (0.07, 0.015, 0.07), "steel_dk", yaw=-math.degrees(az))

# ---------------------------------------------------------------- the burger
ring("BunBulge", CX, CZ, 2.4, 16, 0.0, 0.05, 8.6, 8.88, "bun")
ring("BunBulge", CX, CZ, 2.4, 16, 0.0, 0.025, 8.55, 8.6, "bun")
ring("BunBulge", CX, CZ, 2.4, 16, 0.0, 0.025, 8.88, 8.94, "bun")
r = rnd(1170)
for k in range(40):  # lettuce frills between the bun and the patty
    az = 2 * math.pi * k / 40 + r.uniform(-0.03, 0.03)
    c = pol(CX, CZ, az, 2.6, 8.99 + r.uniform(-0.015, 0.015))
    obox("Lettuce", c, (0.32, 0.012, 0.22), r.choice(("lettuce", "lettuce2")), yaw=-math.degrees(az) + r.uniform(-12, 12),
         roll=-r.uniform(14, 34), pitch=r.uniform(-14, 14), pivot=pol(CX, CZ, az, 2.36, c[1]))
for k in range(56):  # char on the patty's side
    az = r.uniform(0, 360)
    y = r.uniform(9.06, 9.44)
    p, n = surf(PATTY, (CX, y, CZ), (math.cos(math.radians(az)), 0.0, math.sin(math.radians(az))))
    if p is not None:
        skin("Char", p, n, r.uniform(0.05, 0.11), r.uniform(0.03, 0.06), 0.0, r.uniform(0.015, 0.03), r.choice(("char", "patty", "char")),
             spin=r.uniform(-20, 20), jag=0.3, seed=1180 + k)
# The cheese: a slice on the patty, four corners drooping over the side and dripping.
cheese = [pol(CX, CZ, math.radians(20 + 90 * k), 2.82, y) for k in range(4) for y in (9.5, 9.535)]
_hull("Cheese", cheese, "cheese", False)
for k in range(4):
    az = math.radians(20 + 90 * k)
    c = pol(CX, CZ, az, 2.86, 9.43)
    obox("CheeseDroop", c, (0.03, 0.12, 0.17), "cheese", yaw=-math.degrees(az))
    for s in (-1, 1):
        a2 = az + s * math.radians(r.uniform(4, 7))
        p, n = surf(PATTY, (CX, 9.3, CZ), (math.cos(a2), 0.0, math.sin(a2)))
        if p is not None:
            skin("CheeseDrip", p + Vector((0, 0.08, 0)), n, 0.05, r.uniform(0.12, 0.2), 0.025, 0.035, "cheese", spin=90, seed=1240 + k * 2 + s)
for k in range(5):  # tomato slices poking out under the bun
    az = math.radians(65 + 72 * k + r.uniform(-8, 8))
    c = pol(CX, CZ, az, 2.38, 9.56)
    hull("Tomato", cyl_pts(c[0], c[2], 0.32, 9.535, 9.585, 12), "tomato", collide=False)
    hull("TomatoCore", cyl_pts(c[0], c[2], 0.2, 9.585, 9.593, 10), "planet_red", collide=False)
# Sesame seeds on the top bun, peeling paint showing the foam, a crack, droppings, a nest, the flag.
for k in range(90):
    az, el = r.uniform(0, 360), r.uniform(18, 82)
    d = (math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el)), math.cos(math.radians(el)) * math.sin(math.radians(az)))
    p, n = surf(BUN, TOP, d)
    if p is not None:
        skin("Seed", p, n, 0.055, 0.028, 0.004, 0.03, "seed", spin=r.uniform(0, 180), jag=0.0, seed=1300 + k)
for k in range(3):
    az, el = r.uniform(0, 360), r.uniform(20, 60)
    d = (math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el)), math.cos(math.radians(el)) * math.sin(math.radians(az)))
    p, n = surf(BUN, TOP, d)
    skin("Peel", p, n, r.uniform(0.25, 0.4), r.uniform(0.15, 0.3), 0.004, 0.01, "foam", spin=r.uniform(0, 90), jag=0.35, seed=1400 + k)
pts = []
for j in range(7):
    el = 25 + j * 6
    d = (math.cos(math.radians(el)) * math.cos(math.radians(140 + j * 2)), math.sin(math.radians(el)), math.cos(math.radians(el)) * math.sin(math.radians(140 + j * 2)))
    p, n = surf(BUN, TOP, d)
    if p is not None:
        pts.append(tuple(p + n * 0.015))
polyline("BunCrack", pts, 0.014, "char", 4)
for k in range(9):
    az, el = r.uniform(0, 360), r.uniform(30, 85)
    d = (math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el)), math.cos(math.radians(el)) * math.sin(math.radians(az)))
    p, n = surf(BUN, TOP, d)
    skin("Dropping", p, n, 0.035, 0.05, 0.018, 0.021, "dropping", spin=r.uniform(0, 180), seed=1420 + k)
apex, _n = surf(BUN, TOP, (0.0, 1.0, 0.0))
blob("Nest", (apex.x + 0.5, apex.y - 0.12, apex.z - 0.3), 0.22, "wood_dk", 1430, squash=0.35)
tube("Toothpick", tuple(apex + Vector((0, -0.1, 0))), tuple(apex + Vector((0.08, 1.05, 0.02))), 0.018, "wood", 6)
fl = apex + Vector((0.08, 0.92, 0.02))
obox("Flag", (fl.x + 0.24, fl.y - 0.1, fl.z), (0.22, 0.13, 0.005), "white", yaw=-25, pivot=(fl.x, fl.y, fl.z))
obox("FlagStripe", (fl.x + 0.24, fl.y - 0.1, fl.z), (0.22, 0.035, 0.008), "diner_red", yaw=-25, pivot=(fl.x, fl.y, fl.z))
