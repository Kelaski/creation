exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
import math


def sign_at(cx, cz, r, y):
    # On the side facing the arena centre, the marker's -Z pointing out at it.
    d = math.hypot(cx, cz)
    ux, uz = -cx / d, -cz / d
    yaw = math.degrees(math.atan2(-ux, -uz))
    empty("Sign", (cx + ux * r, y, cz + uz * r), yaw)


def dome(name, cx, cz, wall_key):
    start((cx, 0.0, cz))
    hull("Wall", cyl_pts(cx, cz, 4.5, 0.0, 6.0), wall_key)
    hull("WallDome", dome_pts(cx, cz, 4.5, 6.0), "dome")
    hull("WallBand", cyl_pts(cx, cz, 4.65, 5.75, 6.25), "boards")
    sign_at(cx, cz, 4.75, 4.6)
    finish(name)


dome("planetarium_dome", 23.5, 23.5, "wall")
dome("dome_depot", -19.5, 27.5, "wall6")
start((14.0, 0.0, 30.5))
hull("Wall", cyl_pts(14.0, 30.5, 3.5, 0.0, 8.0, 20), "wall3")
hull("WallCap", cyl_pts(14.0, 30.5, 3.8, 8.0, 8.4, 20), "wall")
# The giant burger on the roof: bun, patty, bun.
hull("WallBunLow", cyl_pts(14.0, 30.5, 2.4, 8.4, 9.0, 16), "ramp")
hull("WallPatty", cyl_pts(14.0, 30.5, 2.6, 9.0, 9.5, 16), "rubble")
hull("WallBunTop", dome_pts(14.0, 30.5, 2.4, 9.5, 16, 5), "ramp")
sign_at(14.0, 30.5, 3.6, 4.0)
finish("round_bun")
