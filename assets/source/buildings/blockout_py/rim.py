exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
import math


def sign_at(cx, cz, r, y):
    # On the side facing the arena centre, the marker's -Z pointing out at it.
    d = math.hypot(cx, cz)
    ux, uz = -cx / d, -cz / d
    yaw = math.degrees(math.atan2(-ux, -uz))
    empty("Sign", (cx + ux * r, y, cz + uz * r), yaw)


def pole_at(x, z, ux, uz):
    # A pole sign standing at (x, z) on the ground, its face (the marker's -Z) towards (ux, uz).
    empty("Sign", (x, 0.0, z), math.degrees(math.atan2(-ux, -uz)))


def dome(name, cx, cz, wall_key, sign):
    start((cx, 0.0, cz))
    hull("Wall", cyl_pts(cx, cz, 4.5, 0.0, 6.0), wall_key)
    hull("WallDome", dome_pts(cx, cz, 4.5, 6.0), "dome")
    hull("WallBand", cyl_pts(cx, cz, 4.65, 5.75, 6.25), "boards")
    sign()
    finish(name)


# Planetarium: no road reaches it, so its pole sign stands out west of it in the gap between the
# gym and the north house, facing west down that gap to the road at x = -8.
dome("planetarium_dome", 23.5, 23.5, "wall", lambda: pole_at(17.0, 22.3, -1.0, 0.0))
# Dome Depot: big letters standing on the band at the top of the wall (the roof edge).
dome("dome_depot", -19.5, 27.5, "wall6", lambda: sign_at(-19.5, 27.5, 4.55, 6.25))
start((14.0, 0.0, 30.5))
hull("Wall", cyl_pts(14.0, 30.5, 3.5, 0.0, 8.0, 20), "wall3")
hull("WallCap", cyl_pts(14.0, 30.5, 3.8, 8.0, 8.4, 20), "wall")
# The giant burger on the roof: bun, patty, bun.
hull("WallBunLow", cyl_pts(14.0, 30.5, 2.4, 8.4, 9.0, 16), "ramp")
hull("WallPatty", cyl_pts(14.0, 30.5, 2.6, 9.0, 9.5, 16), "rubble")
hull("WallBunTop", dome_pts(14.0, 30.5, 2.4, 9.5, 16, 5), "ramp")
# The diner's pole sign east of it, clear of the bun and the planetarium, facing south-south-west
# over the square north of the gym.
pole_at(20.2, 28.8, -0.301, -0.954)
finish("round_bun")
