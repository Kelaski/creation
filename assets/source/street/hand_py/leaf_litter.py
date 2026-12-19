# leaf_litter: leaves drifted into a heap, each one curled its own way, over a skin of rotted ones; twigs,
# acorns (one with a worm's door) and a bus ticket.
COLORS.update(roles({"ll_a": "caramel", "ll_b": "rust", "ll_c": "orange", "ll_d": "wood_dk", "ll_e": "red_dk", "ll_f": "moss", "ll_soil": "soil", "ll_tw": "wood_dk", "ll_ac": "wood", "ll_cap": "wood_dk", "ll_tk": "paper", "ll_ink": "navy", "bark": "wood_dk"}))


def leaf_litter():
    at()
    rnd = random.Random(2)
    blot("Rotted", (-0.08, -0.004, -0.05), 0.48, 0.36, 4, "ll_soil", 0.02, 0.4, 60, yaw=15)
    for k in range(190):
        q = math.sqrt(rnd.random()) * (1.0 if k < 110 else 0.6)
        a = rnd.uniform(0, 2 * math.pi)
        x, z = 0.9 * q * math.cos(a) - 0.05, 0.75 * q * math.sin(a)
        in_ = math.hypot((x + 0.08) / 0.5, (z + 0.05) / 0.38) < 1
        y = (0.024 if in_ else 0.012) + rnd.uniform(0, 0.026 if in_ else 0.006)
        L = rnd.uniform(0.08, 0.13)
        leaf3("Leaf", (x, y, z), rnd.uniform(0, 360), rnd.uniform(-2, 16), L, L * rnd.uniform(0.45, 0.75), rnd.choice(("ll_a", "ll_a", "ll_b", "ll_c", "ll_c", "ll_d", "ll_e", "ll_f")), rnd.uniform(0.2, 0.7), rnd.uniform(0.15, 0.45), n=4, t=0.003, wave=rnd.uniform(0, 0.08))
    for (x, z, yw, l, sd) in ((-0.5, 0.3, 30, 0.5, 1), (0.35, -0.35, -50, 0.42, 2), (0.25, 0.45, 100, 0.3, 3)):
        c, s = math.cos(math.radians(yw)), math.sin(math.radians(yw))
        limb3("Twig", [(x, 0.03, z), (x + c * l * 0.5, 0.042, z + s * l * 0.5 + 0.02), (x + c * l, 0.02, z + s * l)], 0.0095, 0.004, sd, "ll_tw", sides=8)
        limb3("Twig", [(x + c * l * 0.45, 0.04, z + s * l * 0.45 + 0.018), (x + c * l * 0.6 - s * 0.07, 0.048, z + s * l * 0.6 + c * 0.07)], 0.006, 0.003, sd + 9, "ll_tw", sides=7)
    for (x, z, yw) in ((-0.25, -0.42, 20), (-0.18, -0.47, 130), (0.5, 0.2, 250)):
        with sub((x, 0.02, z), yaw=yw, roll=78):
            revolve("Acorn", [(-0.028, 0.0), (-0.024, 0.005), (-0.014, 0.0135), (0.004, 0.0155), (0.008, 0.0)], (0, 0, 0), "y", "ll_ac", 16, sharp=70)
            revolve("AcornCap", [(0.0, 0.0), (0.0, 0.0182), (0.008, 0.0175), (0.015, 0.009), (0.016, 0.003), (0.026, 0.0025), (0.026, 0.0)], (0, 0, 0), "y", "ll_cap", 16, sharp=50)
    with sub((0.12, 0.056, -0.1), yaw=25, roll=6):
        rb("Ticket", -0.05, 0.05, -0.002, 0.002, -0.025, 0.025, 0.001, "ll_tk")
        text_mesh("TicketText", "ONE WAY", 0.019, lambda u, v, w: (-u, 0.002 + w, v), 0.0065, "ll_ink", bold=0.04, res=1)
