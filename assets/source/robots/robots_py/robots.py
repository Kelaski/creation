# Scrapyard robot models (docs/decisions/2026-12-07-scrapyard-mode.md): the standard robot, the
# runner and the heavy, each saved as assets/source/robots/<id>.blend and exported to
# assets/models/robots/<id>.glb. Cartoony scrap-built machines in the guns' look: chunky convex
# pieces with a soft bevel, flat painted colors, each kind with its own accent (standard orange,
# runner lime, heavy red) and glowing eyes.
# Frame: Godot coordinates (x right, y up), feet on y = 0, facing -Z (RobotView turns the model).
# Heights match the kinds' hit capsules (modes/scrapyard/*.tres): standard 1.6 m, runner 1.3 m,
# heavy 1.9 m.
# Objects in each .glb, each with its origin at its own pivot so RobotView can swing it in code:
#   "Body" (pelvis, torso and everything that doesn't move), "Head" (at the neck),
#   "ArmL" / "ArmR" (at the shoulders), "LegL" / "LegR" (at the hips). Left is -X.
# Run headless (no window needed):
#   blender -b --factory-startup --python-exit-code 1 -P assets/source/robots/robots_py/robots.py
# from the project folder (CREATION_ROOT overrides it), or exec it and call build("heavy").
import os

CR = os.path.abspath(os.environ.get("CREATION_ROOT", os.getcwd())).replace("\\", "/") + "/"
_src = open(CR + "assets/source/weapons/weapons_py/weapons.py").read()
_src = _src.replace('"~/Documents/creation/assets/source/buildings/blockout_py/lib.py"',
                    repr(CR + "assets/source/buildings/blockout_py/lib.py"))
_src = _src.replace("__import__(\"os\").path.expanduser(" + repr(CR + "assets/source/buildings/blockout_py/lib.py") + ")",
                    repr(CR + "assets/source/buildings/blockout_py/lib.py"))
exec(_src.replace('if __name__ == "__main__":\n    build_all()', ""))  # the gun helpers, without the guns
ROOT = CR
OUT = ROOT + "assets/models/robots/"
ROBOTS = ["standard", "runner", "heavy"]
SMALL = 0.03  # m: thinner pieces get no bevel
BEVEL = 0.012  # robots are prop-sized: the prop bevel (style kit), not the gun's

COLORS.update({
    "rb_orange": (0.86, 0.45, 0.10), "rb_orange_dk": (0.55, 0.25, 0.06), "rb_lime": (0.55, 0.78, 0.12),
    "rb_lime_dk": (0.30, 0.45, 0.06), "rb_red": (0.72, 0.12, 0.09), "rb_red_dk": (0.42, 0.07, 0.05),
    "rb_steel": (0.55, 0.57, 0.60), "rb_iron": (0.24, 0.25, 0.27), "rb_black": (0.07, 0.07, 0.08),
    "rb_rust": (0.45, 0.20, 0.08), "rb_hose": (0.12, 0.12, 0.13), "rb_hazard": (0.92, 0.72, 0.08),
})
EMIT.update({"rb_eye_orange": (1.0, 0.42, 0.08), "rb_eye_green": (0.55, 1.0, 0.25),
             "rb_eye_red": (1.0, 0.18, 0.12), "rb_furnace": (1.0, 0.50, 0.10)})
EMIT_STRENGTH.update({"rb_eye_orange": 4.0, "rb_eye_green": 4.0, "rb_eye_red": 4.0, "rb_furnace": 3.0})


def side_parts(side):
    return ("ArmL", "LegL") if side < 0 else ("ArmR", "LegR")


def hose(a, b, r, m, p, n=5):
    """A ribbed hydraulic hose from a to b (rings along it)."""
    tb(a, b, r, m, sides=8, p=p)
    a, b = Vector(a), Vector(b)
    for i in range(1, n):
        c = a.lerp(b, i / n)
        d = (b - a).normalized() * 0.008
        tb(tuple(c - d), tuple(c + d), r * 1.35, "rb_iron", sides=8, p=p)


def rivets(cx, cy, z, xs, r=0.012, m="rb_steel", p="Body"):
    for x in xs:
        bl((cx + x, cy, z), r, m, rings=3, sides=6, p=p)


def hull_p(pts, m, p):
    return part(p, hull("P", pts, m, collide=False))


def claw(base, side, acc, p, length=0.12, spread=0.045):
    """Three hooked fingers hanging below `base` (a hand's wrist point)."""
    x0, y0, z0 = base
    bx((x0, y0 - 0.02, z0), (0.05, 0.03, 0.05), "rb_iron", p=p)  # palm block
    for k, (dx, dz) in enumerate(((-spread, -0.01), (spread, -0.01), (0.0, 0.035))):
        top = (x0 + dx, y0 - 0.04, z0 + dz - 0.02)
        mid = (x0 + dx * 1.25, y0 - 0.04 - length * 0.6, z0 + dz - 0.05)
        tip = (x0 + dx * 1.1, y0 - 0.04 - length, z0 + dz - 0.02)
        tb(top, mid, 0.016, "rb_iron", sides=8, p=p)
        hull_p([mid, (mid[0] + 0.012, mid[1], mid[2]), (mid[0] - 0.012, mid[1], mid[2]), (mid[0], mid[1], mid[2] - 0.012), tip], acc if k == 2 else "rb_steel", p)


# ------------------------------------------------------------------ standard: the scrap drum-bot

def standard():
    acc, acc_dk, eye = "rb_orange", "rb_orange_dk", "rb_eye_orange"
    hip_y, sh_y, neck_y = 0.62, 1.15, 1.22
    for side in (-1, 1):
        arm, leg = side_parts(side)
        hx, sx = 0.16 * side, 0.37 * side
        # Leg: hip ball, a piston thigh, knee, a painted shin guard and a big boot.
        bl((hx, hip_y, 0.0), 0.075, "rb_iron", p=leg)
        tb((hx, hip_y, 0.0), (hx, 0.36, 0.01), 0.05, "rb_steel", sides=10, p=leg)
        tb((hx + 0.03 * side, 0.58, 0.04), (hx + 0.03 * side, 0.38, 0.05), 0.018, "rb_iron", sides=8, p=leg)  # piston rod
        bl((hx, 0.34, 0.0), 0.068, "rb_iron", p=leg)
        bx((hx, 0.22, -0.01), (0.075, 0.12, 0.08), acc, p=leg)
        bx((hx, 0.22, -0.095), (0.06, 0.09, 0.01), acc_dk, p=leg)  # shin plate
        rivets(hx, 0.29, -0.1, (-0.04, 0.04), p=leg)
        bx((hx, 0.075, -0.04), (0.11, 0.06, 0.17), "rb_iron", p=leg)  # boot (its bottom inside the sole)
        bx((hx, 0.07, -0.19), (0.1, 0.05, 0.04), acc, p=leg)  # toe cap
        bx((hx, 0.015, -0.04), (0.115, 0.015, 0.175), "rb_black", p=leg)  # sole
        # Arm: shoulder ball, upper arm, elbow, a painted forearm can and a claw.
        bl((sx, sh_y, 0.0), 0.095, "rb_steel", p=arm)
        tb((sx, sh_y, 0.0), (sx + 0.02 * side, 0.88, 0.0), 0.045, "rb_iron", sides=10, p=arm)
        bl((sx + 0.02 * side, 0.87, 0.0), 0.06, "rb_iron", p=arm)
        tb((sx + 0.02 * side, 0.86, 0.0), (sx + 0.02 * side, 0.62, -0.02), 0.075, acc, sides=12, p=arm)
        tb((sx + 0.02 * side, 0.82, 0.0), (sx + 0.02 * side, 0.80, -0.003), 0.08, "rb_iron", sides=12, p=arm)  # band
        tb((sx + 0.02 * side, 0.66, -0.02), (sx + 0.02 * side, 0.64, -0.022), 0.08, "rb_iron", sides=12, p=arm)
        hose((sx + 0.07 * side, 1.08, 0.05), (sx + 0.09 * side, 0.7, 0.03), 0.014, "rb_hose", arm)
        claw((sx + 0.02 * side, 0.6, -0.02), side, acc, arm)
    # Body: pelvis, a waist piston, the oil-drum torso with hoops, a chest grille, a shoulder yoke
    # and an exhaust stack on its back.
    bx((0.0, 0.66, 0.0), (0.22, 0.06, 0.14), "rb_iron")
    tb((0.0, 0.7, 0.0), (0.0, 0.8, 0.0), 0.11, "rb_steel", sides=12)
    for y in (0.725, 0.75, 0.775):  # grip rings on the waist piston
        tb((0.0, y - 0.004, 0.0), (0.0, y + 0.004, 0.0), 0.116, "rb_iron", sides=12)
    tb((0.0, 0.79, 0.0), (0.0, 1.17, 0.0), 0.29, acc, sides=16)
    for y in (0.83, 0.98, 1.13):
        tb((0.0, y - 0.012, 0.0), (0.0, y + 0.012, 0.0), 0.302, acc_dk, sides=16)
    bx((0.12, 0.92, -0.265), (0.06, 0.04, 0.03), "rb_rust", yaw=12)  # a rust patch
    bx((0.0, 1.03, -0.27), (0.15, 0.08, 0.03), "rb_iron")  # chest grille plate
    ribs((0.0, 1.03, -0.3), (0.12, 0.006, 0.006), 5, 0.025, "rb_black", axis="y")
    bx((-0.12, 0.9, -0.262), (0.05, 0.02, 0.012), "rb_hazard", roll=20)  # half sunk in the drum
    bx((0.0, 1.18, 0.0), (0.33, 0.05, 0.14), "rb_iron")  # shoulder yoke
    tb((0.12, 1.0, 0.27), (0.12, 1.42, 0.3), 0.04, "rb_steel", sides=10)  # exhaust stack
    tb((0.12, 1.42, 0.3), (0.12, 1.47, 0.3), 0.055, "rb_black", sides=10)
    # Head: a chunky TV-box head on a neck, one big glowing eye in a socket, an antenna.
    tb((0.0, 1.17, 0.0), (0.0, 1.27, 0.0), 0.05, "rb_steel", sides=10, p="Head")
    bx((0.0, 1.38, 0.0), (0.17, 0.12, 0.15), acc, p="Head")
    bx((0.0, 1.37, -0.15), (0.13, 0.085, 0.015), "rb_black", p="Head")  # screen face
    tb((0.0, 1.38, -0.15), (0.0, 1.38, -0.175), 0.058, "rb_steel", sides=12, p="Head")  # eye socket
    tb((0.0, 1.38, -0.17), (0.0, 1.38, -0.185), 0.042, eye, sides=12, p="Head")
    for s in (-1, 1):
        tb((0.17 * s, 1.38, 0.0), (0.2 * s, 1.38, 0.0), 0.04, "rb_iron", sides=10, p="Head")  # ear bolts
    bx((0.0, 1.505, 0.0), (0.1, 0.008, 0.1), acc_dk, p="Head")  # lid
    tb((0.08, 1.5, 0.06), (0.1, 1.6, 0.07), 0.008, "rb_steel", sides=6, p="Head")
    bl((0.1, 1.6, 0.07), 0.018, eye, rings=3, sides=8, p="Head")
    return {"Head": (0.0, neck_y, 0.0), "ArmL": (-0.37, sh_y, 0.0), "ArmR": (0.37, sh_y, 0.0),
            "LegL": (-0.16, hip_y, 0.0), "LegR": (0.16, hip_y, 0.0)}


# ------------------------------------------------------------------ runner: a hunched sprinter

def runner():
    acc, acc_dk, eye = "rb_lime", "rb_lime_dk", "rb_eye_green"
    hip_y, sh_y, neck_y = 0.6, 0.98, 1.02
    for side in (-1, 1):
        arm, leg = side_parts(side)
        hx, sx = 0.12 * side, 0.25 * side
        # Leg: bent backward like a bird's: thigh forward-down, a spring shin back-down, a blade foot.
        bl((hx, hip_y, 0.0), 0.06, "rb_iron", p=leg)
        tb((hx, hip_y, 0.0), (hx, 0.38, -0.12), 0.04, acc, sides=10, p=leg)
        bl((hx, 0.38, -0.12), 0.05, "rb_iron", p=leg)
        tb((hx, 0.38, -0.12), (hx, 0.12, 0.06), 0.03, "rb_steel", sides=8, p=leg)
        for i in range(5):  # the spring around the shin
            t = (i + 0.5) / 5
            c = Vector((hx, 0.38, -0.12)).lerp(Vector((hx, 0.12, 0.06)), t)
            tb(tuple(c + Vector((0, 0.01, 0))), tuple(c - Vector((0, 0.01, 0))), 0.048, "rb_iron", sides=8, p=leg)
        bl((hx, 0.12, 0.06), 0.04, "rb_iron", p=leg)
        hull_p([(hx - 0.05, 0.006, 0.08), (hx + 0.05, 0.006, 0.08), (hx - 0.04, 0.05, 0.06), (hx + 0.04, 0.05, 0.06),
                (hx - 0.03, 0.006, -0.16), (hx + 0.03, 0.006, -0.16), (hx, 0.03, -0.14)], "rb_iron", leg)  # blade foot (on the sole)
        bx((hx, 0.01, -0.04), (0.05, 0.01, 0.12), "rb_black", p=leg)
        # Arm: long and thin, swept back, with three blade fingers.
        bl((sx, sh_y, 0.0), 0.06, "rb_steel", p=arm)
        tb((sx, sh_y, 0.0), (sx + 0.03 * side, 0.74, 0.02), 0.032, "rb_iron", sides=8, p=arm)
        bl((sx + 0.03 * side, 0.73, 0.02), 0.042, "rb_iron", p=arm)
        tb((sx + 0.03 * side, 0.73, 0.02), (sx + 0.03 * side, 0.5, -0.04), 0.045, acc, sides=10, p=arm)
        hose((sx + 0.06 * side, 0.95, 0.03), (sx + 0.06 * side, 0.6, -0.02), 0.01, "rb_hose", arm, n=4)
        claw((sx + 0.03 * side, 0.48, -0.04), side, "rb_steel", arm, length=0.16, spread=0.035)
    # Body: a small tilted chassis with a lime shell, a battery pack on its back and a tail fin.
    bx((0.0, 0.64, 0.02), (0.15, 0.05, 0.1), "rb_iron")
    bx((0.0, 0.82, -0.02), (0.17, 0.15, 0.13), acc, pitch=-18)
    bx((0.0, 0.84, -0.14), (0.12, 0.1, 0.02), acc_dk, pitch=-18)
    for i in range(4):  # vent slats, tilted with the shell
        bx((0.0, 0.8 + 0.028 * i, -0.15 - 0.009 * i), (0.09, 0.006, 0.012), "rb_black", pitch=-18)
    bx((0.0, 0.86, 0.14), (0.11, 0.1, 0.05), "rb_iron", pitch=-18)  # battery pack
    bx((0.0, 0.88, 0.185), (0.08, 0.03, 0.012), "rb_hazard", pitch=-18)
    bx((0.0, 0.97, 0.0), (0.23, 0.035, 0.08), "rb_iron")  # shoulder bar
    hull_p([(0.0, 0.7, 0.12), (0.0, 0.74, 0.12), (0.0, 0.62, 0.34), (0.012, 0.66, 0.2), (-0.012, 0.66, 0.2)], acc, "Body")
    # Head: a low wedge with two glowing eyes and a jaw, thrust forward.
    tb((0.0, 0.96, -0.04), (0.0, 1.05, -0.1), 0.035, "rb_steel", sides=8, p="Head")
    hull_p([(-0.12, 1.02, -0.06), (0.12, 1.02, -0.06), (-0.12, 1.13, -0.04), (0.12, 1.13, -0.04),
            (-0.08, 1.02, -0.25), (0.08, 1.02, -0.25), (-0.07, 1.1, -0.22), (0.07, 1.1, -0.22)], acc, "Head")
    bx((0.0, 1.0, -0.15), (0.08, 0.025, 0.09), "rb_iron", p="Head")  # jaw
    for s in (-1, 1):
        tb((0.055 * s, 1.08, -0.215), (0.055 * s, 1.08, -0.235), 0.022, eye, sides=10, p="Head")
        tb((0.055 * s, 1.08, -0.2), (0.055 * s, 1.08, -0.22), 0.03, "rb_black", sides=10, p="Head")
    tb((0.0, 1.13, -0.05), (0.0, 1.2, 0.03), 0.006, "rb_steel", sides=6, p="Head")
    bl((0.0, 1.2, 0.03), 0.014, eye, rings=3, sides=8, p="Head")
    return {"Head": (0.0, neck_y, -0.06), "ArmL": (-0.25, sh_y, 0.0), "ArmR": (0.25, sh_y, 0.0),
            "LegL": (-0.12, hip_y, 0.0), "LegR": (0.12, hip_y, 0.0)}


# ------------------------------------------------------------------ heavy: the furnace brute

def heavy():
    acc, acc_dk, eye = "rb_red", "rb_red_dk", "rb_eye_red"
    hip_y, sh_y, neck_y = 0.66, 1.46, 1.5
    for side in (-1, 1):
        arm, leg = side_parts(side)
        hx, sx = 0.22 * side, 0.6 * side
        # Leg: thick and short, a plated thigh, a knee cap and a wide stomping foot.
        bl((hx, hip_y, 0.0), 0.11, "rb_iron", p=leg)
        tb((hx, hip_y, 0.0), (hx, 0.38, 0.0), 0.1, "rb_steel", sides=12, p=leg)
        bx((hx, 0.52, -0.09), (0.09, 0.1, 0.03), acc, p=leg)
        bl((hx, 0.36, -0.04), 0.09, acc_dk, p=leg)  # knee cap
        tb((hx, 0.36, 0.0), (hx, 0.12, 0.0), 0.11, "rb_iron", sides=12, p=leg)
        bx((hx, 0.085, -0.05), (0.16, 0.07, 0.22), "rb_iron", p=leg)  # boot (its bottom inside the sole)
        bx((hx, 0.09, -0.26), (0.15, 0.06, 0.04), acc, p=leg)
        bx((hx, 0.015, -0.05), (0.165, 0.015, 0.225), "rb_black", p=leg)
        rivets(hx, 0.14, -0.27, (-0.1, 0.0, 0.1), r=0.014, p=leg)
        # Arm: a striped pauldron, a thick upper arm and a huge wrecking fist with knuckle studs.
        bl((sx, sh_y, 0.0), 0.14, "rb_steel", p=arm)
        hull_p([(sx - 0.17, sh_y + 0.12, -0.17), (sx + 0.17, sh_y + 0.12, -0.17), (sx - 0.17, sh_y + 0.12, 0.17),
                (sx + 0.17, sh_y + 0.12, 0.17), (sx - 0.2, sh_y - 0.05, -0.2), (sx + 0.2, sh_y - 0.05, -0.2),
                (sx - 0.2, sh_y - 0.05, 0.2), (sx + 0.2, sh_y - 0.05, 0.2)], acc, arm)  # pauldron
        for i in range(3):
            bx((sx, sh_y + 0.12, -0.1 + 0.1 * i), (0.15, 0.008, 0.025), "rb_hazard", p=arm)
        tb((sx, sh_y, 0.0), (sx + 0.02 * side, 1.05, 0.0), 0.08, "rb_iron", sides=12, p=arm)
        bl((sx + 0.02 * side, 1.04, 0.0), 0.095, "rb_iron", p=arm)
        tb((sx + 0.02 * side, 1.03, 0.0), (sx + 0.02 * side, 0.78, -0.02), 0.115, acc, sides=12, p=arm)
        hose((sx + 0.12 * side, 1.38, 0.08), (sx + 0.13 * side, 0.85, 0.06), 0.02, "rb_hose", arm)
        bl((sx + 0.02 * side, 0.66, -0.02), 0.17, "rb_iron", rings=6, sides=14, p=arm)  # fist
        for k in range(3):
            bl((sx + 0.02 * side + (k - 1) * 0.08, 0.66, -0.18), 0.035, "rb_steel", rings=3, sides=8, p=arm)
    # Body: a broad boxy chest with a glowing furnace grate, a belly plate, smoke stacks on the back.
    bx((0.0, 0.72, 0.0), (0.3, 0.08, 0.18), "rb_iron")
    bx((0.0, 0.84, -0.035), (0.26, 0.1, 0.2), acc_dk)
    bx((0.0, 1.18, 0.0), (0.44, 0.28, 0.3), acc)
    bx((0.0, 1.14, -0.3), (0.2, 0.13, 0.02), "rb_iron")  # furnace door frame
    bx((0.0, 1.14, -0.322), (0.16, 0.1, 0.004), "rb_furnace")  # the glow, proud of the frame, behind the bars
    for i in range(5):
        bx((-0.12 + 0.06 * i, 1.14, -0.334), (0.008, 0.115, 0.008), "rb_black")  # grate bars, ends in the frame
    rivets(0.0, 1.38, -0.31, (-0.36, -0.24, 0.24, 0.36), r=0.016)
    rivets(0.0, 0.95, -0.31, (-0.36, -0.24, 0.24, 0.36), r=0.016)
    bx((0.25, 1.02, -0.3), (0.07, 0.05, 0.01), "rb_rust", roll=-15)
    for s in (-1, 1):
        tb((0.18 * s, 1.3, 0.3), (0.2 * s, 1.78, 0.36), 0.065, "rb_steel", sides=12)  # stacks
        tb((0.2 * s, 1.78, 0.36), (0.2 * s, 1.84, 0.36), 0.085, "rb_black", sides=12)
    # Head: small and sunk between the shoulders, a visor slit with two eyes.
    bx((0.0, 1.58, -0.06), (0.15, 0.1, 0.14), "rb_iron", p="Head")
    bx((0.0, 1.6, -0.2), (0.13, 0.035, 0.012), "rb_black", p="Head")
    for s in (-1, 1):
        bx((0.06 * s, 1.6, -0.215), (0.035, 0.018, 0.006), eye, p="Head")
    bx((0.0, 1.69, -0.06), (0.12, 0.012, 0.12), acc, p="Head")
    tb((-0.1, 1.68, 0.0), (-0.12, 1.82, 0.02), 0.01, "rb_steel", sides=6, p="Head")
    bl((-0.12, 1.83, 0.02), 0.02, eye, rings=3, sides=8, p="Head")
    return {"Head": (0.0, neck_y, -0.06), "ArmL": (-0.6, sh_y, 0.0), "ArmR": (0.6, sh_y, 0.0),
            "LegL": (-0.22, hip_y, 0.0), "LegR": (0.22, hip_y, 0.0)}


def _join(name, objs, pivot):
    """weapons.py's join (bevel each piece, join into one mesh with its origin at `pivot`), except
    pieces thinner than SMALL get no bevel: a bevel that small only leaves degenerate faces."""
    for o in objs:
        if min(o.dimensions) >= SMALL:
            m = o.modifiers.new("Bevel", "BEVEL")
            m.width = min(BEVEL, 0.25 * min(o.dimensions))
            m.segments = 1
            m.limit_method = "ANGLE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    mats = []
    bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        smooth_round(me, WEAPON_ROUND_DEG)
        src = o.data.materials
        for poly in me.polygons:
            mt = src[poly.material_index] if len(src) else None
            if mt not in mats:
                mats.append(mt)
            poly.material_index = mats.index(mt)
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    org = g2b(pivot) if pivot is not None else Vector((0.0, 0.0, 0.0))
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=-org)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mt in mats:
        out.materials.append(mt)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(name, out)
    ob.location = org
    S["coll"].objects.link(ob)
    return ob


def build(rid):
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    pivots = globals()[rid]()
    tris = 0
    for name, objs in S["parts"].items():
        ob = _join(name, objs, pivots.get(name))
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ROOT + "assets/source/robots/", exist_ok=True)
    blend = ROOT + "assets/source/robots/%s.blend" % rid
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    bpy.ops.export_scene.gltf(filepath=OUT + rid + ".glb", export_format="GLB", use_selection=False,
                              export_yup=True, export_apply=True, export_image_format="NONE")
    check_glb(OUT + rid + ".glb")
    dims = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            dims[o.name] = [round(v, 3) for v in o.dimensions]
    print("ROBOT %s: %d tris, parts %s" % (rid, tris, sorted(S["parts"].keys())))
    return tris


def build_all():
    return {r: build(r) for r in ROBOTS}


if __name__ == "__main__":
    print("ROBOTS", build_all())
