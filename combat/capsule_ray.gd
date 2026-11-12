@tool
class_name CapsuleRay
extends RefCounted
## Pure ray-versus-capsule maths for lag-compensated hit tests. The capsule stands upright:
## its bottom is at `feet`, it is `height` tall, and it has radius `r` (the core segment runs
## from feet + r to feet + height - r).

## Distance along `dir` (unit length) to where the ray enters the capsule, or -1.0 for no hit
## within max_dist. A ray that starts inside returns 0.0.
static func hit(from: Vector3, dir: Vector3, feet: Vector3, height: float, r: float, max_dist: float) -> float:
	var lo: float = feet.y + r
	var hi: float = maxf(feet.y + height - r, lo)
	if segment_distance(from, feet, height, r) <= r:
		return 0.0
	var best: float = INF
	# The side: an infinite upright cylinder, clipped to the segment's height range.
	var ox: float = from.x - feet.x
	var oz: float = from.z - feet.z
	var a: float = dir.x * dir.x + dir.z * dir.z
	if a > 0.000001:
		var b: float = ox * dir.x + oz * dir.z
		var c: float = ox * ox + oz * oz - r * r
		var disc: float = b * b - a * c
		if disc >= 0.0:
			var t: float = (-b - sqrt(disc)) / a
			if t >= 0.0:
				var y: float = from.y + dir.y * t
				if y >= lo and y <= hi:
					best = t
	# The two caps: spheres at the ends of the core segment.
	best = minf(best, _sphere(from, dir, Vector3(feet.x, lo, feet.z), r))
	best = minf(best, _sphere(from, dir, Vector3(feet.x, hi, feet.z), r))
	if best > max_dist or is_inf(best):
		return -1.0
	return best


## Distance from p to the capsule's core segment (inside the capsule when <= r).
static func segment_distance(p: Vector3, feet: Vector3, height: float, r: float) -> float:
	return p.distance_to(closest_on_core(p, feet, height, r))


## The point on the core segment nearest to p.
static func closest_on_core(p: Vector3, feet: Vector3, height: float, r: float) -> Vector3:
	var lo: float = feet.y + r
	var hi: float = maxf(feet.y + height - r, lo)
	return Vector3(feet.x, clampf(p.y, lo, hi), feet.z)


## The point on (or inside) the capsule nearest to p.
static func nearest_point(p: Vector3, feet: Vector3, height: float, r: float) -> Vector3:
	var core: Vector3 = closest_on_core(p, feet, height, r)
	var d: float = p.distance_to(core)
	if d <= r:
		return p
	return core + (p - core) * (r / d)


static func _sphere(from: Vector3, dir: Vector3, center: Vector3, r: float) -> float:
	var oc: Vector3 = from - center
	var b: float = oc.dot(dir)
	var c: float = oc.length_squared() - r * r
	var disc: float = b * b - c
	if disc < 0.0:
		return INF
	var t: float = -b - sqrt(disc)
	return t if t >= 0.0 else INF
