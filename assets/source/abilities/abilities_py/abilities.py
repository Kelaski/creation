# Ability models (docs/decisions/2026-12-04-ability-models.md): the grapple hook, the UAV drone, the
# Magnet's horseshoe magnet and the Rocket Jump pack, each saved as assets/source/abilities/<id>.blend
# and exported to assets/models/abilities/<id>.glb. The Bubble is a shader sphere made in Godot.
# Same frame, helpers and look as the guns (weapons_py/weapons.py): Godot coordinates (x right, y up),
# flat painted colors, convex pieces with a small bevel, each model with its accent color (grapple
# teal, UAV purple, magnet red, rocket pack yellow).
#   hook:        origin at the rope eye, the claws pointing along -Z.
#   uav:         origin at the drone's middle; parts "Rotor0".."Rotor3" (origin at each hub, spun in
#                code about y) and the "Light" empty where its blinking light sits.
#   magnet:      origin in the grip at the bend, the poles pointing along -Z.
#   rocket_pack: origin where it sits on the back (the back is +Z, it faces away from the player along
#                +Z); nozzles point down, with "Nozzle0" / "Nozzle1" empties at their mouths for the flames.
# Run: exec(open(".../abilities.py").read()); build_all()   (or build("uav"))
import os
_src = open(os.path.expanduser("~/Documents/creation/assets/source/weapons/weapons_py/weapons.py")).read()
exec(_src.replace('if __name__ == "__main__":\n    build_all()', ""))  # the gun helpers, without building the guns

OUT = ROOT + "assets/models/abilities/"
ABILITIES = ["hook", "uav", "magnet", "rocket_pack"]

COLORS.update({
    "acc_grapple": (0.10, 0.68, 0.66), "acc_uav": (0.52, 0.30, 0.85), "acc_magnet": (0.86, 0.13, 0.12),
    "acc_rocket": (1.00, 0.78, 0.12), "steel": (0.72, 0.73, 0.75), "rope": (0.78, 0.68, 0.48),
    "rubber": (0.09, 0.09, 0.10), "flame": (1.0, 0.55, 0.12),
})
EMIT.update({"uav_eye": (0.95, 0.35, 1.0), "uav_led": (1.0, 0.2, 0.25), "nozzle_glow": (1.0, 0.55, 0.15)})


def spike(a, b, r, m, sides=8, p="Body"):
    """A cone from radius r at a to a point at b, along any direction."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    pts = [tuple(b)]
    for i in range(sides):
        q = 2 * math.pi * i / sides
        pts.append(tuple(a + (u * math.cos(q) + v * math.sin(q)) * r))
    return part(p, hull("P", pts, m, collide=False))


def hook():
    acc = "acc_grapple"
    # Rope eye and shank: a ring the rope ties to, then a chunky collar and the shank forward.
    for i in range(12):                                                        # rope eye: a loop standing up behind
        q0, q1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12            # the collar, its hole across x
        pts = []
        for q in (q0, q1):
            for r in (0.011, 0.023):
                for x in (-0.006, 0.006):
                    pts.append((x, r * math.sin(q), 0.002 + r * math.cos(q)))
        part("Body", hull("P", pts, "steel", collide=False))
    tb((0.0, 0.0, -0.018), (0.0, 0.0, -0.04), 0.022, acc, sides=12)            # collar
    knurl((0.0, 0.0, -0.02), (0.0, 0.0, -0.038), 0.0235, 3, "gun_dk")
    tb((0.0, 0.0, -0.04), (0.0, 0.0, -0.1), 0.014, "steel", sides=10)          # shank
    tape_band(-0.06, -0.075, 0.015, 0.015)                                     # taped grip on the shank
    # Hub and three claws at 120 degrees, each a root, a curved-back arm and a sharp tip.
    tb((0.0, 0.0, -0.1), (0.0, 0.0, -0.125), 0.024, acc, sides=12)             # hub
    bl((0.0, 0.0, -0.13), 0.02, "gun_dk", rings=4, sides=12)                   # nose
    for k in range(3):
        t = 2 * math.pi * k / 3 + math.pi / 2
        c, s = math.cos(t), math.sin(t)
        a = (0.016 * c, 0.016 * s, -0.112)
        b = (0.05 * c, 0.05 * s, -0.13)                                        # out and forward
        d = (0.078 * c, 0.078 * s, -0.1)                                       # curling back
        f = (0.08 * c, 0.08 * s, -0.07)
        e = (0.066 * c, 0.066 * s, -0.045)                                     # tip, pointing back at the rope
        tb(a, b, 0.012, "steel", sides=10)
        tb(b, d, 0.011, "steel", sides=10)
        tb(d, f, 0.0105, "steel", sides=10)
        spike(f, e, 0.0105, "gun_lt", sides=10)
        bl(b, 0.015, acc, rings=4, sides=10)                                   # knuckles
        bl(d, 0.0125, "steel", rings=4, sides=10)
    return {}


def uav():
    acc = "acc_uav"
    # Body: a squat rounded pod with a dome on top, a lens eye at the front and a skid under it.
    bx((0.0, 0.0, 0.0), (0.07, 0.035, 0.09), acc)
    bx((0.0, -0.034, 0.0), (0.06, 0.006, 0.08), "gun_dk")                      # belly plate
    bl((0.0, 0.03, 0.005), 0.055, "gun_lt", rings=6, sides=14)                 # dome
    tb((0.0, 0.074, 0.005), (0.0, 0.08, 0.005), 0.02, acc, sides=12)           # dome cap
    tb((0.0, 0.0, -0.088), (0.0, 0.0, -0.1), 0.03, "gun_dk", sides=14)         # lens housing
    tb((0.0, 0.0, -0.1), (0.0, 0.0, -0.104), 0.022, "uav_eye", sides=14)       # glowing eye
    tb((0.0, 0.0, -0.103), (0.0, 0.0, -0.106), 0.008, "black", sides=10)       # pupil
    for side in (-1, 1):
        bx((side * 0.071, 0.0, 0.03), (0.002, 0.018, 0.035), "sticker" if side > 0 else "sticker_pink")
        screw((side * 0.071, 0.02, -0.06), "x")
        screw((side * 0.071, -0.02, -0.06), "x")
        # Skids: two legs and a runner per side.
        for z in (-0.05, 0.05):
            tb((side * 0.05, -0.035, z), (side * 0.07, -0.08, z), 0.0055, "gun", sides=8)
        tb((side * 0.07, -0.08, -0.08), (side * 0.07, -0.08, 0.08), 0.007, "rubber", sides=8)
    # Antenna with its light at the back.
    tb((0.0, 0.035, 0.08), (0.0, 0.11, 0.1), 0.004, "gun_dk", sides=6)
    bl((0.0, 0.115, 0.101), 0.009, "uav_led", rings=4, sides=8)
    empty("Light", (0.0, 0.115, 0.101))
    # Four arms out to the rotor pods, a motor can on each, and the props as their own parts.
    hubs = []
    for k, (sx, sz) in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1))):
        hub = (sx * 0.15, 0.02, sz * 0.13)
        hubs.append(hub)
        a = (sx * 0.05, 0.0, sz * 0.05)
        bx(((a[0] + hub[0]) * 0.5, 0.005, (a[2] + hub[2]) * 0.5), (0.012, 0.009, 0.1), "gun",
           yaw=math.degrees(math.atan2(sx * 0.1, sz * 0.08)))
        tb((hub[0], -0.02, hub[2]), (hub[0], 0.03, hub[2]), 0.022, "gun_dk", sides=12)   # motor can
        tb((hub[0], 0.03, hub[2]), (hub[0], 0.036, hub[2]), 0.016, acc, sides=12)        # can top
        # Prop guard: a thin hoop round each rotor.
        g = []
        for i in range(24):
            q0, q1 = 2 * math.pi * (i - 0.08) / 24, 2 * math.pi * (i + 1.08) / 24  # overlapping: one smooth hoop
            pts = []
            for q in (q0, q1):
                for r in (0.075, 0.083):
                    for y in (0.034, 0.05):
                        pts.append((hub[0] + r * math.cos(q), y, hub[2] + r * math.sin(q)))
            seg = part("Body", hull("P", pts, acc if i % 6 == 0 else "gun_lt", collide=False))
            seg["bevel"] = 0.0008
        # Two struts from the can to its guard.
        for q in (math.radians(45 if sx * sz > 0 else 135), math.radians(225 if sx * sz > 0 else 315)):
            tb((hub[0] + 0.02 * math.cos(q), 0.0, hub[2] + 0.02 * math.sin(q)),
               (hub[0] + 0.077 * math.cos(q), 0.04, hub[2] + 0.077 * math.sin(q)), 0.004, "gun", sides=6)
        # The rotor: a hub nut and two blades, spinning about y (origin at its hub).
        rp = "Rotor%d" % k
        tb((hub[0], 0.036, hub[2]), (hub[0], 0.046, hub[2]), 0.008, "gun_lt", sides=8, p=rp)
        for b in (0.0, 180.0):
            bx((hub[0] + 0.035 * math.cos(math.radians(b)), 0.043, hub[2] + 0.035 * math.sin(math.radians(b))),
               (0.032, 0.0018, 0.009), "gun_dk", yaw=-b, roll=8.0 if b == 0.0 else -8.0, p=rp)
    return {"Rotor%d" % k: (hubs[k][0], 0.04, hubs[k][2]) for k in range(4)}


def magnet():
    acc = "acc_magnet"
    # A classic horseshoe: the red U bent round behind the grip, steel pole shoes at both ends, a
    # rubber grip wrap at the bend and a white band with a lightning sticker.
    r_mid, half = 0.05, 0.022                                                  # bend radius, bar half-thickness
    steps = 14
    for i in range(steps):                                                     # the bend, behind the origin (+Z)
        q0 = math.pi * (i - 0.06) / steps                                     # overlapping: one smooth bend
        q1 = math.pi * (i + 1.06) / steps
        pts = []
        for q in (q0, q1):
            for r in (r_mid - half, r_mid + half):
                for y in (-0.02, 0.02):
                    pts.append((r * math.cos(q), y, 0.02 + r * math.sin(q)))
        part("Body", hull("P", pts, acc, collide=False))["bevel"] = 0.0008
    for side in (-1, 1):
        x = side * r_mid
        bx((x, 0.0, -0.05), (half, 0.02, 0.07), acc)                           # the arms, forward
        bx((x, 0.0, -0.135), (half + 0.002, 0.0215, 0.016), "steel")           # pole shoe
        bx((x, 0.0, -0.152), (half - 0.004, 0.017, 0.002), "gun_lt")           # its worn face
        bx((x, 0.0, -0.085), (half + 0.0015, 0.0205, 0.008), "stripe")         # white band
    for i in range(steps):                                                     # rubber wrap on the bend
        q0 = math.pi * (0.25 + 0.5 * (i - 0.06) / steps)
        q1 = math.pi * (0.25 + 0.5 * (i + 1.06) / steps)
        pts = []
        for q in (q0, q1):
            for r in (r_mid - half - 0.003, r_mid + half + 0.003):
                for y in (-0.023, 0.023):
                    pts.append((r * math.cos(q), y, 0.02 + r * math.sin(q)))
        part("Body", hull("P", pts, "rubber", collide=False))["bevel"] = 0.0008
    bx((r_mid + half + 0.001, 0.0, -0.04), (0.0012, 0.012, 0.02), "sticker")   # lightning-bolt sticker
    bx((r_mid + half + 0.0018, 0.0, -0.04), (0.0006, 0.009, 0.003), "hazard", pitch=35)
    bx((-r_mid - half - 0.001, 0.0, -0.03), (0.0012, 0.01, 0.014), "sticker_pink")
    # "N" and "S" ticks: a raised dot on one pole, a bar on the other.
    bl((r_mid, 0.022, -0.135), 0.005, "stripe", rings=3, sides=8)
    bx((-r_mid, 0.022, -0.135), (0.008, 0.002, 0.002), "stripe")
    return {}


def rocket_pack():
    acc = "acc_rocket"
    # A back plate with straps, two stubby rockets side by side (fins, hazard bands, nozzles down), a
    # fuel can between them with a dial, and a big red "GO" button on top.
    bx((0.0, 0.0, 0.0), (0.13, 0.17, 0.018), "gun")                            # back plate
    for side in (-1, 1):
        bx((side * 0.09, 0.08, -0.02), (0.02, 0.012, 0.008), "rubber")        # shoulder strap stubs
        bx((side * 0.09, -0.12, -0.02), (0.02, 0.012, 0.008), "rubber")
        x = side * 0.075
        tb((x, -0.12, 0.07), (x, 0.13, 0.07), 0.05, acc, sides=14)             # rocket body
        bl((x, 0.13, 0.07), 0.05, "gun_lt", rings=5, sides=14)                 # nose
        for y in (-0.03, 0.06):
            tb((x, y + 0.012, 0.07), (x, y - 0.012, 0.07), 0.052, "hazard" if y > 0 else "gun_dk", sides=14)
        for q in (0.0, 120.0, 240.0):                                          # fins
            t = math.radians(q + (90 if side > 0 else 30))
            bx((x + 0.06 * math.cos(t), -0.1, 0.07 + 0.06 * math.sin(t)), (0.004, 0.035, 0.02), "acc_magnet",
               yaw=-math.degrees(t))
        # Nozzle: a flared bell under the rocket with a glowing throat.
        pts = []
        for i in range(12):
            t = 2 * math.pi * i / 12
            for (y, r) in ((-0.12, 0.034), (-0.17, 0.046)):
                pts.append((x + r * math.cos(t), y, 0.07 + r * math.sin(t)))
        part("Body", hull("P", pts, "gun_dk", collide=False))
        tb((x, -0.169, 0.07), (x, -0.172, 0.07), 0.036, "nozzle_glow", sides=12)
        empty("Nozzle%d" % (0 if side < 0 else 1), (x, -0.175, 0.07))
        tb((x - side * 0.0, -0.1, 0.02), (x, 0.1, 0.02), 0.012, "gun", sides=8)  # mount rail to the plate
    tb((0.0, -0.08, 0.055), (0.0, 0.07, 0.055), 0.026, "steel", sides=12)      # fuel can
    tb((0.0, 0.07, 0.055), (0.0, 0.085, 0.055), 0.015, "gun_dk", sides=10)     # its cap
    tb((0.0, 0.0, 0.081), (0.0, 0.0, 0.086), 0.014, "stripe", sides=12)        # dial
    bx((0.0, 0.004, 0.087), (0.0015, 0.008, 0.001), "acc_magnet", roll=30)     # dial needle
    tb((0.0, 0.17, 0.02), (0.0, 0.19, 0.02), 0.02, "gun_dk", sides=12)         # button housing
    tb((0.0, 0.19, 0.02), (0.0, 0.2, 0.02), 0.016, "acc_magnet", sides=12)     # the big button
    bx((0.0, -0.02, 0.083), (0.03, 0.012, 0.0015), "sticker")                  # "WARRANTY VOID" sticker
    return {}


def build(aid):
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    pivots = globals()[aid]()
    tris = 0
    for name, objs in S["parts"].items():
        ob = _join(name, objs, pivots.get(name))
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ROOT + "assets/source/abilities/", exist_ok=True)
    blend = ROOT + "assets/source/abilities/%s.blend" % aid
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=OUT + aid + ".glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    check_glb(OUT + aid + ".glb")
    print("%s: %d tris, parts %s" % (aid, tris, sorted(S["parts"].keys())))
    return tris


def build_all():
    return {a: build(a) for a in ABILITIES}


if __name__ == "__main__":
    build_all()
