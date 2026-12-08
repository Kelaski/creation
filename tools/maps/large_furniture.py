#!/usr/bin/env python3
"""Large arena furniture: writes the Furniture node of each new building's wrapper scene from the lists
below (docs/decisions/2026-12-07-medium-large-cities.md). Coordinates are the arena's own (as in the
building generators); the scenes store them less the building's origin. Run before a building's detail
generator: it keeps litter clear of the furniture. yaw is where the prop's front looks
(0 north +z, 90 east +x, 180 south, -90 west).

    python3 tools/maps/large_furniture.py        (from the repo root)"""
import math, re
import medium_blockout as mb

G = 0.015  # the ground floor's finish


def row(scene, n, p, d, yaw):
    """n copies from p = (x, y, z), each d = (dx, dz) further."""
    return [(scene, p[0] + d[0] * k, p[1], p[2] + d[1] * k, yaw) for k in range(n)]


FURNITURE = {
    "office_tower": ((41.0, 0.0, 1.0),
        # lobby
        row("counter", 2, (36.2, G, -1.0), (0, 2.1), -90) + [("sofa", 31.0, G, 8.0, 90), ("sofa", 32.4, G, 3.2, 0), ("mall_planter", 31.0, G, -2.6, 0), ("mall_planter", 31.0, G, 12.6, 0), ("sofa", 44.0, G, 13.6, 180), ("mall_planter", 41.0, G, 11.6, 0)]
        + [("teacher_desk", 32.0, G, -10.6, 0), ("lockers", 49.6, G, -11.9, 0), ("card_catalog", 46.0, G, -12.0, 0), ("mall_bench", 51.6, G, 1.0, -90)]
        # 2-3, the cantilever
        + [(("teacher_desk"), x, 4.0, z, yaw) for (x, yaw) in ((30.4, 90), (33.6, -90)) for z in (-11.0, -6.8, -2.6, 3.0)]
        + [("teacher_desk", x, 4.0, z, yaw) for (x, yaw) in ((47.4, 90), (50.6, -90)) for z in (-4.6, 0.0, 4.6, 10.0)]
        + [("reading_table", 32.0, 4.0, 13.0, 0), ("card_catalog", 28.6, 4.0, 17.0, 180), ("bookcase", 36.0, 4.0, 17.0, 180), ("lockers", 52.0, 4.0, -15.0, 0), ("kitchen_counter", 46.4, 4.0, -15.0, 0), ("fridge", 49.1, 4.0, -14.8, 0)]
        + [("teacher_desk", x, 8.0, z, yaw) for (x, yaw) in ((29.6, 0), (32.2, 0)) for z in (-11.4, -0.6, 4.6, 9.8)]
        + [("teacher_desk", 51.6, 8.0, z, -90) for z in (-11.0, -6.0, -1.0)] + [("reading_table", 52.2, 8.0, 12.4, 0), ("bookcase", 41.0, 8.0, 17.0, 180), ("bookcase", 44.0, 8.0, 17.0, 180), ("sofa", 46.0, 8.0, -10.0, 90)]
        # 4-7
        + [("teacher_desk", x, 12.0, z, 0) for x in (31.6, 35.2) for z in (-0.6, 11.4)] + [("bookcase", x, 12.0, -12.2, 0) for x in (31.0, 33.0, 36.4)] + [("reading_table", 48.0, 12.0, 11.0, 0), ("lockers", 47.0, 12.0, -12.2, 0), ("teacher_desk", 49.0, 12.0, -6.0, 180)]
        + [("teacher_desk", x, 16.0, z, 180) for x in (31.6, 35.2) for z in (-9.0, -2.0)] + [("sofa", 33.0, 16.0, 11.0, 0), ("sofa", 50.6, 16.0, -9.6, -90), ("kitchen_counter", 48.0, 16.0, 14.2, 180), ("fridge", 50.6, 16.0, 14.1, 180), ("food_table", 47.0, 16.0, 9.0, 0)]
        + [("teacher_desk", x, 20.0, z, 0) for x in (46.4, 50.0) for z in (-1.0, 4.6, 10.2)] + [("lockers", x, 20.0, -12.2, 0) for x in (46.4, 49.0)] + [("shelf", 32.0, 20.0, 14.2, 180), ("shelf_looted", 31.6, 20.0, -12.2, 0), ("shelf", 35.0, 20.0, -12.2, 0)]
        + [("reading_table", x, 24.0, 10.8, 0) for x in (46.6, 49.0)] + [("teacher_desk", 34.0, 24.0, -9.8, 0), ("bookcase", 31.0, 24.0, -12.2, 0), ("bookcase", 37.0, 24.0, -12.2, 0), ("sofa", 31.2, 24.0, 3.0, 90), ("sofa", 33.6, 24.0, 11.0, 180), ("club_bar", 50.8, 24.0, -3.0, -90)]),
}


def write(name, origin, items):
    rel = "props/buildings/%s.tscn" % name
    t = mb.read(rel)
    t = re.sub(r'\[ext_resource [^\n]*id="f_[^\n]*\n', "", t)
    head = t[: t.index('[node name="Furniture"')]
    scenes = sorted({i[0] for i in items})
    last = head.rindex("[ext_resource")
    at = head.index("\n", last) + 1
    head = head[:at] + "".join('[ext_resource type="PackedScene" path="res://props/interior/%s.tscn" id="f_%s"]\n' % (s, s) for s in scenes) + head[at:]
    out = [head + '[node name="Furniture" type="Node3D" parent="."]\n']
    count = {}
    for (s, x, y, z, yaw) in items:
        k = count.get(s, 0)
        count[s] = k + 1
        nm = "".join(w.capitalize() for w in s.split("_")) + str(k)
        c, n = -math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))  # a prop's front is its local -z
        v = (c, 0, n, 0, 1, 0, -n, 0, c, x - origin[0], y - origin[1], z - origin[2])
        out.append('[node name="%s" parent="Furniture" instance=ExtResource("f_%s")]\ntransform = Transform3D(%s)\n' % (nm, s, ", ".join(mb.num(round(q, 5)) for q in v)))
    mb.write(rel, "\n".join(out))


if __name__ == "__main__":
    for (name, (origin, items)) in FURNITURE.items():
        write(name, origin, items)
        print("%s: %d pieces" % (name, len(items)))
