class_name RegionPalette
extends RefCounted
## Turns material names into the lookup tables of set.gdshader, using the same colours as the fighters.

static var _tables: Array = []


static func apply(material: ShaderMaterial) -> void:
	if _tables.is_empty():
		_tables = _build()
	material.set_shader_parameter("pal_a", _tables[0])
	material.set_shader_parameter("pal_b", _tables[1])
	material.set_shader_parameter("pal_c", _tables[2])
	material.set_shader_parameter("case_mix", _tables[3])
	material.set_shader_parameter("case_index", RegionLooks.PALETTE.find("case"))
	material.set_shader_parameter("grunge", load("res://assets/textures/mask_grunge.webp"))
	material.set_shader_parameter("streaks", load("res://assets/textures/mask_streaks.webp"))


static func _build() -> Array:
	var a := PackedVector4Array()
	var b := PackedVector4Array()
	var c := PackedVector4Array()
	for name: String in RegionLooks.PALETTE:
		if RegionLooks.EXTRA.has(name):
			var spec: Array = RegionLooks.EXTRA[name]
			a.append(_linear(spec[0], spec[1]))
			b.append(_linear("#EFE7D2", spec[2]))
			c.append(Vector4(spec[3], spec[4], spec[5], spec[6]))
		else:
			var spec: Array = StageMaterials.SPECS.get(name, StageMaterials.SPECS.putty)
			a.append(_linear(spec[0], spec[1]))
			b.append(_linear(spec[3], spec[2]))
			c.append(Vector4(spec[4], spec[5], 0.0, 0.0))
	while a.size() < 64:
		a.append(Vector4(1, 0, 1, 1))  # Unmistakable: a palette mismatch.
		b.append(Vector4.ZERO)
		c.append(Vector4.ZERO)
	var cases := PackedVector4Array()
	for hex: String in RegionLooks.CASES:
		cases.append(_linear(hex, 0.55))
	return [a, b, c, cases]


static func _linear(hex: String, w: float) -> Vector4:
	var col := Color(hex).srgb_to_linear()
	return Vector4(col.r, col.g, col.b, w)
