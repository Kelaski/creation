#!/usr/bin/env python3
"""Large arena building pass (docs/decisions/2026-12-07-medium-large-cities.md): writes the wrapper
scene of each new building model and swaps maps/arena_large_01.tscn's greybox Building<N> nodes and
its spawns for the rosters below, moves the rim domes clear of the fence and adds the door system.
Safe to run again.

    python3 tools/maps/large_blockout.py        (from the repo root; models imported first)"""
import math, re
import medium_blockout as mb

mb.ARENA = "maps/arena_large_01.tscn"


def bld(name, text, sign, ink, floors, roof=False, style=None):
    d = {"building_type": '&"%s"' % name, "sign_text": '"%s"' % text, "sign_color": "Color(%g, %g, %g, 1)" % sign, "text_color": "Color(%g, %g, %g, 1)" % ink}
    if style:
        d["sign_style"] = '&"%s"' % style
    if floors != 2:
        d["floors"] = str(floors)
    if roof:
        d["roof_access"] = "true"
    return d


STONE, INK = (0.85, 0.82, 0.75), (0.23, 0.2, 0.17)
mb.NEW_SCENES = {
    "office_tower": bld("office_tower", "NUMBER TWO TOWER", (0.3, 0.31, 0.33), (1, 0.93, 0.75), 7, True),
    "casino": bld("casino", "THE GOLDEN THRONE CASINO", STONE, (0.5, 0.1, 0.12), 4),
    "courthouse": bld("courthouse", "POOPVILLE COUNTY COURTHOUSE", STONE, INK, 3),
    "school_brutal": bld("school_brutal", "POOPVILLE HIGH", (0.3, 0.31, 0.33), (1, 0.8, 0.3), 3),
    "housing_slab": bld("housing_slab", "FLATULENCE FLATS", (0.3, 0.31, 0.33), (0.6, 0.9, 1), 5),
    "stepped_block": bld("stepped_block", "STOOL STEPS APARTMENTS", (0.3, 0.31, 0.33), (0.75, 1, 0.6), 4),
    "library_grand": bld("library_grand", "POOPVILLE CENTRAL LIBRARY", STONE, INK, 2, True),
    "nightclub_bunker": bld("nightclub_bunker", "THE BOWEL", (0.1, 0.08, 0.14), (0.35, 1, 0.75), 2),
    "museum": bld("museum", "MUSEUM OF MODERN FART", (0.12, 0.13, 0.16), (1, 1, 1), 2, True),
    "sports_hall": bld("sports_hall", "LOG ROLLERS SPORTS HALL", (0.1, 0.2, 0.45), (1, 0.85, 0.3), 2, True),
    "arcade_tilt": bld("arcade_tilt", "TILT!", (0.08, 0.06, 0.2), (1, 0.4, 0.85), 1),
}
mb.ROSTER = [
    ("OfficeTower", "office_tower", 41.0, 1.0, 0.0, {}),
    ("Casino", "casino", 0.0, -44.0, 0.0, {}),
    ("Courthouse", "courthouse", 0.0, -7.0, 0.0, {}),
    ("School", "school_brutal", -36.0, 42.0, 0.0, {}),
    ("HousingSlab", "housing_slab", 9.0, 43.5, 0.0, {}),
    ("SteppedBlock", "stepped_block", -6.1, 38.0, 0.0, {}),
    ("Library", "library_grand", 33.0, 38.0, 0.0, {}),
    ("Nightclub", "nightclub_bunker", 34.0, -37.0, 0.0, {}),
    ("Museum", "museum", 0.0, 11.0, 0.0, {}),
    ("SportsHall", "sports_hall", -37.0, -40.0, 0.0, {}),
    ("Arcade", "arcade_tilt", -6.1, 56.0, 0.0, {}),
    ("HouseSouth", "house_north", 31.3, -54.1, 0.0, {"sign_text": '"THE BOGGS"'}),
    ("HouseNorth", "house_north", 49.0, 35.3, -90.0, {"sign_text": '"THE SKIDMORES"'}),
    ("Bungalow", "bungalow", 31.4, 53.5, -90.0, {"sign_text": '"THE SQUATTERS"'}),
    ("CornerStore", "corner_store", 50.9, -36.0, 0.0, {"sign_text": '"DOUBLE FLUSH DELI"'}),
]
# Spawn i and i + 6 face each other across the arena; Library, Store, Hall and Court stand indoors, Office under the cantilever.
mb.SPAWNS = [
    ("Spawn0", 62.0, 1.0), ("SpawnLibrary", 38.0, 36.4), ("Spawn90", 8.0, 62.0), ("Spawn135", -38.0, 58.0),
    ("SpawnAlley", -4.0, 47.0), ("SpawnOffice", 38.0, -14.2),
    ("Spawn180", -66.0, 0.0), ("Spawn225", -40.0, -57.0), ("Spawn270", 0.0, -65.0), ("SpawnStore", 52.7, -32.6),
    ("SpawnHall", -46.0, -46.0), ("SpawnCourt", 10.0, -5.0),
]
# Rim domes: bearing (degrees from +x toward +z) and band radius; each leaves GAP at the fence.
RADIUS, GAP = 73.0, 1.6
DOMES = {"DomeNE": (34.0, 3.15), "DomeS": (-115.94, 3.65), "DomeE": (3.0, 3.65)}


def main():
    mb.main()
    t = mb.read(mb.ARENA)
    for (name, (deg, band)) in DOMES.items():
        pat = re.compile(r'(\[node name="%s"[^\n]*\n(?:editor_description[^\n]*\n)?transform = Transform3D\(1, 0, 0, 0, 1, 0, 0, 0, 1, )([-\d.]+), 0, ([-\d.]+)\)' % name)
        m = pat.search(t)
        r = RADIUS - GAP - band
        t = t[: m.start()] + "%s%.2f, 0, %.2f)" % (m.group(1), r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))) + t[m.end():]
    # The sky ceiling stays 41 m over the tower's roof.
    t = t.replace("0, 0, 1, 0, 69, 0)", "0, 0, 1, 0, 69.5, 0)")
    # The greybox grid materials have no users left.
    for line in re.findall(r"\[ext_resource[^\n]*grid_(?:floor|wall)[^\n]*\n", t):
        if 'ExtResource("%s")' % re.search(r' id="([^"]+)"', line).group(1) not in t:
            t = t.replace(line, "")
    if "doors_sys" not in t:
        i = t.rindex("[ext_resource")
        j = t.index("\n", i) + 1
        t = t[:j] + '[ext_resource type="Script" uid="uid://dds5cu2xt6iys" path="res://world/doors/door_system.gd" id="doors_sys"]\n' + t[j:]
        t = t.rstrip("\n") + '\n\n[node name="Doors" type="Node" parent="."]\nscript = ExtResource("doors_sys")\n'
    mb.write(mb.ARENA, t)


main()
