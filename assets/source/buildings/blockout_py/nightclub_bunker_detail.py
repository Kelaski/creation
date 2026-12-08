# THE BOWEL, detail pass. Run from nightclub_bunker.py after the blockout pieces exist. Brutalist: a windowless
# cast bunker cut by thin lines of neon; inside, a lit dance floor in a pit, velvet walls and light rings.
# Shared parts: large_detail.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
EMIT.update({"neon_purple": (0.72, 0.30, 1.0), "floor_pink": (1.0, 0.12, 0.48), "floor_cyan": (0.05, 0.62, 0.95), "floor_violet": (0.42, 0.14, 0.95), "floor_gold": (1.0, 0.58, 0.08)})
EMIT_STRENGTH.update({"neon_purple": 1.4, "floor_pink": 0.5, "floor_cyan": 0.5, "floor_violet": 0.6, "floor_gold": 0.45})
lv = [0.0, RING, F2]
ROOMS = [(IX0, IX1, -0.1, TOP - 0.4, IZ0, IZ1)]
cut_levels(shells(("WallN", "WallS", "WallE", "WallW")), [F2 - 0.15])
MAT = {"WallPier": "city_panel_dark", "WallBaffle": "city_velvet", "WallRail": "city_velvet"}
paint_shells(shell_rule(ROOMS, lambda q: "city_plaster_night" if q.y < F2 - 0.1 else "city_plaster_purple",
                        lambda q: "city_carpet_purple" if q.y > 0.5 else "city_tile_black", "city_panel_dark",
                        special=lambda b, c, n: "city_tile_black" if b.startswith("FloorRamp") and n.y > -0.5 else MAT.get(b)))
settle_shells()
SPOTS = furniture_spots("nightclub_bunker")

# ---------------------------------------------------------------- outside: blind cast walls, neon scars, buttresses
N_, S_, E_, W_ = WF("x", Z1, 1), WF("x", Z0, -1), WF("z", X1, 1), WF("z", X0, -1)
r = rnd(10001)
for (i, (W, a0, a1, d)) in enumerate(((N_, X0, X1, [DOOR]), (S_, X0, X1, []), (E_, Z0, Z1, []), (W_, Z0, Z1, [BACK]))):
    sg = [(32.0, 40.0, 4.5, 6.4)] if W is N_ else []
    cuts = []  # thin slots of neon between the panels
    for k in range(5):
        c = a0 + (a1 - a0) * (k + 0.5) / 5 + r.uniform(-0.4, 0.4)
        if any(x[0] - 0.9 < c < x[1] + 0.9 for x in d + sg):
            continue
        y0, y1 = r.uniform(1.0, 2.2), r.uniform(5.2, 7.2)
        cuts.append((c - 0.09, c + 0.09, y0, y1))
        W.box("SlotBack", c - 0.09, c + 0.09, y0, y1, 0.0, 0.012, "black")
        W.box("SlotGlow", c - 0.025, c + 0.025, y0 + 0.06, y1 - 0.06, 0.012, 0.035, ("neon_pink", "neon_cyan", "neon_purple")[(k + i) % 3])
    skin(W, a0, a1, 0.0, H - 0.45, d + sg + cuts, 10010 + 2 * i, t=T, top=H, ph=1.0, pw=3.0, mk=lambda p, q, r_: CON if (p + q) % 4 else GRAY)
    for k in range(6):
        a = min(max(a0 + (a1 - a0) * k / 5, a0 + 0.25), a1 - 0.25)
        if not any(x[0] - 0.5 < a < x[1] + 0.5 for x in d + sg + cuts):
            fin(W, a, 0.35, 7.6, d=0.6, w=0.24)
wall_lamp(N_, 36.0, 3.0, energy=1.6, rng=7.0)
wall_lamp(W_, (BACK[0] + BACK[1]) / 2, 2.8)
for (a, l1, u1, l2) in ((34.2, "DJ", 0.09, "PLOP"), (37.8, "2", 0.11, "FOR 1")):  # lit posters by the door
    N_.box("CaseFrame", a - 0.5, a + 0.5, 1.0, 2.5, 0.0, 0.1, "steel_dk")
    N_.box("CaseLit", a - 0.43, a + 0.43, 1.07, 2.43, 0.1, 0.112, "poster_lit")
    sign_text(N_, l1, a, 2.05, u1, "purple", 0.112, 0.01)
    sign_text(N_, l2, a, 1.5, 0.038, "red", 0.112, 0.01)

# ---------------------------------------------------------------- the dance floor
GLOW = ("floor_pink", "floor_cyan", "floor_violet", "floor_gold")
plate(*PIT, "steel_dk", y1=0.012)
dx, dz = (PIT[1] - PIT[0]) / 8, (PIT[3] - PIT[2]) / 8
for i in range(8):
    for j in range(8):
        x, z = PIT[0] + dx * i, PIT[2] + dz * j
        box("DanceTile", x + 0.03, x + dx - 0.03, 0.0, 0.025, z + 0.03, z + dz - 0.03, "black" if r.random() < 0.16 else GLOW[(i * 3 + j * 5 + i * j) % 4], collide=False)
for a in (ENT, BAK):
    plate(*a, "city_tile_black")
for (W, a0, a1, gap) in ((WF("z", PIT[0], 1), PIT[2], PIT[3], PW[2:]), (WF("z", PIT[1], -1), PIT[2], PIT[3], None), (WF("x", PIT[2], 1), PIT[0], PIT[1], PS[:2]), (WF("x", PIT[3], -1), PIT[0], PIT[1], None)):
    g = [(gap[0] - 0.02, gap[1] + 0.02, 0, 2)] if gap else []  # chrome and a light line along the ring's edge
    band(W, a0 + 0.05, a1 - 0.05, RING - 0.1, RING - 0.02, 0.03, "chrome", g)
    band(W, a0 + 0.05, a1 - 0.05, RING - 0.3, RING - 0.25, 0.025, "neon_purple", g)
    band(W, a0 + 0.05, a1 - 0.05, 0.04, 0.12, 0.03, "steel_dk", g)

# ---------------------------------------------------------------- walls, piers, gallery
dress([0.0, F2], ROOMS, skirt="steel_dk", frame="chrome", outer_frame=DARK, outer_paint="doorpaint_red", step="city_tile_black", nose="neon_purple", base0=0.0, skip=("WallN", "WallW", "WallS", "WallE", "WallBaffle"))
for (W, a0, a1, hs) in ((WF("z", IX0, 1), IZ0, IZ1, [(BAK[2] - 0.2, BAK[3] + 0.2, 0, 4)]), (WF("x", IZ0, 1), IX0, IX1, []), (WF("x", IZ1, -1), IX0, IX1, [(ENT[0], ENT[1], 0, 4)])):
    band(W, a0 + 0.1, a1 - 0.1, 3.3, 3.36, 0.04, "neon_pink", hs)
    n = int((a1 - a0) / 1.2)
    for k in range(n):  # tufted velvet over the ring
        p = a0 + (a1 - a0) * (k + 0.5) / n
        if not any(h[0] - 0.6 < p < h[1] + 0.6 for h in hs):
            W.pts("Tuft", [(p + q, y, d) for (q, y, d) in ((-0.55, 1.5, 0.0), (0.55, 1.5, 0.0), (-0.55, 3.0, 0.0), (0.55, 3.0, 0.0), (-0.42, 1.65, 0.07), (0.42, 1.65, 0.07), (-0.42, 2.85, 0.07), (0.42, 2.85, 0.07))], "city_velvet")
            W.obox("TuftStud", p, 2.25, 0.075, 0.03, 0.03, 0.01, "brass", tilt=45)
for (W, a0, a1) in ((WF("z", IX0, 1), IZ0, IZ1), (WF("z", IX1, -1), IZ0, IZ1), (WF("x", IZ0, 1), IX0, IX1), (WF("x", IZ1, -1), IX0, IX1)):
    band(W, a0 + 0.1, a1 - 0.1, 7.0, 7.06, 0.04, "neon_cyan")
for (x, z) in PIERS:
    for (W, c) in ((WF("x", z - 0.3, -1), x), (WF("x", z + 0.3, 1), x), (WF("z", x - 0.3, -1), z), (WF("z", x + 0.3, 1), z)):
        mk = "neon_cyan" if z == -37.3 else "neon_pink"
        W.box("PierGlow", c - 0.025, c + 0.025, RING + 0.3, F2 - 0.5, 0.0, 0.02, mk)
        W.box("PierGlow", c - 0.025, c + 0.025, F2 + 1.2, TOP - 0.6, 0.0, 0.02, mk)
        W.box("PierShoe", c - 0.28, c + 0.28, RING + 0.004, RING + 0.14, 0.0, 0.03, "chrome")
for (W, a0, a1) in ((WF("z", PIT[0], 1), PIT[2], PIT[3]), (WF("z", PIT[1], -1), PIT[2], PIT[3]), (WF("x", PIT[2], 1), PIT[0], PIT[1]), (WF("x", PIT[3], -1), PIT[0], PIT[1])):
    edge_band(W, a0 + 0.06, a1 - 0.06, F2, "city_panel_purple", "neon_cyan")
for W in (WF("x", BAF[2], -1), WF("x", BAF[3], 1)):
    c = (BAF[0] + BAF[1]) / 2
    sign_text(W, "THE BOWEL", c, 2.6, 0.13, "neon_pink", 0.0, 0.035, "NeonLetter")
    for y in (1.95, 3.2):
        W.box("BaffleGlow", BAF[0] + 0.2, BAF[1] - 0.2, y, y + 0.05, 0.0, 0.03, "neon_purple")

# ---------------------------------------------------------------- light
for (rr, y, mk, tn) in ((2.6, 6.4, "neon_pink", 0.0), (1.8, 5.9, "neon_cyan", 0.4), (1.0, 5.4, "neon_purple", 0.8)):
    light_ring((34.4, y, -37.3), rr, 8, TOP - 0.4, mk, turn=tn, energy=2.0, rng=10.0)
ball("MirrorBall", (34.4, 6.6, -37.3), 0.42, "chrome", 10, 16)
tube("MirrorWire", (34.4, TOP - 0.4, -37.3), (34.4, 6.95, -37.3), 0.012, "steel_dk", 6)
for (x, z) in ((28.5, -44.4), (28.5, -38.6), (28.5, -33.0), (28.6, -29.6), (34.4, -44.8), (40.2, -44.4), (40.2, -31.2), (36.0, -29.5), (33.4, -32.0)):
    downlight(x, F2 - 0.3, z, True, mk="neon_pink" if x < 34 else "bulb")
    fixture_light("bulb", (x, F2 - 0.45, z), energy=1.6, rng=6.5)
for (x, z) in ((28.4, -42.0), (28.4, -36.0), (28.4, -30.2), (34.4, -44.0), (34.4, -30.6), (40.4, -43.0), (40.4, -31.0)):
    lamp(x, TOP - 0.4, z, "x", 1.4, 3, dead=0.0, energy=1.5, rng=7.0)
IN_, IW_ = WF("x", IZ1, -1), WF("z", IX0, 1)
exit_sign(IN_, 36.0, 2.95, right_of(IN_))
exit_sign(IW_, (BACK[0] + BACK[1]) / 2, 2.95, right_of(IW_))
for (W, a, s, mk) in ((WF("x", IZ0, 1), 34.4, "DROP IT", "neon_yellow"), (IN_, 34.4, "LET IT GO", "neon_green"), (IW_, -38.2, "NO REFUNDS", "neon_red")):
    sign_text(W, s, a, 6.0, 0.12, mk, 0.0, 0.035, "NeonLetter")
litter(F2, [(IX0 + 1, 29.6, IZ0 + 1, IZ1 - 1)], 10201, 12, SPOTS)
vents(TOP, ((30.0, -42.0), (38.0, -42.0), (34.0, -31.0)))
weeds_along(S_, X0 + 0.5, X1 - 0.5, 10301, n=6)
weeds_along(E_, Z0 + 0.5, Z1 - 0.5, 10302, n=6)
wall_art([F2], ROOMS, (poster, poster, extinguisher), 10350, step=1.4)
