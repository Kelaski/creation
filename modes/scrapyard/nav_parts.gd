class_name NavParts
extends RefCounted
## The separate parts of a navigation mesh: polygons joined by shared edges are one part. Used once
## after Scrapyard's bake (ScrapyardNav) to find the parts robots can never get to.

const CELL: float = 2.0  ## m: polygons are looked up on a flat grid this coarse

var of: PackedInt32Array = PackedInt32Array()  ## polygon -> its part's number

var _mesh: NavigationMesh
var _verts: PackedVector3Array
var _grid: Dictionary[Vector2i, PackedInt32Array] = {}


## The same edge from either side gives the same key (corners rounded to 5 cm).
static func edge_key(a: Vector3, b: Vector3) -> Array[Vector3i]:
	var ka: Vector3i = Vector3i((a * 20.0).round())
	var kb: Vector3i = Vector3i((b * 20.0).round())
	var key: Array[Vector3i] = [ka, kb]
	if kb < ka:
		key.reverse()
	return key


func _init(mesh: NavigationMesh) -> void:
	_mesh = mesh
	_verts = mesh.get_vertices()
	var n: int = mesh.get_polygon_count()
	var edges: Dictionary = {}
	for i: int in n:
		of.append(i)
	for i: int in n:
		var polygon: PackedInt32Array = mesh.get_polygon(i)
		var box: Rect2 = Rect2(Vector2(_verts[polygon[0]].x, _verts[polygon[0]].z), Vector2.ZERO)
		for k: int in polygon.size():
			var a: Vector3 = _verts[polygon[k]]
			box = box.expand(Vector2(a.x, a.z))
			var key: Array[Vector3i] = edge_key(a, _verts[polygon[(k + 1) % polygon.size()]])
			if edges.has(key):
				of[_root(i)] = _root(edges[key] as int)
			else:
				edges[key] = i
		for x: int in range(floori(box.position.x / CELL), floori(box.end.x / CELL) + 1):
			for z: int in range(floori(box.position.y / CELL), floori(box.end.y / CELL) + 1):
				var cell: PackedInt32Array = _grid.get(Vector2i(x, z), PackedInt32Array())
				cell.append(i)
				_grid[Vector2i(x, z)] = cell
	for i: int in n:
		of[i] = _root(i)


## The part with the most polygons.
func biggest() -> int:
	var size: Dictionary[int, int] = {}
	var best: int = of[0]
	for part: int in of:
		size[part] = size.get(part, 0) + 1
		if size[part] > size[best]:
			best = part
	return best


## The part a point on the mesh is on, -1 for none near.
func at(p: Vector3) -> int:
	var flat: Vector2 = Vector2(p.x, p.z)
	var best: int = -1
	var best_d: float = 1.0
	for i: int in _grid.get(Vector2i(floori(p.x / CELL), floori(p.z / CELL)), PackedInt32Array()):
		var polygon: PackedInt32Array = _mesh.get_polygon(i)
		var outline: PackedVector2Array = PackedVector2Array()
		var height: float = 0.0
		for k: int in polygon:
			outline.append(Vector2(_verts[k].x, _verts[k].z))
			height += _verts[k].y / polygon.size()
		var d: float = absf(height - p.y) * 0.2
		if not Geometry2D.is_point_in_polygon(flat, outline):
			var edge: float = INF
			for k: int in outline.size():
				edge = minf(edge, Geometry2D.get_closest_point_to_segment(flat, outline[k], outline[(k + 1) % outline.size()]).distance_to(flat))
			d += edge
		if d < best_d:
			best_d = d
			best = i
	return of[best] if best >= 0 else -1


func _root(i: int) -> int:
	while of[i] != i:
		of[i] = of[of[i]]
		i = of[i]
	return i
