# Shared city textures (small-arena buildings, Task 4): hand-painted, seamlessly tiling squares,
# TF2-style -- broad soft value patches, painted edge highlights and shadows, little fine noise --
# with an abandoned-city wear pass (soot, stains, chips). Everything is periodic (noise on wrapped
# grids, blurs in the frequency domain, shapes drawn modulo the size) so each texture tiles.
# Writes res://assets/textures/city/{brick,plaster,boards,concrete,grime,cracks}.png and (Q2) the
# furniture woods {oak,walnut,paintwood,plywood}.png; paint_all(["oak"]) paints just the named ones.
# Run in Blender (numpy ships with it) or any Python with numpy:
#   exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/textures/city/paint_textures.py")).read()); paint_all()
import numpy as np
import struct
import zlib

OUT = __import__("os").path.expanduser("~/Documents/creation/assets/textures/city/")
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
    # bare patches: plaster fell off, gray-brown scratch coat with a light broken lip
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
    # silvering: old wood grays where the sun hit it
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


def doorpaint(seed=149):
    """1 m tile (2026-12-01 doors): a painted door leaf -- one smooth coat in soft TF2 value patches,
    long vertical brush strokes, no plank seams (paintwood's grooves read as lines across a whole
    door), a few small chips down to grey wood with a lighter flake rim, faint grime. Cream: tint
    it per door with albedo_color."""
    rng = np.random.default_rng(seed)
    paint = col((0.93, 0.91, 0.85))
    pv = posterize(0.5 + 0.5 * fbm(rng, 3, 3), 5, 0.45) - 0.5
    paint = paint * (1 + pv[..., None] * 0.08)
    brush = fbm(rng, 24, 2, sy=1.0 / 30.0)  # strokes run down the door (Y)
    paint = paint * (1 + brush[..., None] * 0.045)
    gph = _grain(rng, 24, 0.8, 3, 2).T  # the wood under the paint, grain vertical too
    bare = col((0.55, 0.50, 0.43)) * (1 - 0.22 * _rings(gph, 5)[..., None])
    chipn = fbm(rng, 14, 3) + smooth(0.55, 0.85, fbm(rng, 2, 2)) * 0.2
    chip = smooth(0.66, 0.69, chipn)
    lip = smooth(0.61, 0.66, chipn) - chip
    img = mix(paint, bare, chip)
    img = img * (1 - lip[..., None] * 0.15)
    img = mix(img, np.array((0.98, 0.97, 0.94))[None, None, :], (smooth(0.57, 0.61, chipn) - smooth(0.61, 0.64, chipn)) * 0.35)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.08, stain=0.12)


def marble(seed=401):
    """2 m tile: polished marble (near white: tint it per use) -- big soft value clouds in painted
    steps, a few bold wandering veins with a pale lip, finer branching veins, a little grime."""
    rng = np.random.default_rng(seed)
    v = posterize(0.5 + 0.5 * fbm(rng, 3, 3), 5, 0.45)
    img = mix(col((0.80, 0.79, 0.78)), col((0.95, 0.94, 0.91)), v)
    yy, xx = np.mgrid[0:N, 0:N] / N
    for (kx, ky, warp, width, amt) in ((1, 1, 0.42, 0.030, 0.55), (1, -2, 0.34, 0.016, 0.38), (2, 3, 0.26, 0.012, 0.22)):
        ph = kx * xx + ky * yy + warp * fbm(rng, 3, 4)
        d = np.abs((ph % 1.0) - 0.5)
        thick = width * (0.45 + 0.9 * np.clip(0.5 + 0.7 * fbm(rng, 4, 2), 0.0, 1.0))
        line = 1.0 - smooth(0.0, 1.0, d / thick)
        lip = (1.0 - smooth(0.0, 1.0, d / (thick * 3.2))) * (1.0 - line)
        img = mix(img, col((0.99, 0.98, 0.95)), lip * 0.35)
        img = mix(img, col((0.47, 0.47, 0.50)), line * amt)
    return np.clip(blur(wear(rng, img, 0.07, 0.05), 0.8), 0.0, 1.0)


def steel(seed=419):
    """2 m tile: brushed vault steel (light: tint it per use) -- long brush strokes, painted value
    steps, scratches, and only a few small rust blooms, so big walls do not read as spotted."""
    rng = np.random.default_rng(seed)
    img = col((0.88, 0.89, 0.90)) * (1 + fbm(rng, 2, 3, sy=40.0)[..., None] * 0.07)
    v = posterize(0.5 + 0.5 * fbm(rng, 3, 3), 5, 0.4) - 0.5
    img = img * (1 + v[..., None] * 0.14)
    img = mix(img, col((0.62, 0.64, 0.67)), scratches(rng, 34, 20, 130, 1.0, 0.3) * 0.7)
    f = fbm(rng, 4, 4)
    rust_z = smooth(0.0, 1.0, (f - np.quantile(f, 0.988)) / (0.08 * np.ptp(f)))
    img = mix(img, col((0.58, 0.44, 0.34)), rust_z * 0.6)
    return np.clip(wear(rng, blur(img, 0.6), soot=0.06, stain=0.06), 0.0, 1.0)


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


# --- V3 (visual pass): helpers ------------------------------------------------------------------
def wrapd(a, b, n=N):
    """Signed wrapped difference a - b on a periodic axis of length n."""
    return (a - b + n / 2) % n - n / 2


def cells(rng, g, n=N, jitter=1.0):
    """Periodic jittered-grid Voronoi on a g x g lattice: (F1, F2, cell id), distances in cells."""
    pts = 0.5 + (rng.uniform(0.0, 1.0, (g, g, 2)) - 0.5) * jitter
    ys = np.arange(n)[:, None] * g / n * np.ones((1, n))
    xs = np.arange(n)[None, :] * g / n * np.ones((n, 1))
    iy = np.floor(ys).astype(int)
    ix = np.floor(xs).astype(int)
    f1 = np.full((n, n), 9.0)
    f2 = np.full((n, n), 9.0)
    cid = np.zeros((n, n), int)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cy = (iy + oy) % g
            cx = (ix + ox) % g
            px = ix + ox + pts[cy, cx, 0]
            py = iy + oy + pts[cy, cx, 1]
            d = np.hypot(xs - px, ys - py)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, cy * g + cx, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2, cid


def pebbles(rng, g, size=0.42, jitter=0.9):
    """Rounded stones on a g x g Voronoi: (mask 0..1, top-left light 0..1, per-stone tone -1..1)."""
    f1, f2, cid = cells(rng, g, jitter=jitter)
    tone = rng.uniform(-1.0, 1.0, g * g)[cid]
    rad = size * (0.75 + 0.5 * rng.uniform(0.0, 1.0, g * g)[cid])
    m = 1 - smooth(rad * 0.75, rad, f1)
    # light from the top-left: the stone's dome, brighter on its upper-left side
    gy, gx = np.gradient(f1)
    lit = np.clip(0.5 - (gx + gy) * N / g * 0.9, 0, 1) * m
    return m, lit, tone


def streaks(rng, count, w=(2.0, 7.0), length=(120, 520), val=(0.4, 1.0), n=N):
    """Vertical runoff streaks (tiling): each starts at a random point and fades downward, wobbling."""
    out = np.zeros((n, n))
    y = np.arange(n)
    for _ in range(count):
        x0, y0 = rng.uniform(0, n), rng.uniform(0, n)
        L = rng.uniform(*length)
        wid = rng.uniform(*w)
        v = rng.uniform(*val)
        dy = (y - y0) % n
        wob = np.sin(dy / rng.uniform(40, 90) + rng.uniform(0, 6)) * rng.uniform(1, 5)
        fall = np.clip(1 - dy / L, 0, 1) ** 1.4 * smooth(0, 10, dy)
        R = int(wid * 3 + 7)
        xs = (np.arange(int(x0) - R, int(x0) + R + 1)) % n
        dx = np.arange(int(x0) - R, int(x0) + R + 1)[None, :] - x0 - wob[:, None]
        wd = wid * (0.6 + 0.6 * fall[:, None])
        c = np.exp(-(dx / wd) ** 2) * fall[:, None] * v
        out[:, xs] = np.maximum(out[:, xs], c)
    return out


def rgba(rgb, a):
    return np.concatenate([rgb, np.clip(a, 0, 1)[..., None]], -1)


def scratches(rng, count, lmin, lmax, r0, r1):
    m = np.zeros((N, N))
    for _ in range(count):
        x0, y0 = rng.uniform(0, N), rng.uniform(0, N)
        a = rng.uniform(0, np.pi)
        L = rng.uniform(lmin, lmax)
        stroke(m, [(x0, y0), (x0 + np.cos(a) * L, y0 + np.sin(a) * L)], r0, r1, 1.0)
    return m


def blots(rng, count, rmin, rmax, val, soft):
    """Irregular stains: soft discs broken up by noise into ragged painted splotches."""
    m = np.zeros((N, N))
    for _ in range(count):
        stamp(m, rng.uniform(0, N), rng.uniform(0, N), rng.uniform(rmin, rmax), 1.0, soft)
    if rmax > 8:
        m = smooth(0.3, 0.6, m * 0.8 + (fbm(rng, 24, 3) * 0.5 + 0.2) * (m > 0.02))
    return m * val


def rects(rng, img, x, y, count, wr, hr, fac, edge=None):
    for _ in range(count):
        cx, cy = rng.uniform(0, N), rng.uniform(0, N)
        w, h = rng.uniform(*wr), rng.uniform(*hr)
        ax, ay = np.abs(wrapd(x, cx)), np.abs(wrapd(y, cy))
        p = (ax < w) & (ay < h)
        img = np.where(p[..., None], img * fac, img)
        if edge is not None:
            e = p & ((w - ax < 3) | (h - ay < 3))
            img = np.where(e[..., None], np.array(edge)[None, None, :], img)
    return img


# --- V3: dirty-wall variants (RGBA overlays the city wall shader mixes over a wall, per wall) -----
def dirt_streaks(seed=211):
    """Variant 0: rain runoff -- streaks from ledges and sills running down, uneven and patchy,
    a soft band of grime where water lingered, little else."""
    rng = np.random.default_rng(seed)
    a = streaks(rng, 70, (2.0, 6.0), (150, 620), (0.35, 0.85))
    a = np.maximum(a, streaks(rng, 30, (6.0, 14.0), (220, 700), (0.2, 0.45)))
    band = smooth(0.1, 0.7, fbm(rng, 3, 3, sy=1 / 3.0)) * 0.22
    a = np.clip(posterize(np.clip(a * (0.8 + 0.4 * fbm(rng, 8, 2)) + band, 0, 1), 6, 0.5), 0, 0.78)
    rgb = col((0.27, 0.23, 0.17)) * (1 + 0.2 * fbm(rng, 6, 2))[..., None]
    return rgba(blur(rgb, 1.0), blur(a, 1.0))


def dirt_soot(seed=223):
    """Variant 1: soot and smoke -- broad blotchy soot, darker plumes licking upward (from a fire
    or a vent), flecks of ash."""
    rng = np.random.default_rng(seed)
    blot = smooth(0.05, 0.6, fbm(rng, 3, 4)) * 0.55
    plume = smooth(0.2, 0.75, fbm(rng, 5, 3, sy=0.35)) * smooth(0.0, 0.5, fbm(rng, 2, 2)) * 0.6
    fleck = (fbm(rng, 64, 2) > 0.45) * 0.25 * smooth(0.0, 0.4, fbm(rng, 4, 2))
    a = np.clip(posterize(np.clip(blot + plume + fleck, 0, 1), 5, 0.45), 0, 0.82)
    rgb = mix(col((0.16, 0.14, 0.12)), col((0.08, 0.07, 0.07)), smooth(0.3, 0.8, a))
    return rgba(blur(rgb, 1.2), blur(a, 1.4))


def dirt_damp(seed=239):
    """Variant 2: water damage -- tide-marked damp patches with a darker rim, speckled black-green
    mould spreading from them, a few runs below."""
    rng = np.random.default_rng(seed)
    st = fbm(rng, 3, 4)
    patch = smooth(0.02, 0.3, st) * 0.35
    ring = (smooth(-0.04, 0.02, st) - smooth(0.04, 0.12, st)) * 0.55
    mould_zone = smooth(0.05, 0.4, st)
    spk = smooth(0.35, 0.6, fbm(rng, 96, 2)) * mould_zone * 0.7
    runs = streaks(rng, 25, (3.0, 8.0), (100, 380), (0.2, 0.5)) * smooth(0.0, 0.3, st)
    a = np.clip(posterize(np.clip(patch + ring + spk + runs, 0, 1), 6, 0.5), 0, 0.8)
    rgb = mix(col((0.33, 0.31, 0.22)), col((0.11, 0.14, 0.09)), np.clip(spk * 1.6, 0, 1))
    rgb = mix(rgb, col((0.36, 0.28, 0.17)), np.clip(ring * 1.5, 0, 1))
    return rgba(blur(rgb, 1.0), blur(a, 0.9))


def dirt_mottle(seed=251):
    """Variant 3: city grime -- mottled road-dust film in painted steps, smudges and scuffs,
    splash speckle, a few drips."""
    rng = np.random.default_rng(seed)
    m = smooth(-0.1, 0.6, fbm(rng, 6, 4)) * 0.4
    smudge = blots(rng, 26, 10, 34, 1.0, 14.0) * rng.uniform(0.25, 0.55)
    spl = smooth(0.42, 0.62, fbm(rng, 80, 2)) * smooth(0.1, 0.6, fbm(rng, 3, 2)) * 0.5
    drips = streaks(rng, 22, (2.0, 4.0), (60, 260), (0.3, 0.6))
    a = np.clip(posterize(np.clip(m + smudge * 0.6 + spl + drips, 0, 1), 5, 0.4), 0, 0.75)
    rgb = col((0.30, 0.26, 0.20)) * (1 + 0.25 * fbm(rng, 10, 2))[..., None]
    return rgba(blur(rgb, 1.0), blur(a, 1.1))


DIRT_VARIANTS = (dirt_streaks, dirt_soot, dirt_damp, dirt_mottle)


# --- V3: building surfaces ----------------------------------------------------------------------
def siding(seed=307):
    """1.2 m tile: painted lap siding, 8 boards of 15 cm (light paint: tint per house), each board
    shadowed under the lap above and lit along its lower lip, brush strokes, paint peeling to grey
    wood along the laps, butt joints."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rows = 8
    ph = N / rows
    r = (y // ph).astype(int)
    ly = y - r * ph
    paint = col((0.9, 0.88, 0.83)) * (1 + 0.05 * rng.uniform(-1, 1, rows)[r][..., None])
    paint = paint * (1 + fbm(rng, 3, 2, sy=30.0)[..., None] * 0.06)
    pv = posterize(0.5 + 0.5 * fbm(rng, 4, 3), 5, 0.4) - 0.5
    paint = paint * (1 + pv[..., None] * 0.1)
    shade = 0.78 + 0.22 * smooth(0, ph * 0.55, ly)  # the lap above shades the board's top
    img = paint * shade[..., None]
    lip = smooth(ph - 10, ph - 4, ly) * (1 - smooth(ph - 3, ph - 1, ly))
    img = img * (1 + lip[..., None] * 0.14)
    gap = 1 - smooth(0.0, 2.5, np.minimum(ly, ph - ly))
    img = mix(img, np.array((0.18, 0.15, 0.12))[None, None, :], gap * 0.8)
    joints = rng.uniform(0, N, (rows, 2))
    jd = np.minimum(np.abs(wrapd(x, joints[r, 0])), np.abs(wrapd(x, joints[r, 1])))
    img = mix(img, np.array((0.25, 0.21, 0.17))[None, None, :], (1 - smooth(1.0, 3.0, jd)) * 0.8)
    gph = _grain(rng, 30, 1.0, 3, 2) + r * 0.5
    bare = col((0.5, 0.47, 0.42)) * (1 - 0.25 * _rings(gph, 5)[..., None])
    chipn = fbm(rng, 14, 3) + (1 - smooth(0, ph * 0.35, ph - ly)) * 0.5 + smooth(0.3, 0.7, fbm(rng, 3, 2)) * 0.3
    chip = smooth(0.6, 0.64, chipn)
    img = mix(img, bare * shade[..., None], chip)
    img = img * (1 - (smooth(0.54, 0.6, chipn) - chip)[..., None] * 0.15)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.1, stain=0.18)


def stone(seed=313):
    """2 m tile: dressed limestone ashlar -- 8 courses of 25 cm, blocks 40-90 cm long, thin pale
    joints, each block its own tone, tooled faces, chipped arrises, darker weathering low."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rows = 8
    bh = N / rows
    r = (y // bh).astype(int)
    ly = y - r * bh
    bid = np.zeros((N, N), int)
    edgex = np.full((N, N), 1e3)
    k = 0
    for rr in range(rows):
        xs = [rng.uniform(0, N)]
        while True:
            nx = xs[-1] + rng.uniform(0.2, 0.45) * N
            if nx - xs[0] > N - 0.15 * N:
                break
            xs.append(nx)
        sel = r == rr
        rel = (x[sel] - xs[0]) % N
        starts = np.array(xs) - xs[0]
        idx = np.searchsorted(starts, rel, side="right") - 1
        bid[sel] = k + idx
        ends = np.append(starts[1:], N)
        edgex[sel] = np.minimum(rel - starts[idx], ends[idx] - rel)
        k += len(xs)
    tone = rng.uniform(0.88, 1.1, k)[bid]
    hue = rng.uniform(-1, 1, k)[bid]
    base = mix(col((0.80, 0.76, 0.66)), col((0.76, 0.70, 0.58)), (hue * 0.5 + 0.5))
    tool = blur(fbm(rng, 40, 2, sy=0.4), 1.0)
    img = base * tone[..., None] * (1 + tool[..., None] * 0.05)
    v = posterize(0.5 + 0.5 * fbm(rng, 5, 3), 5, 0.4) - 0.5
    img = img * (1 + v[..., None] * 0.12)
    inside = np.minimum(edgex, np.minimum(ly, bh - ly)) + vnoise(rng, 96) * 1.4
    hi = (1 - smooth(1.0, 6.0, np.minimum(ly, edgex))) * (inside > 1.5)
    lo = 1 - smooth(1.0, 8.0, bh - ly)
    img = img * (1 + hi[..., None] * 0.15) * (1 - lo[..., None] * 0.18)
    joint = 1 - smooth(0.8, 2.2, inside)
    img = mix(img, col((0.86, 0.83, 0.76)) * 0.85, joint)
    chip = (fbm(rng, 28, 2) > 0.5) & (inside < 6)
    img = np.where(chip[..., None], img * 0.82, img)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.16, stain=0.22)


def stucco(seed=331):
    """2 m tile: rough-cast stucco (light: tint per building) -- a pebbly dash in painted light and
    shadow steps, broad trowel patches, hairline map cracks."""
    rng = np.random.default_rng(seed)
    m, lit, tone = pebbles(rng, 220, 0.38)
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 4), 6, 0.4) - 0.5
    img = col((0.88, 0.86, 0.80)) * (1 + v[..., None] * 0.14)
    img = img * (1 - m[..., None] * 0.16 + (lit[..., None] - 0.5 * m[..., None]) * 0.42)
    img = img * (1 + tone[..., None] * 0.05 * m[..., None])
    img = img * (1 - (1 - m)[..., None] * smooth(0.0, 0.5, fbm(rng, 200, 1))[..., None] * 0.12)
    f1, f2, _ = cells(rng, 7, jitter=0.9)
    crack = (1 - smooth(0.0, 0.012, f2 - f1)) * smooth(0.3, 0.6, fbm(rng, 4, 2))
    img = mix(img, col((0.45, 0.42, 0.37)), crack * 0.6)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.12, stain=0.2)


def roof_felt(seed=347):
    """2 m tile: a tarred felt flat roof -- 4 rolled sheets of 50 cm with a tar bead on each lap,
    gravel speckle, darker patch repairs, blisters, puddle marks."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rows = 4
    ph = N / rows
    r = (y // ph).astype(int)
    ly = y - r * ph
    img = col((0.26, 0.26, 0.27)) * rng.uniform(0.9, 1.1, rows)[r][..., None]
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 3), 5, 0.4) - 0.5
    img = img * (1 + v[..., None] * 0.18)
    m, lit, tone = pebbles(rng, 300, 0.3)
    grav = m * smooth(-0.2, 0.4, fbm(rng, 6, 2))
    img = mix(img, col((0.55, 0.52, 0.48)) * (1 + tone[..., None] * 0.15), grav * 0.55)
    lap = 1 - smooth(2, 9, ly)
    img = mix(img, col((0.12, 0.12, 0.13)), lap * 0.85)
    img = img * (1 + (smooth(9, 12, ly) - smooth(12, 18, ly))[..., None] * 0.25)
    img = rects(rng, img, x, y, 2, (60, 160), (40, 100), 0.86, (0.16, 0.16, 0.16))
    img = img * (1 + blots(rng, 30, 5, 14, 1.0, 4.0)[..., None] * 0.12)
    st = fbm(rng, 3, 3)
    img = mix(img, col((0.32, 0.31, 0.29)), (smooth(0.3, 0.33, st) - smooth(0.36, 0.45, st)) * 0.25)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.08, stain=0.1)


def shingle(seed=353):
    """1.2 m tile: three-tab asphalt shingles (mid grey: tint red or blue), 6 courses of 20 cm,
    staggered slots, each tab its own tone, granule speckle, a dark shadow line under each course,
    a few tabs missing to the black felt."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    rows = 6
    ph = N / rows
    r = (y // ph).astype(int)
    ly = y - r * ph
    tabs = 4
    tw = N / tabs
    xo = (x + (r % 2) * tw / 2 + (r % 3) * tw / 6) % N
    t = (xo // tw).astype(int)
    tid = r * tabs + t
    tone = rng.uniform(0.82, 1.15, rows * tabs)[tid]
    img = col((0.62, 0.6, 0.58)) * tone[..., None]
    gm = smooth(0.2, 0.7, fbm(rng, 160, 2))
    img = img * (1 + (gm[..., None] - 0.5) * 0.18)
    lx = xo - t * tw
    slot = (1 - smooth(1.5, 4.0, np.minimum(lx, tw - lx))) * smooth(ph * 0.35, ph * 0.45, ly)
    img = mix(img, col((0.1, 0.09, 0.09)), slot * 0.9)
    under = 1 - smooth(0, 14, ly)
    img = img * (1 - under[..., None] * 0.45)
    img = img * (1 + (smooth(ph - 8, ph - 2, ly))[..., None] * 0.15)
    miss = rng.random(rows * tabs) < 0.06
    img = np.where((miss[tid] & (ly > ph * 0.3))[..., None], col((0.09, 0.08, 0.08)), img)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.14, stain=0.18)


def metal(seed=367):
    """1 m tile: painted sheet metal (light: tint per object) -- brushed paint strokes, scratches
    through to grey steel, rust blooms with a run below."""
    rng = np.random.default_rng(seed)
    img = col((0.88, 0.88, 0.86)) * (1 + fbm(rng, 2, 2, sy=40.0)[..., None] * 0.05)
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 3), 5, 0.4) - 0.5
    img = img * (1 + v[..., None] * 0.1)
    img = mix(img, col((0.55, 0.56, 0.58)), scratches(rng, 40, 20, 110, 1.1, 0.4) * 0.85)
    rust_z = smooth(0.42, 0.62, fbm(rng, 5, 4))
    img = mix(img, col((0.55, 0.30, 0.16)) * (1 + fbm(rng, 30, 2)[..., None] * 0.3), rust_z * 0.85)
    runs = streaks(rng, 18, (2.0, 5.0), (60, 240), (0.3, 0.6)) * smooth(0.2, 0.5, fbm(rng, 5, 4))
    img = mix(img, col((0.50, 0.32, 0.2)), runs * 0.6)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.08, stain=0.12)


def enamel(seed=373):
    """1 m tile: glossy white enamel (fridges, the Round Bun's bands) -- faint warm yellowing,
    soft gloss mottling, a few chips to black-blue steel ringed in rust."""
    rng = np.random.default_rng(seed)
    img = col((0.95, 0.94, 0.9))
    img = mix(img, col((0.9, 0.86, 0.72)), smooth(0.1, 0.7, fbm(rng, 3, 3)) * 0.35)
    img = img * (1 + posterize(0.5 + 0.5 * fbm(rng, 4, 3), 5, 0.4)[..., None] * 0.04 - 0.02)
    chip = np.zeros((N, N))
    ring = np.zeros((N, N))
    for _ in range(14):
        cx, cy, rr = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(3, 11)
        stamp(ring, cx, cy, rr + 4, 1.0, 3.0)
        stamp(chip, cx, cy, rr, 1.0, 1.0)
    img = mix(img, col((0.6, 0.38, 0.22)), np.clip(ring - chip, 0, 1) * 0.6)
    img = mix(img, col((0.13, 0.14, 0.18)), chip)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.05, stain=0.06)


def tile(seed=379):
    """1 m tile: square glazed ceramic tiles of 12.5 cm (white: tint per room), grey grout gone
    dirty, each tile its own tone and a glaze glint at a corner, a few cracked."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    n = 8
    s = N / n
    ty, tx = (y // s).astype(int), (x // s).astype(int)
    tid = ty * n + tx
    ly, lx = y - ty * s, x - tx * s
    tone = rng.uniform(0.92, 1.06, n * n)[tid]
    img = col((0.93, 0.92, 0.88)) * tone[..., None]
    d = np.minimum(np.minimum(ly, s - ly), np.minimum(lx, s - lx))
    glint = (1 - smooth(4, 26, np.hypot(lx - 14, ly - 14))) * 0.12
    img = img * (1 + glint[..., None])
    img = img * (1 - (1 - smooth(3, 9, np.minimum(s - ly, s - lx)))[..., None] * 0.1)
    grout = 1 - smooth(1.5, 3.5, d)
    gcol = mix(col((0.62, 0.6, 0.55)), col((0.32, 0.29, 0.24)), smooth(-0.2, 0.6, fbm(rng, 6, 2)))
    img = mix(img, gcol, grout)
    f1, f2, _ = cells(rng, 5)
    crk = (1 - smooth(0.0, 0.01, f2 - f1)) * (rng.random(n * n) < 0.12)[tid]
    img = mix(img, col((0.25, 0.23, 0.2)), crk * 0.8)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.08, stain=0.12)


def lino(seed=383):
    """1 m tile: vinyl composition floor tiles, 4 x 4 of 25 cm (pale: tint per floor), marbled
    chips in each, alternate tiles a shade apart, scuffs, yellowed wax at the seams."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    n = 4
    s = N / n
    ty, tx = (y // s).astype(int), (x // s).astype(int)
    ly, lx = y - ty * s, x - tx * s
    chk = ((ty + tx) % 2) * 0.06
    img = col((0.86, 0.86, 0.83)) * (1 - chk)[..., None]
    marb = fbm(rng, 6, 4, sy=0.3)
    img = img * (1 - smooth(0.35, 0.6, marb)[..., None] * 0.08)
    spk = (fbm(rng, 128, 1) > 0.55) * 0.12 - (fbm(rng, 128, 1) > 0.6) * 0.1
    img = img * (1 + spk[..., None])
    d = np.minimum(np.minimum(ly, s - ly), np.minimum(lx, s - lx))
    img = mix(img, col((0.55, 0.5, 0.4)), (1 - smooth(1.0, 2.5, d)) * 0.7)
    img = mix(img, col((0.78, 0.72, 0.55)), (1 - smooth(2, 12, d)) * 0.2)
    img = mix(img, col((0.25, 0.24, 0.24)), scratches(rng, 30, 15, 60, 2.0, 1.0) * 0.5)
    img = blur(img, 0.7)
    return wear(rng, img, soot=0.06, stain=0.12)


def carpet(seed=389):
    """0.5 m tile: an arcade carpet -- deep purple with neon confetti (pink squiggles, cyan and
    yellow shapes), fibre fuzz, worn grey paths and dark stains (painted in colour: no tint)."""
    rng = np.random.default_rng(seed)
    img = col((0.30, 0.16, 0.42)) * (1 + fbm(rng, 200, 2)[..., None] * 0.12)
    for c, cnt, rr in (((0.95, 0.35, 0.75), 18, 9.0), ((0.3, 0.85, 0.9), 14, 11.0), ((0.98, 0.85, 0.3), 12, 8.0)):
        m = np.zeros((N, N))
        for _ in range(cnt):
            pts = [(rng.uniform(0, N), rng.uniform(0, N))]
            a = rng.uniform(0, 2 * np.pi)
            for _ in range(rng.integers(2, 5)):
                a += rng.uniform(-1.6, 1.6)
                pts.append((pts[-1][0] + np.cos(a) * 30, pts[-1][1] + np.sin(a) * 30))
            stroke(m, pts, rr * 0.45, rr * 0.45, 1.0)
        img = mix(img, col(c) * 0.9, m * 0.85)
    img = img * (1 + fbm(rng, 256, 1)[..., None] * 0.1)
    worn = smooth(0.25, 0.7, fbm(rng, 2, 3))
    img = mix(img, img.mean(-1, keepdims=True) * np.array((0.95, 0.92, 1.0))[None, None, :] * 1.1, worn * 0.45)
    img = img * (1 - blots(rng, 6, 20, 50, 0.5, 20.0)[..., None] * 0.6)
    return blur(img, 0.7)


def fabric(seed=397):
    """0.5 m tile: upholstery twill (light: tint per piece) -- a diagonal weave in fine threads,
    pilled and worn paler on the high spots, a few dark stains."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    p = 8.0
    tw = np.sin((x + y) / p * np.pi) * 0.5 + 0.5
    warp = np.sin(x / (p / 2) * np.pi) * 0.5 + 0.5
    img = col((0.86, 0.84, 0.8)) * (0.84 + 0.12 * tw + 0.05 * warp)[..., None]
    img = img * (1 + fbm(rng, 64, 2)[..., None] * 0.06)
    worn = smooth(0.2, 0.7, fbm(rng, 3, 3))
    img = mix(img, col((0.95, 0.94, 0.9)), worn * 0.25)
    img = img * (1 + ((fbm(rng, 160, 1) > 0.5) * worn * 0.08)[..., None])
    img = img * (1 - blots(rng, 5, 20, 60, 0.6, 30.0)[..., None] * 0.35)
    img = blur(img, 0.5)
    return wear(rng, img, soot=0.05, stain=0.08)


# --- V3: ground ---------------------------------------------------------------------------------
def asphalt(seed=401):
    """4 m tile: worn street asphalt -- dark mix with light and dark aggregate, patched rectangles,
    sealed cracks (black tar squiggles), oil drips."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    img = col((0.25, 0.25, 0.27))
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 4), 6, 0.45) - 0.5
    img = img * (1 + v[..., None] * 0.18)
    agg = fbm(rng, 256, 1)
    img = img * (1 + (smooth(0.3, 0.6, agg) * 0.35 - smooth(-0.6, -0.3, agg) * 0.25)[..., None])
    img = rects(rng, img, x, y, 3, (50, 150), (50, 140), 0.9)
    seal = np.zeros((N, N))
    for _ in range(7):
        pts = [(rng.uniform(0, N), rng.uniform(0, N))]
        a = rng.uniform(0, 2 * np.pi)
        for _ in range(rng.integers(8, 20)):
            a += rng.normal(0, 0.45)
            pts.append((pts[-1][0] + np.cos(a) * 16, pts[-1][1] + np.sin(a) * 16))
        stroke(seal, pts, 3.2, 2.0, 1.0)
    img = mix(img, col((0.08, 0.08, 0.09)), seal * 0.9)
    img = img * (1 - blots(rng, 8, 8, 30, 0.5, 12.0)[..., None] * 0.45)
    return blur(img, 0.7)


def paving(seed=409):
    """2 m tile: a concrete sidewalk -- 2 x 2 slabs of 1 m (stamped joints, broom finish), each slab
    its own tone, a few cracks, stains and old gum spots, grit in the joints."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    s = N / 2
    ty, tx = (y // s).astype(int), (x // s).astype(int)
    tid = ty * 2 + tx
    ly, lx = y - ty * s, x - tx * s
    img = col((0.68, 0.66, 0.62)) * rng.uniform(0.92, 1.06, 4)[tid][..., None]
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 4), 6, 0.45) - 0.5
    img = img * (1 + v[..., None] * 0.12)
    img = img * (1 + fbm(rng, 4, 1, sy=120.0)[..., None] * 0.04)
    d = np.minimum(np.minimum(ly, s - ly), np.minimum(lx, s - lx))
    img = img * (1 - (1 - smooth(2, 10, d))[..., None] * 0.1)
    img = mix(img, col((0.3, 0.28, 0.25)), 1 - smooth(1.0, 3.0, d))
    f1, f2, _ = cells(rng, 4)
    crk = (1 - smooth(0.0, 0.008, f2 - f1)) * smooth(0.2, 0.5, fbm(rng, 3, 2))
    img = mix(img, col((0.28, 0.27, 0.25)), crk * 0.85)
    img = mix(img, col((0.36, 0.35, 0.34)), blots(rng, 25, 2.0, 3.5, 1.0, 1.0) * 0.6)
    img = img * (1 - blots(rng, 3, 60, 120, 0.5, 50.0)[..., None] * 0.14)
    img = blur(img, 0.6)
    return wear(rng, img, soot=0.1, stain=0.0)


def grass(seed=419):
    """4 m tile: stylised lawn -- painted clumps in three green steps, short blade strokes, sun-dried
    yellow patches and a few darker clover spots."""
    rng = np.random.default_rng(seed)
    clump = posterize(0.5 + 0.5 * fbm(rng, 10, 3), 3, 0.35)
    img = mix(col((0.27, 0.45, 0.19)), col((0.45, 0.66, 0.28)), clump)
    blades = smooth(0.3, 0.7, fbm(rng, 64, 2, sy=3.0))
    img = img * (0.9 + 0.2 * blades)[..., None]
    img = mix(img, col((0.62, 0.62, 0.32)), smooth(0.25, 0.55, fbm(rng, 3, 3)) * 0.45)
    clov = smooth(0.45, 0.6, fbm(rng, 24, 2)) * smooth(0.0, 0.4, fbm(rng, 4, 2))
    img = mix(img, col((0.2, 0.36, 0.16)), clov * 0.6)
    return blur(img, 0.8)


def dirt(seed=431):
    """4 m tile: packed waste-ground earth -- brown in painted steps, pebbles with a lit top, dry
    cracks, damp darker hollows, sparse tufts of dead grass."""
    rng = np.random.default_rng(seed)
    v = posterize(0.5 + 0.5 * fbm(rng, 5, 4), 5, 0.4)
    img = mix(col((0.40, 0.33, 0.25)), col((0.55, 0.47, 0.36)), v)
    m, lit, tone = pebbles(rng, 90, 0.33)
    m = m * smooth(-0.3, 0.3, fbm(rng, 4, 2))
    stones = col((0.6, 0.57, 0.52)) * (1 + tone[..., None] * 0.18) * (0.8 + 0.4 * lit[..., None])
    img = mix(img, stones, m * 0.9)
    f1, f2, _ = cells(rng, 9)
    crk = (1 - smooth(0.0, 0.012, f2 - f1)) * smooth(0.0, 0.5, fbm(rng, 3, 2))
    img = mix(img, col((0.24, 0.19, 0.14)), crk * 0.7)
    img = img * (1 - smooth(0.2, 0.6, fbm(rng, 3, 3))[..., None] * 0.2)
    tuft = smooth(0.55, 0.75, fbm(rng, 40, 2)) * smooth(0.1, 0.5, fbm(rng, 4, 2))
    img = mix(img, col((0.52, 0.52, 0.3)), tuft * 0.7)
    return blur(img, 0.7)


def gravel(seed=443):
    """2 m tile: a park path of fine beige gravel -- packed stones in light and shadow on a sandy
    bed, scuffed bare patches."""
    rng = np.random.default_rng(seed)
    base = col((0.70, 0.62, 0.48)) * (1 + fbm(rng, 6, 3)[..., None] * 0.1)
    m, lit, tone = pebbles(rng, 260, 0.42)
    st = mix(col((0.82, 0.75, 0.62)), col((0.66, 0.6, 0.52)), tone * 0.5 + 0.5)
    img = mix(base * 0.85, st * (0.78 + 0.4 * lit[..., None]), m)
    img = mix(img, col((0.74, 0.66, 0.5)), smooth(0.3, 0.6, fbm(rng, 4, 3)) * 0.4)
    return blur(img, 0.6)


V3_TEXTURES = (("siding", siding), ("stone", stone), ("stucco", stucco), ("roof_felt", roof_felt),
               ("shingle", shingle), ("metal", metal), ("enamel", enamel), ("tile", tile), ("lino", lino),
               ("carpet", carpet), ("fabric", fabric), ("asphalt", asphalt), ("paving", paving),
               ("grass", grass), ("dirt", dirt), ("gravel", gravel))


def paint_dirt_walls():
    """The four dirty-wall variants stacked top to bottom (1024 x 4096 RGBA): the editor imports it
    as a Texture2DArray of four 1024 px slices (dirt_walls.png.import)."""
    layers = [fn() for fn in DIRT_VARIANTS]
    write_png(OUT + "dirt_walls.png", np.concatenate(layers, 0))
    print("dirt_walls", len(layers))


# --- GPF: the arena ground (patchy grass) -------------------------------------------------------
def lawn_lush(seed=461):
    """Ground variant 1, 4 m tile: thicker lawn -- deeper greens in painted clumps, clover drifts,
    a scatter of daisies and buttercups."""
    rng = np.random.default_rng(seed)
    clump = posterize(0.5 + 0.5 * fbm(rng, 8, 3), 3, 0.35)
    img = mix(col((0.22, 0.42, 0.17)), col((0.38, 0.62, 0.24)), clump)
    blades = smooth(0.3, 0.7, fbm(rng, 72, 2, sy=3.0))
    img = img * (0.88 + 0.24 * blades)[..., None]
    clov = smooth(0.4, 0.58, fbm(rng, 20, 2)) * smooth(-0.1, 0.4, fbm(rng, 3, 2))
    img = mix(img, col((0.17, 0.33, 0.14)), clov * 0.7)
    fl = np.zeros((N, N))
    fy = np.zeros((N, N))
    for k in range(260):
        x, y = rng.uniform(0, N), rng.uniform(0, N)
        stamp(fl if k % 3 else fy, x, y, rng.uniform(1.6, 2.6), 1.0, 0.8)
    img = mix(img, col((0.95, 0.94, 0.86)), fl * 0.9)
    img = mix(img, col((0.98, 0.84, 0.22)), fy * 0.9)
    return blur(img, 0.7)


def lawn_dry(seed=467):
    """Ground variant 2, 4 m tile: sun-scorched lawn -- yellowed straw patches over tired green,
    seed heads, a few dandelion rosettes."""
    rng = np.random.default_rng(seed)
    clump = posterize(0.5 + 0.5 * fbm(rng, 10, 3), 3, 0.35)
    img = mix(col((0.32, 0.46, 0.2)), col((0.5, 0.64, 0.3)), clump)
    straw = smooth(0.05, 0.45, fbm(rng, 4, 3))
    img = mix(img, col((0.66, 0.62, 0.34)), straw * 0.7)
    blades = smooth(0.3, 0.7, fbm(rng, 64, 2, sy=3.0))
    img = img * (0.9 + 0.2 * blades)[..., None]
    ros = np.zeros((N, N))
    for k in range(40):
        stamp(ros, rng.uniform(0, N), rng.uniform(0, N), rng.uniform(5, 9), 1.0, 2.0)
    img = mix(img, col((0.24, 0.4, 0.16)), ros * 0.8)
    return blur(img, 0.8)


def lawn_worn(seed=479):
    """Ground variant 3, 4 m tile: trampled grass -- thin, flattened, yellow-green, earth showing
    through in scuffed bald spots and along trodden lines."""
    rng = np.random.default_rng(seed)
    clump = posterize(0.5 + 0.5 * fbm(rng, 9, 3), 3, 0.4)
    img = mix(col((0.38, 0.47, 0.22)), col((0.55, 0.6, 0.32)), clump)
    earth = mix(col((0.42, 0.34, 0.24)), col((0.52, 0.44, 0.32)), 0.5 + 0.5 * fbm(rng, 6, 3))
    bald = smooth(0.0, 0.25, fbm(rng, 6, 4)) * 0.85
    scuff = smooth(0.35, 0.6, fbm(rng, 18, 2, sy=0.4)) * 0.5
    img = mix(img, earth, np.clip(posterize(np.clip(bald + scuff, 0, 1), 4, 0.5), 0, 1))
    blades = smooth(0.3, 0.7, fbm(rng, 48, 2, sy=2.0))
    img = img * (0.9 + 0.16 * blades)[..., None]
    return blur(img, 0.8)


def earth_trodden(seed=487):
    """Ground variant 4, 4 m tile: bare trodden earth -- packed brown in painted steps, worn
    smooth and lighter, grit and small stones, damp dark dips, odd tufts hanging on."""
    rng = np.random.default_rng(seed)
    v = posterize(0.5 + 0.5 * fbm(rng, 5, 4), 5, 0.4)
    img = mix(col((0.42, 0.34, 0.25)), col((0.58, 0.49, 0.37)), v)
    m, lit, tone = pebbles(rng, 48, 0.3)
    m = m * smooth(0.0, 0.5, fbm(rng, 4, 2))
    stones = col((0.6, 0.56, 0.5)) * (1 + tone[..., None] * 0.15) * (0.85 + 0.3 * lit[..., None])
    img = mix(img, stones, m * 0.6)
    img = img * (1 - smooth(0.25, 0.6, fbm(rng, 3, 3))[..., None] * 0.22)
    tuft = smooth(0.58, 0.78, fbm(rng, 36, 2)) * smooth(0.2, 0.6, fbm(rng, 4, 2))
    img = mix(img, col((0.42, 0.52, 0.24)), tuft * 0.8)
    return blur(img, 0.7)


GROUND_LAYERS = (grass, lawn_lush, lawn_dry, lawn_worn, earth_trodden)


def paint_ground():
    """The arena ground's five layers stacked top to bottom (1024 x 5120 RGB; imported as a
    Texture2DArray, ground_layers.png.import): three lawns, trampled grass, bare trodden earth."""
    layers = [fn() for fn in GROUND_LAYERS]
    write_png(OUT + "ground_layers.png", np.concatenate(layers, 0))
    print("ground_layers", len(layers))


# --- ground zones: what the lawn gives way to (gravel lots, cracked hardpan, meadow) -------------
def zone_gravel(seed=503):
    """Zone 0, 4 m tile: a crushed-stone lot -- gray and tan stones of mixed size packed on a
    darker bed, oil-dark stains, wheel-pressed finer strips, weeds pushing up in drifts."""
    rng = np.random.default_rng(seed)
    bed = mix(col((0.40, 0.38, 0.35)), col((0.52, 0.49, 0.44)), posterize(0.5 + 0.5 * fbm(rng, 5, 3), 4, 0.4))
    m, lit, tone = pebbles(rng, 150, 0.44)
    st = mix(col((0.74, 0.72, 0.68)), col((0.60, 0.55, 0.47)), tone * 0.5 + 0.5)
    img = mix(bed, st * (0.76 + 0.42 * lit[..., None]), m)
    m2, lit2, tone2 = pebbles(rng, 46, 0.36)
    m2 = m2 * smooth(0.0, 0.4, fbm(rng, 5, 2))
    big = mix(col((0.80, 0.78, 0.74)), col((0.55, 0.53, 0.52)), tone2 * 0.5 + 0.5)
    img = mix(img, big * (0.74 + 0.46 * lit2[..., None]), m2)
    img = mix(img, col((0.56, 0.53, 0.47)), smooth(0.35, 0.6, fbm(rng, 3, 2, sy=0.25)) * 0.45)   # pressed strips
    img = img * (1 - smooth(0.3, 0.65, fbm(rng, 4, 3))[..., None] * 0.3)   # stains
    weed = smooth(0.5, 0.7, fbm(rng, 44, 2)) * smooth(0.15, 0.5, fbm(rng, 4, 2))
    img = mix(img, col((0.38, 0.5, 0.22)), weed * 0.85)
    return blur(img, 0.6)


def zone_hardpan(seed=509):
    """Zone 1, 4 m tile: dried, cracked clay -- pale plates curling at their edges between dark
    cracks, a finer crazing inside the plates, dust drifts, a few dead tufts in the cracks."""
    rng = np.random.default_rng(seed)
    v = posterize(0.5 + 0.5 * fbm(rng, 4, 3), 4, 0.4)
    img = mix(col((0.56, 0.47, 0.35)), col((0.72, 0.62, 0.47)), v)
    f1, f2, cid = cells(rng, 11)
    edge = f2 - f1
    plate_tone = rng.uniform(-1.0, 1.0, 11 * 11)[cid]
    img = img * (1 + plate_tone[..., None] * 0.07)
    img = mix(img, col((0.80, 0.71, 0.56)), (smooth(0.05, 0.16, edge) - smooth(0.16, 0.34, edge)) * 0.45)   # curled lit rim
    img = mix(img, col((0.25, 0.19, 0.14)), 1 - smooth(0.0, 0.035, edge))
    g1, g2, _ = cells(rng, 34)
    img = mix(img, col((0.38, 0.3, 0.22)), (1 - smooth(0.0, 0.03, g2 - g1)) * smooth(0.1, 0.5, fbm(rng, 5, 2)) * 0.55)
    img = mix(img, col((0.76, 0.68, 0.54)), smooth(0.3, 0.7, fbm(rng, 3, 3)) * 0.3)   # dust
    tuft = smooth(0.6, 0.8, fbm(rng, 40, 2)) * (1 - smooth(0.02, 0.12, edge))
    img = mix(img, col((0.55, 0.52, 0.28)), tuft * 0.9)
    return blur(img, 0.6)


def zone_meadow(seed=521):
    """Zone 2, 4 m tile: unmown meadow -- long grass in deep and pale green swathes laid over by
    the wind, seed-head straw streaks, thistle-dark clumps, poppies, daisies and cornflowers."""
    rng = np.random.default_rng(seed)
    clump = posterize(0.5 + 0.5 * fbm(rng, 6, 3), 4, 0.35)
    img = mix(col((0.21, 0.43, 0.16)), col((0.42, 0.62, 0.24)), clump)
    lay = smooth(0.25, 0.75, fbm(rng, 30, 2, sy=4.0))
    img = img * (0.8 + 0.4 * lay)[..., None]
    straw = smooth(0.4, 0.62, fbm(rng, 26, 2, sy=6.0)) * smooth(0.0, 0.45, fbm(rng, 3, 2))
    img = mix(img, col((0.72, 0.66, 0.36)), straw * 0.6)
    dark = smooth(0.25, 0.5, fbm(rng, 7, 2))
    img = mix(img, col((0.13, 0.3, 0.14)), dark * 0.3)
    red, white, blue = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    for k in range(420):
        stamp((red, white, blue, white)[k % 4], rng.uniform(0, N), rng.uniform(0, N), rng.uniform(2.6, 4.4), 1.0, 0.8)
    drift = smooth(-0.1, 0.35, fbm(rng, 3, 2))
    img = mix(img, col((0.86, 0.2, 0.14)), red * drift * 0.95)
    img = mix(img, col((0.96, 0.95, 0.86)), white * 0.9)
    img = mix(img, col((0.36, 0.45, 0.85)), blue * (1 - drift) * 0.95)
    return blur(img, 0.7)


ZONE_LAYERS = (zone_gravel, zone_hardpan, zone_meadow)


def paint_zones():
    """The ground zones' three layers stacked top to bottom (1024 x 3072 RGB; imported as a
    Texture2DArray, ground_zones.png.import): gravel lot, cracked hardpan, meadow."""
    layers = [fn() for fn in ZONE_LAYERS]
    write_png(OUT + "ground_zones.png", np.concatenate(layers, 0))
    print("ground_zones", len(layers))


def paint_all(names=None):
    import os
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("brick", brick), ("plaster", plaster), ("boards", boards), ("concrete", concrete),
                     ("grime", grime), ("cracks", cracks), ("oak", oak), ("walnut", walnut),
                     ("paintwood", paintwood), ("plywood", plywood), ("doorpaint", doorpaint), ("marble", marble),
                     ("steel", steel)) + V3_TEXTURES:
        if names and name not in names:
            continue
        img = fn()
        write_png(OUT + name + ".png", img)
        print(name, img.shape)
    if not names or "dirt_walls" in names:
        paint_dirt_walls()
    if not names or "ground_layers" in names:
        paint_ground()
    if not names or "ground_zones" in names:
        paint_zones()
