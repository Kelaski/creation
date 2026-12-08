# Medium arena: the nightclub (modern angular, 2 storeys). A wedge roof runs from the flat roof
# down to the street: walk up it (the building's roof access) or slide down it.
# Blockout only so far. 2026-12-07-medium-large-cities.md.
DETAIL = globals().get("DETAIL", False)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
# World frame: maps/arena_medium_01.tscn, lot x 22.6..40.6, z -28..-12; the door faces north (the z road).
start((31.6, 0.0, -20.0), detail=DETAIL)
T = 0.3
X0, XM, X1, Z0, Z1 = 22.6, 28.6, 40.6, -28.0, -12.0
H = 8.6
# The slide: 8 m down over 16 m (26.6 degrees), 6 m wide, from the roof's south edge to the sidewalk.
slope("RoofSlide", "z", X0, XM, Z1, 0.0, Z0 + T, 8.0, mkey="panel2")
hull("WallFin", [(x, y, z) for x in (X0, X0 + T) for (y, z) in ((0.0, Z1), (0.0, Z0), (7.7, Z0))], "panel")
wall_x("WallS", Z0, Z0 + T, X0, XM, 0.0, H, [(24.6, 26.6, 0.0, 2.6)], mkey="panel", top_crest=True, high=Z0)
# The hall. Its west wall is the slide's side wall: flush with the roof, so you step across.
wall_z("WallMid", XM, XM + T, Z0, Z1, 0.0, 8.0, [(-27.0, -24.0, 0.0, 3.0)], mkey="panel")
wall_x("WallN", Z1 - T, Z1, XM, X1, 0.0, H, [(33.6, 35.6, 0.0, 2.6), (37.0, 39.0, 5.0, 6.6)], mkey="panel", top_crest=True, high=Z1)
wall_z("WallE", X1 - T, X1, Z0, Z1, 0.0, H, [(-19.0, -17.0, 5.0, 6.6)], mkey="panel", top_crest=True, high=X1)
wall_x("WallS", Z0, Z0 + T, XM, X1, 0.0, H, [(36.0, 37.7, 0.0, 2.45)], mkey="panel", top_crest=True, high=Z0)
# Mezzanine ring round the dance floor; the stair runs up the east wall.
LANE = (38.3, 40.3)
slab("Floor2", XM + T, X1 - T, Z0 + T, Z1 - T, 4.0, [(31.0, 38.0, -25.0, -15.0), (LANE[0], LANE[1], -20.0, -15.0)])
ramp("FloorStairs", "z", LANE[0], LANE[1], -15.0, -20.0, 0.0, 4.0)
slab("Roof", XM + T, X1 - T, Z0 + T, Z1 - T, 8.0, [(33.0, 36.0, -22.0, -19.0)], mkey="roof")
# The marked route is the slide itself: from the sidewalk at its foot up to the roof.
empty("Stair0", (25.6, 0.0, -10.6))
empty("Stair1", (25.6, 1.0, -14.0))
empty("Stair2", (25.6, 8.0, -27.2))
empty("RoofAccess", (29.9, 8.0, -26.5))
empty("Sign", (34.6, 3.6, Z1), 180.0)
ground_floor(X0 + T, X1 - T, Z0 + T, Z1 - T, "concrete_dk")
# Blockout room lights (the detail pass replaces them with real fixtures).
for c in ((34.6, 3.6, -13.6), (30.0, 3.6, -20.0), (34.5, 3.6, -26.4), (25.6, 3.2, -25.0), (34.5, 7.6, -13.6)):
    room_light(c)
finish("nightclub")
