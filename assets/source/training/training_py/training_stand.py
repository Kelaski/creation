# Training's target stand (docs/decisions/2026-12-11-training-lobby-news.md): what holds up a dummy (the
# player's body, added in Godot by modes/training/training_dummy.gd). A scrap base plate with a sandbag
# on it, and a post on a hinge with two clamps into the body's back and a painted bullseye on its chest.
# Frame: Godot coordinates (x right, y up), the dummy facing -Z with its soles on y = 0, which is the
# plate's top: the dummy stands PLATE above the floor.
# Objects in the .glb: "Base" (stays put) and "Moving" (origin on the hinge pin; Godot swings it back
# with the body when the dummy is knocked down).
# Run headless from the project folder (CREATION_ROOT overrides it):
#   blender -b --factory-startup --python-exit-code 1 -P assets/source/training/training_py/training_stand.py
import os

CR = os.path.abspath(os.environ.get("CREATION_ROOT", os.getcwd())).replace("\\", "/") + "/"
exec(open(CR + "assets/source/buildings/blockout_py/lib.py").read())
ROOT = CR
exec(open(CR + "assets/source/style/style_kit.py").read())
use_palette()

PLATE = 0.05                    # m: the plate's thickness, under the soles
PIN = (0.0, 0.035, 0.36)        # the hinge pin, behind the heels
ROUND = 24                      # sides on the round parts you see up close
PARTS = {"Base": [], "Moving": []}


def bx(p, c, h, m, **k):
    PARTS[p].append(obox("P", c, h, m, **k))


def tb(p, a, b, r, m, sides=ROUND):
    PARTS[p].append(tube("P", a, b, r, m, sides=sides))


def base():
    tb("Base", (0, 0.004 - PLATE, 0.1), (0, 0.0, 0.1), 0.52, "steel_dk", 36)
    tb("Base", (0, -PLATE, 0.1), (0, -0.018, 0.1), 0.55, "amber", 36)  # a worn painted rim
    for k in range(8):  # bolts round the rim
        a = math.radians(22.5 + 45 * k)
        x, z = 0.46 * math.cos(a), 0.1 + 0.46 * math.sin(a)
        tb("Base", (x, -0.01, z), (x, 0.012, z), 0.02, "steel_lt", 6)
    for s in (-1, 1):  # hinge cheeks, the pin through both
        bx("Base", (0.085 * s, 0.03, 0.36), (0.018, 0.045, 0.06), "steel")
        bx("Base", (0.085 * s, 0.004, 0.36), (0.034, 0.01, 0.075), "steel")
    tb("Base", (-0.125, PIN[1], PIN[2]), (0.125, PIN[1], PIN[2]), 0.016, "steel_lt", 14)
    for s in (-1, 1):  # a sandbag each side of the hinge, slumped on the plate
        bag = [(0.29 * s + dx * w, y, 0.33 + dz * d) for (y, w, d) in ((-0.004, 0.105, 0.14), (0.04, 0.125, 0.165), (0.085, 0.1, 0.13))
               for dx in (-1, -0.6, 0.6, 1) for dz in ((-0.65, 0.65) if abs(dx) == 1 else (-1, 1))]
        PARTS["Base"].append(hull("P", bag, "cardboard", collide=False))
        bx("Base", (0.29 * s, 0.078, 0.33), (0.016, 0.012, 0.12), "wood_dk")  # its tied seam


def moving():
    x, y, z = PIN
    tb("Moving", (-0.066, y, z), (0.066, y, z), 0.033, "steel", 18)  # the knuckle
    tb("Moving", (0, y, z), (0, 1.3, 0.3), 0.032, "steel", 16)  # the post, leaning in to the back
    tb("Moving", (0, 1.285, 0.301), (0, 1.315, 0.299), 0.042, "rubber", 16)  # its cap
    for h, r in ((0.42, 0.04), (0.78, 0.04), (1.02, 0.04)):  # tape
        c = 0.36 - 0.06 * (h - y) / (1.3 - y)
        tb("Moving", (0, h - 0.025, c + 0.001), (0, h + 0.025, c - 0.001), r, "amber" if h != 0.78 else "rubber", 16)
    # Clamps: a sleeve on the post, an arm, and a pad sunk a centimeter or two into the body's back.
    for h, back in ((0.93, 0.055), (1.2, 0.072)):
        c = 0.36 - 0.06 * (h - y) / (1.3 - y)
        tb("Moving", (0, h - 0.035, c + 0.0015), (0, h + 0.035, c - 0.0015), 0.047, "red_dk", 16)
        tb("Moving", (0, h, c), (0, h, back + 0.03), 0.026, "steel_lt", 14)
        tb("Moving", (0, h, back + 0.075), (0, h, back), 0.07, "rubber", 24)
        tb("Moving", (0.04, h, c), (0.07, h, c), 0.014, "steel_lt", 6)  # its bolt
    # The bullseye, lying on the upper chest's slope above the folded arms: each ring a step prouder.
    slope = math.radians(28)
    n = Vector((0, math.sin(slope), -math.cos(slope)))
    mid = Vector((0, 1.25, -0.122))
    for k, (r, m) in enumerate(((0.088, "trim_white"), (0.067, "red"), (0.046, "trim_white"), (0.025, "red"))):
        tb("Moving", mid - n * (0.05 - 0.004 * k), mid + n * (0.016 + 0.005 * k), r, m, 32)
        PARTS["Moving"][-1]["thin"] = True  # a step this low takes the small bevel


def finish_part(name, pivot):
    for o in PARTS[name]:
        add_bevel(o, "character" if o.get("thin") else "prop")
        apply_modifiers(o)
        smooth_round(o.data, 40.0)
    ob = join(PARTS[name], name)
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.matrix_world = Matrix()
    paint(ob, ground_z=-PLATE, strength=0.8)
    org = g2b(pivot)
    ob.data.transform(Matrix.Translation(-Vector(org)))
    ob.location = org
    return ob


def build():
    start((0.0, 0.0, 0.0))
    base()
    moving()
    obs = [finish_part("Base", (0, 0, 0)), finish_part("Moving", PIN)]
    out = ROOT + "assets/models/training/training_stand.glb"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + "assets/source/training/training_stand.blend")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False, export_yup=True,
                              export_apply=True, export_image_format="NONE",
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True)
    check_glb(out)
    for o in obs:
        o.data.calc_loop_triangles()
        print("STAND %s: %d tris, %s" % (o.name, len(o.data.loop_triangles), [round(v, 3) for v in o.dimensions]))


if __name__ == "__main__":
    build()
