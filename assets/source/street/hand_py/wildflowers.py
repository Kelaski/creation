# wildflowers: poppies, ox-eye daisies and cornflowers that seeded themselves, a bee at work and a tiny
# hand-lettered sign from whoever still cares.
COLORS.update(roles({"leaf": "leaf", "leaf_lt": "leaf_lt", "moss": "moss", "wf_st": "green_dk", "wf_red": "red", "wf_rdk": "red_dk", "wf_ink": "black", "wf_wh": "paper", "wf_y": "amber", "wf_bl": "blue", "wf_pu": "purple", "wf_w": "wood_lt", "wf_wing": "steel_lt"}))


def wildflowers():
    at()
    rnd = random.Random(88)
    for k in range(13):
        a = k * 2.4
        r = 0.17 * math.sqrt(k)
        weeds((r * math.cos(a) * 1.25, -0.004, r * math.sin(a) * 0.8), 7, 0.24 * rnd.uniform(0.8, 1.25), 800 + k, r=0.07, base="Blades")
    bms, kinds = {}, ("poppy", "daisy", "corn", "daisy", "poppy", "corn", "poppy", "daisy")
    for k in range(30):
        a = k * 2.399 + 0.5
        r = 0.165 * math.sqrt(k + 0.5)
        x, z = r * math.cos(a) * 1.12, r * math.sin(a) * 0.66
        kind = kinds[(k * 5 + k // 8) % 8]
        h = rnd.uniform(0.26, 0.46) * (1 if kind != "daisy" else 0.85)
        tip = Vector((x + rnd.uniform(-0.05, 0.05), h, z + rnd.uniform(-0.05, 0.05)))
        mid = Vector((x, h * 0.55, z))
        sweep_tube("FlowerStem", smooth_path([(x, -0.004, z), tuple(mid), tuple(tip)], 4), 0.0042, "wf_st", 7)
        for j in range(2):
            q = Vector((x, 0, z)).lerp(mid, 0.45 + 0.4 * j)
            leaf3("StemLeaf", tuple(q), a * 57 + 170 * j, 42, 0.09, 0.02, "wf_st", 0.7, 0.3, n=4, t=0.003)
        n = (tip - mid).normalized() + Vector((rnd.uniform(-0.35, 0.35), 0.5, -0.35 + rnd.uniform(-0.3, 0.3)))
        n.normalize()
        if kind == "poppy":
            for j in range(4):          # four crumpled petals, cupped
                with sub(tuple(tip), yaw=j * 90 + k * 31):
                    G = [[((0.006 + 0.05 * v) * math.cos(0.95 * (u - 0.5) * (1.1 + v)), 0.004 + 0.03 * v ** 1.5 + 0.0035 * math.sin(u * 14 + k) * v + 0.004 * (j % 2), (0.006 + 0.05 * v) * math.sin(0.95 * (u - 0.5) * (1.1 + v) * 1.4)) for u in [i / 6 for i in range(7)]] for v in (0.0, 0.35, 0.7, 1.0)]
                    o = obj_from("Poppy", skin(G, closed=False), ["wf_red" if k % 3 else "wf_rdk"], sharp=80)
                    thicken(o, 0.003)
            ball3("PoppyHeart", tuple(tip + Vector((0, 0.012, 0))), 0.0115, "wf_ink", 12, rings=6)
        elif kind == "daisy":
            floret(bms, tuple(tip), tuple(n), 0.042, "wf_wh", petals=13, w=0.75, lift=0.1, seed=k)
            floret(bms, tuple(tip - n * 0.004), tuple(-n), 0.04, "wf_wh", petals=13, w=0.75, lift=-0.15, seed=k)
            ball3("DaisyHeart", tuple(tip + n * 0.002), 0.0135, "wf_y", 12, 0.7, rings=6)
        else:
            for (m, rr, lf, mk) in ((9, 0.034, 0.35, "wf_bl"), (7, 0.024, 0.8, "wf_bl"), (5, 0.014, 1.4, "wf_pu")):
                floret(bms, tuple(tip + n * 0.003), tuple(n), rr, mk, petals=m, w=0.7, lift=lf, seed=k)
            floret(bms, tuple(tip - n * 0.003), tuple(-n), 0.032, "wf_bl", petals=9, w=0.7, lift=-0.4, seed=k)
            revolve("CornCup", [(-0.016, 0.0), (-0.012, 0.0085), (0.0, 0.0095), (0.006, 0.006), (0.006, 0.0)], tuple(tip), "y", "wf_st", 10)
    bloom_out("Blossom", bms)
    bee = Vector((0.21, 0.385, -0.16))      # resting on a stem of its own
    sweep_tube("FlowerStem", [(0.2, -0.004, -0.15), (0.205, 0.2, -0.155), (0.21, 0.37, -0.16)], 0.0042, "wf_st", 7)
    for i, (d, r) in enumerate(((-0.018, 0.0115), (-0.009, 0.0145), (0.0, 0.0155), (0.009, 0.014), (0.018, 0.0105))):
        tb("Bee", (bee.x + d - 0.0048, bee.y, bee.z), (bee.x + d + 0.0048, bee.y, bee.z), r, "wf_ink" if i % 2 else "wf_y", 14)
    ball3("BeeHead", (bee.x - 0.029, bee.y, bee.z), 0.0105, "wf_ink", 12, rings=6)
    for s in (-1, 1):
        leaf3("BeeWing", (bee.x - 0.004, bee.y + 0.011, bee.z), 65 * s, 38, 0.032, 0.018, "wf_wing", 0.2, 0.1, n=4, t=0.002)
    with sub((-0.62, 0, -0.36), yaw=12, roll=5):
        board("SignPost", (0, -0.008, 0.01), (0, 0.22, 0.01), 0.022, 0.014, (0, 0, -1), "wf_w", None, 3)
        board("Sign", (-0.11, 0.2, 0), (0.11, 0.2, 0), 0.1, 0.01, (0, 0, -1), "wf_w", None, 4)
        text_mesh("SignText", "FREE HUGS", 0.026, lambda u, v, w: (-u, 0.221 + v, -0.005 - w), 0.0065, "wf_rdk", bold=0.05, res=2)
        text_mesh("SignText", "(FOR BEES)", 0.022, lambda u, v, w: (-u, 0.18 + v, -0.005 - w), 0.0065, "wf_ink", bold=0.05, res=2)
