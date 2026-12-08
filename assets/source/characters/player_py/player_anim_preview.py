# Contact sheets of the player's clips, for checking poses while editing player_anim.py: for each
# clip, 8 phases left to right, seen from the front (top row) and from the side (bottom row).
#   blender -b assets/source/characters/player.blend --python .../player_anim_preview.py -- <out_dir> [clip ...]
import bpy, sys, math, os
from mathutils import Matrix

args = sys.argv[sys.argv.index("--") + 1:]
out_dir, want = args[0], args[1:]
N = 8
rig = bpy.data.objects["Rig"]
body = bpy.data.objects["body"]
ad = rig.animation_data
for tr in ad.nla_tracks:
    tr.mute = True
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "SINGLE"
scene.display.shading.single_color = (0.85, 0.55, 0.35)
scene.display.shading.show_cavity = True
scene.render.resolution_x, scene.render.resolution_y = 1920, 900
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.9, 0.9, 0.92)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 8.6
cam.location = (3.5, 20.0, 1.95)
cam.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))
scene.camera = cam
# a floor line per row
for z in (0.0, 2.05):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(3.5, 0.0, z - 0.005))
    bpy.context.object.scale = (9.0, 0.9, 1.0)
body.hide_render = True
for name in want or [t.name for t in ad.nla_tracks]:
    act = bpy.data.actions[name]
    ad.action = act
    f0, f1 = act.frame_range
    made = []
    for i in range(N):
        scene.frame_set(int(round(f0 + (f1 - f0) * i / N)), subframe=0.0)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(body.evaluated_get(dg), depsgraph=dg)
        for row, rot in ((2.05, 0.0), (0.0, -90.0)):
            ob = bpy.data.objects.new("c", me)
            ob.matrix_world = Matrix.Translation(((N - 1 - i) * 1.0, 0.0, row)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
            scene.collection.objects.link(ob)
            made.append(ob)
    scene.render.filepath = os.path.join(out_dir, name + ".png")
    bpy.ops.render.render(write_still=True)
    for ob in made:
        bpy.data.objects.remove(ob, do_unlink=True)
