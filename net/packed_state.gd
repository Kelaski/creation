class_name PackedState
extends RefCounted
## A component's whole rollback state as one property, so netfox handles one value per component
## instead of one per field. netfox's bookkeeping (record, compare, encode, apply) runs in GDScript
## for every property on every rollback tick, and with ~110 fields per player it cost ~0.5 ms per
## player per tick: most of a frame at 150 ms ping (measured with tests/tools/net_smooth.py).
##
## The value is compact bytes, because netfox now sends the whole value whenever one field changes:
## a bitmask of the fields that are not zero (false, 0, 0.0, "", ZERO vectors), then only those
## fields, floats as 32 bits. Most fields sit at zero most of the time. Every game (host and joiner)
## records and restores the same bytes, so the 32-bit floats are the same everywhere.
##
## A component lists its fields in STATE_PROPS (tests snapshot them one by one) and exposes
##   static var _NET: PackedState = PackedState.new(STATE_PROPS)
##   var net_state: Variant:
##       get: return _NET.pack(self)
##       set(v): _NET.unpack(self, v)
## Setters on the fields still run on unpack, as they did when netfox set each field.
##
## Unpacking the bytes a node already holds is skipped: in a replay netfox puts back, before every
## tick, the state it recorded from that same node just after the tick before (~45 us a player at
## 128 Hz, most of a replayed tick). "Already holds" means the last bytes packed from or unpacked
## into it during this rollback loop; anything may change a node between loops (the host's combat
## does), so each loop starts with nothing remembered, and outside a loop nothing is skipped.

static var _loop: int = 0  ## counts rollback loops (see _watch_loops)
static var _in_loop: bool = false
static var _watching: bool = false

var _names: Array[StringName] = []
var _types: PackedInt32Array = []  ## each field's Variant type, read from the first node packed
var _held: Dictionary[int, PackedByteArray] = {}  ## node instance id -> the bytes it holds (this loop)
var _held_loop: int = -1  ## the loop _held belongs to


func _init(props: PackedStringArray) -> void:
	for p: String in props:
		_names.append(StringName(p))


## The fields' values as bytes (see above).
func pack(node: Object) -> PackedByteArray:
	var out: PackedByteArray = _pack(node)
	_hold(node, out)
	return out


func _pack(node: Object) -> PackedByteArray:
	_learn_types(node)
	var count: int = _names.size()
	var mask := PackedByteArray()
	mask.resize((count + 7) >> 3)
	var body := StreamPeerBuffer.new()
	for i: int in count:
		var v: Variant = node.get(_names[i])
		match _types[i]:  # zero values are left out (see above)
			TYPE_BOOL:
				if not v:
					continue
			TYPE_INT:
				if v == 0:
					continue
				body.put_32(v)
			TYPE_FLOAT:
				if v == 0.0:
					continue
				body.put_float(v)
			TYPE_VECTOR3:
				var v3: Vector3 = v
				if v3 == Vector3.ZERO:
					continue
				body.put_float(v3.x)
				body.put_float(v3.y)
				body.put_float(v3.z)
			TYPE_VECTOR2:
				var v2: Vector2 = v
				if v2 == Vector2.ZERO:
					continue
				body.put_float(v2.x)
				body.put_float(v2.y)
			TYPE_STRING:
				if (v as String).is_empty():
					continue
				body.put_utf8_string(v)
			_:
				body.put_var(v)
		mask[i >> 3] |= 1 << (i & 7)
	mask.append_array(body.data_array)
	return mask


## Puts bytes from pack() back. Returns false, changing nothing, for anything else (an empty netfox
## snapshot gives null).
func unpack(node: Object, data: Variant) -> bool:
	if not data is PackedByteArray:
		return false
	var bytes: PackedByteArray = data
	_watch_loops()
	if _in_loop and _held_loop == _loop and _held.get(node.get_instance_id(), PackedByteArray()) == bytes and not bytes.is_empty():
		return true  # it holds these already (see above)
	if not _unpack(node, bytes):
		return false
	_hold(node, bytes)
	return true


func _unpack(node: Object, bytes: PackedByteArray) -> bool:
	_learn_types(node)
	var count: int = _names.size()
	var mask_len: int = (count + 7) >> 3
	if bytes.size() < mask_len:
		return false
	var body := StreamPeerBuffer.new()
	body.data_array = bytes
	body.seek(mask_len)
	for i: int in count:
		var set_bit: bool = bytes[i >> 3] & (1 << (i & 7)) != 0
		var v: Variant
		match _types[i]:
			TYPE_BOOL:
				v = set_bit
			TYPE_INT:
				v = body.get_32() if set_bit else 0
			TYPE_FLOAT:
				v = body.get_float() if set_bit else 0.0
			TYPE_VECTOR3:
				v = Vector3(body.get_float(), body.get_float(), body.get_float()) if set_bit else Vector3.ZERO
			TYPE_VECTOR2:
				v = Vector2(body.get_float(), body.get_float()) if set_bit else Vector2.ZERO
			TYPE_STRING:
				v = body.get_utf8_string() if set_bit else ""
			_:
				v = body.get_var() if set_bit else type_convert(null, _types[i])
		node.set(_names[i], v)
	return true


## Remembers the bytes `node` now holds, for this rollback loop only.
func _hold(node: Object, bytes: PackedByteArray) -> void:
	_watch_loops()
	if not _in_loop:
		return
	if _held_loop != _loop:
		_held.clear()
		_held_loop = _loop
	_held[node.get_instance_id()] = bytes


## Starts counting rollback loops, once (NetworkRollback is an autoload: there in every game).
static func _watch_loops() -> void:
	if _watching:
		return
	_watching = true
	NetworkRollback.before_loop.connect(func() -> void:
		_loop += 1
		_in_loop = true)
	NetworkRollback.after_loop.connect(func() -> void: _in_loop = false)


func _learn_types(node: Object) -> void:
	if _types.is_empty():
		for n: StringName in _names:
			_types.append(typeof(node.get(n)))

