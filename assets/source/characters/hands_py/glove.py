"""Your first-person hands: the slim scrapyard work glove (docs/decisions/2026-12-15-animation-redo.md).

  blender -b --factory-startup --python-exit-code 1 --python glove.py -- <checkout root> [out.glb] [out.blend]

Writes assets/models/hands/glove.glb: Glove_R and Glove_L, each one mesh with two surfaces (Skin: your
color times the painted shade; Leather: painted) and two blend shapes: "fist" closes the grip from a
gun's handle to a thin knob, "open" lets go. Each thing held for long has a shape of its own too (HOLDS),
the palm, fingers and thumb laid round its real outline, a finger on the trigger. It is shaped open, where no finger touches the thumb, and closed from there. Axes as in the game: the origin is the middle of what the
hand holds, +y the thumb's side along it, the palm toward +x +z (the right hand; -x +z the left), the
wrist toward +z, down and out. ViewHands turns it.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index("--") + 1:]
ROOT = args[0].replace("\\", "/").rstrip("/") + "/"
OUT = args[1] if len(args) > 1 else ROOT + "assets/models/hands/glove.glb"
exec(open(ROOT + "assets/source/buildings/blockout_py/lib.py", encoding="utf-8").read())
bpy.ops.wm.read_factory_settings(use_empty=True)

SCALE = 0.74           # the sketch's units to meters
GRIP, FIST = 0.021, 0.007   # radius held, sketch units: a gun's handle, a knob
FINGERS = (0.0215, 0.0, -0.0215)
WR = Vector((0.026, -0.030, 0.056))    # the wrist
PALM = Vector((0.018, -0.004, 0.026))
AXIS = (WR - PALM).normalized()        # down the sleeve
MOUTH = WR + AXIS * 0.026              # the glove's open end

# ---- the hand's lines, for a held radius: what the shapes are swept along and posed by

def pol(deg, r, y):
    a = math.radians(deg)
    return Vector((r * math.sin(a), y, r * math.cos(a)))

def arc(a0, a1, r0, r1, y0, y1, n=14):
    return [pol(a0 + (a1 - a0) * i / n, r0 + (r1 - r0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]

def finger(R, y, let_go):
    pts = arc(95, 272, R + 0.0122, R + 0.0085, y, y * 0.95)
    if not let_go:
        return pts
    out = [pts[0]]     # the same finger, each joint bent less
    head = 0.0
    for a, b in zip(pts, pts[1:]):
        d = b - a
        out.append(out[-1] + Matrix.Rotation(-head, 3, "Y") @ d)
        head += math.radians(177 / 14) * 0.5
    for i, p in enumerate(out):     # fanned, so no finger is ever one skin with the next past its knuckle
        p.y += y * 0.42 * min(1.0, i / 9)
    return out

def thumb(R, let_go):
    k = (R + 0.0125) / 0.0335
    up = 0.004 if R < 0.015 else 0.0
    out = [Vector((0.012 * k, 0.008, 0.030 * k)), Vector((-0.010 * k, 0.021 + up, 0.028 * k)),
           Vector((-0.025 * k, 0.027 + up, 0.010 * k)), Vector((-0.027 * k, 0.028 + up, -0.010 * k))]
    if let_go:
        out[2] += Vector((-0.004, 0.006, 0.004)); out[3] += Vector((-0.010, 0.013, 0.004))
    return out

def finer(line, n=4):    # the same line in smaller steps, so it can follow a curve
    out = [tuple(x + (y - x) * i / n for x, y in zip(a, b)) for a, b in zip(line, line[1:]) for i in range(n)] + [tuple(line[-1])]
    return [Vector(p) for p in out] if isinstance(line[0], Vector) else out

def lines(R, let_go=False):
    """Every line of the hand, same count and order for every pose."""
    out = [finger(R, y, let_go) for y in FINGERS]
    out += [arc(20, 100, R + 0.0125, R + 0.0125, y * 0.85, y, 8) for y in (-0.023, -0.0077, 0.0077, 0.023)]
    out += [finer(thumb(R, let_go)), [PALM, WR, MOUTH]]
    return out

# ---- holds made for one thing: the same hand laid round its outline. Positions are the gun's (as
# modeled); `at`, `thumb` and `palm` are the hold's in WeaponModel and ViewHands.GRIPS, `view` is
# WeaponModel.VIEW_SCALE. hand_hold_check fails when they stop agreeing.

def oval(w, back, front, turn=2.6, n=72):     # a rounded box, (across, along) points
    out = []
    for i in range(n):
        a = math.tau * i / n; c, d = math.cos(a), math.sin(a)
        k = (abs(c) ** turn + abs(d) ** turn) ** (-1 / turn)
        out.append((w * c * k, (back if d > 0 else front) * d * k))
    return out

def handle(top, bottom, y, w, front, back):   # a gun's grip: where its axis is at height `y`, its outline there
    top, bottom = Vector(top), Vector(bottom); ax = (bottom - top).normalized(); fw = Vector((0, ax.z, -ax.y))
    at = top + ax * ((y - top.y) / ax.y)
    return {"at": at, "thumb": -ax, "outline": [at + Vector((a, 0, 0)) + fw * b for a, b in oval(w, back, front, 3.0)]}

def circle(x, y, r, z, n=48):
    return [Vector((x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z)) for i in range(n)]

def frame3(y, x):
    y = y.normalized(); x = (x - y * x.dot(y)).normalized(); z = x.cross(y)
    return Matrix((x, y, z)).transposed()

PISTOL, CRADLE = Vector((0.5, 0.0, 0.85)), Vector((-0.35, -0.95, 0.0))
AHEAD = Vector((0, 0, -1))
HOLDS = {
    "grip_ar": dict(handle((0, -0.032, 0.056), (0, -0.1400, 0.0905), -0.0765, 0.0188, 0.0215, 0.0212), side=1, view=0.70, palm=PISTOL, trigger=(0, -0.0500, -0.0095)),
    "grip_shotgun": dict(handle((0, -0.028, 0.094), (0, -0.1308, 0.1265), -0.0935, 0.0218, 0.0230, 0.0240), side=1, view=0.90, palm=PISTOL, trigger=(0, -0.0640, 0.0470)),
    "grip_sniper": dict(handle((0, -0.028, 0.083), (0, -0.1165, 0.112), -0.0870, 0.0204, 0.0220, 0.0222), side=1, view=0.90, palm=PISTOL, trigger=(0, -0.0560, 0.0310)),
    "grip_gl": dict(handle((0, -0.030, 0.098), (0, -0.134, 0.130), -0.0950, 0.0214, 0.0230, 0.0225), side=1, view=0.75, palm=PISTOL, trigger=(0, -0.0620, 0.0540)),
    "fore_ar": dict(side=-1, view=0.70, palm=CRADLE, thumb=AHEAD, at=Vector((0, 0.0, -0.285)), knuckle=80,
                    outline=circle(-0.007, -0.006, 0.0245, -0.285) + circle(0.007, -0.006, 0.0245, -0.285) + circle(0, 0.030, 0.017, -0.285)),
    "fore_shotgun": dict(side=-1, view=0.90, palm=CRADLE, thumb=AHEAD, at=Vector((0, -0.030, -0.300)), knuckle=62,
                         outline=[Vector((a, -0.0300 + b, -0.300)) for a, b in oval(0.0318, 0.0262, 0.0272)]),
    "fore_sniper": dict(side=-1, view=0.90, palm=CRADLE, thumb=AHEAD, at=Vector((0, 0.0, -0.330)), knuckle=76,
                        outline=circle(0, 0.012, 0.0325, -0.33) + circle(-0.023, -0.037, 0.0092, -0.33) + circle(0.023, -0.037, 0.0092, -0.33)),
    # the same place with the gun flat on its left side: the palm under what is then its underside
    "under_sniper": dict(side=-1, view=0.90, palm=Vector((-0.87, 0.51, 0.0)), thumb=AHEAD, at=Vector((0, 0.0, -0.330)), knuckle=76,
                         outline=circle(0, 0.012, 0.0325, -0.33) + circle(-0.023, -0.037, 0.0092, -0.33) + circle(0.023, -0.037, 0.0092, -0.33)),
    "fore_gl": dict(side=-1, view=0.75, palm=Vector((-0.7, 0, 0.7)), thumb=Vector((0, 1, 0)), at=Vector((0, -0.098, -0.282)),
                    outline=[Vector((a, -0.098, -0.282 + b)) for a, b in oval(0.0175, 0.0205, 0.0215)]),
    # the rifle's magazine, round its lower half; it hangs at -0.04, -0.075 and leans forward as it goes down
    "mag_ar": dict(side=-1, view=0.70, palm=Vector((-0.64, -0.38, 0.67)), thumb=Vector((0, 0.870, 0.492)), at=Vector((0, -0.1504, -0.1152)),
                   outline=[Vector((a, -0.1504 - 0.492 * b, -0.1152 + 0.870 * b)) for a, b in oval(0.0195, 0.0335, 0.0340, 4.0)]),
    "rack": dict(side=1, view=0.70, palm=Vector((0, 0.2, 1)), thumb=Vector((-1, 0, 0)), at=Vector((0, 0, 0)), outline=[Vector((0, a, b)) for a, b in oval(0.0072, 0.0072, 0.0072, 2)]),
    # the sniper's bolt knob in the palm, thumb's side to the gun
    "knob": dict(side=1, view=0.90, palm=Vector((0.48, -0.63, 1.17)), thumb=Vector((-0.88, -0.46, 0.11)), at=Vector((0, 0, 0)), ball=0.004,
                 outline=[frame3(Vector((-0.88, -0.46, 0.11)), Vector((0.48, -0.63, 1.17))) @ Vector((p.x, 0, p.y)) for p in circle(0, 0, 0.0108, 0)]),
    # the same knob with the gun flat on its side: a fist over the top like a gear shift, the handle coming out below it
    "knob_over": dict(side=1, view=0.90, palm=Vector((0.24, -1.15, 0.79)), thumb=Vector((0.98, 0.21, 0)), at=Vector((0, 0, 0)), ball=0.004, thumb_up=0.35,
                      outline=[frame3(Vector((0.98, 0.21, 0)), Vector((0.24, -1.15, 0.79))) @ Vector((p.x, 0, p.y)) for p in circle(0, 0, 0.0108, 0)]),
    # the launcher's can from behind: its base in the palm, fingers over the top
    "can": dict(side=-1, view=0.75, palm=Vector((-0.3, -0.45, 1.0)), thumb=Vector((1.0, -0.1, 0)), at=Vector((0, -0.011, 0.034)), outline=[Vector((0, a, -0.0031 + b)) for a, b in oval(0.0172, 0.0416, 0.0416, 6.0)]),
    # a rifle round from above, palm down: the fingers over it, the thumb under it; then the fingertips alone, pressing it down into the port
    "cartridge": dict(side=1, palm=Vector((0.761, -0.982, 0.676)), thumb=Vector((0.121, 0.624, 0.772)), at=Vector((0, 0, 0)), reach="pick"),
    "cartridge_push": dict(side=1, palm=Vector((0.761, -0.982, 0.676)), thumb=Vector((0.121, 0.624, 0.772)), at=Vector((0, 0, 0)), reach="press"),
    # a shotgun shell between the fingertips and the thumb, its nose out ahead; then the thumb alone behind it, the
    # fingers lying along the gun's belly. The hand is flat here, so its lines are written out (reach).
    "shell": dict(side=-1, palm=Vector((0, -1, 1)), thumb=Vector((-1, 0, 0)), at=Vector((0, 0, 0.0123)), reach="pinch"),
    "shell_push": dict(side=-1, palm=Vector((0, -1, 1)), thumb=Vector((-1, 0, 0)), at=Vector((0, 0, 0.037)), reach="push"),
    "bat_r": dict(side=1, view=0.80, palm=Vector((0.8, -0.6, 0)), thumb=AHEAD, at=Vector((0, 0, 0)), outline=circle(0, 0, 0.0232, 0)),
    "bat_l": dict(side=-1, view=0.80, palm=Vector((-0.8, -0.6, 0)), thumb=AHEAD, at=Vector((0, 0, 0)), outline=circle(0, 0, 0.0232, 0)),
}

def to_hand(h, p):      # a gun's point as the right glove sees it, in the sketch's units
    turn = frame3(h["thumb"], h["palm"]) @ frame3(Vector((0, 1, 0)), Vector((h["side"], 0, 1))).transposed()
    q = turn.transposed() @ (Vector(p) - h["at"]) * h["view"] / SCALE
    return Vector((q.x * h["side"], q.y, q.z))

def bent(start, turns, y1, n=14):
    """A finger from its knuckle, reaching ahead (-z): its three joints' `turns` (degrees in all) toward the palm, its tip at height `y1`."""
    out = [Vector(start)]
    for i in range(n):
        f = (i + 0.5) / n * 3 - 0.5; k = max(0, min(1, int(f))); w = max(0.0, min(1.0, f - k))
        a = math.radians(turns[k] + (turns[k + 1] - turns[k]) * w)
        out.append(out[-1] + Vector((-math.sin(a), (y1 - start[1]) / n, -math.cos(a))) * (0.0950 / n))
        out[-1].y = start[1] + (y1 - start[1]) * (i + 1) / n
    return out

REACH = {    # knuckles (x, z), each finger's joints and tip height, the thumb's joints: the hand's own axes
    "pinch": dict(knuckle=(0.0370, 0.0520), fingers=[((-4, 13, 25), 0.0105), ((-4, 13, 25), -0.0105), ((-2, 22, 38), -0.0280)],
                  thumb=[(0.034, 0.007, 0.080), (0.022, 0.021, 0.060), (0.004, 0.0265, 0.040), (-0.0095, 0.0200, 0.017)]),
    "pick": dict(knuckle=(0.0210, 0.0450), fingers=[((0, 50, 122), 0.0150), ((0, 43, 102), -0.0060), ((0, 38, 88), -0.0250)],
                 thumb=[(0.019, 0.007, 0.073), (0.008, 0.021, 0.052), (-0.010, 0.019, 0.028), (-0.0170, 0.006, 0.004)]),
    "press": dict(knuckle=(0.0740, 0.0560), fingers=[((15, 50, 78), 0.0130), ((15, 50, 78), -0.0070), ((17, 54, 84), -0.0260)],
                  thumb=[(0.072, 0.007, 0.084), (0.070, 0.022, 0.064), (0.064, 0.030, 0.046), (0.054, 0.032, 0.028)]),
    "push": dict(knuckle=(0.0360, 0.0450), fingers=[((-6, 3, 12), 0.0180), ((-6, 3, 12), -0.0020), ((-5, 5, 13), -0.0215)],
                 thumb=[(0.034, 0.006, 0.074), (0.033, 0.014, 0.051), (0.014, 0.008, 0.0300), (0.000, 0.000, 0.0094)]),
}

def flat(h):
    """lines() for an outstretched hand: the back of it straight behind the knuckles, the wrist nearly straight."""
    r = REACH[h["reach"]]; x, z = r["knuckle"]
    out = [bent((x, y, z), turns, y1) for y, (turns, y1) in zip(FINGERS, r["fingers"])]
    out += [[Vector((x, -0.003 + (y + 0.003) * (0.15 + 0.85 * math.sin(math.pi / 2 * i / 8)), z + 0.0430 * (1 - i / 8) - 0.003)) for i in range(9)] for y in (-0.023, -0.0077, 0.0077, 0.023)]
    out.append(finer([Vector(p) for p in r["thumb"]]))
    palm = Vector((x - 0.003, 0.002, z + 0.035)); back = Vector((0.12, -0.22, 0.95)).normalized()
    out.append([palm, palm + back * (WR - PALM).length, palm + back * ((WR - PALM).length + 0.026)])
    return out

def held(h):
    if "reach" in h:
        return flat(h)
    return wrapped(h)

def wrapped(h):
    """lines() for one of HOLDS: every length along the skin stays what it is on a round handle."""
    rim = [to_hand(h, p) for p in h["outline"]]
    thetas = [math.radians(t * 0.5) for t in range(-720, 1441)]
    walk, s = [], 0.0
    for t in thetas:
        n = Vector((math.sin(t), 0, math.cos(t)))
        v = max(rim, key=lambda p: p.dot(n)); p = Vector((v.x, 0, v.z)) + n * 0.0115
        if walk: s += (p - walk[-1][1]).length
        walk.append((s, p, n, t))
    K = math.radians(h.get("knuckle", 95)); s0 = min(walk, key=lambda w: abs(w[3] - K))[0]

    def at(d, c, y):      # `d` along the outline from the knuckles, `c` off it
        i = next(i for i, w in enumerate(walk) if w[0] >= s0 + d)
        a, b = walk[i - 1], walk[i]; f = (s0 + d - a[0]) / max(1e-9, b[0] - a[0])
        n = (a[2] + (b[2] - a[2]) * f).normalized()
        p = a[1] + (b[1] - a[1]) * f + n * (c - 0.0115)
        return Vector((p.x, y, p.z)), a[3] + (b[3] - a[3]) * f
    out = [[at(0.0950 * i / 14, 0.0110 - 0.0022 * min(1, i / 8), y * (1 - 0.05 * i / 14))[0] for i in range(15)] for y in FINGERS]
    if "ball" in h:       # nothing beside it for the outer fingers: they curl in past it
        for k in (0, 2):
            for i in range(15):
                w = min(1.0, i / 7); c = at(0.0950 * i / 14 * (1 + 0.25 * w), 0.0, 0.0)[0]
                n = Vector((c.x, 0, c.z)).normalized()
                out[k][i] = out[k][i].lerp(n * (h["ball"] + 0.0095) + Vector((0, out[k][i].y * 0.92, 0)), w)
    if "trigger" in h:
        tip = to_hand(h, h["trigger"]); a = out[0][0]; reach = tip.z - 0.0085
        c = [a, Vector((a.x + 0.001, a.y + (tip.y - a.y) * 0.35, a.z + (reach - a.z) * 0.62)), Vector((a.x * 0.95, tip.y, reach - 0.004)), Vector((-0.006, tip.y, reach))]
        path = [c[0] * (1 - t) ** 3 + c[1] * 3 * t * (1 - t) ** 2 + c[2] * 3 * t * t * (1 - t) + c[3] * t ** 3 for t in [i / 140 for i in range(141)]]
        cum = [0.0]
        for p, q in zip(path, path[1:]): cum.append(cum[-1] + (q - p).length)
        print("  trigger finger %.0f%% of its length, %.1f mm up" % (100 * cum[-1] / 0.0950, (tip.y - a.y) * SCALE * 1000))
        out[0] = [path[min(range(141), key=lambda j: abs(cum[j] - cum[-1] * i / 14))] for i in range(15)]
    out += [[at(-0.0438 + 0.0467 * i / 8, 0.0110, y * (0.85 + 0.15 * i / 8))[0] for i in range(9)] for y in (-0.023, -0.0077, 0.0077, 0.023)]
    up = h.get("thumb_up", 1.0)   # how high over the first finger the thumb lies
    out.append([at(d, c, y * up)[0] for d, c, y in finer([(-0.0427, 0.0113, 0.008), (-0.0648, 0.0105, 0.021), (-0.0882, 0.0100, 0.027), (-0.1083, 0.0094, 0.028)])])
    base, t = at(-0.0351, 0.0110, 0.0); was = pol(35, GRIP + 0.0125, 0.0)
    out.append([base + Matrix.Rotation(t - math.radians(35), 3, "Y") @ (p - was) for p in (PALM, WR, MOUTH)])
    return out

# ---- swept shapes, blended into one skin

_b = bmesh.new(); bmesh.ops.create_icosphere(_b, subdivisions=3, radius=1.0)
BALL = [v.co.copy() for v in _b.verts]; BALL_F = [[v.index for v in f.verts] for f in _b.faces]; _b.free()

def ball(acc, c, r, sc=(1, 1, 1), turn=None):
    k = len(acc[0])
    for p in BALL:
        q = Vector((p.x * r * sc[0], p.y * r * sc[1], p.z * r * sc[2]))
        acc[0].append((turn @ q if turn else q) + c)
    acc[1].extend([i + k for i in f] for f in BALL_F)

def sweep(acc, pts, radii, step=0.0015):
    for (a, ra), (b, rb) in zip(zip(pts, radii), list(zip(pts, radii))[1:]):
        n = max(1, math.ceil((b - a).length / step))
        for i in range(n + 1):
            ball(acc, a.lerp(b, i / n), ra + (rb - ra) * i / n)

def ease(r0, r1, n):
    return [r0 + (r1 - r0) * i / (n - 1) for i in range(n)]

def solid(name, fill, voxel, smooth, tris, cuts=()):
    acc = ([], []); fill(acc)
    me = bpy.data.meshes.new(name); me.from_pydata(acc[0], [], acc[1])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    m = ob.modifiers.new("smooth", "SMOOTH"); m.factor = 0.5; m.iterations = smooth
    for cut in cuts:
        m = ob.modifiers.new("hollow", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    m = ob.modifiers.new("fewer", "DECIMATE")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    m.ratio = 1.0
    bpy.context.view_layer.update()
    full = sum(len(p.vertices) - 2 for p in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)
    m.ratio = min(1.0, tris / full)
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return out

def skin(acc):
    L = lines(GRIP, True)
    for f in L[:3]:
        r = ease(0.0106, 0.0094, len(f))
        for i in (5, 9): r[i] += 0.0006        # the joints, a little fuller
        sweep(acc, f, r)
    for k in range(7):
        y = -0.023 + 0.0077 * k
        sweep(acc, arc(20, 100, GRIP + 0.0125, GRIP + 0.0125, y * 0.85, y, 8), ease(0.0125, 0.0115, 9))
    sweep(acc, L[7], [r for r, in finer([(0.0135,), (0.0110,), (0.0098,), (0.0090,)])])
    sweep(acc, [PALM, WR, MOUTH - AXIS * 0.004], [0.0185, 0.0150, 0.0150])

def cuff(acc):      # two rolls of worn leather, the last one round the rim of the sleeve
    u = AXIS.cross(Vector((0, 1, 0))).normalized(); v = AXIS.cross(u)
    for d, r, w in ((-0.0095, 0.0158, 0.0033), (-0.0025, 0.0150, 0.0040)):
        ring = [MOUTH + AXIS * d + (u * math.cos(t) + v * math.sin(t)) * r for t in [math.tau * i / 48 for i in range(49)]]
        sweep(acc, ring, [w] * 49)

def on_skin(c, out):    # where a line from far out along `out` back to `c` meets the glove
    out = out.normalized()
    hit = SKIN.ray_cast(c + out * 0.06, -out, 0.07)[0]
    return hit if hit is not None else c + out * 0.0125

def across(deg, phi):   # the back of the hand, `deg` round the grip, `phi` from its middle over either edge
    c = pol(deg, GRIP + 0.0125, 0.0); radial = pol(deg, 1.0, 0.0)
    a = math.radians(phi); y = max(-0.023, min(0.023, 0.030 * math.sin(a) / max(0.35, math.cos(a)) if abs(phi) < 60 else math.copysign(0.023, phi)))
    return on_skin(c + Vector((0, y, 0)), radial * math.cos(a if abs(phi) > 45 else 0.0) + Vector((0, math.sin(a) if abs(phi) > 45 else 0.0, 0)))

def strap(acc):     # across the back of the hand and over both edges
    for deg in [49 + 1.5 * i for i in range(15)]:
        sweep(acc, [across(deg, phi) for phi in range(-105, 106, 5)], [0.0019] * 43)

def pads(acc):      # one on each knuckle
    for y in FINGERS:
        for i in range(9):
            for j in range(9):
                u, v = i / 4 - 1, j / 4 - 1
                if u ** 4 + v ** 4 > 1.15:
                    continue
                deg = 110 + 10 * u; yy = y + 0.0062 * v
                ball(acc, on_skin(pol(deg, GRIP + 0.006, yy), pol(deg, 1.0, 0.0)), 0.0030 - 0.0008 * max(abs(u), abs(v)) ** 2)

def stitches(acc):  # thread along both edges of the strap
    for deg in (50.5, 68.5):
        for phi in range(-40, 41, 10):
            q = across(deg, phi)
            ball(acc, q + pol(deg, 0.0017, 0.0), 0.0009, (1.0, 2.0, 1.0))

# ---- poses: each point follows the nearest lines

def pose_map(points, frm, to, soft=0.0022):     # `soft`: how widely one line's pull fades into the next
    segs = []
    for la, lb in zip(frm, to):
        for i in range(len(la) - 1):
            a0, a1, b0, b1 = la[i], la[i + 1], lb[i], lb[i + 1]
            segs.append((a0, a1, b0, b1, (a1 - a0).rotation_difference(b1 - b0).to_matrix()))
    out = []
    for p in points:
        total, acc = 0.0, Vector()
        near = []
        for a0, a1, b0, b1, rot in segs:
            d = a1 - a0
            t = max(0.0, min(1.0, (p - a0).dot(d) / d.length_squared))
            c = a0 + d * t
            near.append(((p - c).length, b0 + (b1 - b0) * t + rot @ (p - c)))
        least = min(n[0] for n in near)
        for dist, q in near:
            w = math.exp(-((dist - least) / soft) ** 2)
            total += w; acc += q * w
        out.append(acc / total)
    return out

def even_out(points, posed, rounds=24):
    """The heel of an outstretched hand, where thumb, palm and wrist pull apart: its skin is relaxed until the creases are gone."""
    skin_n = len(skin_me.vertices); near = [set() for _ in range(skin_n)]
    for p in skin_me.polygons:
        for a, b in p.edge_keys: near[a].add(b); near[b].add(a)
    band = KDTree(len(PARTS[2][1].vertices))     # the strap stays on the hand: the skin under it stays too
    for i, v in enumerate(PARTS[2][1].vertices): band.insert(v.co, i)
    band.balance()
    heel = [PALM, Vector((0.012, 0.012, 0.030)), PALM.lerp(WR, 0.6)]
    move = {}
    for i in range(skin_n):
        p = points[i]; w = min(1.0, (0.032 - min((p - c).length for c in heel)) / 0.012, (band.find(p)[2] - 0.001) / 0.005)
        if w > 0.0: move[i] = w * 0.6
    for n in range(rounds * 2):     # every second step pushes back out, so the wrist keeps most of its thickness
        was = {i: posed[i].copy() for i in move}
        for i, w in move.items():
            mid = sum((was.get(j, posed[j]) for j in near[i]), Vector()) / len(near[i])
            posed[i] = was[i] + (mid - was[i]) * (w if n % 2 == 0 else w * -0.35)
    return posed

# ---- paint

def mix(a, b, t):
    t = max(0.0, min(1.0, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))

LEATHER, LEATHER_DK, SCUFF, TAN, THREAD = (0.13, 0.075, 0.042), (0.055, 0.032, 0.02), (0.30, 0.20, 0.125), (0.36, 0.20, 0.095), (0.62, 0.52, 0.36)

def n3(p, f): return noise.noise(p * f)      # -1..1

def paint(kind, p, nrm, occ):
    if kind == "skin":
        depth = (p - MOUTH).dot(AXIS)
        off = ((p - MOUTH) - AXIS * depth).length
        if depth > -0.024 and off < 0.0122 and (nrm.dot(p - MOUTH - AXIS * depth) < 0 or nrm.dot(AXIS) > 0.8 and depth < -0.006):
            v = 0.10 + 0.25 * max(0.0, 1.0 + depth / 0.020)     # inside the sleeve
            return (v, v, v)
        v = 1.0 - 0.42 * occ
        tip = max(0.0, 1.0 - min((p - f[-1]).length for f in lines(GRIP, True)[:3]) / 0.018)
        dirt = tip * 0.5 + max(0.0, n3(p, 95) - 0.18) * 0.9     # grime on the fingertips and in patches
        v *= 1.0 - 0.40 * min(1.0, dirt)
        g = min(1.0, dirt) * 0.10
        return (v + g * 0.5, v + g * 0.35, v * (1.0 - g))
    if kind == "thread":
        return mix(THREAD, LEATHER, 0.35 + 0.5 * n3(p, 300))
    base = TAN if kind == "pad" else LEATHER
    c = mix(base, LEATHER_DK, occ * 0.9 + 0.25 * max(0.0, n3(p, 70)))
    worn = n3(p, 160) * 0.7 + n3(p, 420) * 0.4 + (0.20 if kind == "pad" else 0.02)
    return mix(c, SCUFF if kind != "pad" else (0.50, 0.34, 0.20), (worn - 0.22) * 4.0) if worn > 0.22 else c

# ---- build

def drill(r0, r1, d0, d1):     # a cylinder down the sleeve, from d0 to d1 past its mouth
    me = bpy.data.meshes.new("cut"); cb = bmesh.new()
    bmesh.ops.create_cone(cb, cap_ends=True, segments=48, radius1=r0, radius2=r1, depth=d1 - d0)
    q = Vector((0, 0, 1)).rotation_difference(AXIS).to_matrix().to_4x4()
    bmesh.ops.transform(cb, matrix=Matrix.Translation(MOUTH + AXIS * (d0 + d1) / 2) @ q, verts=cb.verts)
    cb.to_mesh(me); cb.free()
    ob = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(ob)
    return ob

cutters = [drill(0.0112, 0.0122, -0.018, 0.012), drill(0.030, 0.030, -0.0020, 0.030)]
skin_me = solid("skin", skin, 0.0011, 9, 7000, cutters)
for c in cutters: bpy.data.objects.remove(c)
SKIN = BVHTree.FromPolygons([v.co.copy() for v in skin_me.vertices], [tuple(p.vertices) for p in skin_me.polygons])
PARTS = [("skin", skin_me, 0), ("cuff", solid("cuff", cuff, 0.0008, 5, 2400), 1), ("strap", solid("strap", strap, 0.0007, 5, 2000), 1),
         ("pad", solid("pads", pads, 0.0007, 5, 1500), 1), ("thread", solid("thread", stitches, 0.0004, 2, 900), 1)]

trees = {}
for kind, me, _ in PARTS:
    trees[kind] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

def occlusion(p, n):     # how closed in a spot is: short rays round its normal
    u = n.orthogonal().normalized(); w = n.cross(u); hit = 0.0
    for k in range(10):
        a = math.tau * k / 10; d = (n + (u * math.cos(a) + w * math.sin(a)) * 1.1).normalized()
        best = min((t.ray_cast(p + n * 0.0007, d, 0.016)[3] or 0.016) for t in trees.values())
        hit += 1.0 - best / 0.016
    return hit / 10

def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    c = m.node_tree.nodes.new("ShaderNodeVertexColor"); c.layer_name = "Col"
    m.node_tree.links.new(c.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    return m
MATS = [material("Skin"), material("Leather")]

pts, faces, mats, cols = [], [], [], []
for kind, me, mat in PARTS:
    k = len(pts)
    for v in me.vertices:
        pts.append(v.co.copy()); cols.append(paint(kind, v.co, v.normal, occlusion(v.co, v.normal)))
    for p in me.polygons:
        faces.append([i + k for i in p.vertices]); mats.append(mat)
made = lines(GRIP, True)
shapes = {"fist": pose_map(pts, made, lines(FIST)), "open": pts}
for hold in HOLDS:
    print(hold, "at", [round(x, 4) for x in HOLDS[hold]["at"]], "thumb", [round(x, 3) for x in HOLDS[hold]["thumb"]])
    shapes[hold] = pose_map(pts, made, held(HOLDS[hold]), 0.0055 if "reach" in HOLDS[hold] else 0.0022)
    if "reach" in HOLDS[hold]: shapes[hold] = even_out(pts, shapes[hold])
grip = pose_map(pts, made, lines(GRIP))

to_b = lambda p, side: Vector((p.x * side, -p.z, p.y)) * SCALE      # the game's axes -> Blender's
for name, side in (("Glove_R", 1), ("Glove_L", -1)):
    me = bpy.data.meshes.new(name)
    # (x, -z, y) is a pure turn, so the faces keep their way round; the mirrored hand flips them.
    me.from_pydata([to_b(p, side) for p in grip], [], [f if side > 0 else f[::-1] for f in faces])
    for m in MATS: me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols): ca.data[i].color = (*c, 1.0)
    me.color_attributes.active_color = ca
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.shape_key_add(name="Basis")
    for s, where in shapes.items():
        if s in HOLDS and HOLDS[s]["side"] != side:
            continue
        key = ob.shape_key_add(name=s)
        for i, p in enumerate(where): key.data[i].co = to_b(p, side)
    print(name, len(me.polygons), [round(x, 3) for x in ob.dimensions])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_apply=False, export_morph=True,
                          export_morph_normal=True, export_image_format="NONE", export_vertex_color="ACTIVE")
check_glb(OUT, names=["Glove_R", "Glove_L"])
if len(args) > 2:
    bpy.ops.wm.save_as_mainfile(filepath=args[2])
