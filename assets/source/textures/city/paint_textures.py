# Shared city textures (small-arena buildings, Task 4): hand-painted, seamlessly tiling squares,
# TF2-style -- broad soft value patches, painted edge highlights and shadows, little fine noise --
# with an abandoned-city wear pass (soot, stains, chips). Everything is periodic (noise on wrapped
# grids, blurs in the frequency domain, shapes drawn modulo the size) so each texture tiles.
# Writes res://assets/textures/city/{brick,plaster,boards,concrete,grime,cracks}.png and (Q2) the
# furniture woods {oak,walnut,paintwood,plywood}.png; paint_all(["oak"]) paints just the named ones.
# Run in Blender (numpy ships with it) or any Python with numpy:
#   exec(open("~/Documents/creation/assets/source/textures/city/paint_textures.py").read()); paint_all()
import numpy as np
import struct
import zlib

OUT = "~/Documents/creation/assets/textures/city/"
N = 1024


# --- helpers ------------------------------------------------------------------------------------
def write_png(path, img):
    """img: float array (h, w, 3 or 4) in 0..1, sRGB values."""
    a = (np.clip(img, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    h, w, c = a.shape
    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ctype = 2 if c == 3 else 6
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def vnoise(rng, gx, gy=None, n=N):
    """Periodic value noise in -1..1 on a gx x gy lattice, smooth (quintic) interpolation."""
    gy = gx if gy is None else gy
    lat = rng.uniform(-1.0, 1.0, (gy, gx))
    ys = np.arange(n) * gy / n
    xs = np.arange(n) * gx / n
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    fy = ys - y0
    fx = xs - x0
    fy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    y1 = (y0 + 1) % gy
    x1 = (x0 + 1) % gx
    a = lat[np.ix_(y0, x0)]
    b = lat[np.ix_(y0, x1)]
    c = lat[np.ix_(y1, x0)]
    d = lat[np.ix_(y1, x1)]
    top = a + (b - a) * fx[None, :]
    bot = c + (d - c) * fx[None, :]
    return top + (bot - top) * fy[:, None]


def fbm(rng, g, octaves=4, gain=0.5, sy=1.0, n=N):
    out = np.zeros((n, n))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gg = g * (2 ** o)
        out += amp * vnoise(rng, gg, max(1, int(round(gg * sy))), n)
        tot += amp
        amp *= gain
    return out / tot


def blur(img, sigma):
    """Periodic gaussian blur (FFT), img (h, w) or (h, w, c)."""
    h, w = img.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    k = np.exp(-2.0 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))
    if img.ndim == 2:
        return np.real(np.fft.ifft2(np.fft.fft2(img) * k))
    return np.stack([np.real(np.fft.ifft2(np.fft.fft2(img[..., i]) * k)) for i in range(img.shape[2])], -1)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def posterize(x, levels, soft=0.35):
    """Soft banding: the painted-patch look (values gather into a few flat steps)."""
    q = np.round(x * levels) / levels
    return q * (1 - soft) + x * soft


def mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def col(c, n=N):
    return np.ones((n, n, 3)) * np.array(c)[None, None, :]


def stamp(mask, cx, cy, r, val=1.0, soft=1.0):
    """Max-stamp a soft disc into mask at (cx, cy), wrapping across the edges."""
    n = mask.shape[0]
    R = int(np.ceil(r + soft + 1))
    ys = (np.arange(int(cy) - R, int(cy) + R + 1)) % n
    xs = (np.arange(int(cx) - R, int(cx) + R + 1)) % n
    dy = np.arange(int(cy) - R, int(cy) + R + 1) - cy
    dx = np.arange(int(cx) - R, int(cx) + R + 1) - cx
    d = np.sqrt(dy[:, None] ** 2 + dx[None, :] ** 2)
    v = np.clip((r + soft - d) / max(soft, 1e-3), 0.0, 1.0) * val
    sub = mask[np.ix_(ys, xs)]
    mask[np.ix_(ys, xs)] = np.maximum(sub, v)


def stroke(mask, pts, r0, r1, val=1.0):
    """Stamp discs along a polyline, radius tapering r0 -> r1."""
    total = sum(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    run = 0.0
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = np.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(L / 0.7))
        for s in range(steps):
            t = s / steps
            r = r0 + (r1 - r0) * min(1.0, (run + L * t) / max(total, 1e-3))
            stamp(mask, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, val, 0.8)
        run += L


def wear(rng, img, soot=0.22, stain=0.18):
    """Abandoned-city pass: soft soot patches and vertical rain stains (both tiling)."""
    s = smooth(0.15, 0.7, fbm(rng, 3, 3)) * soot
    streak = smooth(0.2, 0.9, fbm(rng, 24, 2, sy=1 / 12.0)) * smooth(-0.3, 0.6, fbm(rng, 2, 2)) * stain
    dirt = np.array((0.20, 0.16, 0.11))
    return mix(img, dirt[None, None, :], np.clip(s + streak, 0, 0.6))


# --- textures -----------------------------------------------------------------------------------
def brick(seed=11):
    """2 m tile: 16 courses of chunky bricks, 8 per course, running bond; painted bevel light from
    the top-left, warm mortar, a few chipped, sooted and odd-coloured bricks."""
    rng = np.random.default_rng(seed)
    rows, per = 16, 8
    bh, bw = N // rows, N // per
    mort = 6.0
    y, x = np.mgrid[0:N, 0:N].astype(float)
    r = (y // bh).astype(int)
    xo = x + (r % 2) * (bw / 2)
    c = ((xo // bw).astype(int)) % per
    ly = y - r * bh
    lx = xo % bw
    # distance inside the brick from each edge (mortar half on every side)
    dl, dr = lx - mort / 2, bw - mort / 2 - lx
    dt, db = ly - mort / 2, bh - mort / 2 - ly
    inside = np.minimum(np.minimum(dl, dr), np.minimum(dt, db))
    # wobbly edges so bricks are not ruler-straight
    inside = inside + vnoise(rng, 64) * 1.6 + vnoise(rng, 128) * 0.8
    pal = np.array([(0.62, 0.27, 0.18), (0.70, 0.33, 0.20), (0.56, 0.24, 0.17), (0.66, 0.38, 0.25), (0.50, 0.22, 0.17)])
    idx = rng.integers(0, len(pal), (rows, per))
    val = rng.uniform(0.86, 1.1, (rows, per))
    odd = rng.random((rows, per)) < 0.06  # a few dark, glazed bricks
    base = pal[idx][r, c] * val[r, c][..., None]
    base = np.where(odd[r, c][..., None], np.array((0.34, 0.17, 0.14)), base)
    # per-brick painted value patches
    patch = posterize(0.5 + 0.5 * fbm(rng, 16, 3), 5) - 0.5
    base = base * (1.0 + patch[..., None] * 0.25)
    # bevel: top/left catch light, bottom/right shadowed
    hi = (1 - smooth(0.0, 7.0, np.minimum(dt, dl))) * (inside > 0)
    lo = (1 - smooth(0.0, 9.0, np.minimum(db, dr))) * (inside > 0)
    base = base * (1 + hi[..., None] * 0.28) * (1 - lo[..., None] * 0.32)
    # chips: a noise bite out of some brick corners shows mortar
    chip = (fbm(rng, 24, 2) > 0.58) & (inside < 7)
    mortar = col((0.74, 0.69, 0.60)) * (1 + 0.10 * fbm(rng, 48, 2))[..., None]
    mortar = mortar * (1 - 0.25 * smooth(-1.0, 3.0, -np.abs(inside))[..., None])  # mortar recessed under the brick lip
    solid = smooth(-0.6, 0.6, inside) * (1 - chip)
    img = mix(mortar, base, solid)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.25, stain=0.2)


def plaster(seed=23):
    """2 m tile: warm off-white render (tint it per building with albedo_color), broad painted
    blotches, trowel swirls, damp stains and a couple of bare patches."""
    rng = np.random.default_rng(seed)
    base = np.array((0.87, 0.83, 0.74))
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 4), 6, 0.4) - 0.5
    trowel = blur(fbm(rng, 24, 2), 3.0)
    img = col(base) * (1 + v[..., None] * 0.16 + trowel[..., None] * 0.05)
    # damp stains: soft rings (darker edge) where water sat
    st = fbm(rng, 3, 3)
    ring = smooth(0.25, 0.32, st) - smooth(0.36, 0.5, st)
    img = mix(img, np.array((0.64, 0.58, 0.45))[None, None, :], np.clip(ring * 0.5 + smooth(0.32, 0.6, st) * 0.18, 0, 1))
    # bare patches: plaster fell off, grey-brown scratch coat with a light broken lip
    p = fbm(rng, 4, 4)
    bare = smooth(0.5, 0.53, p)
    lip = smooth(0.44, 0.5, p) - bare
    img = mix(img, np.array((0.95, 0.93, 0.88))[None, None, :], lip * 0.6)
    img = mix(img, np.array((0.52, 0.47, 0.40))[None, None, :] * (1 + 0.15 * fbm(rng, 64, 2))[..., None], bare)
    img = blur(img, 0.8)
    return wear(rng, img, soot=0.14, stain=0.24)


def boards(seed=37):
    """2 m tile: 8 horizontal planks with staggered butt joints, painted grain, knots, nail heads,
    silvered weathering and dark gaps -- the planks nailed over windows, floors and furniture wood."""
    rng = np.random.default_rng(seed)
    rows = 8
    ph = N // rows
    gap = 5.0
    y, x = np.mgrid[0:N, 0:N].astype(float)
    r = (y // ph).astype(int)
    ly = y - r * ph
    # each row: 2 planks, joint positions staggered
    joints = rng.uniform(0, N, rows)
    lens = N / 2 + rng.uniform(-110, 110, rows)
    joints2 = (joints + lens) % N
    seg = ((x - joints[r]) % N) < lens[r]
    pid = r * 2 + seg.astype(int)
    pal = np.array([(0.56, 0.38, 0.22), (0.48, 0.32, 0.19), (0.62, 0.44, 0.27), (0.44, 0.30, 0.20)])
    pc = pal[rng.integers(0, len(pal), rows * 2)][pid] * rng.uniform(0.85, 1.12, rows * 2)[pid][..., None]
    grain = fbm(rng, 6, 3, sy=10.0)
    grain = np.sin((grain * 3.5 + ly / ph * 1.5) * np.pi) * 0.5 + 0.5
    img = pc * (0.82 + 0.26 * posterize(grain, 4, 0.5))[..., None]
    # knots: dark ellipses with a ring
    for _ in range(14):
        kx, ky = rng.uniform(0, N), rng.integers(0, rows) * ph + rng.uniform(ph * 0.3, ph * 0.7)
        dx = (x - kx + N / 2) % N - N / 2
        dy = (y - ky + N / 2) % N - N / 2
        d = np.sqrt((dx / 2.6) ** 2 + dy ** 2)
        img = img * (1 - 0.45 * (1 - smooth(4, 9, d)))[..., None] * (1 - 0.15 * (smooth(9, 12, d) - smooth(13, 17, d)))[..., None]
    # silvering: old wood greys where the sun hit it
    silver = smooth(0.0, 0.7, fbm(rng, 3, 3))
    img = mix(img, np.array((0.55, 0.52, 0.47))[None, None, :] * img.mean(-1, keepdims=True) / 0.38, silver * 0.45)
    # plank edges: top highlight, bottom shadow, dark gap; butt joints dark too
    def wd(a, b):
        return np.minimum((a - b) % N, (b - a) % N)
    jd = np.minimum(wd(x, joints[r]), wd(x, joints2[r]))
    hi = 1 - smooth(gap, gap + 6, ly)
    lo = 1 - smooth(gap, gap + 9, ph - ly)
    img = img * (1 + hi[..., None] * 0.22) * (1 - lo[..., None] * 0.3)
    gapm = np.maximum(1 - smooth(gap * 0.4, gap, np.minimum(ly, ph - ly)), 1 - smooth(1.5, 3.5, jd))
    img = mix(img, np.array((0.09, 0.07, 0.05))[None, None, :], gapm)
    # nail heads beside each joint
    nails = np.zeros((N, N))
    hl = np.zeros((N, N))
    for rr in range(rows):
        for jx in (joints[rr], joints2[rr]):
            for side in (-1, 1):
                for fy in (0.3, 0.7):
                    cx, cy = jx + side * 14, rr * ph + ph * fy
                    stamp(nails, cx, cy, 4.2)
                    stamp(hl, cx - 1.3, cy - 1.3, 1.6)
    img = mix(img, np.array((0.20, 0.19, 0.19))[None, None, :], nails)
    img = mix(img, np.array((0.62, 0.42, 0.30))[None, None, :], np.minimum(hl, nails) * 0.8)  # rusty glint
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.12, stain=0.16)


def concrete(seed=53):
    """2 m tile: grey board-formed concrete -- broad blotches, faint pour lines and panel seams,
    form-tie holes, pits, rust bleed under the ties."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 4), 6, 0.45) - 0.5
    img = col((0.62, 0.61, 0.58)) * (1 + v[..., None] * 0.2 + 0.04 * fbm(rng, 64, 2)[..., None])
    # pour lines every 1/4 tile, wavy; panel seams on the half lines
    pour = smooth(N / 8 - 4, N / 8 - 1, np.abs(((y + vnoise(rng, 8) * 6.0) % (N / 4)) - N / 8))
    img = img * (1 - pour[..., None] * 0.08)
    seam = np.maximum(1 - smooth(0.5, 2.5, np.abs(((x) % (N / 2)) - 0.0)), 1 - smooth(0.5, 2.5, np.abs((x % (N / 2)) - N / 2)))
    img = img * (1 - seam[..., None] * 0.22)
    # form-tie holes, with a rust bleed running down from each
    ties = np.zeros((N, N))
    rust = np.zeros((N, N))
    for ty in range(4):
        for tx in range(4):
            cx, cy = tx * N / 4 + N / 8, ty * N / 4 + N / 8
            stamp(ties, cx, cy, 7.0, 1.0, 1.5)
            for k in range(30):
                stamp(rust, cx + rng.normal(0, 2.0), cy + k * 2.4, 6.0 - k * 0.17, 0.5 * (1 - k / 30), 3.0)
    img = mix(img, np.array((0.50, 0.32, 0.20))[None, None, :], rust * 0.7)
    img = mix(img, np.array((0.22, 0.22, 0.22))[None, None, :], ties)
    # pits
    pits = np.zeros((N, N))
    for _ in range(260):
        stamp(pits, rng.uniform(0, N), rng.uniform(0, N), rng.uniform(1.0, 3.2), rng.uniform(0.4, 0.9), 1.0)
    img = img * (1 - pits[..., None] * 0.4)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.2, stain=0.26)


def grime(seed=71):
    """RGBA overlay: soot and runoff (alpha) in dark brown, for decals / a second pass over any
    surface -- heavier blobs, rain streaks running down, clean gaps between."""
    rng = np.random.default_rng(seed)
    blobs = smooth(0.05, 0.55, fbm(rng, 3, 4))
    streak = smooth(0.15, 0.85, fbm(rng, 20, 2, sy=1 / 10.0)) * smooth(-0.4, 0.5, fbm(rng, 2, 2))
    a = np.clip(posterize(np.clip(blobs * 0.8 + streak * 0.7, 0, 1), 5, 0.5), 0, 0.85)
    a = blur(a, 1.2)
    rgb = col((0.16, 0.12, 0.08)) * (1 + 0.25 * fbm(rng, 16, 2))[..., None]
    return np.concatenate([rgb, np.clip(a, 0, 1)[..., None]], -1)


def cracks(seed=89):
    """RGBA overlay: branching cracks (dark core, light chipped lip), drawn wrapped so they tile."""
    rng = np.random.default_rng(seed)
    core = np.zeros((N, N))
    lip = np.zeros((N, N))

    def crack(x, y, ang, length, r, depth):
        pts = [(x, y)]
        for _ in range(int(length / 12)):
            ang += rng.normal(0, 0.35)
            x += np.cos(ang) * 12
            y += np.sin(ang) * 12
            pts.append((x, y))
            if depth < 2 and rng.random() < 0.12:
                crack(x, y, ang + rng.choice((-1, 1)) * rng.uniform(0.5, 1.1), length * 0.45, r * 0.6, depth + 1)
        stroke(lip, [(p[0] + 1.6, p[1] + 1.6) for p in pts], r + 1.4, 0.8, 0.55)
        stroke(core, pts, r, 0.4, 1.0)

    for _ in range(7):
        crack(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, 2 * np.pi), rng.uniform(220, 460), 2.6, 0)
    a = np.maximum(core, lip * (1 - core))
    rgb = mix(col((0.86, 0.82, 0.74)), np.array((0.07, 0.06, 0.05))[None, None, :], core)
    return np.concatenate([rgb, a[..., None]], -1)


# --- wood family (Q2): furniture grain, kept apart from the plank boards of floors and windows ---
def _grain(rng, cycles, warp, wx=3, wy=2, fine=0.0):
    """A periodic grain field along X: phase in turns, `cycles` growth rings down the tile, bent by
    a long low-frequency warp (cathedral arches and drift) plus optional fine wobble."""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    w = fbm(rng, wx, 3, sy=wy / wx) * warp + vnoise(rng, wx * 2, wy * 4) * warp * 0.35
    if fine:
        w = w + vnoise(rng, 6, 96) * fine
    return cycles * y / N + w


def _rings(phase, sharp=6.0):
    """Ring lines from a phase field: soft early wood, a darker late-wood line each turn."""
    f = phase % 1.0
    return np.clip(1 - np.abs(f - 0.8) * sharp, 0, 1) ** 1.5


def oak(seed=101):
    """1 m tile: honey oak furniture grain, four wide glued boards down the tile, long flowing
    lines with cathedral arches, ray flecks, broad painted value patches; worn lighter on top."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    boards = 4
    bh = N / boards
    r = (y // bh).astype(int)
    img = np.zeros((N, N, 3))
    tone = rng.uniform(0.9, 1.08, boards)
    ph = _grain(rng, 26, 2.2, 2, 2, fine=0.08) + r * 0.37
    lines = _rings(ph, 5.0)
    wide = _rings(ph * 0.25 + 0.3, 3.0)
    base = col((0.74, 0.52, 0.30)) * tone[r][..., None]
    img = base * (1 - 0.30 * lines[..., None]) * (1 - 0.12 * wide[..., None])
    # ray flecks: short light dashes across the grain
    fl = smooth(0.55, 0.75, fbm(rng, 48, 2, sy=0.25)) * smooth(0.2, 0.6, fbm(rng, 4, 2))
    img = mix(img, np.array((0.88, 0.68, 0.44))[None, None, :], fl * 0.35)
    v = posterize(0.5 + 0.5 * fbm(rng, 3, 3), 5, 0.4) - 0.5
    img = img * (1 + v[..., None] * 0.18)
    # glue joints: a thin dark line and a light lip on each board edge
    ly = y - r * bh
    img = img * (1 - 0.35 * (1 - smooth(0.5, 2.5, np.minimum(ly, bh - ly)))[..., None])
    img = img * (1 + 0.10 * (1 - smooth(2.5, 7.0, ly))[..., None])
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.10, stain=0.06)


def walnut(seed=113):
    """1 m tile: dark walnut, chocolate with plum and gold streaks, tighter wavy grain, a few
    burl knots, high-gloss highlight patches painted in (old varnish), scuffs lighter."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    ph = _grain(rng, 40, 1.6, 3, 2, fine=0.12)
    lines = _rings(ph, 6.0)
    streak = smooth(-0.2, 0.6, fbm(rng, 2, 3, sy=6.0))
    base = mix(col((0.30, 0.18, 0.11)), col((0.40, 0.26, 0.15)), streak)
    base = mix(base, col((0.27, 0.15, 0.14)), smooth(0.2, 0.7, fbm(rng, 3, 2, sy=4.0)) * 0.6)  # plum
    img = base * (1 - 0.38 * lines[..., None])
    gold = smooth(0.6, 0.8, fbm(rng, 2, 2, sy=10.0))
    img = mix(img, np.array((0.55, 0.38, 0.20))[None, None, :], gold * 0.35)
    for _ in range(4):
        kx, ky = rng.uniform(0, N), rng.uniform(0, N)
        dx = (x - kx + N / 2) % N - N / 2
        dy = (y - ky + N / 2) % N - N / 2
        d = np.sqrt((dx / 2.0) ** 2 + dy ** 2)
        ring = np.sin(d * 0.9) * 0.5 + 0.5
        k = 1 - smooth(6, 26, d)
        img = img * (1 - k * (0.25 + 0.25 * ring))[..., None]
    gloss = smooth(0.35, 0.75, fbm(rng, 3, 3, sy=0.5))
    img = img * (1 + gloss[..., None] * 0.22)
    scuff = smooth(0.66, 0.72, fbm(rng, 12, 2, sy=4.0))
    img = mix(img, np.array((0.52, 0.40, 0.30))[None, None, :], scuff * 0.4)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.08, stain=0.05)


def paintwood(seed=127):
    """1 m tile: painted tongue-and-groove planks (light cream paint: tint it per use with
    albedo_color), brush strokes along the grain, the paint chipped and flaking at the plank
    edges and in patches, grey weathered wood under the chips, dirt in the grooves."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rows = 6
    ph = N / rows
    r = (y // ph).astype(int)
    ly = y - r * ph
    paint = col((0.92, 0.90, 0.84)) * (1 + 0.05 * rng.uniform(-1, 1, rows)[r][..., None])
    brush = fbm(rng, 3, 2, sy=40.0)
    paint = paint * (1 + brush[..., None] * 0.06)
    pv = posterize(0.5 + 0.5 * fbm(rng, 4, 3), 5, 0.4) - 0.5
    paint = paint * (1 + pv[..., None] * 0.1)
    gph = _grain(rng, 30, 1.2, 3, 2) + r * 0.5
    bare = col((0.52, 0.48, 0.42)) * (1 - 0.25 * _rings(gph, 5)[..., None])
    edge = 1 - smooth(3, 22, np.minimum(ly, ph - ly))
    chipn = fbm(rng, 18, 3) + edge * 0.55 + smooth(0.3, 0.7, fbm(rng, 3, 2)) * 0.25
    chip = smooth(0.48, 0.52, chipn)
    lip = smooth(0.42, 0.48, chipn) - chip
    img = mix(paint, bare, chip)
    img = img * (1 - lip[..., None] * 0.18)  # the flake's shadowed lip
    img = mix(img, np.array((0.98, 0.97, 0.93))[None, None, :], (smooth(0.36, 0.42, chipn) - smooth(0.42, 0.46, chipn)) * 0.4)
    groove = 1 - smooth(0.5, 3.5, np.minimum(ly, ph - ly))
    img = mix(img, np.array((0.16, 0.13, 0.10))[None, None, :], groove * 0.85)
    img = img * (1 + 0.12 * (1 - smooth(3.5, 8, ly))[..., None])
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.14, stain=0.2)


def plywood(seed=139):
    """1 m tile: pale birch plywood sheet -- broad rotary-cut figure in soft blotches, faint
    patch plugs (football-shaped repairs), water tide marks, screw holes on a 0.5 m grid."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    ph = _grain(rng, 14, 1.4, 2, 2) + fbm(rng, 4, 2) * 0.25
    fig = _rings(ph, 2.5)
    base = col((0.80, 0.66, 0.46)) * (1 - 0.16 * fig[..., None])
    v = posterize(0.5 + 0.5 * fbm(rng, 5, 3), 6, 0.45) - 0.5
    img = base * (1 + v[..., None] * 0.14)
    for _ in range(6):
        cx, cy = rng.uniform(0, N), rng.uniform(0, N)
        dx = (x - cx + N / 2) % N - N / 2
        dy = (y - cy + N / 2) % N - N / 2
        d = np.sqrt((dx / 3.0) ** 2 + dy ** 2)
        plug = 1 - smooth(10, 12, d)
        img = mix(img, np.array((0.84, 0.70, 0.50))[None, None, :], plug * 0.8)
        img = img * (1 - 0.3 * (smooth(10, 11.5, d) - smooth(12, 13.5, d)))[..., None]
    st = fbm(rng, 3, 3)
    tide = smooth(0.30, 0.34, st) - smooth(0.36, 0.42, st)
    img = mix(img, np.array((0.48, 0.36, 0.24))[None, None, :], np.clip(tide * 0.6 + smooth(0.34, 0.7, st) * 0.2, 0, 1))
    holes = np.zeros((N, N))
    for gy in range(2):
        for gx in range(8):
            stamp(holes, gx * N / 8 + N / 16, gy * N / 2 + 24, 3.2, 1.0, 1.0)
    img = mix(img, np.array((0.20, 0.17, 0.14))[None, None, :], holes)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.12, stain=0.14)


def paint_all(names=None):
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("brick", brick), ("plaster", plaster), ("boards", boards), ("concrete", concrete),
                     ("grime", grime), ("cracks", cracks), ("oak", oak), ("walnut", walnut),
                     ("paintwood", paintwood), ("plywood", plywood)):
        if names and name not in names:
            continue
        img = fn()
        write_png(OUT + name + ".png", img)
        print(name, img.shape)
