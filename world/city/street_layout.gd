class_name StreetLayout
extends RefCounted
## Pure street geometry for one CityStreetSpec: road extents after clipping to street_radius,
## junctions (4-way crossings and T-junctions), sidewalk rects, blocks, and the sidewalk height
## field. No nodes; CityStreets builds meshes and bodies from this, and its query API reads it.
## XZ plane: a Vector2 / Rect2 here is (x, z).
##
## Network rules:
## - Each road starts at the longest extent whose pavement, side sidewalks and end caps fit in
##   street_radius. Those ends are rim ends and get a sidewalk cap -- unless the spec has a
##   border_radius: then (after the network settles) every rim end opens, no cap, and runs on
##   through the border (see _open_rim_ends, road_rects vs full_road_rects, gates()).
## - Where two roads meet and each runs fully across the other's band (pavement + sidewalks), it
##   is a 4-way crossing.
## - Where they meet but don't both fit, one terminates at the other in a T: the road that doesn't
##   cover the other; if neither does, the outer one (larger |offset|); if still tied, the z-road.
##   The terminating road's pavement runs up to the through road's pavement edge (no cap) and the
##   through road's sidewalk opens there with corner squares. The through road keeps its extent.
## - If the through road doesn't span the terminator's band either (it ends inside the junction),
##   there is no T: the terminator stops short with its own cap, its sidewalk meeting the through
##   road's and the pavements never overlapping. Both caps are at the circle edge (rim caps).
## - Extents are recomputed from the raw lengths on every settle pass, so nothing is stranded. A
##   road left shorter than sidewalk_width is dropped and the network settles again.

const SNAP: float = 0.0001
const EPS: float = 0.001
const MAX_PASSES: int = 32
const PAD: float = 1.0  ## ground cells around the street grid
const END_TEE: int = 0  ## a terminated end that joins the through road in a T
const END_CAP_BEFORE: int = 1  ## a terminated end that stops short with its own cap
const BORDER_SIDES: int = 96  ## ArenaBorder's default segment count: border_poly matches its ring

enum Cell { GROUND, ROAD, SIDEWALK }


## One road: across is its center line (x for a north-south road, z for an east-west one), and
## [lo, hi] is its pavement extent along the way it runs. A rim end has a sidewalk cap beyond
## it; a junction end stops at a through road's pavement edge.
class Road:
	var along_x: bool  ## true: an east-west road (from z_roads), running along x
	var across: float
	var lo: float
	var hi: float
	var lo_junction: bool = false
	var hi_junction: bool = false
	var lo_short: bool = false  ## lo end stops short of a crossing road with its own cap
	var hi_short: bool = false
	## With a border (spec.border_radius > 0) every rim end is open: no cap, the pavement runs on
	## through the border to lo_out / hi_out (lo / hi stay the settled network extent).
	var lo_open: bool = false
	var hi_open: bool = false
	var lo_out: float = 0.0
	var hi_out: float = 0.0

	## An end at the circle edge (not a T, not a short cap): capped at street_radius, or open
	## through the border when the spec has one.
	func lo_rim() -> bool:
		return not lo_junction and not lo_short

	func hi_rim() -> bool:
		return not hi_junction and not hi_short

	## Where the pavement really ends: lo / hi, or past the border for an open end.
	func lo_end() -> float:
		return lo_out if lo_open else lo

	func hi_end() -> float:
		return hi_out if hi_open else hi

	func alive() -> bool:
		return hi - lo > 0.001

	## The settled network extent [lo, hi].
	func rect(half_w: float) -> Rect2:
		return _rect_between(lo, hi, half_w)

	## The whole pavement, open ends included (past the border too).
	func full_rect(half_w: float) -> Rect2:
		return _rect_between(lo_end(), hi_end(), half_w)

	func _rect_between(t0: float, t1: float, half_w: float) -> Rect2:
		if along_x:
			return Rect2(t0, across - half_w, t1 - t0, half_w * 2.0)
		return Rect2(across - half_w, t0, half_w * 2.0, t1 - t0)


## A 4-way crossing (term == -1) or a T-junction where road `term` ends at the other road.
class Junction:
	var at: Vector2  ## (x of the north-south road, z of the east-west road)
	var ns: int  ## index into roads
	var ew: int
	var term: int = -1
	## For a T: the side (+1 / -1, along the through road's across axis) the terminator comes from.
	var term_side: float = 0.0

	func is_tee() -> bool:
		return term >= 0

	func through() -> int:
		return ew if term == ns else ns


var road_width: float
var sidewalk_width: float
var curb_height: float
var bevel_run: float
var street_radius: float
## The border (spec.border_radius; 0 = none) and how far open rim ends run past it.
var border_radius: float
var outer_length: float
## The playable area's edge: a BORDER_SIDES-gon with apothem border_radius whose facets face
## angle i * TAU / BORDER_SIDES -- exactly ArenaBorder's ring inner faces. Empty without a border.
var border_poly: PackedVector2Array = PackedVector2Array()
## Roundabouts (CityStreetSpec.roundabout_radius > 0): the center of every four-way crossing, the
## ring road's outer radius and the center island's. RING_SIDES is the polygon the ring is built
## as (vertices on the circle): meshes, collision and the curb all use ring_poly().
const RING_SIDES: int = 64
var roundabout_radius: float = 0.0
var roundabout_island_radius: float = 0.0
var roundabouts: PackedVector2Array = PackedVector2Array()

var roads: Array[Road] = []  ## every spec road, north-south first, in spec order (check alive())
## Playable parts only (inside the border): the bounding rect of each piece's part inside
## border_poly, so where a road meets the border obliquely a corner can reach past it -- point
## queries (is_on_road, ...) clip exactly. Without a border these are the whole pieces.
var road_rects: Array[Rect2] = []  ## surviving roads only
var sidewalk_rects: Array[Rect2] = []
## Every piece, open ends past the border included (the visual streets and the cell grid).
var full_road_rects: Array[Rect2] = []
var full_sidewalk_rects: Array[Rect2] = []
var junctions: Array[Junction] = []  ## sorted by x then z
var intersections: PackedVector2Array = PackedVector2Array()  ## every junction point, crossings and Ts
## Pavement runs between junctions (crosswalk zones excluded): [road index, t0, t1]. Lane dashes
## and street lamps follow these.
var center_runs: Array[PackedFloat32Array] = []

## Cell grid over every road and sidewalk edge (plus a ground border); see cell().
var xs: Array[float] = []
var zs: Array[float] = []
var cells: PackedByteArray = PackedByteArray()

var _x_lines: Array[float] = []  ## sorted spec x_roads (block columns)
var _z_lines: Array[float] = []
var _block_of: PackedInt32Array = PackedInt32Array()  ## index cell -> component root
var _block_rect_of: Dictionary = {}  ## component root -> Rect2


func _init(spec: CityStreetSpec) -> void:
	road_width = spec.road_width
	sidewalk_width = spec.sidewalk_width
	curb_height = spec.curb_height
	bevel_run = maxf(spec.bevel_run, 0.01)
	street_radius = spec.street_radius
	border_radius = maxf(spec.border_radius, 0.0)
	outer_length = maxf(spec.outer_length, 0.0)
	if border_radius > 0.0:
		var step: float = TAU / float(BORDER_SIDES)
		var corner: float = border_radius / cos(step * 0.5)
		for i: int in BORDER_SIDES:
			var a: float = step * (float(i) + 0.5)
			border_poly.append(Vector2(cos(a), sin(a)) * corner)
	for v: float in spec.x_roads:
		_x_lines.append(v)
	for v: float in spec.z_roads:
		_z_lines.append(v)
	_x_lines.sort()
	_z_lines.sort()
	if rad_to_deg(atan(curb_height / bevel_run)) > 20.0:
		push_warning("CityStreetSpec: curb bevel is %.1f deg, over the 20 deg slope rule" % rad_to_deg(atan(curb_height / bevel_run)))
	_build_roads(spec)
	_build_sidewalks()
	_build_cells()
	_build_blocks()
	roundabout_radius = maxf(spec.roundabout_radius, 0.0)
	roundabout_island_radius = clampf(spec.roundabout_island_radius, 0.0, roundabout_radius)
	if roundabout_radius > 0.0:
		var reach: float = roundabout_radius + 1.0
		for p: Vector2 in intersections:
			var arms: int = 0
			for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				arms += 1 if _in_any(full_road_rects, p + d * reach) else 0
			if arms == 4:
				roundabouts.append(p)


func half_w() -> float:
	return road_width * 0.5


## Road half plus its sidewalks: the band a crossing road (or a block) has to clear.
func band() -> float:
	return road_width * 0.5 + sidewalk_width


# --- roads -------------------------------------------------------------------------------------

func _build_roads(spec: CityStreetSpec) -> void:
	for v: float in spec.x_roads:
		roads.append(_raw_road(false, v))
	for v: float in spec.z_roads:
		roads.append(_raw_road(true, v))
	var raw: Array[Vector2] = []
	for r: Road in roads:
		raw.append(Vector2(r.lo, r.hi))
	# Roads left shorter than a sidewalk are dropped, then the network settles again so any road
	# that ended against one gets its own end (cap or T) recomputed.
	var term: Dictionary = {}
	for _round: int in roads.size() + 1:
		term = _settle(raw)
		var dropped: bool = false
		for i: int in roads.size():
			# Raw-alive but now shorter than a sidewalk (or cut right through): drop it.
			if _raw_alive(raw, i) and roads[i].hi - roads[i].lo < sidewalk_width:
				raw[i] = Vector2.ZERO
				dropped = true
		if not dropped:
			break
	for ai: int in roads.size():
		var a: Road = roads[ai]
		if a.along_x or not a.alive():
			continue
		for bi: int in roads.size():
			var b: Road = roads[bi]
			if b.along_x and b.alive() and _covers(a, b.across) and _covers(b, a.across):
				var j: Junction = Junction.new()
				j.at = Vector2(a.across, b.across)
				j.ns = ai
				j.ew = bi
				junctions.append(j)
	for key: Vector2i in term:
		var t: int = key.x
		var p: int = (term[key] as Vector2i).x
		if (term[key] as Vector2i).y != END_TEE or not roads[t].alive() or not roads[p].alive():
			continue
		var j: Junction = Junction.new()
		j.ns = p if roads[t].along_x else t
		j.ew = t if roads[t].along_x else p
		j.at = Vector2(roads[j.ns].across, roads[j.ew].across)
		j.term = t
		j.term_side = -1.0 if key.y == 1 else 1.0
		junctions.append(j)
	junctions.sort_custom(func(a: Junction, b: Junction) -> bool:
		return a.at.x < b.at.x or (is_equal_approx(a.at.x, b.at.x) and a.at.y < b.at.y))
	for j: Junction in junctions:
		intersections.append(j.at)
	_open_rim_ends()
	for r: Road in roads:
		if r.alive():
			full_road_rects.append(r.full_rect(half_w()))
	road_rects = _playable(full_road_rects)


## With a border, every rim end of a surviving road opens: no cap, its pavement runs on to where
## its center line is border_radius + outer_length from the center. Runs after the network has
## settled (junctions are judged on the settled extents), so opening changes no topology.
func _open_rim_ends() -> void:
	if border_radius <= 0.0:
		return
	var reach: float = border_radius + outer_length
	for r: Road in roads:
		if not r.alive() or absf(r.across) + band() >= border_radius:
			continue
		var t: float = sqrt(reach * reach - r.across * r.across)
		if r.lo_rim():
			r.lo_open = true
			r.lo_out = minf(-t, r.lo)
		if r.hi_rim():
			r.hi_open = true
			r.hi_out = maxf(t, r.hi)


## Each rect's part inside the border, as its bounding rect (rects fully inside pass unchanged,
## rects fully outside are dropped). Without a border, a copy.
func _playable(rects: Array[Rect2]) -> Array[Rect2]:
	if border_radius <= 0.0:
		return rects.duplicate()
	var out: Array[Rect2] = []
	for r: Rect2 in rects:
		var corners: PackedVector2Array = PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
		var all_in: bool = true
		for c: Vector2 in corners:
			if not inside_border(c):
				all_in = false
				break
		if all_in:
			out.append(r)
			continue
		var clipped: Rect2 = Rect2()
		var any: bool = false
		for poly: PackedVector2Array in Geometry2D.intersect_polygons(corners, border_poly):
			for p: Vector2 in poly:
				clipped = clipped.expand(p) if any else Rect2(p, Vector2.ZERO)
				any = true
		if any and clipped.size.x > EPS and clipped.size.y > EPS:
			out.append(clipped)
	return out


## Whether p (x, z) is on the playable side of the border (always, without one).
func inside_border(p: Vector2) -> bool:
	if border_radius <= 0.0:
		return true
	var d: float = p.length()
	if d <= border_radius:
		return true
	var step: float = TAU / float(BORDER_SIDES)
	var a: float = step * roundf(atan2(p.y, p.x) / step)
	return p.dot(Vector2(cos(a), sin(a))) <= border_radius + SNAP


## One entry per open rim end, in road order (lo end first): where the road's band (pavement and
## both sidewalks) crosses the border circle. "angle" (radians, x/z: direction (cos, sin)) points
## at the middle of the chord between the band's two edges on the circle, "width" is that chord's
## length (the band width, longer where the road meets the border obliquely).
func gates() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if border_radius <= 0.0:
		return out
	var r2: float = border_radius * border_radius
	for ri: int in roads.size():
		var r: Road = roads[ri]
		if not r.alive():
			continue
		for end: int in 2:
			if not (r.lo_open if end == 0 else r.hi_open):
				continue
			var s: float = -1.0 if end == 0 else 1.0
			var pts: Array[Vector2] = []
			for c: float in [r.across - band(), r.across + band()]:
				var t: float = s * sqrt(maxf(r2 - c * c, 0.0))
				pts.append(Vector2(t, c) if r.along_x else Vector2(c, t))
			var mid: Vector2 = (pts[0] + pts[1]) * 0.5
			out.append({"angle": atan2(mid.y, mid.x), "width": pts[0].distance_to(pts[1]), "road": ri, "end": end})
	return out


## Longest road at `across` whose pavement, side sidewalks and end caps all fit in street_radius.
func _raw_road(along_x: bool, across: float) -> Road:
	var r: Road = Road.new()
	r.along_x = along_x
	r.across = across
	var reach: float = absf(across) + band()
	var arg: float = street_radius * street_radius - reach * reach
	var half: float = sqrt(arg) - sidewalk_width if arg > 0.0 else 0.0
	r.lo = -half
	r.hi = half
	return r


## Whether road i has any extent before terminations (dropped roads have none).
func _raw_alive(raw: Array[Vector2], i: int) -> bool:
	return raw[i].y - raw[i].x > EPS


## Settles the network from the raw extents and returns the terminations it settled on.
func _settle(raw: Array[Vector2]) -> Dictionary:
	var term: Dictionary = {}
	var settled: bool = false
	for _pass: int in MAX_PASSES:
		_apply_terms(raw, term)
		var next: Dictionary = _find_terms(raw)
		if next.recursive_equal(term, 2):
			settled = true
			break
		term = next
	if not settled:
		push_warning("CityStreetSpec: road network did not settle in %d passes" % MAX_PASSES)
	_apply_terms(raw, term)
	return term


## Where a terminated end of a road stops, given the through road p: at p's pavement edge for a
## T, or (cap-before) so that its rim-style cap ends at p's sidewalk edge.
func _cut(p: Road, end: int, kind: int) -> float:
	var off: float = half_w() if kind == END_TEE else band() + sidewalk_width
	return p.across - off if end == 1 else p.across + off


## Resets every road to its raw extent, then applies each termination
## (Vector2i(road, end: 0 lo / 1 hi) -> Vector2i(through road, END_TEE / END_CAP_BEFORE)).
func _apply_terms(raw: Array[Vector2], term: Dictionary) -> void:
	for i: int in roads.size():
		roads[i].lo = raw[i].x
		roads[i].hi = raw[i].y
		roads[i].lo_junction = false
		roads[i].hi_junction = false
		roads[i].lo_short = false
		roads[i].hi_short = false
	for key: Vector2i in term:
		var r: Road = roads[key.x]
		var v: Vector2i = term[key] as Vector2i
		var cut: float = _cut(roads[v.x], key.y, v.y)
		if key.y == 1:
			r.hi = minf(r.hi, cut)
			r.hi_junction = v.y == END_TEE
			r.hi_short = v.y == END_CAP_BEFORE
		else:
			r.lo = maxf(r.lo, cut)
			r.lo_junction = v.y == END_TEE
			r.lo_short = v.y == END_CAP_BEFORE


## Every meeting of two roads that isn't a crossing terminates one of them: picks the road and
## its end. It forms a T when the through road spans the terminator's band; otherwise (the
## through road itself ends inside the junction) the terminator stops short with its own cap,
## sidewalk to sidewalk with the through road (END_CAP_BEFORE). Of two cuts on one end, the
## nearer one wins.
## Roads are judged by raw extent, so one cut right through by a termination keeps that
## termination (and is then dropped) instead of flickering back to full length.
func _find_terms(raw: Array[Vector2]) -> Dictionary:
	var out: Dictionary = {}
	for ai: int in roads.size():
		var a: Road = roads[ai]
		if a.along_x or not _raw_alive(raw, ai):
			continue
		for bi: int in roads.size():
			var b: Road = roads[bi]
			if not b.along_x or not _raw_alive(raw, bi) or not _collide(a, b):
				continue
			var ca: bool = _covers(a, b.across)
			var cb: bool = _covers(b, a.across)
			if ca and cb:
				continue
			var t: int = bi
			if cb and not ca:
				t = ai
			elif not ca and not cb and absf(a.across) > absf(b.across) + EPS:
				t = ai
			var p: int = ai if t == bi else bi
			var tr: Road = roads[t]
			var pr: Road = roads[p]
			var end: int = 1 if pr.across >= (tr.lo + tr.hi) * 0.5 else 0
			var kind: int = END_TEE if _covers(pr, tr.across) else END_CAP_BEFORE
			var key: Vector2i = Vector2i(t, end)
			var cut: float = _cut(pr, end, kind)
			if out.has(key):
				var cur: Vector2i = out[key] as Vector2i
				var cur_cut: float = _cut(roads[cur.x], end, cur.y)
				if (end == 1 and cut < cur_cut) or (end == 0 and cut > cur_cut):
					out[key] = Vector2i(p, kind)
			else:
				out[key] = Vector2i(p, kind)
	return out


## Road r's pavement runs fully across a band centered at t (corner squares included).
func _covers(r: Road, t: float) -> bool:
	return r.lo <= t - band() + EPS and t + band() <= r.hi + EPS


## Road a's footprint (rim caps included) overlaps or touches road b's band, and the other way
## round. Touching counts so a cap-before end, which stops exactly at the through road's band,
## keeps its termination on the next settle pass.
func _collide(a: Road, b: Road) -> bool:
	var bb: float = band()
	var a_lo: float = a.lo - (0.0 if a.lo_junction else sidewalk_width)
	var a_hi: float = a.hi + (0.0 if a.hi_junction else sidewalk_width)
	var b_lo: float = b.lo - (0.0 if b.lo_junction else sidewalk_width)
	var b_hi: float = b.hi + (0.0 if b.hi_junction else sidewalk_width)
	var a_hits: bool = a_lo < b.across + bb + EPS and b.across - bb < a_hi + EPS
	var b_hits: bool = b_lo < a.across + bb + EPS and a.across - bb < b_hi + EPS
	return a_hits and b_hits


# --- sidewalks ---------------------------------------------------------------------------------

func _build_sidewalks() -> void:
	var hw: float = half_w()
	var bb: float = band()
	var s: float = sidewalk_width
	for ri: int in roads.size():
		var r: Road = roads[ri]
		if not r.alive():
			continue
		var t0: float = r.lo_end() + (s if r.lo_junction else 0.0)
		var t1: float = r.hi_end() - (s if r.hi_junction else 0.0)
		var all_cuts: Array[float] = []
		for side: float in [1.0, -1.0]:
			var cuts: Array[float] = []
			for j: Junction in junctions:
				if (j.ns != ri and j.ew != ri) or j.term == ri:
					continue
				var c: float = roads[j.ew if ri == j.ns else j.ns].across
				if not j.is_tee() or is_equal_approx(j.term_side, side):
					cuts.append(c)
				if side > 0.0 and not all_cuts.has(c):
					all_cuts.append(c)
			for seg: Vector2 in _runs(t0, t1, cuts):
				if side > 0.0:
					full_sidewalk_rects.append(_span_rect(r, seg.x, seg.y, r.across + hw, r.across + bb))
				else:
					full_sidewalk_rects.append(_span_rect(r, seg.x, seg.y, r.across - bb, r.across - hw))
		for seg: Vector2 in _runs(t0, t1, all_cuts):
			center_runs.append(PackedFloat32Array([ri, seg.x, seg.y]))
		# Caps at rim ends and short ends; an open end runs on past the border with no cap.
		if not r.hi_junction and not r.hi_open:
			full_sidewalk_rects.append(_span_rect(r, r.hi, r.hi + s, r.across - bb, r.across + bb))
		if not r.lo_junction and not r.lo_open:
			full_sidewalk_rects.append(_span_rect(r, r.lo - s, r.lo, r.across - bb, r.across + bb))
	for j: Junction in junctions:
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				if j.is_tee():
					var side: float = sx if roads[j.through()].along_x == false else sz
					if not is_equal_approx(side, j.term_side):
						continue
				var x0: float = j.at.x + sx * hw
				var x1: float = j.at.x + sx * bb
				var z0: float = j.at.y + sz * hw
				var z1: float = j.at.y + sz * bb
				full_sidewalk_rects.append(Rect2(minf(x0, x1), minf(z0, z1), s, s))
	sidewalk_rects = _playable(full_sidewalk_rects)


## [t0, t1] minus a crossing band around every cut, as non-empty intervals.
func _runs(t0: float, t1: float, cuts: Array[float]) -> Array[Vector2]:
	var sorted_cuts: Array[float] = cuts.duplicate()
	sorted_cuts.sort()
	var out: Array[Vector2] = []
	var t: float = t0
	for c: float in sorted_cuts:
		if c - band() >= t1:
			break
		if c - band() - t > EPS:
			out.append(Vector2(t, minf(c - band(), t1)))
		t = maxf(t, c + band())
	if t1 - t > EPS:
		out.append(Vector2(t, t1))
	return out


## Rect from [t0, t1] along road r and [c0, c1] across it.
func _span_rect(r: Road, t0: float, t1: float, c0: float, c1: float) -> Rect2:
	if r.along_x:
		return Rect2(t0, c0, t1 - t0, c1 - c0)
	return Rect2(c0, t0, c1 - c0, t1 - t0)


# --- cell grid and heights ---------------------------------------------------------------------

func _build_cells() -> void:
	var xv: Array[float] = []
	var zv: Array[float] = []
	for r: Rect2 in full_road_rects + full_sidewalk_rects:
		xv.append_array([r.position.x, r.end.x])
		zv.append_array([r.position.y, r.end.y])
	if xv.is_empty():
		return
	xs = unique_sorted(xv)
	zs = unique_sorted(zv)
	xs.push_front(xs[0] - PAD)
	xs.push_back(xs[xs.size() - 1] + PAD)
	zs.push_front(zs[0] - PAD)
	zs.push_back(zs[zs.size() - 1] + PAD)
	var nz: int = zs.size() - 1
	cells.resize((xs.size() - 1) * nz)
	for i: int in xs.size() - 1:
		for j: int in nz:
			var c: Vector2 = Vector2((xs[i] + xs[i + 1]) * 0.5, (zs[j] + zs[j + 1]) * 0.5)
			var kind: Cell = Cell.GROUND
			if _in_any(full_road_rects, c):
				kind = Cell.ROAD
			elif _in_any(full_sidewalk_rects, c):
				kind = Cell.SIDEWALK
			cells[i * nz + j] = kind


func cell(i: int, j: int) -> Cell:
	return cells[i * (zs.size() - 1) + j] as Cell


static func unique_sorted(vals: Array[float]) -> Array[float]:
	var arr: Array[float] = []
	for v: float in vals:
		arr.append(snappedf(v, SNAP))
	arr.sort()
	var out: Array[float] = []
	for v: float in arr:
		if out.is_empty() or v - out[out.size() - 1] > SNAP * 0.5:
			out.append(v)
	return out


func _in_any(rects: Array[Rect2], p: Vector2) -> bool:
	for r: Rect2 in rects:
		if r.has_point(p):
			return true
	return false


## The ring road of roundabout `index` as a polygon (RING_SIDES vertices on the circle).
func ring_poly(index: int) -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	for s: int in RING_SIDES:
		var a: float = TAU * float(s) / float(RING_SIDES)
		out.append(roundabouts[index] + Vector2(cos(a), sin(a)) * roundabout_radius)
	return out


## How far p is outside the nearest roundabout's ring road (negative inside it); INF without one.
func ring_gap(p: Vector2) -> float:
	var d: float = INF
	for c: Vector2 in roundabouts:
		d = minf(d, p.distance_to(c) - roundabout_radius)
	return d


## Playable road only: false past the border. A roundabout's ring counts.
func is_on_road(p: Vector2) -> bool:
	return inside_border(p) and (_in_any(full_road_rects, p) or ring_gap(p) < 0.0)


## Playable sidewalk only: false past the border.
func is_on_sidewalk(p: Vector2) -> bool:
	return inside_border(p) and not _in_any(full_road_rects, p) and ring_gap(p) >= 0.0 and _in_any(full_sidewalk_rects, p)


## Non-sidewalk cells within one bevel_run (L-infinity) of the rect, as Vector2i cell indices.
func ground_near(r: Rect2) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	if xs.size() < 2:
		return out
	var i0: int = maxi(xs.bsearch(r.position.x - bevel_run) - 1, 0)
	var i1: int = mini(xs.bsearch(r.end.x + bevel_run) + 1, xs.size() - 1)
	var j0: int = maxi(zs.bsearch(r.position.y - bevel_run) - 1, 0)
	var j1: int = mini(zs.bsearch(r.end.y + bevel_run) + 1, zs.size() - 1)
	for i: int in range(i0, i1):
		for j: int in range(j0, j1):
			if cell(i, j) == Cell.SIDEWALK:
				continue
			var gx: float = maxf(maxf(xs[i] - r.end.x, r.position.x - xs[i + 1]), 0.0)
			var gz: float = maxf(maxf(zs[j] - r.end.y, r.position.y - zs[j + 1]), 0.0)
			if maxf(gx, gz) < bevel_run - SNAP:
				out.append(Vector2i(i, j))
	return out


## Sidewalk surface height: curb_height on top, falling linearly to 0 over bevel_run towards any
## non-sidewalk ground (L-infinity distance, which gives mitred corners on both sides).
func sidewalk_height(p: Vector2) -> float:
	var d: float = bevel_run
	for k: Vector2i in ground_near(Rect2(p, Vector2.ZERO)):
		var dx: float = maxf(maxf(xs[k.x] - p.x, p.x - xs[k.x + 1]), 0.0)
		var dz: float = maxf(maxf(zs[k.y] - p.y, p.y - zs[k.y + 1]), 0.0)
		d = minf(d, maxf(dx, dz))
	d = minf(d, ring_gap(p))  # the curb round a roundabout
	return curb_height * clampf(d / bevel_run, 0.0, 1.0)


# --- blocks ------------------------------------------------------------------------------------
# Blocks are indexed (column, row) on the grid of spec lines: column i lies between sorted
# x_roads[i - 1] and x_roads[i] (column 0 and the last column reach the street_radius bounding
# square), rows likewise for z_roads. Two neighboring index cells belong to the same block unless
# a surviving road runs along their shared side, so a dropped road splits nothing and a terminated
# road splits only the cells it actually reaches. A block's rect is the bounding rect of its
# cells' lots: inside the sidewalks of the roads around it, straight across lines with no road,
# clamped to the street_radius bounding square (cells outside the square add nothing).

func block_count() -> Vector2i:
	return Vector2i(_x_lines.size() + 1, _z_lines.size() + 1)


## Whether any surviving road runs on this spec line.
func _line_alive(along_x: bool, across: float) -> bool:
	for r: Road in roads:
		if r.alive() and r.along_x == along_x and is_equal_approx(r.across, across):
			return true
	return false


## Span [lo, hi] of index cell k between sorted lines (inset by a band only at lines with a
## surviving road), clamped to the street_radius square; hi <= lo means the cell is empty.
func _span(lines: Array[float], k: int, along_x_roads: bool) -> Vector2:
	var r: float = street_radius
	var bb: float = band()
	var lo: float = -r if k == 0 else lines[k - 1] + (bb if _line_alive(along_x_roads, lines[k - 1]) else 0.0)
	var hi: float = r if k == lines.size() else lines[k] - (bb if _line_alive(along_x_roads, lines[k]) else 0.0)
	return Vector2(clampf(lo, -r, r), clampf(hi, -r, r))


## Index cell (i, j)'s true clamped extent (empty Rect2 when it has no room): used to decide
## which lines separate and which cells can join at all.
func _cell_rect(i: int, j: int) -> Rect2:
	var sx: Vector2 = _span(_x_lines, i, false)  # columns lie between north-south roads
	var sz: Vector2 = _span(_z_lines, j, true)
	if sx.y - sx.x <= EPS or sz.y - sz.x <= EPS:
		return Rect2()
	return Rect2(sx.x, sz.x, sx.y - sx.x, sz.y - sz.x)


## The lot part of index cell (i, j): a side on a separating road stops at that road's sidewalk,
## a side on a non-separating line runs to the line itself (so the neighbor across continues
## it), and everything is clamped to the street_radius bounding square. Empty when the cell lies
## outside the square.
func _lot_rect(i: int, j: int, sep_x: PackedByteArray, sep_z: PackedByteArray) -> Rect2:
	var n: Vector2i = block_count()
	var bb: float = band()
	var r: float = street_radius
	var x0: float = -r if i == 0 else _x_lines[i - 1] + (bb if sep_x[(i - 1) * n.y + j] else 0.0)
	var x1: float = r if i == n.x - 1 else _x_lines[i] - (bb if sep_x[i * n.y + j] else 0.0)
	var z0: float = -r if j == 0 else _z_lines[j - 1] + (bb if sep_z[i * n.y + j - 1] else 0.0)
	var z1: float = r if j == n.y - 1 else _z_lines[j] - (bb if sep_z[i * n.y + j] else 0.0)
	x0 = clampf(x0, -r, r)
	x1 = clampf(x1, -r, r)
	z0 = clampf(z0, -r, r)
	z1 = clampf(z1, -r, r)
	if x1 - x0 <= EPS or z1 - z0 <= EPS:
		return Rect2()
	return Rect2(x0, z0, x1 - x0, z1 - z0)


## Whether a surviving road with this center line (along_x as given) separates the cells along
## [t0, t1] of its run: it overlaps that span, or the span lies beyond one of its rim ends (out
## there is rim ground, and lots on either side of the line don't join round the cap). A T end
## or a short cap separates nothing beyond it.
func _road_spans(along_x: bool, across: float, t0: float, t1: float) -> bool:
	for r: Road in roads:
		if r.alive() and r.along_x == along_x and is_equal_approx(r.across, across):
			var lo: float = -INF if r.lo_rim() else r.lo
			var hi: float = INF if r.hi_rim() else r.hi
			if minf(hi, t1) - maxf(lo, t0) > EPS:
				return true
	return false


func _find(parent: PackedInt32Array, k: int) -> int:
	while parent[k] != k:
		k = parent[k]
	return k


func _build_blocks() -> void:
	var n: Vector2i = block_count()
	var parent: PackedInt32Array = PackedInt32Array()
	parent.resize(n.x * n.y)
	for k: int in parent.size():
		parent[k] = k
	# sep_x[i * n.y + j]: the line between columns i and i + 1 is a road along row j;
	# sep_z[i * n.y + j]: the line between rows j and j + 1 is a road along column i.
	var sep_x: PackedByteArray = PackedByteArray()
	var sep_z: PackedByteArray = PackedByteArray()
	sep_x.resize(n.x * n.y)
	sep_z.resize(n.x * n.y)
	for i: int in n.x:
		for j: int in n.y:
			var c: Rect2 = _cell_rect(i, j)
			# Empty cells (outside the square, or squeezed out between close lines) belong to no
			# block, so nothing joins through them.
			var live: bool = c.has_area()
			if i + 1 < n.x:
				sep_x[i * n.y + j] = 1 if _road_spans(false, _x_lines[i], c.position.y, c.end.y) else 0
				if not sep_x[i * n.y + j] and live and _cell_rect(i + 1, j).has_area():
					_union(parent, i * n.y + j, (i + 1) * n.y + j)
			if j + 1 < n.y:
				sep_z[i * n.y + j] = 1 if _road_spans(true, _z_lines[j], c.position.x, c.end.x) else 0
				if not sep_z[i * n.y + j] and live and _cell_rect(i, j + 1).has_area():
					_union(parent, i * n.y + j, i * n.y + j + 1)
	_block_of.resize(parent.size())
	var count: Dictionary = {}  ## root -> number of index cells
	var span: Dictionary = {}  ## root -> Rect2i of index cells (position = min col/row, end = max + 1)
	for k: int in parent.size():
		var root: int = _find(parent, k)
		_block_of[k] = root
		var idx: Vector2i = Vector2i(k / n.y, k % n.y)
		var c: Rect2 = _lot_rect(idx.x, idx.y, sep_x, sep_z)
		if not _block_rect_of.has(root):
			_block_rect_of[root] = Rect2()
		if c.has_area():  # cells outside the bounding square add nothing
			var cur: Rect2 = _block_rect_of[root] as Rect2
			_block_rect_of[root] = c if not cur.has_area() else cur.merge(c)
		count[root] = (count.get(root, 0) as int) + 1
		var one: Rect2i = Rect2i(idx, Vector2i.ONE)
		span[root] = one if not span.has(root) else (span[root] as Rect2i).merge(one)
	for root: int in count:
		# A block made of a non-rectangular set of index cells still reports its bounding rect.
		var cells_span: Rect2i = span[root] as Rect2i
		if cells_span.get_area() != (count[root] as int):
			push_warning("CityStreetSpec: block at index %s is not rectangular; reporting its bounding rect" % cells_span.position)


func _union(parent: PackedInt32Array, a: int, b: int) -> void:
	var ra: int = _find(parent, a)
	var rb: int = _find(parent, b)
	if ra != rb:
		parent[maxi(ra, rb)] = mini(ra, rb)  # the smallest index (first column, then row) is the root


## The block containing index cell (column, row); empty Rect2 out of range.
func block_rect(index: Vector2i) -> Rect2:
	var n: Vector2i = block_count()
	if index.x < 0 or index.y < 0 or index.x >= n.x or index.y >= n.y:
		return Rect2()
	return _block_rect_of[_block_of[index.x * n.y + index.y]] as Rect2


## Each block once (in order of its first index cell, column by column) whose rect is non-empty
## and reaches inside the street circle.
func block_rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	var seen: Dictionary = {}
	for k: int in _block_of.size():
		var root: int = _block_of[k]
		if seen.has(root):
			continue
		seen[root] = true
		var r: Rect2 = _block_rect_of[root] as Rect2
		if r.size.x <= EPS or r.size.y <= EPS:
			continue
		var nearest: Vector2 = Vector2(clampf(0.0, r.position.x, r.end.x), clampf(0.0, r.position.y, r.end.y))
		if nearest.length() < street_radius:
			out.append(r)
	return out
