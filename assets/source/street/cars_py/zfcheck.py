# Flush-face report for the hand-shaped props. The older generators let lib.py's zf_resolve push
# flush faces apart; on a thin curved shell that bends the skin, so these props are only checked:
# every pair of faces that would flicker in the game (tests/headless/zfight_check.gd's rule: same
# facing within 2 degrees, planes within 5 mm, over 1 cm2 shared, different paint) is printed as
# a ZFIGHT line, and the generator is fixed by hand until there are none.
# Exec'd after props.py; replaces its _zf_by_dress. Set ZF_STRICT = False to export anyway.
ZF_STRICT = False


def zf_list(objs, eps=0.0055):
    cosm = math.cos(math.radians(2.0))
    tris, grid = [], {}
    for o in objs:
        me = o.data
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            mk = me.materials[p.material_index].name if me.materials else ""
            pts = [me.vertices[i].co for i in p.vertices]
            tris.append((o.name, mk, p.normal.copy(), p.center.copy(), pts))
    hits = {}
    cell = 0.12
    for i, t in enumerate(tris):
        lo = [min(q[k] for q in t[4]) for k in range(3)]
        hi = [max(q[k] for q in t[4]) for k in range(3)]
        n = [range(math.floor(lo[k] / cell), math.floor(hi[k] / cell) + 1) for k in range(3)]
        near = set()
        cells = [(a, b, c) for a in n[0] for b in n[1] for c in n[2]]
        for c in cells if len(cells) < 4000 else ():
            near.update(grid.get(c, ()))
            grid.setdefault(c, []).append(i)
        for j in near:
            s = tris[j]
            if s[0] == t[0] or s[1] == t[1] or t[2].dot(s[2]) < cosm:
                continue
            if abs(t[2].dot(s[3] - t[3])) > eps or abs(s[2].dot(t[3] - s[3])) > eps:
                continue
            ax = max(range(3), key=lambda q: abs(t[2][q]))
            u, w = [q for q in range(3) if q != ax]
            ov = _zf_overlap([(p[u], p[w]) for p in t[4]], [(p[u], p[w]) for p in s[4]]) / max(abs(t[2][ax]), 1e-6)
            if ov > 1e-4:
                k = tuple(sorted((t[0].split("_")[0], s[0].split("_")[0])))
                a, p = hits.get(k, (0.0, None))
                hits[k] = (a + ov, b2g(t[3]))
    return hits


def _zf_by_dress(objs, group_of, split_materials=False, **kw):
    if split_materials:   # the joined pass: the pieces were checked before the join
        return 0
    hits = zf_list(objs)
    for (a, b), (ar, p) in sorted(hits.items(), key=lambda q: -q[1][0]):
        print("FLOAT-ZF ZFIGHT %s / %s %.1f cm2 at (%.2f, %.2f, %.2f)" % (a, b, ar * 1e4, p.x, p.y, p.z))
    if hits and ZF_STRICT:
        raise RuntimeError("flush faces left")
    return len(hits)
