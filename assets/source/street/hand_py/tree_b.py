# tree_b: the leaning maple. Wind has pushed it over for sixty years; two trunks from one root, an
# abandoned tree house that never got past its steps, a flying saucer toy stuck out of reach, autumn early.
COLORS.update(roles({"bark": "wood", "leaf_dk": "red_dk", "leaf": "rust", "leaf_lt": "orange", "tb_moss": "moss", "tb_w": "wood_lt", "tb_g": "stone_dk", "tb_wh": "paper", "tb_red": "red_dk", "tb_ink": "black", "tb_disc": "blue", "tb_lf": "orange", "tb_lf2": "red_dk", "tb_rope": "wall_cream", "cream": "wall_cream", "beige": "red_dk"}))


def tree_b():
    at()
    limb3("Trunk", [(0, -0.015, 0), (-0.02, 0.5, 0.0), (0.04, 1.3, 0.0), (0.16, 2.2, 0.04), (0.4, 3.1, 0.08), (0.75, 4.1, 0.1)], 0.22, 0.06, 5, sides=26, ridge=0.06, k=8, flare=[(0, 0.2), (70, 0.3), (140, 0.24), (195, 0.38), (285, 0.3)], flare_h=0.18, moss="tb_moss", moss_at=0.3)
    limb3("Trunk", [(-0.03, 0.8, 0.02), (-0.17, 1.3, 0.1), (-0.28, 2.0, 0.2), (-0.35, 2.9, 0.28), (-0.2, 3.9, 0.3)], 0.14, 0.04, 8, sides=20, ridge=0.07, k=6)
    for (P, r, sd) in (([(0.16, 2.2, 0.04), (0.45, 2.65, -0.3), (0.85, 3.05, -0.7)], 0.075, 1), ([(0.3, 2.75, 0.06), (0.75, 3.1, 0.4), (1.2, 3.35, 0.7)], 0.065, 2), ([(-0.32, 2.5, 0.24), (-0.75, 2.95, 0.4), (-1.15, 3.25, 0.5)], 0.06, 3), ([(-0.34, 2.8, 0.27), (-0.6, 3.2, -0.25), (-0.75, 3.5, -0.7)], 0.055, 4)):
        limb3("Limb", P, r, 0.022, 40 + sd, sides=12, ridge=0.07)
    # a dead snag on the windward side
    limb3("Snag", [(0.02, 1.7, 0.0), (-0.12, 1.98, -0.28), (-0.22, 2.12, -0.5)], 0.05, 0.026, 50, sides=12)
    for (x, y, z) in ((-0.2, 2.16, -0.54), (-0.235, 2.135, -0.555), (-0.245, 2.17, -0.53)):
        tb("SnagSplint", (-0.215, 2.11, -0.48), (x, y, z), 0.016, "tb_w", 8, r1=0.002)
    # the steps: five boards, then nothing
    for k, (y, rl, ln, gone) in enumerate(((0.42, 3, 0.4, 0), (0.78, -5, 0.44, 0), (1.14, 2, 0.38, 0), (1.5, -24, 0.4, 1), (1.86, 4, 0.36, 0))):
        x = (0.0, 0.01, 0.03, 0.06, 0.11)[k]
        with sub((x, y, -0.225 + 0.016 * (k > 2) + 0.03 * (k > 3)), roll=rl):
            board("Step", (-ln / 2, 0, 0), (ln / 2, 0, 0), 0.085, 0.034, (0, 0, -1), "tb_w", "tb_g", 60 + k, 0.0, nails=(ln / 2 - 0.06, ln / 2 + 0.06) if not gone else (ln / 2 - 0.05,))
    with sub((0.15, 2.22, -0.21), roll=-7):
        board("Notice", (-0.23, 0, 0), (0.23, 0, 0), 0.2, 0.022, (0, 0, -1), "tb_w", "tb_g", 71, -0.1, nails=(0.215, 0.245))
        text_mesh("NoticeText", "TREE HOUSE", 0.05, lambda u, v, w: (-u, 0.042 + v, -0.011 - w), 0.0065, "tb_red", bold=0.05, res=2)
        text_mesh("NoticeText", "HOUSE SOLD", 0.032, lambda u, v, w: (-u, -0.018 + v, -0.011 - w), 0.0065, "tb_ink", bold=0.05, res=2)
        text_mesh("NoticeText", "SEPARATELY", 0.032, lambda u, v, w: (-u, -0.062 + v, -0.011 - w), 0.0065, "tb_ink", bold=0.05, res=2)
    # rope for the swing that wore through
    sweep_tube("SwingRope", [(0.86 + 0.03 * math.cos(t), 3.03 + 0.04 * math.sin(t), -0.68) for t in [2 * math.pi * i / 12 for i in range(12)]], 0.011, "tb_rope", 8, closed=True)
    sweep_tube("SwingRope", [(0.86, 3.0, -0.68), (0.865, 2.7, -0.68), (0.85, 2.42, -0.675)], 0.0105, "tb_rope", 8)
    for k in range(5):
        tb("SwingFray", (0.85, 2.425, -0.675), (0.85 + 0.03 * math.cos(k * 1.26), 2.36, -0.675 + 0.03 * math.sin(k * 1.26)), 0.004, "tb_rope", 6, r1=0.0015)
    foliage("Crown", [((0.35, 3.95, 0.08), (1.15, 0.8, 1.05)), ((1.25, 3.75, 0.5), (0.8, 0.55, 0.72)), ((1.15, 3.65, -0.62), (0.82, 0.55, 0.75)), ((0.3, 3.55, 1.05), (0.75, 0.5, 0.7)), ((0.15, 3.5, -1.0), (0.78, 0.52, 0.72)),
                      ((-0.85, 3.55, 0.55), (0.78, 0.55, 0.7)), ((-0.85, 3.7, -0.5), (0.75, 0.55, 0.72)), ((0.75, 4.55, 0.1), (0.8, 0.5, 0.75)), ((-0.1, 4.4, 0.1), (0.75, 0.5, 0.7))], 171, L=0.2, W=0.165, dens=92, fold=0.3, hang=0.6)
    with sub((-0.9, 4.1, 0.25), yaw=30, roll=24):
        revolve("Saucer", [(0.0, 0.0), (0.0, 0.115), (-0.012, 0.13), (-0.004, 0.137), (0.012, 0.13), (0.03, 0.09), (0.034, 0.0)], (0, 0, 0), "y", "tb_disc", 32)
        hoop("SaucerBand", [(0.026, 0.06), (0.026, 0.075), (0.039, 0.073), (0.041, 0.062)], (0, 0, 0), "y", "tb_wh", 28)
    toadstools([(-0.42, -0.25, 0.07), (-0.5, -0.2, 0.05)], 5)
    for k in range(22):
        a = k * 2.4
        r = 0.5 + 0.055 * k
        leaf3("FallenLeaf", (r * math.cos(a), 0.022 + 0.004 * (k % 3), r * math.sin(a)), a * 70, 5, 0.1, 0.075, "tb_lf" if k % 3 else "tb_lf2", 0.4, 0.3, n=4)
    recenter(2.3, 3.4)
    col_parts([[(0.25 * math.cos(2 * math.pi * i / 12), y, 0.25 * math.sin(2 * math.pi * i / 12)) for y in (0.0, 3.2) for i in range(12)]])
