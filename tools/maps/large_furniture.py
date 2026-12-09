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


def flats():
    """The housing slab: four flats a floor, each with a bed and a kitchen along its blind wall, a sofa
    against its neighbor's."""
    out = []
    for f in range(5):
        y = G if f == 0 else 4.0 * f
        for (i, (blind, party, s)) in enumerate(((30.3, 35.5, 1), (40.9, 35.7, -1), (46.1, 51.2, 1), (56.7, 51.4, -1))):
            k, yaw = (f * 3 + i * 5) % 4, 0 if s > 0 else 180
            out += [("bed", 5.5, y, blind + s * 0.62, 90), ("kitchen_counter", 9.9, y, blind + s * 0.42, yaw)]
            out += [[("wardrobe", 7.5, y, blind + s * 0.4, yaw)], [("fridge", 7.5, y, blind + s * 0.45, yaw)], [("bookcase", 7.5, y, blind + s * 0.4, yaw)], [("fridge", 7.5, y, blind + s * 0.45, yaw)]][k]
            out += [("sofa", 8.3, y, party - s * 0.55, yaw + 180)]
            if k in (1, 2) and f % 2 == 0:
                out += [("food_table", 5.3, y, party - s * 0.95, 0)]
    return out


def school():
    """Classes of desks in every room but the halls, lockers in the corridor, a canteen and a library."""
    desk = lambda xs, zs, y, yaw: [("school_desk", x, y, z, yaw) for x in xs for z in zs]
    out = []
    for f in range(3):
        y = G if f == 0 else 4.0 * f
        out += [("lockers", x, y, 40.0, 180) for x in ((-32.4, -29.9) if f == 0 else (-31.4, -28.9))]
        if f:
            out += [("lockers", -42.9, y, 40.0, 180)]
            out += desk((-40.2, -38.7, -37.2), (32.6, 34.2), y, 180) + [("teacher_desk", -38.4, y, 30.9, 0)]
        out += desk((-33.4, -31.9, -30.4) if f == 0 else (-33.4, -31.8, -30.2, -28.6), (32.8, 34.4), y, 180)
        if f:
            out += [("teacher_desk", -31.0, y, 30.9, 0)]
    out += [("food_table", x, G, z, 0) for x in (-44.3, -41.8) for z in (47.0, 50.0)] + [("counter", -43.2, G, 53.1, 180), ("vending_machine", -40.0, G, 53.1, 180), ("fridge", -45.2, G, 53.2, 180)]
    out += [("bleachers", -36.0, G, 52.4, 180)] + [("weight_bench", -29.4, G, 51.8, 0), ("lockers", -26.7, G, 48.4, -90), ("weight_bench", -29.4, G, 48.6, 0)]
    out += [("bookcase", x, 4.0, z, 90) for x in (-44.6, -42.6, -40.6) for z in (49.0, 50.6, 52.2)] + [("reading_table", -35.9, 4.0, 50.6, 0), ("card_catalog", -35.9, 4.0, 53.2, 180)]
    out += desk((-31.6, -30.0, -28.4), (48.6, 50.2), 4.0, 0) + [("teacher_desk", -29.8, 4.0, 52.8, 180)]
    out += desk((-44.0, -42.4, -40.8), (48.6, 50.2), 8.0, 0) + [("teacher_desk", -42.2, 8.0, 52.8, 180), ("sofa", -35.9, 8.0, 53.1, 180), ("food_table", -35.9, 8.0, 50.2, 0), ("sculpture", -29.6, 8.0, 50.4, 0)]
    return out


FURNITURE = {
    "office_tower": ((41.0, 0.0, 1.0),
        # lobby
        row("counter", 2, (36.2, G, -1.0), (0, 2.1), -90) + [("sofa", 31.0, G, 8.0, 90), ("sofa", 32.4, G, 3.2, 0), ("mall_planter", 31.0, G, -2.6, 0), ("mall_planter", 31.0, G, 12.6, 0), ("sofa", 44.0, G, 13.6, 180), ("mall_planter", 41.0, G, 11.6, 0)]
        + [("teacher_desk", 32.0, G, -10.6, 0), ("lockers", 49.6, G, -11.9, 0), ("card_catalog", 46.0, G, -12.0, 0), ("mall_bench", 51.6, G, 1.0, -90)]
        + [("vending_machine", 46.3, G, 10.6, -90)]
        # 2-3, the cantilever: banks of cubicles back to back
        + [("cubicle", x, 4.0, z, yaw) for (z, yaw) in ((-12.6, 0), (-6.0, 180), (-4.2, 0), (2.4, 180)) for x in (29.2, 31.3, 33.4)]
        + [("cubicle", x, 4.0, z, yaw) for (z, yaw) in ((-3.6, 0), (3.0, 180), (4.8, 0), (11.4, 180)) for x in (48.4, 50.5, 52.6)]
        + [("reading_table", 31.0, 4.0, 13.0, 0), ("card_catalog", 28.6, 4.0, 17.0, 180), ("bookcase", 36.0, 4.0, 17.0, 180), ("lockers", 52.0, 4.0, -15.0, 0), ("kitchen_counter", 46.4, 4.0, -15.0, 0), ("fridge", 49.1, 4.0, -14.8, 0), ("food_table", 46.6, 4.0, -11.4, 0), ("food_table", 52.6, 4.0, -11.4, 0)]
        + [("vending_machine", 43.0, 4.0, 16.9, 180), ("vending_machine", 44.2, 4.0, 16.9, 180)]
        + [("cubicle", x, 8.0, z, yaw) for (z, yaw) in ((-2.4, 0), (4.2, 180), (6.0, 0), (12.6, 180)) for x in (29.2, 31.3, 33.4)]
        + [("cubicle", 51.8, 8.0, z, -90) for z in (-11.6, -9.5, -7.4, -2.6, -0.5)] + [("reading_table", 52.2, 8.0, 12.4, 0), ("bookcase", 41.0, 8.0, 17.0, 180), ("bookcase", 44.0, 8.0, 17.0, 180), ("sofa", 46.0, 8.0, -10.0, 90), ("vending_machine", 38.6, 8.0, 16.9, 180), ("teacher_desk", 30.0, 8.0, -11.4, 0), ("bookcase", 28.4, 8.0, -15.0, 0)]
        # 4-7
        + [("cubicle", x, 12.0, z, yaw) for (z, yaw) in ((-1.0, 0), (9.4, 180)) for x in (31.0, 33.1, 35.2)] + [("bookcase", x, 12.012, -12.2, 0) for x in (31.0, 33.0, 36.4)] + [("reading_table", 48.0, 12.0, 11.0, 0), ("lockers", 47.0, 12.0, -12.2, 0), ("judge_bench", 48.6, 12.0, 4.6, 180), ("court_pew", 48.6, 12.0, 0.8, 0), ("card_catalog", 41.0, 12.0, 14.2, 180)]
        + [("cubicle", x, 16.0, z, yaw) for (z, yaw) in ((-10.4, 0), (-3.4, 180), (-1.6, 0), (4.3, 180)) for x in (31.0, 33.1, 35.2)] + [("sofa", 33.0, 16.0, 11.0, 0), ("sofa", 50.6, 16.0, -9.6, -90), ("kitchen_counter", 48.0, 16.0, 14.2, 180), ("fridge", 50.6, 16.0, 14.1, 180), ("food_table", 47.0, 16.0, 9.0, 0), ("food_table", 50.4, 16.0, 9.0, 0), ("vending_machine", 45.2, 16.0, 14.1, 180), ("sofa", 50.9, 16.0, 1.0, -90), ("mall_planter", 47.4, 16.0, 1.0, 0)]
        + [("server_rack", x, 20.0, z, yaw) for (z, yaw) in ((-2.6, 0), (0.2, 180), (3.4, 0), (6.2, 180), (9.4, 0)) for x in (47.0, 47.85, 48.7, 49.55, 50.4)] + [("lockers", x, 20.0, -12.2, 0) for x in (46.4, 49.0)] + [("shelf", 32.0, 20.0, 14.2, 180), ("shelf_looted", 31.6, 20.0, -12.2, 0), ("shelf", 35.0, 20.0, -12.2, 0)]
        + [("cubicle", x, 20.0, z, yaw) for (z, yaw) in ((-7.6, 0), (-0.6, 180)) for x in (31.0, 33.1, 35.2)]
        + [("reading_table", x, 24.0, 10.8, 0) for x in (46.6, 49.0)] + [("teacher_desk", 34.0, 24.0, -9.8, 0), ("bookcase", 31.0, 24.0, -12.2, 0), ("bookcase", 37.0, 24.0, -12.2, 0), ("sofa", 31.2, 24.0, 3.0, 90), ("sofa", 33.6, 24.0, 11.0, 180), ("club_bar", 50.8, 24.0, -3.0, -90), ("sculpture", 47.6, 24.0, -9.6, 0), ("display_case", 31.0, 24.0, 8.0, 90), ("mall_planter", 37.0, 24.0, 12.4, 0)]),
    "housing_slab": ((9.0, 0.0, 43.5), flats()),
    "stepped_block": ((-6.1, 0.0, 38.0),
        [("lockers", -11.8, G, 31.2, 0), ("sofa", -6.2, G, 36.6, -90), ("vending_machine", -6.0, G, 33.4, -90), ("mall_planter", -12.0, G, 37.0, 0)]
        + [("sofa", -1.6, G, 31.5, 0), ("bed", 0.4, G, 37.0, 180), ("kitchen_counter", -0.4, G, 40.1, 180), ("food_table", -3.6, G, 34.6, 0)]
        + [("bed", -12.6, 4.0, 35.0, 180), ("wardrobe", -10.0, 4.0, 40.2, 180), ("sofa", -9.8, 4.0, 33.8, 0), ("kitchen_counter", -0.3, 4.0, 40.1, 180), ("fridge", 0.7, 4.0, 36.4, -90), ("bed", 0.4, 4.0, 34.5, 180), ("food_table", -5.4, 4.0, 35.2, 0)]
        + [("bed", -12.6, 8.0, 37.2, 180), ("bookcase", -8.8, 8.0, 40.1, 180), ("food_table", -8.6, 8.0, 37.0, 0), ("kitchen_counter", -0.3, 8.0, 40.1, 180), ("sofa", -5.6, 8.0, 36.4, 0), ("bed", 0.4, 8.0, 37.2, 180)]
        + [("bed", -8.6, 12.0, 39.4, 180), ("sofa", -6.8, 12.0, 40.0, 180)] + [("kitchen_counter", 0.0, 12.0, 40.1, 180), ("wardrobe", -10.0, 12.0, 40.2, 180)]),
    "school_brutal": ((-36.0, 0.0, 42.0), school()),
    "nightclub_bunker": ((34.0, 0.0, -37.0),
        [("dj_booth", 34.4, G, -40.4, 0)]
        + [("club_speaker", 31.2, G, -40.9, 0), ("club_speaker", 37.6, G, -40.9, 0)]
        + row("club_bar", 2, (28.2, 0.9, -39.8), (0, 2.05), 90) + row("club_booth", 3, (40.9, 0.9, -44.3), (0, 0), -90)[:1] + [("club_booth", 38.8, 0.9, -44.9, 0), ("club_table", 38.8, 0.9, -43.4, 0), ("club_booth", 28.0, 0.9, -32.2, 90), ("club_booth", 28.0, 0.9, -30.0, 90), ("club_table", 29.3, 0.9, -31.1, 0)]
        + [("club_booth", 27.1, 4.2, z, 90) for z in (-43.0, -40.0, -37.0, -34.0)] + [("club_table", 28.4, 4.2, z, 0) for z in (-41.5, -35.5)] + [("club_booth", x, 4.2, -45.0, 0) for x in (32.0, 35.0)] + [("club_table", 33.5, 4.2, -44.4, 0)] + [("club_booth", x, 4.2, -29.0, 180) for x in (31.0, 34.2, 37.4)] + [("club_table", x, 4.2, -30.4, 0) for x in (32.6, 35.8)]),
    "casino": ((0.0, 0.0, -44.0),
        [("slot_machine", -2.2 + 1.1 * k, 0.03, z, yaw) for (z, yaw) in ((-37.6, 0), (-38.85, 180), (-45.6, 0), (-46.85, 180)) for k in range(5)]
        + [("card_table", -4.9, 0.03, -42.2, 90), ("card_table", 4.9, 0.03, -42.2, -90)]
        + row("slot_machine", 10, (12.97, G, -47.0), (0, 1.1), -90) + row("club_bar", 3, (-2.1, G, -51.8), (2.1, 0), 0)
        + [("teller_counter", 10.6, G, -52.5, 0), ("teller_counter", 12.65, G, -52.5, 0), ("mall_planter", -12.2, G, -33.4, 0), ("mall_planter", 12.2, G, -33.4, 0), ("sculpture", 5.2, G, -33.2, 0)]
        + [("vault_shelf", 12.9, G, -58.4, -90), ("vault_shelf", 8.0, G, -59.2, 0), ("vault_shelf", 10.0, G, -59.2, 0), ("lockers", -12.2, G, -59.2, 0), ("food_table", -11.6, G, -55.6, 0)]
        + row("slot_machine", 12, (-12.97, 4.0, -48.0), (0, 1.1), 90) + row("slot_machine", 12, (12.97, 4.0, -48.0), (0, 1.1), -90) + [("sofa", -3.0, 4.0, -32.3, 180), ("sofa", 3.0, 4.0, -32.3, 180), ("club_bar", 0.0, 4.0, -51.8, 0)]
        + [("card_table", x, 8.0, z, yaw) for (x, yaw) in ((-11.0, 90), (11.0, -90)) for z in (-46.0, -41.0, -36.0)] + [("club_booth", x, 8.0, -52.4, 0) for x in (-3.0, 0.0, 3.0)] + [("club_table", -1.5, 8.0, -50.9, 0)]
        + [("card_table", -10.8, 12.0, -42.0, 90), ("card_table", 10.8, 12.0, -42.0, -90), ("sofa", -12.8, 12.0, -36.4, 90), ("sofa", 12.8, 12.0, -36.4, -90), ("display_case", -12.6, 12.0, -47.6, 90), ("display_case", 12.6, 12.0, -47.6, -90), ("club_bar", -1.05, 12.0, -51.8, 0), ("club_bar", 1.05, 12.0, -51.8, 0), ("sculpture", 0.0, 12.0, -33.0, 0)]
        + [(p, x, 4.0 * f, z, yaw) for f in (1, 2, 3) for (p, x, z, yaw) in (("teacher_desk", 9.4, -57.2, 0), ("bookcase", 12.4, -59.2, 0), ("lockers", -12.2, -59.2, 0), ("sofa", -13.0, -55.4, 90))]),
    "courthouse": ((0.0, 0.0, -7.0),
        [("judge_bench", 12.9, y, -4.0, -90) for y in (G, 4.0, 8.0)] + [("court_pew", 7.3, y, z, 90) for (y, z) in ((G, -2.3), (4.0, -7.9), (4.0, -2.3), (8.0, -7.9), (8.0, -2.3))]
        + [("court_pew", 8.7, y, z, 90) for (y, z) in ((4.0, -7.9), (4.0, -2.3), (8.0, -7.9), (8.0, -2.3))]
        + [("court_pew", x, y, -12.2, 0) for y in (G, 4.0, 8.0) for x in (-9.6, -4.4, 4.4)] + [("bookcase", 13.2, y, z, -90) for (y, z) in ((4.0, -11.2), (8.0, -11.2))]
        + [("bookcase", x, y, 1.6, 180) for y in (G, 4.0, 8.0) for x in (-3.4, -1.0, 3.0)] + [("teacher_desk", -7.0, y, 0.6, 180) for y in (G, 8.0)] + [("bookcase", x, y, 1.6, 180) for y in (G, 8.0) for x in (-12.6, -10.8)]
        + [("lockers", -6.6, G, -1.6, 180), ("reading_table", -8.2, G, -6.4, 0), ("card_catalog", -13.2, 4.0, 0.2, 90), ("reading_table", -8.4, 8.0, -5.4, 0), ("display_case", -10.6, G, -9.6, 0), ("sculpture", -12.2, G, -11.6, 0), ("mall_planter", 0.5, G, -2.9, 0)]),
    "library_grand": ((33.0, 0.0, 38.0),
        [("reading_table", 33.3, G, 37.3, 0), ("reading_table", 35.7, G, 37.3, 0), ("counter", 30.9, G, 35.2, 0), ("card_catalog", 37.8, G, 33.5, 0), ("bookcase", 39.3, G, 39.4, -90)]
        + [("bookcase", x, G, 40.6, 180) for x in (32.0, 33.6, 35.2)] + [("bookcase", 38.5, G, 44.9, 0)]
        + [("reading_table", 30.7, 4.0, 36.6, 90), ("reading_table", 38.1, 4.0, 37.4, 90)] + [("bookcase", x, 4.0, 33.62, 0) for x in (31.0, 32.6, 34.2, 35.8, 37.4)] + [("bookcase", 39.17, 4.0, z, -90) for z in (41.0, 42.6, 44.2)] + [("sofa", 34.5, 4.0, 40.4, 180)]),
    "museum": ((0.0, 0.0, 11.0),
        [("display_case", 0.2, G, 9.4, 180), ("display_case", -1.4, G, 13.6, 90), ("display_case", 4.6, G, 11.2, 90), ("sculpture", 9.8, G, 9.0, 0), ("display_case", 12.9, G, 11.0, -90), ("sculpture", 9.8, G, 13.6, 0), ("mall_bench", 8.0, G, 11.2, 90), ("counter", 4.9, G, 14.4, -90)]
        + [("display_case", 8.6, 4.0, 7.2, 0), ("sculpture", 10.6, 4.0, 11.0, 0), ("display_case", 8.6, 4.0, 14.6, 180), ("display_case", 12.9, 4.0, 8.0, -90), ("display_case", 12.9, 4.0, 13.8, -90)]),
    "sports_hall": ((-37.0, 0.0, -40.0),
        [("bleachers", -46.5, G, -40.6, 90), ("bleachers", -46.5, G, -36.4, 90), ("lockers", -47.3, G, -50.2, 90), ("vending_machine", -47.2, G, -33.4, 90), ("weight_bench", -42.4, G, -30.6, 0)]
        + [("court_pew", -47.1, 4.0, z, 90) for z in (-50.0, -47.2, -44.4, -41.6, -38.8, -36.0)] + [("court_pew", x, 4.0, -29.0, 180) for x in (-42.6, -45.4)]
        + [("shelf", -26.8, G, -50.4, -90), ("shelf", -26.8, G, -29.6, -90)]),
    "arcade_tilt": ((-6.1, 0.0, 56.0),
        [(("candy_cab", "candy_cab_pink", "candy_cab_yellow")[k % 3], -11.0 + 0.95 * k, G, 62.35, 180) for k in range(9)] + [(("candy_cab_yellow", "candy_cab", "candy_cab_pink")[k % 3], -11.0 + 0.95 * k, G, 49.65, 0) for k in range(5)]
        + [("arcade_cabinet", -3.4 + 0.9 * k, G, 49.35, 0) for k in range(4)] + [("racer_cab", 0.1, G, z, -90) for z in (51.4, 52.8, 54.2)] + [("air_hockey", -7.0, G, 58.9, 0), ("claw_machine", -3.2, G, 56.9, -90), ("claw_machine", -3.2, G, 58.1, -90)]
        + [("prize_counter", -2.95, G, 60.2, -90), ("shelf", 0.6, G, 58.8, -90)]),
}


# Light thrown by the neon and the lit signs (tod_neon, no shadows): (name, (x, y, z), color, energy, range).
PINK, CYAN, GOLD = (1, 0.35, 0.7), (0.4, 0.95, 1), (1, 0.82, 0.5)
NEON = {
    "casino": [("SignL", (-1.76, 16.25, -26.72), GOLD, 1.8, 6), ("SignR", (1.76, 16.25, -26.72), GOLD, 1.8, 6), ("CashOut", (11.2, 2.9, -52.7), (0.4, 1, 0.5), 0.9, 4.5)],
    "nightclub_bunker": [("Sign", (36.0, 5.4, -27.0), PINK, 1.8, 7), ("RingPink", (33.0, 5.6, -37.3), PINK, 1.6, 7), ("RingCyan", (35.8, 5.6, -37.3), CYAN, 1.6, 7)],
    "museum": [("SignL", (4.66, 5.35, 17.4), (1, 0.9, 0.7), 1.2, 5), ("SignR", (7.74, 5.35, 17.4), (1, 0.9, 0.7), 1.2, 5)],
    "sports_hall": [("StripS", (-25.7, 4.05, -46.9), (1, 0.85, 0.35), 1.6, 6), ("StripN", (-25.7, 4.05, -33.1), (1, 0.85, 0.35), 1.6, 6)],
    "arcade_tilt": [("SlashL", (-13.5, 5.5, 50.1), PINK, 1.6, 6), ("SignL", (-14.08, 5.75, 54.46), CYAN, 1.2, 6), ("SignR", (-14.08, 5.75, 57.54), CYAN, 1.2, 6), ("SlashR", (-13.5, 5.5, 61.9), PINK, 1.6, 6), ("Play", (-4.9, 3.4, 62.9), (1, 0.85, 0.35), 1.0, 5)],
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
    if name in NEON:
        out.append('[node name="Lights" type="Node3D" parent="."]\n')
    for (nm, p, col, energy, rng) in NEON.get(name, []):
        at = ", ".join(mb.num(round(p[i] - origin[i], 5)) for i in range(3))
        out.append('[node name="%s" type="OmniLight3D" parent="Lights" groups=["tod_neon"]]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s)\n'
                   'light_color = Color(%s, %s, %s, 1)\nlight_energy = %s\nomni_range = %s\n' % ((nm, at) + col + (energy, rng)))
    mb.write(rel, "\n".join(out))


if __name__ == "__main__":
    for (name, (origin, items)) in FURNITURE.items():
        write(name, origin, items)
        print("%s: %d pieces" % (name, len(items)))
