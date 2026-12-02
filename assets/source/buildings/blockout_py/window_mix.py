# Which windows of a building are broken open and which stay boarded (decision 2026-12-01: about
# half open, each window rolling on its own so open and boarded mix across every side).
# exec() it from a building's generator, after lib.py / detail.py.
import random as _wm_random

OPEN_SHARE = 0.5


def mix_windows(slots, seed, share=OPEN_SHARE, closed=(), opened=()):
    """The open subset of `slots` (window keys, in a fixed order). Every slot rolls once from
    `seed`, whether or not it is forced, so forcing one closed (a fairness fix: it opened a long
    sightline onto a spawn or zone) never reshuffles the others. `closed` keys stay boarded,
    `opened` keys open whatever they roll."""
    r = _wm_random.Random(seed)
    out = []
    for k in slots:
        roll = r.random()
        if k in opened or (roll < share and k not in closed):
            out.append(k)
    return out
