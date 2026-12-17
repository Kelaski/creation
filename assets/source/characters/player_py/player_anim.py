# Player animation clips (docs/decisions/2026-12-08-player-animations.md): keyframed by this
# script, exported inside player.glb, blended in Godot by PlayerAnimator. exec'd by player_model.py.
#
# Everything here is in Godot player space (x = the player's right, y up, facing -Z, feet at the
# origin). The game skeleton has 17 bones whose rest orientations are all the same, so a bone's
# pose is just "its turn from rest" (a 3x3) and the joint it turns about. Legs and arms are solved
# with two-bone IK from foot and hand targets, so a clip is written as: where the hips are and how
# they lean, how the spine bends, and where the feet and hands go.
#
# Style: snappy and exaggerated (TF2): big swings, a forward lean in the run, poses that read as
# silhouettes. Clips play in place (no root motion); PlayerAnimator scales their speed to the
# player's. The run's two steps take RUN_T so a step lands every PlayerSounds.STEP_LEN at sprint.
#
# In Godot the arms are re-aimed at the held gun every frame (PlayerAnimator), so the arms here
# only matter where a clip takes a hand off the gun (mantle, ability poses).
import math
from mathutils import Vector, Matrix

FPS = 30
BONES = [("hips", None), ("spine", "hips"), ("chest", "spine"), ("neck", "chest"), ("head", "neck")]
for _s in ("r", "l"):
    BONES += [("upperarm_" + _s, "chest"), ("forearm_" + _s, "upperarm_" + _s), ("hand_" + _s, "forearm_" + _s),
              ("thigh_" + _s, "hips"), ("shin_" + _s, "thigh_" + _s), ("foot_" + _s, "shin_" + _s)]
PARENT = dict(BONES)
SPRINT = 7.4  # MoveTuning.sprint
STEP_LEN = 2.2  # PlayerSounds.STEP_LEN
RUN_T = 2.0 * STEP_LEN / SPRINT  # s for the run's two steps
CROUCH_SPEED = 2.8  # MoveTuning.crouch_speed
CROUCH_T = 0.56
I3 = Matrix.Identity(3)
FWD = Vector((0.0, 0.0, -1.0))
UP = Vector((0.0, 1.0, 0.0))


def lean(deg):
    """Tips the top forward (toward -Z)."""
    return Matrix.Rotation(math.radians(-deg), 3, "X")


def yaw(deg):
    """Turns left (counter-clockwise seen from above)."""
    return Matrix.Rotation(math.radians(deg), 3, "Y")


def roll(deg):
    """Tips the top to the player's right (+X)."""
    return Matrix.Rotation(math.radians(-deg), 3, "Z")


def toward(direction, deg):
    """Tips the top toward a level direction."""
    d = Vector((direction.x, 0.0, direction.z))
    if d.length < 1e-6 or abs(deg) < 1e-6:
        return I3.copy()
    return Matrix.Rotation(math.radians(deg), 3, UP.cross(d.normalized()))


def _frame(d, pole):
    n = pole - d * pole.dot(d)
    if n.length < 1e-6:
        n = Vector((1.0, 0.0, 0.0)) - d * d.x
    n.normalize()
    c = d.cross(n)
    return Matrix(((d.x, n.x, c.x), (d.y, n.y, c.y), (d.z, n.z, c.z)))


def ik2(root, target, l1, l2, pole, d1_rest, d2_rest, pole_rest):
    """Two-bone IK: the turns from rest of the upper and lower bone, the middle joint and the end
    actually reached (the target, pulled in if it is out of reach)."""
    v = target - root
    dist = max(min(v.length, l1 + l2 - 1e-4), abs(l1 - l2) + 1e-4)
    u = v.normalized() if v.length > 1e-6 else Vector((0.0, -1.0, 0.0))
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2.0 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    n = pole - u * pole.dot(u)
    if n.length < 1e-6:
        n = FWD - u * FWD.dot(u)
    n.normalize()
    mid = root + u * a + n * h
    end = root + u * dist
    f0a = _frame(d1_rest, pole_rest)
    f0b = _frame(d2_rest, pole_rest)
    g1 = _frame((mid - root).normalized(), n) @ f0a.transposed()
    g2 = _frame((end - mid).normalized(), n) @ f0b.transposed()
    return g1, g2, mid, end


class Rig:
    """The rest skeleton: joint places (Godot space) and what the IK needs from them."""

    def __init__(self, joints, hold):
        self.J = {k: Vector(v) for k, v in joints.items()}
        self.hold = {k: Vector(v) for k, v in hold.items()}  # wrist_r, wrist_l: the standing two-handed hold
        self.len = {}
        self.dir = {}
        for s in ("r", "l"):
            for a, b, c in (("thigh_", "shin_", "foot_"), ("upperarm_", "forearm_", "hand_")):
                A, B, C = self.J[a + s], self.J[b + s], self.J[c + s]
                self.len[a + s] = (B - A).length
                self.len[b + s] = (C - B).length
                self.dir[a + s] = (B - A).normalized()
                self.dir[b + s] = (C - B).normalized()
            sh, el, wr = self.J["upperarm_" + s], self.J["forearm_" + s], self.J["hand_" + s]
            u = (wr - sh).normalized()
            p = (el - sh) - u * (el - sh).dot(u)
            self.dir["elbow_" + s] = p.normalized() if p.length > 0.005 else Vector((0.0, -0.3, 1.0)).normalized()
        self.hip_y = self.J["hips"].y
        self.ankle = {s: self.J["foot_" + s].copy() for s in ("r", "l")}

    def solve(self, P):
        """P: hips (Vector), hips_R, spine_R, chest_R, neck_R, head_R (3x3 turns; the spine's are
        relative to the bone below), head_level (True: the head ignores the body's lean), foot_r /
        foot_l (ankle Vectors), foot_R_r / foot_R_l, knee_r / knee_l (pole directions), hand_r /
        hand_l (wrist Vectors in the chest's rest space: they ride the chest), elbow_r / elbow_l,
        hand_R_r / hand_R_l (relative to the chest). Returns bone -> (turn from rest, joint)."""
        J = self.J
        out = {}
        gh = P.get("hips_R", I3)
        ph = P.get("hips", J["hips"])
        out["hips"] = (gh, ph)
        g, p = gh, ph
        for b in ("spine", "chest", "neck", "head"):
            p = p + g @ (J[b] - J[PARENT[b]])
            g = g @ P.get(b + "_R", I3)
            if b == "head" and P.get("head_level", True):
                g = P.get("head_R", I3)
            out[b] = (g, p)
        gc, pc = out["chest"]
        for s in ("r", "l"):
            sx = 1.0 if s == "r" else -1.0
            root = ph + gh @ (J["thigh_" + s] - J["hips"])
            tgt = P.get("foot_" + s, self.ankle[s])
            pole = P.get("knee_" + s, Vector((0.12 * sx, 0.0, -1.0)))
            g1, g2, mid, end = ik2(root, tgt, self.len["thigh_" + s], self.len["shin_" + s], gh @ pole if P.get("knee_local") else pole,
                                   self.dir["thigh_" + s], self.dir["shin_" + s], FWD)
            out["thigh_" + s] = (g1, root)
            out["shin_" + s] = (g2, mid)
            out["foot_" + s] = (P.get("foot_R_" + s, I3), end)
            root = pc + gc @ (J["upperarm_" + s] - J["chest"])
            tgt = pc + gc @ (P.get("hand_" + s, self.hold["wrist_" + s]) - J["chest"])
            pole = gc @ P.get("elbow_" + s, self.dir["elbow_" + s])
            g1, g2, mid, end = ik2(root, tgt, self.len["upperarm_" + s], self.len["forearm_" + s], pole,
                                   self.dir["upperarm_" + s], self.dir["forearm_" + s], self.dir["elbow_" + s])
            out["upperarm_" + s] = (g1, root)
            out["forearm_" + s] = (g2, mid)
            out["hand_" + s] = (gc @ P.get("hand_R_" + s, I3) if "hand_R_" + s in P else g2, end)
        return out


def ease(u):
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, t):
    return a + (b - a) * t


def _mixv(a, b, t):
    return a.lerp(b, t)


def _mixm(a, b, t):
    return a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()


def mix(Pa, Pb, t):
    """A pose between two poses."""
    out = {}
    for k in set(Pa) | set(Pb):
        a, b = Pa.get(k), Pb.get(k)
        if a is None or b is None or isinstance(a, bool):
            out[k] = b if (a is None or t >= 0.5) else a
        elif isinstance(a, Matrix):
            out[k] = _mixm(a, b, t)
        else:
            out[k] = _mixv(a, b, t)
    return out


# ---------------------------------------------------------------------------------------- poses

def _full(rig, P):
    """Fills in every key mix() needs, from the rest pose."""
    base = {"hips": rig.J["hips"].copy(), "hips_R": I3.copy(), "spine_R": I3.copy(), "chest_R": I3.copy(),
            "neck_R": I3.copy(), "head_R": I3.copy()}
    for s in ("r", "l"):
        sx = 1.0 if s == "r" else -1.0
        base["foot_" + s] = rig.ankle[s].copy()
        base["foot_R_" + s] = I3.copy()
        base["knee_" + s] = Vector((0.12 * sx, 0.0, -1.0))
        base["hand_" + s] = rig.hold["wrist_" + s].copy()
        base["elbow_" + s] = rig.dir["elbow_" + s].copy()
    base.update(P)
    return base


def keys(rig, t, ks):
    """The pose at t through key poses [(t, pose)], easing out of each into the next."""
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1:
            return mix(_full(rig, a), _full(rig, b), ease(max(0.0, (t - t0) / (t1 - t0))))
    return _full(rig, ks[-1][1])


def in_reach(rig, P, slack=0.015):
    """Pulls each foot in to where its leg can get to (slack: what the knee keeps bent, m)."""
    g, h = P["hips_R"], P["hips"]
    for s in ("r", "l"):
        root = h + g @ (rig.J["thigh_" + s] - rig.J["hips"])
        far = rig.len["thigh_" + s] + rig.len["shin_" + s] - slack
        d = P["foot_" + s] - root
        if d.length > far:
            P["foot_" + s] = root + d * (far / d.length)
    return P


def idle(rig, t):
    """Standing ready, like a boxer between rounds: the left foot ahead, the knees loose, the weight
    rolling from one leg to the other while the chest fills and sinks."""
    c = 2.0 * math.pi * t
    side = math.sin(c)
    b = 0.5 - 0.5 * math.cos(2.0 * c)  # two breaths a loop
    ar, al = rig.ankle["r"], rig.ankle["l"]
    return _full(rig, {
        "hips": Vector((0.028 * side, rig.hip_y - 0.065 - 0.012 * b, 0.02)),
        "hips_R": lean(5.0) @ yaw(-14.0) @ roll(-2.0 * side),
        "spine_R": yaw(6.0) @ lean(1.5 * b) @ roll(1.5 * side),
        "chest_R": yaw(8.0) @ lean(-1.0 - 1.0 * b) @ roll(1.0 * side),
        "foot_r": Vector((ar.x + 0.045, ar.y, ar.z + 0.15)),
        "foot_R_r": yaw(-28.0),
        "knee_r": Vector((0.50, 0.0, -1.0)),
        "foot_l": Vector((al.x - 0.035, al.y, al.z - 0.13)),
        "foot_R_l": yaw(6.0),
        "knee_l": Vector((-0.22, 0.0, -1.0)),
    })


def step_cycle(rig, t, d, hip_y, stride, lift, bob, lean_deg, twist, sway, stance, sep=1.0, hips_R0=None,
               hips_z=0.0, kick=1.0, face=30.0):
    """One frame of a two-step cycle moving along d (x right, y forward): the stance foot rides
    back under the body, the swing foot arcs forward; the hips bob, sway and twist with it."""
    d3 = Vector((d[0], 0.0, -d[1]))
    P = {}
    for s, off in (("r", 0.0), ("l", 0.5)):
        sx = 1.0 if s == "r" else -1.0
        ph = (t + off) % 1.0
        a0 = rig.ankle[s]
        if ph < stance:
            u = ph / stance
            along = stride * (0.5 - u)
            y = 0.0
            pitch = 14.0 * max(0.0, 1.0 - u / 0.2) - 30.0 * max(0.0, (u - 0.75) / 0.25)  # heel strike .. heel lift
        else:
            u = (ph - stance) / (1.0 - stance)
            along = stride * (-0.5 + ease(u))
            y = lift * math.sin(math.pi * u ** 0.75)
            pitch = lerp(-30.0 - 35.0 * kick * math.sin(math.pi * min(u / 0.55, 1.0)), 14.0, ease(max(0.0, (u - 0.55) / 0.45)))
        P["foot_" + s] = Vector((a0.x * sep, a0.y + y, a0.z + hips_z)) + d3 * along
        P["foot_R_" + s] = lean(-pitch * d[1])  # toes up = leaning back
        P["knee_" + s] = Vector((0.14 * sx + 0.35 * d[0], 0.0, -1.0))
    c = 2.0 * math.pi * (t - stance * 0.5)
    yaw_h = twist * math.cos(2.0 * math.pi * t) * d[1] - face * d[0] * d[1]
    P["hips"] = Vector((sway * math.cos(c), hip_y - bob * math.cos(2.0 * c), hips_z))
    base = hips_R0 if hips_R0 is not None else I3
    P["hips_R"] = toward(d3, lean_deg) @ yaw(yaw_h) @ base
    P["spine_R"] = yaw(-yaw_h * 0.5) @ lean(-lean_deg * 0.25 * d[1])
    P["chest_R"] = yaw(-yaw_h * 0.5 - 0.3 * twist * math.cos(2.0 * math.pi * t) * d[1])
    return P


# The foot in the air, from toe-off to touchdown: (share of the swing, along the stride (TOE_OFF ..
# LANDING), height (m), pitch (degrees, toes up)): heel whipped up behind, the knee driven through
# high, the shin thrown out ahead, then clawed back onto the ground.
LANDING = 0.42  # shares of the stride ahead of the hips where a foot lands...
TOE_OFF = LANDING - 1.0  # ...and behind them where it leaves
SWING = [(0.0, TOE_OFF, 0.10, -52.0), (0.22, -0.62, 0.36, -92.0), (0.48, 0.06, 0.40, -62.0), (0.74, 0.60, 0.25, -8.0),
         (0.90, 0.60, 0.08, 14.0), (1.0, LANDING, 0.0, 8.0)]


def _swing(u):
    """SWING at u, through its keys in one smooth curve."""
    k = SWING
    i = max(j for j in range(len(k) - 1) if k[j][0] <= u)
    p0, p1, p2, p3 = k[max(i - 1, 0)], k[i], k[i + 1], k[min(i + 2, len(k) - 1)]
    h = p2[0] - p1[0]
    x = (u - p1[0]) / h
    out = []
    for c in (1, 2, 3):
        m1 = (p2[c] - p0[c]) / (p2[0] - p0[0]) * h
        m2 = (p3[c] - p1[c]) / (p3[0] - p1[0]) * h
        out.append((2 * x ** 3 - 3 * x ** 2 + 1) * p1[c] + (x ** 3 - 2 * x ** 2 + x) * m1
                   + (-2 * x ** 3 + 3 * x ** 2) * p2[c] + (x ** 3 - x ** 2) * m2)
    return out


def run_cycle(rig, t, d):
    """A bounding sprint: a short hard push, then both feet off the ground. The planted foot travels
    back at the sprint's own speed, so it doesn't skate; the hips sink into each landing and fly
    over the top, rolling and twisting against the shoulders."""
    f, back, side = max(d[1], 0.0), max(-d[1], 0.0), abs(d[0])
    d3 = Vector((d[0], 0.0, -d[1]))
    stance = lerp(0.135, 0.18, f)  # sideways and back: shorter steps, not splits
    stride = SPRINT * RUN_T * stance  # what the ground travels under a planted foot
    high = lerp(0.62, 1.0, f)
    P = {}
    for s, off in (("r", 0.0), ("l", 0.5)):
        sx = 1.0 if s == "r" else -1.0
        ph = (t + off) % 1.0
        a0 = rig.ankle[s]
        if ph < stance:
            u = ph / stance
            along = LANDING - u
            heel = ease(max(0.0, (u - 0.35) / 0.65))
            pitch = 8.0 * max(0.0, 1.0 - u / 0.25) - 52.0 * heel
            y = 0.10 * heel
        else:
            along, y, pitch = _swing((ph - stance) / (1.0 - stance))
            along = lerp(max(min(along, 0.5), TOE_OFF), along, f)
            y = y if y < 0.10 else 0.10 + (y - 0.10) * high
        sep = lerp(0.95, 0.62, f)
        P["foot_" + s] = Vector((a0.x * sep, a0.y + y, a0.z + 0.09 * sx * d[0])) + d3 * (along * stride)  # strafing, the far leg passes in front
        # Going backward the foot lands on its toes and the shin doesn't whip.
        P["foot_R_" + s] = yaw(-30.0 * d[0]) @ lean(-pitch * (d[1] if d[1] >= 0.0 else -0.35 * back))
        P["knee_" + s] = Vector((0.16 * sx + 0.45 * d[0], 0.0, -1.0))
    w = math.cos(2.0 * math.pi * t)  # 1 as the right foot lands ahead, -1 as the left does
    c = 2.0 * math.pi * (t - stance * 0.5)
    bob = lerp(0.035, 0.05, f)
    twist = 16.0 * f - 10.0 * back
    face = -38.0 * d[0] * (1.0 if d[1] >= -0.01 else -0.6)  # the hips half turn to where a strafe goes
    P["hips"] = Vector((0.03 * math.cos(c), rig.hip_y - 0.115 - bob * math.cos(2.0 * c), 0.02 * f))
    P["hips_R"] = toward(d3, 18.0 * f + 9.0 * side * (1.0 - f) + 5.0 * back) @ yaw(twist * w + face) @ roll(5.0 * math.cos(c))
    P["spine_R"] = yaw(-face * 0.5 - twist * 0.6 * w) @ lean(-3.0 * f + 7.0 * back) @ roll(-4.0 * math.cos(c))
    P["chest_R"] = yaw(-face * 0.5 - twist * 0.95 * w) @ lean(4.0 * math.cos(2.0 * c)) @ roll(-5.0 * math.cos(c))
    return _full(rig, P)


def _crouch_base(rig):
    """The crouched hitbox pose (player_model.py's CROUCH_* numbers): hips low and back, the body
    leaning forward about them, head level."""
    az = rig.ankle["r"].z
    return {"hips": Vector((0.0, CROUCH_HIP_Y, az + CROUCH_HIP_BACK)), "hips_R": lean(CROUCH_LEAN_DEG)}


def crouch_idle(rig, t):
    """Coiled low: the left foot ahead and flat, the right up on its ball, the weight creeping from one
    to the other, ready to go either way."""
    c = 2.0 * math.pi * t
    side = math.sin(c)
    b = 0.5 - 0.5 * math.cos(2.0 * c)
    P = _crouch_base(rig)
    ar, al = rig.ankle["r"], rig.ankle["l"]
    P["hips"] = P["hips"] + Vector((0.02 * side, -0.008 * b, 0.0))
    P["hips_R"] = roll(-3.0 * side) @ P["hips_R"]
    P["spine_R"] = lean(2.0 * b) @ roll(1.5 * side)
    P["chest_R"] = roll(2.0 * side)
    P["foot_r"] = Vector((ar.x + 0.02, ar.y + 0.05, ar.z + 0.11))
    P["foot_R_r"] = yaw(-14.0) @ lean(28.0)
    P["knee_r"] = Vector((0.45, 0.0, -1.0))
    P["foot_l"] = Vector((al.x - 0.03, al.y, al.z - 0.09))
    P["foot_R_l"] = yaw(8.0)
    P["knee_l"] = Vector((-0.30, 0.0, -1.0))
    return _full(rig, P)


def crouch_walk(rig, t, d):
    """A low scurry: quick flat steps that don't skate, the hips rolling over each planted foot and
    the shoulders working against them while the gun stays level."""
    base = _crouch_base(rig)
    d3 = Vector((d[0], 0.0, -d[1]))
    stance = 0.46
    stride = CROUCH_SPEED * CROUCH_T * stance
    P = {}
    for s, off in (("r", 0.0), ("l", 0.5)):
        sx = 1.0 if s == "r" else -1.0
        ph = (t + off) % 1.0
        a0 = rig.ankle[s]
        if ph < stance:
            u = ph / stance
            along, heel = 0.5 - u, ease(max(0.0, (u - 0.55) / 0.45))
            y, pitch = 0.06 * heel, 12.0 * max(0.0, 1.0 - u / 0.25) - 34.0 * heel
        else:
            u = (ph - stance) / (1.0 - stance)
            along = -0.5 + ease(u)
            y = 0.06 * (1.0 - ease(u)) + 0.11 * math.sin(math.pi * u)
            pitch = lerp(-34.0, 12.0, ease(u))
        P["foot_" + s] = Vector((a0.x * 1.05, a0.y + y, a0.z + 0.07 * sx * d[0])) + d3 * (along * stride)
        P["foot_R_" + s] = yaw(-22.0 * d[0]) @ lean(-pitch * (d[1] if d[1] >= 0.0 else 0.5 * d[1]))
        P["knee_" + s] = Vector((0.30 * sx + 0.35 * d[0], 0.0, -1.0))
    w = math.cos(2.0 * math.pi * t)
    c = 2.0 * math.pi * (t - stance * 0.5)
    face = -20.0 * d[0] * (1.0 if d[1] >= -0.01 else -0.6)
    P["hips"] = base["hips"] + Vector((0.03 * math.cos(c), -0.014 * math.cos(2.0 * c), 0.0))
    P["hips_R"] = yaw(9.0 * d[1] * w + face) @ roll(5.0 * math.cos(c)) @ base["hips_R"]
    P["spine_R"] = yaw(-face * 0.5 - 6.0 * d[1] * w) @ roll(-3.0 * math.cos(c))
    P["chest_R"] = yaw(-face * 0.5 - 8.0 * d[1] * w) @ roll(-4.0 * math.cos(c))
    return _full(rig, P)


def slide(rig, t):
    """A baseball slide: thrown back onto one hip, the lead leg shot straight out with its heel down,
    the other folded under, the chest curled up to keep the gun on target. It all rattles along."""
    c = 2.0 * math.pi * t
    w = math.sin(c)
    buzz = math.sin(4.0 * c)  # the ground shaking the legs
    az = rig.ankle["r"].z
    return in_reach(rig, _full(rig, {
        "hips": Vector((0.05, 0.105 + 0.004 * buzz, az + 0.22)),
        "hips_R": lean(-46.0 + 1.5 * w) @ yaw(-16.0) @ roll(14.0),
        "spine_R": lean(27.0) @ yaw(8.0) @ roll(-6.0),
        "chest_R": lean(29.0 + 2.0 * w) @ yaw(8.0) @ roll(-6.0),
        "foot_l": Vector((-0.13, 0.072 + 0.008 * buzz, az - 0.62)),
        "foot_R_l": lean(-42.0 + 4.0 * buzz) @ yaw(10.0),
        "knee_l": Vector((-0.20, 1.0, -0.2)),
        "foot_r": Vector((0.06, 0.09, az - 0.10)),
        "foot_R_r": yaw(-50.0) @ roll(38.0),
        "knee_r": Vector((1.0, 0.55, -0.7)),
    }))


def jump(rig, t):
    """Off the ground: squashed, stretched out long through the toes, then the lead knee punched up
    high and the back leg whipped behind."""
    az = rig.ankle["r"].z
    squash = {"hips": Vector((0.0, rig.hip_y - 0.22, 0.04)), "hips_R": lean(22.0), "spine_R": lean(8.0),
              "knee_r": Vector((0.35, 0.0, -1.0)), "knee_l": Vector((-0.35, 0.0, -1.0))}
    stretch = {
        "hips": Vector((0.0, rig.hip_y + 0.05, -0.03)), "hips_R": lean(4.0), "spine_R": lean(-9.0), "chest_R": lean(-7.0),
        "foot_r": Vector((0.10, 0.10, az + 0.04)), "foot_R_r": lean(48.0),
        "foot_l": Vector((-0.11, 0.12, az + 0.20)), "foot_R_l": lean(62.0),
    }
    drive = {
        "hips": Vector((0.0, rig.hip_y + 0.03, 0.0)), "hips_R": lean(8.0) @ yaw(14.0), "spine_R": lean(-5.0) @ yaw(-6.0),
        "chest_R": lean(-3.0) @ yaw(-8.0),
        "foot_r": Vector((0.13, 0.55, az - 0.26)), "foot_R_r": lean(-22.0), "knee_r": Vector((0.22, 0.3, -1.0)),
        "foot_l": Vector((-0.13, 0.30, az + 0.46)), "foot_R_l": lean(66.0), "knee_l": Vector((-0.12, -0.4, -1.0)),
    }
    return in_reach(rig, keys(rig, t, [(0.0, squash), (0.22, stretch), (0.70, drive), (1.0, drive)]))


def fall(rig, t):
    """Dropping: the legs wide and pedaling for balance, the hips rocking over them, looking for the
    ground."""
    c = 2.0 * math.pi * t
    w, v = math.sin(c), math.cos(c)
    az = rig.ankle["r"].z
    return in_reach(rig, _full(rig, {
        "hips": Vector((0.0, rig.hip_y + 0.01, 0.0)),
        "hips_R": lean(12.0) @ yaw(9.0 * w) @ roll(4.0 * v),
        "spine_R": lean(-8.0) @ yaw(-4.0 * w) @ roll(-3.0 * v),
        "chest_R": lean(-4.0) @ yaw(-5.0 * w),
        "foot_r": Vector((0.23, 0.27 + 0.09 * v, az - 0.12 - 0.17 * w)),
        "foot_R_r": lean(-8.0 + 22.0 * w),
        "foot_l": Vector((-0.23, 0.23 - 0.09 * v, az + 0.06 + 0.17 * w)),
        "foot_R_l": lean(14.0 - 22.0 * w),
        "knee_r": Vector((0.45, 0.0, -1.0)),
        "knee_l": Vector((-0.45, 0.0, -1.0)),
    }))


def land(rig, t):
    """A landing: slammed down into a wide squat in a few frames, held a beat, then sprung back up a
    little past standing (plays over whatever follows)."""
    stand = idle(rig, 0.0)
    ar, al = rig.ankle["r"], rig.ankle["l"]
    squat = {
        "hips": Vector((0.0, rig.hip_y - 0.40, 0.10)), "hips_R": lean(36.0) @ yaw(-10.0), "spine_R": lean(12.0) @ yaw(5.0),
        "chest_R": lean(4.0) @ yaw(5.0),
        "foot_r": Vector((ar.x + 0.10, ar.y, ar.z + 0.12)), "foot_R_r": yaw(-30.0), "knee_r": Vector((0.75, 0.0, -1.0)),
        "foot_l": Vector((al.x - 0.09, al.y, al.z - 0.12)), "foot_R_l": yaw(18.0), "knee_l": Vector((-0.60, 0.0, -1.0)),
    }
    over = dict(stand)
    over["hips"] = stand["hips"] + Vector((0.0, 0.03, -0.01))
    over["hips_R"] = lean(0.0) @ yaw(-14.0)
    return in_reach(rig, keys(rig, t, [(0.0, stand), (0.16, squat), (0.30, squat), (0.80, over), (1.0, stand)]))


def wallrun(rig, t, side):
    """Sprinting along a wall on `side` (+1 right): the run's own whip and drive, with the feet planted
    flat on the wall, the body hung out away from it and the chest righted over the gun."""
    P = run_cycle(rig, t, (0.0, 1.0))
    P["hips_R"] = roll(-32.0 * side) @ P["hips_R"]
    P["hips"] = P["hips"] + Vector((-0.14 * side, 0.03, 0.0))
    for s in ("r", "l"):
        sx = 1.0 if s == "r" else -1.0
        f = P["foot_" + s]
        lift = f.y - rig.ankle[s].y  # off the ground in the run: off the wall here
        P["foot_" + s] = Vector((side * (0.36 - 0.55 * lift), rig.ankle[s].y + 0.20 + 0.45 * lift + 0.07 * sx * side, f.z))
        P["foot_R_" + s] = roll(-58.0 * side) @ P["foot_R_" + s]
        P["knee_" + s] = Vector((-0.35 * side + 0.15 * sx, 0.35, -1.0))
    P["spine_R"] = roll(13.0 * side) @ P["spine_R"]
    P["chest_R"] = roll(12.0 * side) @ P["chest_R"]
    return in_reach(rig, P)


def walljump(rig, t):
    """Kicking off a wall: coiled against it, both legs shot out long behind, then snapped up into a
    tuck with the hips twisting round."""
    az = rig.ankle["r"].z
    coil = {"hips": Vector((0.0, rig.hip_y - 0.16, 0.06)), "hips_R": lean(24.0), "spine_R": lean(10.0),
            "foot_r": Vector((0.15, 0.22, az + 0.16)), "foot_R_r": lean(40.0), "knee_r": Vector((0.4, 0.0, -1.0)),
            "foot_l": Vector((-0.15, 0.28, az + 0.10)), "foot_R_l": lean(35.0), "knee_l": Vector((-0.4, 0.0, -1.0))}
    shot = {
        "hips": Vector((0.0, rig.hip_y + 0.05, -0.05)), "hips_R": lean(30.0), "spine_R": lean(-16.0), "chest_R": lean(-12.0),
        "foot_r": Vector((0.13, 0.16, az + 0.52)), "foot_R_r": lean(78.0),
        "foot_l": Vector((-0.14, 0.26, az + 0.56)), "foot_R_l": lean(80.0),
    }
    tuck = {
        "hips": Vector((0.0, rig.hip_y + 0.03, 0.0)), "hips_R": lean(16.0) @ yaw(22.0), "spine_R": lean(2.0) @ yaw(-10.0),
        "chest_R": yaw(-12.0),
        "foot_r": Vector((0.15, 0.56, az - 0.18)), "foot_R_r": lean(-14.0), "knee_r": Vector((0.35, 0.3, -1.0)),
        "foot_l": Vector((-0.17, 0.38, az + 0.16)), "foot_R_l": lean(38.0), "knee_l": Vector((-0.35, 0.0, -1.0)),
    }
    return in_reach(rig, keys(rig, t, [(0.0, coil), (0.25, shot), (0.40, shot), (0.85, tuck), (1.0, tuck)]))


def mantle(rig, t):
    """Up and over a ledge: the left hand slaps the top, the knees come up under the body, then
    the legs swing through to standing."""
    az = rig.ankle["r"].z
    jc = rig.J["chest"]
    reach = {
        "hips": Vector((0.0, rig.hip_y - 0.04, 0.03)),
        "hips_R": lean(20.0),
        "spine_R": lean(8.0),
        "hand_l": Vector((-0.20, jc.y + 0.30, -0.42)),
        "elbow_l": Vector((-0.6, -0.5, 0.2)),
        "foot_r": Vector((0.14, 0.08, az + 0.18)),
        "foot_R_r": lean(30.0),
        "foot_l": Vector((-0.14, 0.20, az - 0.10)),
        "foot_R_l": lean(-10.0),
    }
    pull = {
        "hips": Vector((0.0, rig.hip_y - 0.02, -0.02)),
        "hips_R": lean(34.0),
        "spine_R": lean(10.0),
        "hand_l": Vector((-0.22, jc.y - 0.28, -0.20)),
        "elbow_l": Vector((-0.7, 0.2, 0.6)),
        "foot_r": Vector((0.15, 0.46, az - 0.24)),
        "foot_R_r": lean(-25.0),
        "foot_l": Vector((-0.15, 0.34, az - 0.06)),
        "foot_R_l": lean(-5.0),
        "knee_r": Vector((0.35, 0.0, -1.0)),
        "knee_l": Vector((-0.35, 0.0, -1.0)),
    }
    over = {
        "hips": Vector((0.0, rig.hip_y - 0.10, 0.02)),
        "hips_R": lean(14.0),
        "spine_R": lean(4.0),
        "foot_r": Vector((0.15, 0.10, az - 0.26)),
        "foot_R_r": lean(-10.0),
        "foot_l": Vector((-0.16, 0.0, az + 0.10)),
    }
    if t < 0.45:
        return mix(_full(rig, reach), _full(rig, pull), ease(t / 0.45))
    return mix(_full(rig, pull), _full(rig, over), ease((t - 0.45) / 0.55))


DIRS = {"f": (0.0, 1.0), "fr": (0.7071, 0.7071), "r": (1.0, 0.0), "br": (0.7071, -0.7071),
        "b": (0.0, -1.0), "bl": (-0.7071, -0.7071), "l": (-1.0, 0.0), "fl": (-0.7071, 0.7071)}


def doublejump(rig, t):
    """A second jump in the air: both heels stamped down on nothing, then the knees snatched to the
    chest with a twist of the hips, and let go."""
    az = rig.ankle["r"].z
    drop = fall(rig, 0.0)
    stamp = {
        "hips": Vector((0.0, rig.hip_y + 0.06, -0.02)), "hips_R": lean(2.0), "spine_R": lean(-9.0), "chest_R": lean(-5.0),
        "foot_r": Vector((0.12, 0.08, az + 0.02)), "foot_R_r": lean(44.0),
        "foot_l": Vector((-0.12, 0.10, az + 0.10)), "foot_R_l": lean(50.0),
    }
    tuck = {
        "hips": Vector((0.0, rig.hip_y + 0.04, 0.0)), "hips_R": lean(28.0) @ yaw(-26.0), "spine_R": lean(10.0) @ yaw(12.0),
        "chest_R": lean(6.0) @ yaw(14.0),
        "foot_r": Vector((0.16, 0.60, az - 0.12)), "foot_R_r": lean(16.0), "knee_r": Vector((0.40, 0.3, -1.0)),
        "foot_l": Vector((-0.16, 0.56, az - 0.04)), "foot_R_l": lean(26.0), "knee_l": Vector((-0.40, 0.3, -1.0)),
    }
    return in_reach(rig, keys(rig, t, [(0.0, drop), (0.18, stamp), (0.50, tuck), (0.66, tuck), (1.0, drop)]))


def rocketjump(rig, t):
    """Blown upward: the legs flung up in front, the body thrown back, then opening out."""
    amt = max(math.sin(math.pi * min(t, 1.0) ** 0.5), 0.0)
    az = rig.ankle["r"].z
    return _full(rig, {
        "hips": Vector((0.0, rig.hip_y + 0.02, 0.04 * amt)),
        "hips_R": lean(9.0 - 30.0 * amt),
        "spine_R": lean(-4.0 + 16.0 * amt),
        "chest_R": lean(14.0 * amt),
        "foot_r": Vector((0.18, 0.22 + 0.36 * amt, az - 0.20 - 0.34 * amt)),
        "foot_R_r": lean(-18.0 - 30.0 * amt),
        "foot_l": Vector((-0.18, 0.13 + 0.34 * amt, az + 0.16 - 0.56 * amt)),
        "foot_R_l": lean(22.0 - 60.0 * amt),
        "knee_r": Vector((0.4, 1.0, -0.6)),
        "knee_l": Vector((-0.4, 1.0, -0.6)),
    })


def grapple(rig, t):
    """Hauled along on the rope: the chest led forward, the legs trailing loose behind."""
    w = math.sin(2.0 * math.pi * t)
    az = rig.ankle["r"].z
    return _full(rig, {
        "hips": Vector((0.0, rig.hip_y + 0.02, 0.05)),
        "hips_R": lean(26.0) @ roll(3.0 * w),
        "spine_R": lean(-10.0),
        "chest_R": lean(-8.0) @ yaw(-12.0),
        "foot_r": Vector((0.14, 0.20 + 0.03 * w, az + 0.42)),
        "foot_R_r": lean(55.0),
        "foot_l": Vector((-0.15, 0.30 - 0.03 * w, az + 0.26)),
        "foot_R_l": lean(50.0),
        "knee_r": Vector((0.2, -0.3, -1.0)),
        "knee_l": Vector((-0.2, -0.3, -1.0)),
    })


def dash(rig, t):
    """Warp's dash: dropped low and thrown forward, one leg driving, then back up."""
    amt = max(math.sin(math.pi * min(t, 1.0) ** 0.45), 0.0)
    az = rig.ankle["r"].z
    return _full(rig, {
        "hips": Vector((0.0, rig.hip_y - 0.035 - 0.30 * amt, 0.015 - 0.10 * amt)),
        "hips_R": lean(4.0 + 34.0 * amt),
        "spine_R": lean(2.0 + 10.0 * amt),
        "chest_R": lean(-1.0 + 6.0 * amt),
        "foot_r": rig.ankle["r"] + Vector((0.02, 0.0, -0.30 * amt)),
        "foot_l": rig.ankle["l"] + Vector((-0.02, 0.10 * amt, 0.42 * amt)),
        "foot_R_l": lean(50.0 * amt),
        "knee_r": Vector((0.25, 0.0, -1.0)),
        "knee_l": Vector((-0.25, 0.0, -1.0)),
    })


def hunch(rig, t):
    """Phantom's prowl and Hider's huddle: the back rounded over, the head pushed low and forward
    (blended over the spine alone, so the legs keep their own cycle)."""
    b = 0.5 - 0.5 * math.cos(2.0 * math.pi * t)
    return _full(rig, {
        "hips": Vector((0.0, rig.hip_y - 0.035, 0.015)),
        "hips_R": lean(4.0),
        "spine_R": lean(20.0 + 2.0 * b),
        "chest_R": lean(18.0 + 1.5 * b),
        "neck_R": lean(8.0),
        "head_level": False,
        "head_R": lean(-22.0),
    })


def clips(rig):
    """name -> (length in s, loops, pose function of the phase 0..1)."""
    out = {"idle": (2.4, True, lambda t: idle(rig, t)),
           "crouch_idle": (2.4, True, lambda t: crouch_idle(rig, t)),
           "slide": (0.8, True, lambda t: slide(rig, t)),
           "jump": (0.5, False, lambda t: jump(rig, t)),
           "fall": (0.9, True, lambda t: fall(rig, t)),
           "land": (0.36, False, lambda t: land(rig, t)),
           "wallrun_r": (RUN_T, True, lambda t: wallrun(rig, t, 1.0)),
           "wallrun_l": (RUN_T, True, lambda t: wallrun(rig, t, -1.0)),
           "walljump": (0.4, False, lambda t: walljump(rig, t)),
           "mantle": (0.5, False, lambda t: mantle(rig, t)),
           "doublejump": (0.45, False, lambda t: doublejump(rig, t)),
           "rocketjump": (0.7, False, lambda t: rocketjump(rig, t)),
           "grapple": (1.2, True, lambda t: grapple(rig, t)),
           "dash": (0.32, False, lambda t: dash(rig, t)),
           "hunch": (2.4, True, lambda t: hunch(rig, t))}
    for k, d in DIRS.items():
        out["run_" + k] = (RUN_T, True, lambda t, d=d: run_cycle(rig, t, d))
        out["crouch_" + k] = (CROUCH_T, True, lambda t, d=d: crouch_walk(rig, t, d))
    return out
