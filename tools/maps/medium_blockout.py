#!/usr/bin/env python3
"""Medium arena building pass (docs/decisions/2026-12-07-medium-large-cities.md): writes the
wrapper scene of each new building model and swaps maps/arena_medium_01.tscn's greybox
Building<N> nodes for the roster below. Only the Buildings node is touched.

    python3 tools/maps/medium_blockout.py        (from the repo root; models imported first)

A plain text edit of the scene, for sessions without the editor. Opening and saving the scenes in
the Godot editor afterwards gives them their uids."""
import math, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ARENA = "maps/arena_medium_01.tscn"
BUILDING_UID = "uid://bc42rivq6cw3k"

# New models: wrapper properties (GDScript literals).
NEW_SCENES = {
    "mall": {"building_type": '&"mall"', "sign_style": '&"roof_letters"', "sign_text": '"POOPVILLE MALL – EVERYTHING MUST GO"',
             "sign_color": "Color(0.86, 0.47, 0.3, 1)", "text_color": "Color(1, 0.96, 0.8, 1)", "floors": "4", "roof_access": "true"},
    "library_roman": {"building_type": '&"library_roman"', "sign_text": '"POOPVILLE BRANCH LIBRARY"',
                      "sign_color": "Color(0.85, 0.82, 0.75, 1)", "text_color": "Color(0.23, 0.2, 0.17, 1)", "roof_access": "true"},
    "theater": {"building_type": '&"theater"', "sign_text": '"THE PLOPHOUSE THEATER"',
                "sign_color": "Color(0.55, 0.12, 0.14, 1)", "text_color": "Color(1, 0.9, 0.6, 1)"},
    "bank": {"building_type": '&"bank"', "sign_text": '"FIRST BANK OF POOPVILLE"',
             "sign_color": "Color(0.85, 0.82, 0.75, 1)", "text_color": "Color(0.2, 0.3, 0.2, 1)"},
    "nightclub": {"building_type": '&"nightclub"', "sign_style": '&"blade"', "sign_text": '"CLUB FLUSH"',
                  "sign_color": "Color(0.12, 0.1, 0.18, 1)", "text_color": "Color(1, 0.3, 0.75, 1)", "roof_access": "true"},
    "arcade_modern": {"building_type": '&"arcade_modern"', "sign_text": '"PIXEL PUNKS"',
                      "sign_color": "Color(0.15, 0.3, 0.55, 1)", "text_color": "Color(1, 0.96, 0.4, 1)"},
    "parking_garage": {"building_type": '&"parking_garage"', "sign_text": '"PARK & PRAY PARKING"',
                       "sign_color": "Color(0.2, 0.35, 0.6, 1)", "text_color": "Color(1, 1, 1, 1)", "floors": "3"},
}

# The roster in child order (index 0 is the anchor): node name, scene, x, z, yaw in degrees, and
# property overrides for a scene shared with the small arena.
ROSTER = [
    ("Mall", "mall", 7.0, -28.0, 0.0, {}),
    ("Library", "library_roman", 28.6, 25.0, 180.0, {}),
    ("Theater", "theater", 5.0, 10.0, 0.0, {}),
    ("Bank", "bank", -24.0, -33.0, 0.0, {}),
    ("Nightclub", "nightclub", 31.6, -20.0, 0.0, {}),
    ("Arcade", "arcade_modern", 26.1, 7.5, 0.0, {}),
    ("ParkingGarage", "parking_garage", 6.0, 33.0, 0.0, {}),
    ("House", "house_north", 41.6, 6.0, 0.0, {"sign_text": '"THE PLUNKETTS"'}),
    ("Bungalow", "bungalow", -23.2, -18.0, 0.0, {"sign_text": '"THE DRIBBLES"'}),
    ("CornerStore", "corner_store", -38.5, -19.7, 0.0, {"sign_text": '"GASSY GUS\'S QUIK-STOP"'}),
]

# Spawns (x, z); outdoor ones first, then the indoor ones (lit ground-floor rooms).
SPAWNS = [
    ("SpawnA", 23.0, -35.0), ("SpawnB", -32.0, 34.0), ("SpawnC", 46.0, 14.0), ("SpawnD", -26, -42),
    ("SpawnE", 30.0, 36.0), ("SpawnF", -5.5, -44.0),
    ("SpawnG", 8, 30),   # parking garage, ground deck
    ("SpawnH", 17.5, -26.6),  # mall, an east shop
    ("SpawnI", 30.2, -13.8),  # nightclub, under the mezzanine
]

# Edge blockers round the fence: (model, angle in degrees, atan2(z, x)). Free spots come from
# tests/tools/edge_scan; tests/headless/edge_blockers_check holds the spacing rule.
FENCE_RADIUS = 52.0
EDGE_BLOCKERS = [
    ("edge_wall", 12), ("edge_wall", 66), ("edge_wall", 114), ("edge_containers", 152), ("edge_substation", 198),
    ("edge_wall", 242), ("edge_containers", 298), ("edge_wall", 342),
]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def uid_of(rel):
    """A resource's uid: from a scene's header or a model's .import file ('' when it has none)."""
    src = rel + ".import" if rel.endswith(".glb") else rel
    m = re.search(r'uid="(uid://[a-z0-9]+)"', read(src).split("\n\n")[0] if not rel.endswith(".glb") else read(src))
    return m.group(1) if m else ""


def ext(kind, rel, rid):
    uid = uid_of(rel)
    return '[ext_resource type="%s" %spath="res://%s" id="%s"]' % (kind, 'uid="%s" ' % uid if uid else "", rel, rid)


def wrapper(name, props):
    lines = ["[gd_scene format=3]", "",
             '[ext_resource type="Script" uid="%s" path="res://props/buildings/building.gd" id="1_bld"]' % BUILDING_UID,
             ext("PackedScene", "assets/models/buildings/%s.glb" % name, "2_mdl"), "",
             '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("1_bld")']
    lines += ["%s = %s" % kv for kv in props.items()]
    lines += ["", '[node name="Model" parent="." instance=ExtResource("2_mdl")]', "", '[node name="Furniture" type="Node3D" parent="."]', ""]
    return "\n".join(lines)


def num(v):
    return ("%.6g" % v) if abs(v) > 1e-9 else "0"


def main():
    for name, props in NEW_SCENES.items():
        rel = "props/buildings/%s.tscn" % name
        if not os.path.exists(os.path.join(ROOT, rel)):  # never overwrite a dressed scene
            write(rel, wrapper(name, props))
    text = read(ARENA)
    head, *blocks = re.split(r"\n(?=\[node )", text)
    kept = []
    for b in blocks:
        m = re.match(r'\[node name="([^"]+)"[^\]]*?(?: parent="([^"]*)")?[ \]]', b)
        parent = re.search(r' parent="([^"]*)"', b.split("\n", 1)[0])
        parent = parent.group(1) if parent else ""
        if parent == "Buildings" or parent.startswith("Buildings/"):
            continue
        if parent == "Spawns":
            continue
        if b.startswith('[node name="EdgeBlockers"') or parent == "EdgeBlockers":
            continue
        kept.append(b)
    scenes = []
    for (_n, scene, *_r) in ROSTER:
        if scene not in scenes:
            scenes.append(scene)
    ext_lines = [l for l in head.split("\n") if l.startswith("[ext_resource")]
    head = "\n".join(l for l in head.split("\n") if not (l.startswith("[ext_resource") and "/props/buildings/" in l and any('/%s.tscn"' % s in l for s in scenes)))
    new_ext = [ext("PackedScene", "props/buildings/%s.tscn" % s, "bld_%s" % s) for s in scenes]
    last = max(i for i, l in enumerate(head.split("\n")) if l.startswith("[ext_resource"))
    hl = head.split("\n")
    head = "\n".join(hl[: last + 1] + new_ext + hl[last + 1:])
    models = []
    for (model, _a) in EDGE_BLOCKERS:
        if model not in models:
            models.append(model)
    head = "\n".join(l for l in head.split("\n") if 'id="edge_' not in l)
    hl = head.split("\n")
    last = max(i for i, l in enumerate(hl) if l.startswith("[ext_resource"))
    head = "\n".join(hl[: last + 1] + [ext("PackedScene", "assets/models/buildings/%s.glb" % m, m) for m in models] + hl[last + 1:])
    edge = ['[node name="EdgeBlockers" type="Node3D" parent="."]\n']
    for (i, (model, deg)) in enumerate(EDGE_BLOCKERS):
        a = math.radians(deg)
        ox, oz = math.cos(a), math.sin(a)  # local +z points out through the fence
        r = FENCE_RADIUS - 0.05
        t = ", ".join(num(v) for v in (oz, 0, ox, 0, 1, 0, -ox, 0, oz, ox * r, 0, oz * r))
        edge.append('[node name="%s%d" parent="EdgeBlockers" instance=ExtResource("%s")]\ntransform = Transform3D(%s)\n' % (
            "".join(w.capitalize() for w in model.split("_")[1:]), i + 1, model, t))
    nodes = []
    for (name, scene, x, z, yaw, props) in ROSTER:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        t = ", ".join(num(v) for v in (c, 0, s, 0, 1, 0, -s, 0, c, x, 0, z))
        lines = ['[node name="%s" parent="Buildings" instance=ExtResource("bld_%s")]' % (name, scene), "transform = Transform3D(%s)" % t]
        lines += ["%s = %s" % kv for kv in props.items()]
        nodes.append("\n".join(lines) + "\n")
    out = [head]
    for b in kept:
        out.append(b)
        if b.startswith('[node name="Buildings"'):
            out.extend(nodes)
        if b.startswith('[node name="Spawns"'):
            out.extend('[node name="%s" type="Marker3D" parent="Spawns"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0.05, %s)\n' % (n, num(x), num(z)) for (n, x, z) in SPAWNS)
    out.extend(edge)
    write(ARENA, "\n".join(out))
    print("wrote %d wrapper scenes, %d buildings into %s" % (len(NEW_SCENES), len(ROSTER), ARENA))


main()
