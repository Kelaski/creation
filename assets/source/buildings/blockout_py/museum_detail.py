# MUSEUM OF MODERN FART, detail pass. Run from museum.py after the blockout pieces exist. Modern angular: one
# long metal slope, flanks of silver cassettes cut by slanting lines of light; inside, white rooms, spotlit
# canvases and the bones of a Poopasaurus. Shared parts: large_detail.py, modern.py. Furniture: tools/maps/large_furniture.py.
exec(open(PY + "large_detail.py").read())
lv = [0.0, 4.0]
IX1, IZ0, IZ1 = X1 - T, Z0 + T, Z1 - T
under = lambda x: min(sl(x), TOP) - 0.3            # the ceiling over x
ins = lambda p: XF + 0.8 < p[0] < IX1 and IZ0 < p[2] < IZ1 and -0.1 < p[1] < under(p[0])
cut_levels(shells(("WallN", "WallS", "WallE")), [4.0])


def special(b, c, n):
    if b == "RoofSlide":
        return "city_panel_white" if n.y < -0.5 and IZ0 < c.z < IZ1 else "city_panel_gray"
    return "city_panel_white" if b == "WallShow" else None


paint_shells(shell_rule(ins, lambda q: "city_plaster_blue" if q.x > 13.5 and q.y < 4 else "city_panel_white", lambda q: "city_oak", "city_panel_white", out=DARK, special=special))
settle_shells()
SPOTS = furniture_spots("museum")

# ---------------------------------------------------------------- the slope: standing seams, lit edges, a painted run
L = math.hypot(XR - XF, TOP)
R_ = PF((XF, 0.0, Z0), (XR - XF, TOP, 0.0), (0, 0, 1))
if R_.n.y < 0:
    R_.n = -R_.n
n = 14
for k in range(1, n):
    R_.box("RoofSeam", 0.5, L - 0.05, (Z1 - Z0) * k / n - 0.02, (Z1 - Z0) * k / n + 0.02, -0.01, 0.012, "steel")
for k in range(6):  # chevrons up the middle
    a, m = 2.4 + 3.1 * k, (Z1 - Z0) / 2
    for s in (-1, 1):
        R_.pts("SlopeMark", [(a + p, m + s * q, d) for (p, q) in ((0.0, 1.5), (0.45, 1.5), (0.9, 0.02), (1.35, 0.02)) for d in (-0.01, 0.021)], "city_panel_orange")
N_, S_, E_ = WF("x", Z1, 1), WF("x", Z0, -1), WF("z", X1, 1)
for W in (N_, S_):
    edge_strip(W, (XF + 0.9, sl(XF + 0.9) - 0.14), (XR, TOP - 0.14), "neon_cyan", 0.07, 0.05)
    coping(W, XR, X1, H, T, WHITE)
coping(E_, Z0, Z1, H, T, WHITE)

# ---------------------------------------------------------------- the flanks: windows, silver cassettes, slanting light
WN = [(-1.5, 0.4, 0.9, 2.4), (4.4, 8.2, 0.9, 2.9), (9.4, 13.0, 0.9, 2.9), (10.3, 13.2, 4.9, 7.2)]
WS = [(6.4, 9.4, 0.9, 2.9), (6.0, 8.4, 4.7, 5.8), (10.3, 13.2, 4.9, 7.2)]
WE = [(7.0, 9.8, 0.9, 2.9), (11.6, 14.4, 0.9, 2.9), (7.0, 9.8, 4.9, 7.2), (11.6, 14.4, 4.9, 7.2)]
for (W, hs, sd) in ((N_, WN, 15000), (S_, WS, 15100), (E_, WE, 15200)):
    for (k, h) in enumerate(hs):
        glazed(W, *h, T, int(round((h[1] - h[0]) / 0.95)), sd + k, mk=DARK, lining=WHITE, dirty=0.2)
pk = lambda i, j: (GRAY, WHITE, GRAY, "steel_lt", GRAY)[(i * 3 + j * 7) % 5]
for (W, hs, dr, sg) in ((N_, WN, DOOR, [(2.7, 9.7, 3.75, 5.5)]), (S_, WS, SDOOR, [])):
    H_ = _g(hs, 0.1) + _g([dr], 0.18) + sg
    clad_to(W, XF + 1.0, XR, 0.3, TOP, lambda a: sl(a) - 0.36, H_, pk, 1.5, 0.64)
    clad_to(W, XR, X1, 0.3, H - 0.4, lambda a: 99.0, H_, pk, 1.5, 0.64)
    band(W, XF + 1.2, X1, 0.0, 0.28, 0.07, "city_concrete", _g([dr], 0.16))
    for (a, y0, y1, ln) in ((-5.6, 0.5, 1.5, 0.5), (-3.6, 0.5, 2.1, 0.8), (-2.6, 0.5, 2.6, 1.0)):
        slash(W, a, y0, y1, ln, "lit", 0.12, 0.03, 0.07)
clad_to(E_, Z0, Z1, 0.3, H - 0.4, lambda a: 99.0, _g(WE, 0.1), pk, 1.5, 0.64)
band(E_, Z0, Z1, 0.0, 0.28, 0.07, "city_concrete")
for (a, ln) in ((10.2, 0.8), (10.5, 0.8)):
    slash(E_, a, 0.6, 7.6, ln * 0.9, "lit", 0.09, 0.03, 0.07)
m = (DOOR[0] + DOOR[1]) / 2  # a sharp prow over the door
N_.pts("Prow", [(a, y, d) for (a, y, d) in ((m - 1.7, 3.0, 0.0), (m + 1.7, 3.0, 0.0), (m - 1.7, 3.42, 0.0), (m + 1.7, 3.42, 0.0), (m + 1.2, 3.1, 0.75), (m + 1.2, 3.16, 0.75))], "city_panel_orange")
wall_lamp(S_, (SDOOR[0] + SDOOR[1]) / 2, SDOOR[3] + 0.28)
fixture_light("bulb", (m + 0.6, 2.8, Z1 + 0.6), energy=1.8, rng=7.0)
for (W, x) in ((N_, -3.0), (S_, -3.0)):
    fixture_light("tube", W.P(x, 1.7, 0.6), energy=1.2, rng=6.0)

# ---------------------------------------------------------------- the rooms
plate(XF + 0.8, IX1, IZ0, IZ1, "city_concrete")
plate(PLAZA, XF, Z0, Z1, "city_paving")
dress(lv, ins, skirt=DARK, frame=DARK, outer_frame=DARK, outer_paint="doorpaint", step="city_oak", nose="steel")
edge_band(WF("z", MZ, -1), IZ0 + 1.95, IZ1 - 0.05, 4.0, "city_panel_orange", "lit")
rail_stubs((MZ + 0.12, IZ0 + 2.0), (MZ + 0.12, IZ1 - 0.1), 4.0, 15301)
W1, W2, W3, W4 = WF("z", -3.2, -1), WF("z", -3.0, 1), WF("z", 6.6, -1), WF("z", 6.8, 1)
for (W, a, c, w, h, sd) in ((W2, 10.6, 1.55, 0.95, 0.75, 1), (W2, 12.9, 1.55, 0.8, 0.85, 2), (W1, 11.7, 1.35, 1.1, 0.6, 3), (W3, 10.3, 1.9, 0.85, 1.1, 4), (W3, 12.4, 1.9, 0.75, 0.75, 5), (W4, 11.3, 1.9, 1.6, 1.05, 6)):
    canvas_(W, a, 0.0, 15310 + sd, w, h, c)


def spot(x, z, dx, dz, live=True):
    """A track head on the ceiling over (x, z), turned toward (dx, dz)."""
    t = under(x)
    p = (x, t - 0.32, z)
    tube("SpotStem", (x, t + 0.03, z), p, 0.015, "black", 6)
    q = (x + dx * 0.16, t - 0.5, z + dz * 0.16)
    tube("SpotCan", p, q, 0.075, "black", 10)
    tube("SpotLens", (x + dx * 0.15, t - 0.489, z + dz * 0.15), (x + dx * 0.172, t - 0.513, z + dz * 0.172), 0.055, "bulb" if live else "bulb_dead", 10)


for (x, z, dx) in ((-1.4, 10.6, -1), (-1.4, 12.9, -1), (4.2, 10.3, 1), (4.2, 12.4, 1), (1.6, 8.8, 1)):
    spot(x, z, dx, 0)
for (x, z) in ((-1.2, 11.7), (3.4, 11.3), (2.0, 8.4), (2.4, 14.6)):
    fixture_light("bulb", (x, under(x) - 0.75, z), energy=2.2, rng=8.5)
for (y, pts) in ((3.7, ((8.6, 8.0), (8.6, 11.2), (8.6, 14.2), (11.8, 8.0), (11.8, 11.2), (11.8, 14.2))), (TOP - 0.3, ((11.6, 7.4), (11.6, 14.4)))):
    for (x, z) in pts:
        lamp(x, y, z, "x", 1.8, 4, dead=0.0, energy=1.6, rng=8.0, drop=0.25)
light_ring((9.0, 6.7, 10.8), 0.9, 3, under(9.0), "lit", turn=0.3, energy=2.0, rng=8.0)
skylight(((10.9, 12.5, 8.2, 9.8), (10.9, 12.5, 11.7, 13.3)), TOP, 0.3, TOP - 0.12, TOP - 0.03, mk="city_panel_white")

# the bones, hung over the hall on wires
bone = "cream"
P = [(-0.9, 3.0), (-0.3, 3.15), (0.3, 3.3), (0.9, 3.5), (1.5, 3.72), (2.1, 3.85), (2.7, 3.85), (3.2, 3.95), (3.6, 4.15)]
for (k, (a, b)) in enumerate(zip(P, P[1:])):
    tube("Bone", (a[0], a[1], 11.9), (b[0], b[1], 11.9), 0.045 + 0.006 * min(k, 5), bone, 8)
for (k, (x, y)) in enumerate(P):
    ball("BoneJoint", (x, y, 11.9), 0.07 + 0.009 * min(k, 6), bone, 5, 8)
for (x, rr) in ((1.2, 0.36), (1.5, 0.46), (1.8, 0.5), (2.1, 0.48), (2.4, 0.4)):
    y = 3.6 + (x - 1.2) * 0.22
    for s in (-1, 1):
        q = [(x, y, 11.9), (x, y - rr * 0.35, 11.9 + s * rr * 0.8), (x + 0.05, y - rr * 0.95, 11.9 + s * rr * 0.75), (x + 0.1, y - rr * 1.4, 11.9 + s * rr * 0.25)]
        for (a, b) in zip(q, q[1:]):
            tube("Rib", a, b, 0.028, bone, 6)
ball("Skull", (3.9, 4.2, 11.9), 0.25, bone, 8, 12)
_hull("Snout", [(x, y, 11.9 + s * w) for s in (-1, 1) for (x, y, w) in ((3.95, 4.35, 0.17), (3.95, 4.08, 0.2), (4.5, 4.2, 0.09), (4.5, 4.06, 0.11))], bone, False)
_hull("Jaw", [(x, y, 11.9 + s * w) for s in (-1, 1) for (x, y, w) in ((3.9, 4.02, 0.15), (3.9, 3.9, 0.15), (4.42, 3.84, 0.08), (4.42, 3.78, 0.08))], bone, False)
for s in (-1, 1):
    ball("EyeHole", (4.02, 4.28, 11.9 + s * 0.2), 0.065, "black", 5, 8)
for x in (0.3, 2.1, 3.6):
    y = dict(P).get(x, 3.5)
    tube("BoneWire", (x, under(x) + 0.02, 11.9), (x, y, 11.9), 0.008, "steel_dk", 6)
IN_, IS_, IE_ = WF("x", IZ1, -1), WF("x", IZ0, 1), WF("z", IX1, -1)
exit_sign(IN_, m, DOOR[3] + 0.22, right_of(IN_))
exit_sign(IS_, (SDOOR[0] + SDOOR[1]) / 2, SDOOR[3] + 0.24, right_of(IS_))
sign_text(WF("z", MZ, -1), "DO NOT SNIFF THE ART", 12.6, 3.82, 0.03, "black", 0.035, 0.02)
litter(4.0, [(6.0, 13.0, 6.6, 15.0)], 15401, 8, SPOTS)
vents(TOP, ((10.2, 6.6), (13.0, 15.0)))
weeds_along(S_, XF + 2.5, X1 - 0.5, 15402, n=8)
weeds_along(E_, Z0 + 0.5, Z1 - 0.5, 15403, n=5)
wall_art(lv, ins, (canvas_, canvas_, extinguisher), 15450, step=1.2)
