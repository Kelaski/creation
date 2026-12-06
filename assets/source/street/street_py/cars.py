# Street cars (Task 7 redo, ruling R14 detail bar): car_a (red sedan), car_b (blue wagon), car_c
# (yellow pickup) and car_wreck (the parking lot's wreck: a faded sedan on flat tires and bricks).
# The old cars were twelve-face boxes. Each car keeps the old collision's footprint: one convex
# body, the box x -0.95..0.95, y 0.25..1.25, z -2.2..2.2 with the cabin's roof on it (Q1: up to
# 1.47, where the roof is drawn) (Hull-convcolonly; street_post_import.gd puts it on
# L_WALL, mask 0, no_wallrun). Godot frame: origin at the base center, front towards -Z, +Y up.
# Flat painted colors (lib.py COLORS) merged into vertex color on one material (vcol_flat) and a
# few emissives; the pieces are joined into one mesh (one draw call per material) after the z-fight pass, saved as assets/source/street/<name>.blend
# and exported to assets/models/street/<name>.glb.
# Run: exec(open(".../cars.py").read()); build_all()   (or build("car_wreck"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os

COLORS.update({
    "car_red": (0.80, 0.14, 0.10), "car_blue": (0.17, 0.42, 0.76), "car_yellow": (0.95, 0.74, 0.14),
    "wreck_paint": (0.36, 0.58, 0.52), "glass": (0.30, 0.42, 0.48), "chrome": (0.78, 0.79, 0.80),
    "rubber": (0.10, 0.10, 0.11), "trim": (0.15, 0.16, 0.18), "seat": (0.36, 0.20, 0.14),
    "plate": (0.92, 0.90, 0.80), "dirt": (0.36, 0.29, 0.21), "tail": (0.75, 0.08, 0.08),
    "head": (0.92, 0.90, 0.78), "rust_dk": (0.40, 0.20, 0.10), "cinder": (0.58, 0.58, 0.56),
    "tag_pink": (0.95, 0.30, 0.65), "orange": (0.95, 0.50, 0.12), "blue": (0.20, 0.40, 0.78),
    "tarp_blue": (0.18, 0.36, 0.70),
})
EMIT.update({"hazard": (1.0, 0.55, 0.10)})

WX, WY, WZ, WR = 0.8, 0.34, 1.4, 0.34  # wheel center x, y, z and radius


def rr_pts(hx, hz, y, rad, segs=3):
    """A rounded-rectangle outline (x half hx, z half hz, corner radius rad) at height y."""
    pts = []
    for (sx, sz) in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        cx, cz = sx * (hx - rad), sz * (hz - rad)
        a0 = math.atan2(sz, sx) - math.pi / 4
        for k in range(segs + 1):
            a = a0 + (math.pi / 2) * k / segs
            pts.append((cx + rad * math.cos(a), y, cz + rad * math.sin(a)))
    return pts


def slab(base, x0, x1, y0, y1, z0, z1, mk):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return None
    return _hull(base, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], mk, False)  # emissives too


def pane(base, quad, inset, off, thick, mk, centre):
    """A window pane on the face through quad (4 Godot points, in order), shrunk by inset, off..off +
    thick out of it (away from centre)."""
    q = [Vector(p) for p in quad]
    m = sum(q, Vector()) / 4
    n = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
    if n.dot(m - Vector(centre)) < 0:
        n = -n
    pts = []
    for p in q:
        s = p + (m - p).normalized() * inset
        for t in (off, off + thick):
            pts.append(tuple(s + n * t))
    return _hull(base, pts, mk, False)


def wheel(x, z, flat=False, gone=False):
    sx = 1 if x > 0 else -1
    if gone:
        # Bricks under the hub instead: two cinder blocks stacked, the bare hub on top.
        for k, y in enumerate((0.0, 0.2)):
            slab("Cinder", x - 0.14 - 0.02 * k, x + 0.12, y, y + 0.19, z - 0.2 + 0.03 * k, z + 0.2, "cinder")
        tube("Hub", (x - sx * 0.06, 0.48, z), (x + sx * 0.04, 0.48, z), 0.13, "rust", 10)
        return
    # A flat tire: the hub drops 10 cm, the tire's lower half squashed onto the ground and bulging.
    r, y = WR, (WY - 0.1 if flat else WY)
    pts = []
    for e in (x - 0.11, x + 0.11):
        for k in range(16):
            t = 2 * math.pi * k / 16
            yy, zz = y + r * math.sin(t), z + r * math.cos(t)
            if flat and math.sin(t) < 0:
                yy, zz = y + y * math.sin(t), z + r * math.cos(t) * 1.12
            pts.append((e, max(yy, 0.0), zz))
    hl = _hull("Tyre", pts, "rubber", False)
    hy = y
    tube("Rim", (x + sx * 0.09, hy, z), (x + sx * 0.115, hy, z), 0.21, "chrome", 12)
    tube("Hubcap", (x + sx * 0.115, hy, z), (x + sx * 0.13, hy, z), 0.09, "trim", 10)
    for k in range(5):
        t = 2 * math.pi * k / 5
        slab("Bolt", x + sx * 0.112 - 0.012, x + sx * 0.112 + 0.012, hy + 0.15 * math.sin(t) - 0.012, hy + 0.15 * math.sin(t) + 0.012,
             z + 0.15 * math.cos(t) - 0.012, z + 0.15 * math.cos(t) + 0.012, "trim")
    return hl


def body(paint, style, rnd_seed, wreck=False):
    r = random.Random(rnd_seed)
    zf_well = (WZ - 0.44, WZ + 0.44)  # the wheel wells
    # Core: narrow between the wells, the full length (the wells cut in from the sides).
    hull("Core", rr_pts(0.64, 2.12, 0.3, 0.2) + rr_pts(0.66, 2.15, 0.84, 0.25), paint, collide=False)
    # Sides between the wheels (doors) and the nose / tail ends, full width.
    hull("Doors", rr_pts(0.9, zf_well[0], 0.3, 0.08) + rr_pts(0.9, zf_well[0], 0.84, 0.08), paint, collide=False)
    for s in (-1, 1):
        z0, z1 = s * zf_well[1], s * 2.15
        a, b = min(z0, z1), max(z0, z1)
        pts = [(x, y, z) for x in (-0.9, 0.9) for z in (a, b) for y in (0.3, 0.8 if s < 0 else 0.84)]
        pts += [(x, y, s * 2.17) for x in (-0.78, 0.78) for y in (0.34, 0.76 if s < 0 else 0.8)]
        hull("End", pts, paint, collide=False)
        # The fender over the well: a flat-topped arch, a black arch trim under its lip.
        w0, w1 = s * zf_well[0], s * zf_well[1]
        a, b = min(w0, w1), max(w0, w1)
        hull("Fender", [(x, y, z) for x in (-0.9, 0.9) for z in (a, b) for y in (0.66, 0.8 if s < 0 else 0.84)], paint, collide=False)
        for sx in (-1, 1):
            arch = [(sx * 0.905, WY + 0.4 * math.sin(t), s * WZ + 0.44 * math.cos(t)) for t in [math.pi * k / 8 for k in range(9)]]
            arch = [(p[0], min(p[1], 0.665), p[2]) for p in arch]
            for p, q in zip(arch, arch[1:]):
                tube("ArchTrim", p, q, 0.022, "trim", 5)
    # Hood and trunk lines, door seams, handles, side trim strip, sills.
    # Layers on the door sides (|x| from the body's 0.9), 1 cm apart so no two same-facing faces
    # share a plane where they cross: dirt 0.900-0.905, rust 0.910-0.915, tags 0.920-0.925,
    # seams 0.930-0.935, the side strip 0.940-0.945, handles 0.950-0.975, rust holes 0.960-0.965; the sill 0.86-0.92.
    for sx in (-1, 1):
        def side(base, d0, d1, y0, y1, z0, z1, mk):
            a, b = sx * d0, sx * d1
            slab(base, min(a, b), max(a, b), y0, y1, z0, z1, mk)
        side("Seam", 0.93, 0.935, 0.34, 0.82, -0.02, 0.0, "trim")
        side("Seam", 0.93, 0.935, 0.34, 0.82, -0.94, -0.92, "trim")
        if style != "pickup":
            side("Seam", 0.93, 0.935, 0.34, 0.82, 0.92, 0.94, "trim")
        for z in (-0.25, 0.7):
            side("Handle", 0.95, 0.975, 0.7, 0.74, z - 0.09, z + 0.09, "chrome")
        side("SideStrip", 0.94, 0.945, 0.55, 0.59, -0.92, 0.92, "chrome")
        side("Sill", 0.86, 0.92, 0.28, 0.34, -0.92, 0.92, "trim")
    slab("HoodSeam", -0.66, 0.66, 0.84, 0.846, -1.42, -1.4, "trim")
    # Cabin: the glasshouse in body color, the panes laid on its faces.
    if style == "pickup":
        z0, z1, t0, t1 = -0.9, 0.35, -0.4, 0.3
    elif style == "wagon":
        z0, z1, t0, t1 = -0.9, 2.05, -0.35, 1.95
    else:
        z0, z1, t0, t1 = -0.9, 1.3, -0.35, 0.95
    lo, hi = (0.82, 0.84), (0.7, 1.42)
    cab = [(x, 0.84, z) for x in (-lo[0], lo[0]) for z in (z0, z1)] + [(x, 1.42, z) for x in (-hi[0], hi[0]) for z in (t0, t1)]
    hull("Cabin", cab, paint, collide=False)
    hull("Roof", [(x, 1.42, z) for x in (-0.66, 0.66) for z in (t0 + 0.04, t1 - 0.04)] +
         [(x, 1.47, z) for x in (-0.6, 0.6) for z in (t0 + 0.1, t1 - 0.1)], paint, collide=False)
    ctr = (0.0, 1.1, (z0 + z1) / 2)
    ws = [(-lo[0], 0.84, z0), (lo[0], 0.84, z0), (hi[0], 1.42, t0), (-hi[0], 1.42, t0)]
    rw = [(-lo[0], 0.84, z1), (lo[0], 0.84, z1), (hi[0], 1.42, t1), (-hi[0], 1.42, t1)]
    panes = {"Windscreen": ws, "RearWindow": rw}
    for sx in (-1, 1):
        panes["Side%d" % sx] = [(sx * lo[0], 0.84, z0), (sx * lo[0], 0.84, z1), (sx * hi[0], 1.42, t1), (sx * hi[0], 1.42, t0)]
    out = {}
    for nm, q in panes.items():
        out[nm] = (q, ctr)
    # Seats seen through the glass: dark headrests just inside.
    for sx in (-0.38, 0.38):
        slab("Headrest", sx - 0.15, sx + 0.15, 1.0, 1.22, (t0 + t1) / 2 + 0.1, (t0 + t1) / 2 + 0.18, "seat")
        # On a seat back down to the cabin floor (Q1 grounding: the headrests hung in the cabin).
        slab("SeatBack", sx - 0.2, sx + 0.2, 0.84, 1.0, (t0 + t1) / 2 + 0.09, (t0 + t1) / 2 + 0.19, "seat")
    # Nose: grille, headlights, indicators, bumper, plate; tail: lights, bumper, plate, exhaust.
    slab("Grille", -0.46, 0.46, 0.46, 0.7, -2.2, -2.15, "trim")
    for k in range(5):
        slab("GrilleBar", -0.44, 0.44, 0.48 + k * 0.045, 0.495 + k * 0.045, -2.215, -2.2, "chrome")
    for sx in (-1, 1):
        tube("HeadRim", (sx * 0.64, 0.6, -2.16), (sx * 0.64, 0.6, -2.2), 0.12, "chrome", 12)
        tube("Headlight", (sx * 0.64, 0.6, -2.2), (sx * 0.64, 0.6, -2.215), 0.095, "dark" if wreck and sx > 0 else "head", 12)
        slab("Indicator", sx * 0.64 - 0.08, sx * 0.64 + 0.08, 0.42, 0.47, -2.19, -2.15, "hazard" if wreck else "orange")
        slab("Taillight", sx * 0.62 - 0.17, sx * 0.62 + 0.17, 0.56, 0.74, 2.16, 2.2, "tail")
        slab("TailIndicator", sx * 0.62 - 0.17, sx * 0.62 + 0.17, 0.5, 0.56, 2.16, 2.2, "hazard" if wreck else "orange")
        slab("MudFlap", sx * 0.8 - 0.14, sx * 0.8 + 0.14, 0.08, 0.32, WZ + 0.46, WZ + 0.47, "rubber")
        # Mirrors on little arms by the windscreen's foot.
        tube("MirrorArm", (sx * 0.8, 0.9, z0 + 0.15), (sx * 0.96, 0.95, z0 + 0.15), 0.015, "trim", 5)
        obox("Mirror", (sx * 1.0, 0.97, z0 + 0.15), (0.05, 0.06, 0.035), "trim", yaw=sx * 10)
    return out


def bumper(z, mk="chrome", droop=0.0):
    pts = [(x, y, z + dz) for x in (-0.94, 0.94) for y in (0.3, 0.46) for dz in (-0.07, 0.07)]
    if droop:
        pts = [(x, y - (droop if x > 0 else 0.0), zz) for (x, y, zz) in pts]
    return _hull("Bumper", pts, mk, False)


def plate(z, s):
    slab("Plate", -0.2, 0.2, 0.32, 0.43, z + s * 0.07, z + s * 0.08, "plate")
    for k in range(4):
        slab("PlateText", -0.15 + k * 0.08, -0.1 + k * 0.08, 0.35, 0.4, z + s * 0.08, z + s * 0.086, "trim")


def dirt(seed, n=8, wreck=False):
    r = random.Random(seed)
    for k in range(n):
        sx = r.choice((-1, 1))
        z = r.uniform(-2.0, 2.0)
        if abs(abs(z) - WZ) < 0.5:
            continue
        mk = "rust" if wreck and k % 2 else "dirt"
        d = 0.91 if mk == "rust" else 0.9  # one depth per material (overlapping pieces)
        y0 = r.uniform(0.32, 0.4)
        slab("Dirt", min(sx * d, sx * (d + 0.005)), max(sx * d, sx * (d + 0.005)), y0, y0 + r.uniform(0.08, 0.2 if not wreck else 0.35),
             z - r.uniform(0.1, 0.3), z + r.uniform(0.1, 0.3), mk)


def build(name):
    start((0.0, 0.0, 0.0))
    style = {"car_a": "sedan", "car_b": "wagon", "car_c": "pickup", "car_wreck": "sedan"}[name]
    paint = {"car_a": "car_red", "car_b": "car_blue", "car_c": "car_yellow", "car_wreck": "wreck_paint"}[name]
    wreck = name == "car_wreck"
    seed = sum(map(ord, name))
    # The proven collision box (its roof raised to the cabin's below).
    ob = box("Hull", -0.95, 0.95, 0.25, 1.25, -2.2, 2.2, "trim")
    ob.name = "Hull-convcolonly"
    ob.data.materials.clear()
    panes = body(paint, style, seed, wreck)
    # The box stops at 1.25, under the cabin's roof (1.42..1.47): you stood 22 cm deep in a roof
    # that reads as solid (Q1 solid_look). The one convex body now takes the roof's top too: the
    # box's corners plus the Roof piece's vertices (same footprint, no new bodies).
    roof = [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == "Roof"]
    pts = [(x, y, z) for x in (-0.95, 0.95) for y in (0.25, 1.25) for z in (-2.2, 2.2)]
    for o in roof:
        pts += [(w.x, w.z, -w.y) for w in (o.matrix_world @ v.co for v in o.data.vertices)]
    bpy.data.objects.remove(ob)
    ob = hull("Hull", pts, "trim", collide=False)
    ob.name = "Hull-convcolonly"
    ob.data.materials.clear()
    bumper(-2.2)
    bumper(2.2, droop=0.22 if wreck else 0.0)
    plate(-2.2, -1)
    if not wreck:
        plate(2.2, 1)
    tube("Exhaust", (-0.5, 0.26, 1.9), (-0.5, 0.26, 2.26), 0.035, "steel_dk", 8)
    tube("Antenna", (0.62, 0.84, 1.85 if style != "pickup" else 0.0), (0.66, 1.5, 1.95 if style != "pickup" else 0.1), 0.006, "trim", 4)
    # Wipers on the windscreen's foot.
    for sx in (-0.3, 0.25):
        obox("Wiper", (sx, 0.87, -0.86), (0.25, 0.01, 0.012), "trim", roll=8, pitch=-48)
    for sx in (-1, 1):
        for sz in (-1, 1):
            flat = wreck and (sx, sz) in ((1, -1), (-1, -1))
            gone = wreck and (sx, sz) == (1, 1)
            wheel(sx * WX, sz * WZ, flat=flat, gone=gone)
    if style == "wagon":
        for sx in (-0.55, 0.55):
            tube("RoofRail", (sx, 1.5, -0.1), (sx, 1.5, 1.75), 0.022, "chrome", 6)
            for z in (-0.05, 1.7):
                slab("RailFoot", sx - 0.03, sx + 0.03, 1.44, 1.5, z - 0.04, z + 0.04, "trim")
        for z in (0.35, 1.25):
            tube("RoofBar", (-0.6, 1.53, z), (0.6, 1.53, z), 0.018, "trim", 5)
        # A suitcase strapped on the rack, resting on the front bar (Q1 grounding: it spanned the
        # gap between the bars, on nothing).
        slab("Suitcase", -0.3, 0.25, 1.548, 1.768, 0.3, 0.85, "seat")
        tube("Strap", (-0.35, 1.778, 0.58), (0.3, 1.778, 0.58), 0.012, "rubber", 4)
    if style == "pickup":
        # The bed: low walls round an open box, a tailgate, a spare tire and a tarp-wrapped load.
        slab("BedFloor", -0.82, 0.82, 0.84, 0.86, 0.4, 2.12, "trim")
        for sx in (-1, 1):
            slab("BedWall", sx * 0.9 - 0.04, sx * 0.9 + 0.04, 0.84, 1.12, 0.4, 2.12, paint)
            slab("BedRail", sx * 0.9 - 0.05, sx * 0.9 + 0.05, 1.12, 1.15, 0.38, 2.14, "chrome")
        slab("BedFront", -0.86, 0.86, 0.84, 1.12, 0.38, 0.44, paint)
        slab("Tailgate", -0.86, 0.86, 0.84, 1.12, 2.08, 2.15, paint)
        tube("Spare", (0.0, 0.88, 1.6), (0.0, 1.06, 1.6), 0.32, "rubber", 12)
        obox("Load", (-0.35, 1.0, 1.0), (0.3, 0.14, 0.35), "tarp_blue" if "tarp_blue" in COLORS else "blue", yaw=8)
    if wreck:
        r = random.Random(seed)
        # The hood popped and bent up at the front, the engine bay dark under it.
        slab("EngineBay", -0.6, 0.6, 0.82, 0.835, -2.05, -1.45, "dark")
        obox("Hood", (0.0, 0.98, -1.75), (0.66, 0.02, 0.36), paint, pitch=-22, pivot=(0.0, 0.86, -1.4))
        obox("HoodRust", (0.18, 1.001, -1.8), (0.25, 0.006, 0.18), "rust", pitch=-22, pivot=(0.0, 0.862, -1.4))
        # The trunk lid sprung, rust holes in the sills and doors, a tag on the side.
        obox("TrunkLid", (0.0, 0.9, 1.85), (0.64, 0.02, 0.3), paint, pitch=10, pivot=(0.0, 0.86, 1.56))
        dirt(seed, n=14, wreck=True)
        # Rust eating through the roof and the trunk, bird mess on the roof.
        slab("RoofRust", -0.45, 0.2, 1.47, 1.476, 0.0, 0.5, "rust")
        slab("RoofRust", 0.1, 0.4, 1.47, 1.476, -0.15, 0.1, "rust_dk")
        for k in range(5):
            slab("Dropping", -0.3 + 0.13 * k - 0.03, -0.3 + 0.13 * k + 0.03, 1.47, 1.474, 0.6 - 0.1 * k, 0.65 - 0.1 * k, "dropping")
        for k in range(4):
            sx, z = r.choice((-1, 1)), r.uniform(-0.8, 0.8)
            slab("RustHole", min(sx * 0.96, sx * 0.965), max(sx * 0.96, sx * 0.965), 0.36, 0.46, z - 0.08, z + 0.1, "dark")
        for k in range(4):
            slab("Tag", -0.925, -0.92, 0.45 + k * 0.08, 0.5 + k * 0.08, -0.6 + 0.1 * k, 0.1 + 0.12 * k, "tag_pink")
        # The door on the driver's side ajar a hand's width (inside the old collision).
        obox("DoorAjar", (-0.93, 0.56, -0.47), (0.02, 0.26, 0.42), paint, yaw=-6, pivot=(-0.9, 0.56, -0.92))
        # Weeds through the floor pan and round the wheels, broken glass under the side windows.
        for k in range(6):
            tuft("Weeds", (r.uniform(-0.75, 0.75), 0.0, r.uniform(-2.0, 2.0)), r.uniform(0.2, 0.45), seed + k)
        for k in range(14):
            # 1.7..2.1 cm up: clear of the lot's asphalt top (1.1 cm) by more than the zf plane.
            obox("Glass", (r.choice((-1, 1)) * r.uniform(0.4, 0.88), 0.019, r.uniform(-1.0, 1.0)), (0.03, 0.002, 0.02), "glass",
                 yaw=r.uniform(0, 180))
        # Panes: the windscreen crazed (kept, with cracks), the side windows smashed out (teeth).
        for nm, (q, ctr) in panes.items():
            if nm.startswith("Side"):
                pane(nm, q, 0.07, 0.006, 0.01, "dark", ctr)  # smashed out: the dark cab behind the teeth
                for k in range(3):
                    p0 = Vector(q[0]).lerp(Vector(q[1]), 0.15 + 0.3 * k)
                    p1 = p0 + (Vector(q[3]) - Vector(q[0])) * r.uniform(0.15, 0.3)
                    obox("Shard", tuple(p0.lerp(p1, 0.5)), (0.006, (p1 - p0).length / 2, 0.05), "glass")
                continue
            pane(nm, q, 0.07, 0.006, 0.01, "glass", ctr)
            if nm == "Windscreen":
                m = sum((Vector(p) for p in q), Vector()) / 4 + Vector((0.2, -0.05, 0.0))
                for k in range(7):
                    t = 2 * math.pi * k / 7
                    d = Vector((math.cos(t) * 0.25, math.sin(t) * 0.15, -math.sin(t) * 0.15 * 0.55))
                    tube("Crack", tuple(m + Vector((0, 0.01, -0.015))), tuple(m + d + Vector((0, 0.01, -0.015))), 0.005, "white", 3)
    else:
        dirt(seed, n=6)
        for nm, (q, ctr) in panes.items():
            pane(nm, q, 0.07, 0.006, 0.01, "glass", ctr)
    return finish_car(name)


# The buildings' flat-color merge (detail.py, copied: cars.py runs on lib.py alone). Fix round 1:
# a car drew 12 to 19 materials; now vcol_flat (swapped at import by street_post_import.gd for
# res://assets/materials/buildings/vcol_flat.tres) plus its emissives.
def flatten_colors(o):
    """The flat painted colours (bk_* materials, emissives aside) become vertex colours on one
    material, vcol_flat (swapped at import for res://assets/materials/buildings/vcol_flat.tres):
    one draw call for all of them instead of one each. Returns how many materials it merged."""
    me = o.data
    flat = {}
    for i, m in enumerate(me.materials):
        if m is not None and m.name.startswith("bk_") and m.name[3:] not in EMIT:
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            flat[i] = tuple(bsdf.inputs["Base Color"].default_value)
    if not flat:
        return 0
    vm = bpy.data.materials.get("vcol_flat") or bpy.data.materials.new("vcol_flat")
    vm.use_nodes = True
    nt = vm.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = next((n for n in nt.nodes if n.type == "VERTEX_COLOR"), None) or nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    col = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = col
    me.materials.append(vm)
    vi = len(me.materials) - 1
    white = (1.0, 1.0, 1.0, 1.0)
    for p in me.polygons:
        c = flat.get(p.material_index, white)
        for li in p.loop_indices:
            col.data[li].color = c
        if p.material_index in flat:
            p.material_index = vi
    # Drop the emptied slots (remap the faces onto the kept ones).
    used = sorted(set(p.material_index for p in me.polygons))
    keep = [me.materials[i] for i in used]
    remap = {old: new for new, old in enumerate(used)}
    idx = [remap[p.material_index] for p in me.polygons]
    me.materials.clear()
    for m in keep:
        me.materials.append(m)
    for p, i in zip(me.polygons, idx):
        p.material_index = i
    return len(flat)


def finish_car(name):
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    for o in vis:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
    zf_delete_ground_faces(vis)
    pushed = zf_resolve(vis, passes=20, split_materials=True, joined=True)
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    smooth_pieces(vis)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=vis[0],
                                   selected_editable_objects=vis, selected_objects=vis):
        bpy.ops.object.join()
    o = vis[0]
    o.name = o.data.name = "SM_" + name
    flatten_colors(o)
    col = bpy.data.objects["Hull-convcolonly"]
    col.display_type = "WIRE"
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    blend = ROOT + "assets/source/street/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/street/%s.glb" % name, export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")
    print("%s: %d tris, %d materials, %d z-fight pushes" % (name, tris, len(o.data.materials), pushed))
    return tris


def build_all():
    return {n: build(n) for n in ("car_a", "car_b", "car_c", "car_wreck")}
