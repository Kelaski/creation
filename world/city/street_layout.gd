class_name StreetLayout
extends RefCounted
## Pure street geometry for one CityStreetSpec: road extents after clipping to street_radius,
## sidewalk rects, intersections, blocks, and the sidewalk height field. No nodes; CityStreets
## builds meshes and bodies from this, and its query API reads it.
## XZ plane: a Vector2 / Rect2 here is (x, z).

const SNAP: float = 0.0001
const EPS: float = 0.001

enum Cell { GROUND, ROAD, SIDEWALK }


## One road: across is its centre line (x for a north-south road, z for an east-west one), and
## [lo, hi] is its paved extent along the way it runs. Caps add sidewalk_width beyond each end.
class Road:
	var along_x: bool  ## true: an east-west road (from z_roads), running along x
	var across: float
	var lo: float
	var hi: float

	func alive() -> bool:
		return hi > lo

	func rect(half_w: float) -> Rect2:
		if along_x:
			return Rect2(lo, across - half_w, hi - lo, half_w * 2.0)
		return Rect2(across - half_w, lo, half_w * 2.0, hi - lo)


var road_width: float
var sidewalk_width: float
var curb_height: float
var bevel_run: float
var street_radius: float

var roads: Array[Road] = []  ## surviving roads, north-south first, in spec order
var road_rects: Array[Rect2] = []
var sidewalk_rects: Array[Rect2] = []
var intersections: PackedVector2Array = PackedVector2Array()  ## (x of the NS road, z of the EW road)
## Sidewalk runs beside roads between crossings and caps: [road index, t0, t1] each. Lamps, lane
## dashes and the per-road sidewalk strips come from these.
var segments: Array[PackedFloat32Array] = []

## Cell grid over every road and sidewalk edge; cells[i * (zs.size() - 1) + j] is a Cell.
var xs: Array[float] = []
var zs: Array[float] = []
var cells: PackedByteArray = PackedByteArray()

var _x_lines: Array[float] = []  ## sorted spec x_roads (block columns)
var _z_lines: Array[float] = []


func _init(spec: CityStreetSpec) -> void:
	road_width = spec.road_width
	sidewalk_width = spec.sidewalk_width
	curb_height = spec.curb_height
	bevel_run = maxf(spec.bevel_run, 0.01)
	street_radius = spec.street_radius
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


# --- roads -------------------------------------------------------------------------------------

func _half_w() -> float:
	return road_width * 0.5


## Road half plus its sidewalks: the band a crossing road (or a block) has to clear.
func _band() -> float:
	return road_width * 0.5 + sidewalk_width


func _build_roads(spec: CityStreetSpec) -> void:
	var all: Array[Road] = []
	for v: float in spec.x_roads:
		all.append(_raw_road(false, v))
	for v: float in spec.z_roads:
		all.append(_raw_road(true, v))
	# A crossing is an intersection only when each road runs fully across the other's band. Any
	# other pair that would overlap is pulled apart: a road that doesn't reach across ends with
	# its cap at the other's sidewalk edge. Ends only move inwards, so this settles.
	for _pass: int in 16:
		var moved: bool = false
		for a: Road in all:
			if a.along_x or not a.alive():
				continue
			for b: Road in all:
				if not b.along_x or not b.alive():
					continue
				if _crosses(a, b) or not _collide(a, b):
					continue
				if not _covers(a, b.across):
					moved = _end_before(a, b.across) or moved
				if not _covers(b, a.across):
					moved = _end_before(b, a.across) or moved
		if not moved:
			break
	for r: Road in all:
		if r.alive() and r.hi - r.lo >= sidewalk_width:
			roads.append(r)
	for r: Road in roads:
		road_rects.append(r.rect(_half_w()))
	for a: Road in roads:
		if a.along_x:
			continue
		for b: Road in roads:
			if b.along_x and _crosses(a, b):
				intersections.append(Vector2(a.across, b.across))


## Longest road at `across` whose rect, side sidewalks and end caps all fit in street_radius.
func _raw_road(along_x: bool, across: float) -> Road:
	var r: Road = Road.new()
	r.along_x = along_x
	r.across = across
	var reach: float = absf(across) + _band()
	var arg: float = street_radius * street_radius - reach * reach
	var half: float = sqrt(arg) - sidewalk_width if arg > 0.0 else -1.0
	r.lo = -half
	r.hi = half
	return r


## Road r runs fully across a crossing band centred at t (corner squares included).
func _covers(r: Road, t: float) -> bool:
	return r.lo <= t - _band() + EPS and t + _band() <= r.hi + EPS


func _crosses(a: Road, b: Road) -> bool:
	return _covers(a, b.across) and _covers(b, a.across)


## Road a's footprint (caps included) overlaps road b's banded strip, and the other way round.
func _collide(a: Road, b: Road) -> bool:
	var s: float = sidewalk_width
	var bb: float = _band()
	var a_hits: bool = a.lo - s < b.across + bb - EPS and b.across - bb < a.hi + s - EPS
	var b_hits: bool = b.lo - s < a.across + bb - EPS and a.across - bb < b.hi + s - EPS
	return a_hits and b_hits


## Shortens r so its cap stops at the band of a crossing road at t. Returns whether it moved.
func _end_before(r: Road, t: float) -> bool:
	if absf(t) < EPS:
		push_warning("CityStreetSpec: a road can't reach across the centre road at 0; dropping it")
		r.hi = r.lo - 1.0
		return true
	if t > 0.0:
		var hi: float = t - _band() - sidewalk_width
		if hi < r.hi - EPS:
			r.hi = hi
			return true
	else:
		var lo: float = t + _band() + sidewalk_width
		if lo > r.lo + EPS:
			r.lo = lo
			return true
	return false


# --- sidewalks ---------------------------------------------------------------------------------

func _build_sidewalks() -> void:
	var hw: float = _half_w()
	var bb: float = _band()
	var s: float = sidewalk_width
	for ri: int in roads.size():
		var r: Road = roads[ri]
		var cuts: Array[float] = []
		for p: Vector2 in intersections:
			var on: bool = (r.along_x and is_equal_approx(p.y, r.across)) or (not r.along_x and is_equal_approx(p.x, r.across))
			if on:
				cuts.append(p.x if r.along_x else p.y)
		cuts.sort()
		var t: float = r.lo
		for c: float in cuts:
			_add_segment(ri, t, c - bb)
			t = c + bb
		_add_segment(ri, t, r.hi)
		# End caps: full banded width, one sidewalk deep.
		sidewalk_rects.append(_span_rect(r, r.hi, r.hi + s, r.across - bb, r.across + bb))
		sidewalk_rects.append(_span_rect(r, r.lo - s, r.lo, r.across - bb, r.across + bb))
	for p: Vector2 in intersections:
		for sx: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				var x0: float = p.x + sx * hw
				var x1: float = p.x + sx * bb
				var z0: float = p.y + sz * hw
				var z1: float = p.y + sz * bb
				sidewalk_rects.append(Rect2(minf(x0, x1), minf(z0, z1), s, s))


func _add_segment(ri: int, t0: float, t1: float) -> void:
	if t1 - t0 <= EPS:
		return
	segments.append(PackedFloat32Array([ri, t0, t1]))
	var r: Road = roads[ri]
	var hw: float = _half_w()
	var bb: float = _band()
	sidewalk_rects.append(_span_rect(r, t0, t1, r.across + hw, r.across + bb))
	sidewalk_rects.append(_span_rect(r, t0, t1, r.across - bb, r.across - hw))


## Rect from [t0, t1] along road r and [c0, c1] across it.
func _span_rect(r: Road, t0: float, t1: float, c0: float, c1: float) -> Rect2:
	if r.along_x:
		return Rect2(t0, c0, t1 - t0, c1 - c0)
	return Rect2(c0, t0, c1 - c0, t1 - t0)


# --- cell grid and heights ---------------------------------------------------------------------

func _build_cells() -> void:
	var xv: Array[float] = []
	var zv: Array[float] = []
	for r: Rect2 in road_rects + sidewalk_rects:
		xv.append(r.position.x)
		xv.append(r.end.x)
		zv.append(r.position.y)
		zv.append(r.end.y)
	xs = unique_sorted(xv)
	zs = unique_sorted(zv)
	var nz: int = maxi(zs.size() - 1, 0)
	cells.resize(maxi(xs.size() - 1, 0) * nz)
	for i: int in xs.size() - 1:
		for j: int in nz:
			var c: Vector2 = Vector2((xs[i] + xs[i + 1]) * 0.5, (zs[j] + zs[j + 1]) * 0.5)
			var kind: Cell = Cell.GROUND
			if is_on_road(c):
				kind = Cell.ROAD
			elif _in_any(sidewalk_rects, c):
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


func is_on_road(p: Vector2) -> bool:
	return _in_any(road_rects, p)


func is_on_sidewalk(p: Vector2) -> bool:
	return not is_on_road(p) and _in_any(sidewalk_rects, p)


## Sidewalk surface height: curb_height on top, falling linearly to 0 over bevel_run towards any
## non-sidewalk ground (L-infinity distance, which gives mitred corners on both sides).
func sidewalk_height(p: Vector2) -> float:
	return curb_height * clampf(_clearance(p) / bevel_run, 0.0, 1.0)


func _clearance(p: Vector2) -> float:
	if xs.size() < 2 or zs.size() < 2:
		return 0.0
	var best: float = minf(bevel_run, minf(minf(p.x - xs[0], xs[xs.size() - 1] - p.x), minf(p.y - zs[0], zs[zs.size() - 1] - p.y)))
	var i0: int = maxi(xs.bsearch(p.x - bevel_run) - 1, 0)
	var i1: int = mini(xs.bsearch(p.x + bevel_run), xs.size() - 1)
	var j0: int = maxi(zs.bsearch(p.y - bevel_run) - 1, 0)
	var j1: int = mini(zs.bsearch(p.y + bevel_run), zs.size() - 1)
	for i: int in range(i0, i1):
		for j: int in range(j0, j1):
			if cell(i, j) == Cell.SIDEWALK:
				continue
			var dx: float = maxf(maxf(xs[i] - p.x, p.x - xs[i + 1]), 0.0)
			var dz: float = maxf(maxf(zs[j] - p.y, p.y - zs[j + 1]), 0.0)
			best = minf(best, maxf(dx, dz))
	return maxf(best, 0.0)


# --- blocks ------------------------------------------------------------------------------------

func block_count() -> Vector2i:
	return Vector2i(_x_lines.size() + 1, _z_lines.size() + 1)


## Lot between consecutive spec roads (inside their sidewalks); outer blocks reach the
## street_radius bounding square. Empty Rect2 for an index out of range.
func block_rect(index: Vector2i) -> Rect2:
	var n: Vector2i = block_count()
	if index.x < 0 or index.y < 0 or index.x >= n.x or index.y >= n.y:
		return Rect2()
	var bb: float = _band()
	var x0: float = -street_radius if index.x == 0 else _x_lines[index.x - 1] + bb
	var x1: float = street_radius if index.x == n.x - 1 else _x_lines[index.x] - bb
	var z0: float = -street_radius if index.y == 0 else _z_lines[index.y - 1] + bb
	var z1: float = street_radius if index.y == n.y - 1 else _z_lines[index.y] - bb
	return Rect2(x0, z0, x1 - x0, z1 - z0)


## Every non-empty block rect that reaches inside the street circle, column by column.
func block_rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	var n: Vector2i = block_count()
	for i: int in n.x:
		for j: int in n.y:
			var r: Rect2 = block_rect(Vector2i(i, j))
			if r.size.x <= EPS or r.size.y <= EPS:
				continue
			var nearest: Vector2 = Vector2(clampf(0.0, r.position.x, r.end.x), clampf(0.0, r.position.y, r.end.y))
			if nearest.length() < street_radius:
				out.append(r)
	return out
