class_name RegionLamps
extends RefCounted
## The small lamps of a region set. They light nothing but the set and cast no shadow, so they are not lights of the
## engine but numbers for the shaders of the set (src/shaders/lamps.gdshaderinc), which costs next to nothing.

const LIMIT := 8  ## Same as LAMPS in the shader.
const FLICKERING := ["fire", "faulty"]

var restless := false  ## Some lamp changes over time, so shine() has to be called every frame.
var _lamps: Array[Dictionary] = []


## spec comes from RegionLooks: colour, energy, range.
func add(kind: String, spec: Array, at: Vector3) -> void:
	if _lamps.size() >= LIMIT:
		push_error("A region set can have %d lamps. '%s' stays dark." % [LIMIT, kind])
		return
	restless = restless or kind in FLICKERING or kind == "cursor"
	_lamps.append({"kind": kind, "light": Color(spec[0]).srgb_to_linear() * float(spec[1]), "at": Vector4(at.x, at.y, at.z, spec[2])})


## Tells the materials where the lamps hang.
func place(materials: Array[ShaderMaterial]) -> void:
	var at := PackedVector4Array(_lamps.map(func(lamp: Dictionary) -> Vector4: return lamp.at))
	for material in materials:
		material.set_shader_parameter("lamp_count", _lamps.size())
		material.set_shader_parameter("lamp_at", at)


## Brightness at this moment. cursor is the share by which the lamp of the great cursor is lit.
func shine(materials: Array[ShaderMaterial], time: float, cursor := 1.0) -> void:
	var light := PackedVector4Array()
	for lamp in _lamps:
		var share := cursor if lamp.kind == "cursor" else _flicker(lamp, time)
		light.append(Vector4(lamp.light.r, lamp.light.g, lamp.light.b, 0.0) * share)
	for material in materials:
		material.set_shader_parameter("lamp_light", light)


static func _flicker(lamp: Dictionary, time: float) -> float:
	if lamp.kind not in FLICKERING:
		return 1.0
	if Settings.val("reduce_flashing"):
		return 0.9
	return 0.82 + 0.18 * sin(time * 9.0 + sin(time * 5.3) * 2.0 + float(lamp.at.x))
