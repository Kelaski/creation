# pallet_stack: three shipping pallets stacked askew and a broken one leaned on them. Somebody used
# the top as a card table: a hand of cards, a mug, a stub of candle. The old collision and size.
COLORS.update(roles({"pa_w": "wood", "pa_d": "wood_dk", "pa_g": "stone_dk", "pa_b": "navy", "pa_r": "red_dk", "pa_st": "steel_dk", "pa_pap": "paper", "pa_ink": "black",
                     "pa_wax": "wall_cream", "pa_mug": "teal", "pa_tea": "soil", "pa_new": "wood_lt"}))


def pa_pallet(c, yaw=0.0, pitch=0.0, roll=0.0, mk="pa_w", under="pa_d", seed=0, gone=(), snapped=()):
    with sub(c, yaw=yaw, pitch=pitch, roll=roll):
        for q, z in enumerate((-0.44, 0.0, 0.44)):     # stringers, notched for the forks
            P = [(-0.598, 0.022), (-0.4, 0.022)]
            for (a, b) in ((-0.4, -0.16), (0.16, 0.4)):
                P += [(a, 0.022), (a + 0.025, 0.062), (b - 0.025, 0.062), (b, 0.022)]
            P += [(0.598, 0.022), (0.598, 0.118), (-0.598, 0.118)]
            P = [p for i, p in enumerate(P) if i == 0 or p != P[i - 1]]
            o = weld(slab("Stringer", P, lambda u, v, w, z=z: (u, v, z + w), -0.042, 0.042, under))
        for k in range(7):
            x = -0.545 + k * 1.09 / 6
            if k in gone:
                for z in (-0.44, 0.0, 0.44):           # its nails are still there
                    tb("Nail", (x, 0.112, z + 0.01), (x + 0.006, 0.139, z + 0.013), 0.0035, "rust", 8)
                continue
            w = 0.098 + 0.012 * math.sin(seed * 3 + k * 2.3)
            dx = 0.006 * math.sin(seed + k * 1.9)
            if k in snapped:
                e = 0.06 + 0.02 * k
                board("Deck", (x, 0.129, -0.5), (x + dx, 0.129, e - 0.1), w, 0.022, (0, 1, 0), mk, "pa_g", seed + k, 0.0, nails=(0.06, 0.48))
                for j in range(4):                     # the splintered end
                    u = -w / 2 + w * (j + 0.5) / 4
                    l = 0.04 + 0.05 * abs(math.sin(j * 2.2 + seed))
                    weld(loft_rings("Splinter", [[(x + dx + u + s_ * w / 8 * q, 0.129 + t_ * 0.0105 * q, zz) for (s_, t_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for (zz, q) in ((e - 0.11, 0.98), (e - 0.1 + l, 0.12))], "pa_new", sharp=35))
                continue
            board("Deck", (x - dx, 0.129, -0.5), (x + dx, 0.129, 0.5), w, 0.022, (0, 1, 0), mk, "pa_g", seed + k, 0.02, nails=(0.06, 0.5, 0.94))
        for k, x in enumerate((-0.54, 0.0, 0.54)):
            board("Bottom", (x, 0.011, -0.5), (x, 0.011, 0.5), 0.1, 0.022, (0, -1, 0), under, "pa_g", seed + 20 + k)


def pallet_stack():
    at()
    pa_pallet((0.0, 0.0, 0.0), yaw=3, seed=1, mk="pa_w")
    pa_pallet((0.025, 0.14, 0.03), yaw=-5, seed=12, mk="pa_b", under="pa_b")
    pa_pallet((-0.03, 0.28, -0.015), yaw=5, seed=23, mk="pa_w", snapped=(5,))
    pa_pallet((0.845, 0.532, 0.02), yaw=90, roll=-66, seed=34, mk="pa_w", gone=(4,), snapped=(2,))
    T = 0.42
    # the steel strap: still tight round the front, snapped at the top and curled back
    with sub((-0.03, 0.28, -0.015), yaw=5):
        sweep_tube("Strap", [(-0.45, -0.27, -0.506), (-0.45, 0.0, -0.506), (-0.45, 0.14, -0.506), (-0.45, 0.1455, -0.49), (-0.45, 0.1455, -0.3), (-0.45, 0.16, -0.22), (-0.45, 0.21, -0.18), (-0.45, 0.25, -0.22), (-0.45, 0.24, -0.27), (-0.45, 0.215, -0.26)], 0.005, "pa_st", 8)
        rb("StrapSeal", -0.468, -0.432, 0.05, 0.095, -0.516, -0.503, 0.003, "pa_st")
        # the card game
        for (x, z, yw, mk, pip) in ((-0.15, -0.16, 12, "pa_pap", "pa_r"), (-0.055, -0.18, -8, "pa_pap", "pa_ink"), (0.03, -0.15, 25, "pa_pap", "pa_r")):
            with sub((x, 0.14, z), yaw=yw):
                rb("Card", -0.032, 0.032, 0.0, 0.0065, -0.045, 0.045, 0.001, mk)
                if pip == "pa_r":
                    weld(slab("Pip", [(0.0, -0.02), (0.014, 0.0), (0.0, 0.02), (-0.014, 0.0)], lambda u, v, w: (u, 0.0065 + w, v), -0.001, 0.0065, pip))
                else:
                    tb("Pip", (0, 0.0055, 0), (0, 0.013, 0), 0.014, pip, 18)
        rb("Deck52", 0.11, 0.174, 0.14, 0.168, 0.02, 0.11, 0.002, "pa_r")
        revolve("Mug", [(0.0, 0.0), (0.0, 0.036), (0.004, 0.04), (0.088, 0.041), (0.092, 0.039), (0.09, 0.035), (0.06, 0.034)], (-0.32, 0.14, 0.14), "y", "pa_mug", 28)
        revolve("Tea", [(0.055, 0.0), (0.068, 0.0), (0.068, 0.0355), (0.055, 0.0355)], (-0.32, 0.14, 0.14), "y", "pa_tea", 28)
        sweep_tube("MugHandle", smooth_path([(-0.356, 0.21, 0.14), (-0.385, 0.212, 0.14), (-0.394, 0.188, 0.14), (-0.382, 0.164, 0.14), (-0.356, 0.163, 0.14)], 4), 0.006, "pa_mug", 10)
        revolve("Candle", [(0.0, 0.0), (0.0, 0.05), (0.006, 0.044), (0.01, 0.024), (0.05, 0.02), (0.062, 0.018), (0.058, 0.01), (0.054, 0.0)], (0.19, 0.14, -0.3), "y", "pa_wax", 22,
                deform=lambda p, i=0, k=0: (p[0] * (1 + 0.2 * math.sin(math.atan2(p[2], p[0]) * 4 + 1)), p[1], p[2] * (1 + 0.2 * math.sin(math.atan2(p[2], p[0]) * 3))))
        sweep_tube("Wick", [(0.19, 0.185, -0.3), (0.19, 0.203, -0.3), (0.193, 0.21, -0.3)], 0.002, "pa_ink", 6)
    # what is left of the snapped board, on the ground
    with sub((-0.58, 0.0, 0.64), yaw=62):
        board("Loose", (0, 0.011, -0.16), (0, 0.011, 0.16), 0.095, 0.022, (0, 1, 0), "pa_w", "pa_g", 71, 0.1, nails=(0.07,))
    for (x, z, h, k) in ((-0.3, 0.6, 0.3, 1), (0.42, -0.58, 0.26, 2), (-0.68, -0.15, 0.3, 3), (0.95, 0.62, 0.2, 4)):
        weeds((x, 0.0, z), 6, h, 7300 + k)
    col_parts([box_pts(-0.64, 0.64, 0.0, 0.44, -0.54, 0.54), [(0.6, 0.0, -0.6), (0.6, 0.0, 0.6), (1.05, 0.0, -0.6), (1.05, 0.0, 0.6), (0.62, 0.58, -0.6), (0.62, 0.58, 0.6)]])
