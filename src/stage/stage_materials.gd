class_name StageMaterials
extends RefCounted
## Shared materials by the names in ART_BIBLE section 3. Values follow tools/blender/kitlib/materials.py,
## so a device looks the same in game as in its Blender review render.

const WORN := "#EFE7D2"
const BARE := "#D9D6CE"
## name: [colour, roughness, metal, wear colour, wear, grime, dust, fade, vary, coat, grain]
const SPECS := {
	"putty": ["#D8CDB4", 0.52, 0.0, WORN, 0.5, 0.55, 0.25, 0.55, 0.10, 0.0, 0.12],
	"putty_dark": ["#A69B82", 0.55, 0.0, WORN, 0.5, 0.55, 0.25, 0.3, 0.10, 0.0, 0.12],
	"yellowed": ["#C9A961", 0.5, 0.0, WORN, 0.5, 0.55, 0.25, 0.2, 0.10, 0.0, 0.12],
	"bone": ["#EFE7D2", 0.42, 0.0, "#FFFFFF", 0.5, 0.55, 0.25, 0.3, 0.10, 0.0, 0.12],
	"graphite": ["#2F3033", 0.5, 0.0, "#7C7C78", 0.35, 0.5, 0.35, 0.0, 0.10, 0.0, 0.12],
	"black_glass": ["#1B1A17", 0.07, 0.0, "#3A3A38", 0.1, 0.1, 0.12, 0.0, 0.05, 1.0, 0.0],
	"pcb_green": ["#1F5B46", 0.34, 0.0, "#7FA88A", 0.6, 0.55, 0.3, 0.0, 0.10, 0.35, 0.05],
	"pcb_navy": ["#22314F", 0.34, 0.0, "#7D8DAA", 0.6, 0.55, 0.3, 0.0, 0.10, 0.35, 0.05],
	"copper": ["#B8693D", 0.3, 1.0, "#F0B48C", 0.6, 0.55, 0.1, 0.0, 0.10, 0.0, 0.06],
	"brass": ["#B08D4A", 0.32, 1.0, "#F0D79A", 0.6, 0.55, 0.1, 0.0, 0.10, 0.0, 0.06],
	"gold_pin": ["#D9A94A", 0.22, 1.0, "#FFE3A0", 0.4, 0.35, 0.0, 0.0, 0.06, 0.0, 0.0],
	"steel": ["#A9ABA8", 0.32, 1.0, BARE, 0.6, 0.55, 0.08, 0.0, 0.04, 0.0, 0.06],
	"dark_steel": ["#55585A", 0.42, 1.0, BARE, 0.7, 0.55, 0.15, 0.0, 0.10, 0.0, 0.1],
	"rust": ["#8A4B2A", 0.85, 0.15, "#C27A48", 0.6, 0.55, 0.25, 0.0, 0.45, 0.0, 0.5],
	"rubber": ["#26251F", 0.72, 0.0, "#5A574E", 0.4, 0.4, 0.4, 0.0, 0.10, 0.0, 0.1],
	"orange": ["#E8632B", 0.42, 0.0, "#F7D9B8", 0.75, 0.55, 0.15, 0.15, 0.10, 0.0, 0.1],
	"oxblood": ["#7A2A23", 0.42, 0.0, "#D9B79A", 0.75, 0.55, 0.15, 0.1, 0.10, 0.0, 0.1],
	"teal": ["#4F7F8C", 0.45, 0.0, "#DCE3DC", 0.7, 0.55, 0.15, 0.15, 0.10, 0.0, 0.1],
	"paper": ["#F2EAD6", 0.9, 0.0, WORN, 0.0, 0.35, 0.0, 0.0, 0.10, 0.0, 0.1],
	"card_stock": ["#C9A97C", 0.88, 0.0, WORN, 0.3, 0.4, 0.0, 0.0, 0.20, 0.0, 0.2],
	"ribbon": ["#9FA3A3", 0.5, 0.0, WORN, 0.2, 0.5, 0.2, 0.0, 0.10, 0.0, 0.03],
	"cloth_dark": ["#3B3630", 0.95, 0.0, "#6B6458", 0.5, 0.5, 0.25, 0.0, 0.12, 0.0, 0.45],
	"tarp": ["#4E6B63", 0.6, 0.0, "#A9BBAF", 0.5, 0.55, 0.25, 0.0, 0.12, 0.0, 0.3],
	"frost": ["#DCE7E8", 0.65, 0.0, "#FFFFFF", 0.4, 0.05, 0.0, 0.0, 0.10, 0.0, 0.45],
	"dust": ["#9C9384", 1.0, 0.0, WORN, 0.0, 0.3, 0.4, 0.0, 0.15, 0.0, 0.6],
	"fur": ["#8E8678", 1.0, 0.0, "#C9C0AE", 0.3, 0.5, 0.2, 0.0, 0.25, 0.0, 0.8],
	"keycap": ["#DDD3BC", 0.55, 0.0, WORN, 0.5, 0.55, 0.1, 0.45, 0.10, 0.0, 0.12],
	"keycap_dark": ["#8F8772", 0.55, 0.0, WORN, 0.5, 0.55, 0.1, 0.2, 0.10, 0.0, 0.12],
	"label": ["#EDE3CB", 0.6, 0.0, WORN, 0.3, 0.45, 0.05, 0.0, 0.12, 0.0, 0.03],
	"lavender": ["#9A90B5", 0.5, 0.0, "#E3DEEE", 0.6, 0.55, 0.25, 0.1, 0.10, 0.0, 0.1],
	"sepia": ["#A88D67", 0.8, 0.0, "#E0CFAF", 0.5, 0.55, 0.25, 0.0, 0.20, 0.0, 0.12],
	"toner": ["#23222A", 0.95, 0.0, "#3C3A44", 0.2, 0.1, 0.0, 0.0, 0.10, 0.0, 0.5],
	"magenta": ["#C2406F", 0.5, 0.0, "#F0B9CC", 0.6, 0.55, 0.25, 0.0, 0.10, 0.0, 0.1],
}
const LEDS := {"led_red": ["#FF1E08", 3.4], "led_amber": ["#FF8A10", 3.0], "led_green": ["#6FD845", 2.6], "led_white": ["#FFF3DC", 3.6]}
const SCREENS := {"screen_amber": "#FFB347", "screen_green": "#A7D98A", "screen_white": "#E9EEDF"}
## name: [colour with alpha, roughness]
const CLEAR := {"smoke": ["#2E2821B8", 0.12], "clear_tint": ["#BFD3D050", 0.08], "ice": ["#BFD9DEA0", 0.12], "glass": ["#DDE5E230", 0.03]}

static var _cache := {}
static var _noise: NoiseTexture3D


## `masked` false is for plain primitives without the baked vertex colours.
static func named(name: String, masked := true) -> Material:
	var key := name if masked else name + "#plain"
	if not _cache.has(key):
		_cache[key] = _build(name, masked)
	return _cache[key]


static func _build(name: String, masked: bool) -> Material:
	if SCREENS.has(name):
		var screen := ShaderMaterial.new()
		screen.shader = load("res://src/shaders/face.gdshader")
		screen.set_shader_parameter("phosphor", Color(SCREENS[name]))
		return screen
	if CLEAR.has(name):
		return _clear(CLEAR[name])
	var glow := 0.0
	var spec: Array = SPECS.get(name, SPECS.putty)
	if LEDS.has(name):
		spec = [LEDS[name][0], 0.3, 0.0, "#FFFFFF", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
		glow = LEDS[name][1]
	elif not SPECS.has(name):
		push_warning("Unknown material name '%s'." % name)
	return _device(spec, glow, masked)


static func _device(spec: Array, glow: float, masked: bool) -> ShaderMaterial:
	var out := ShaderMaterial.new()
	out.shader = load("res://src/shaders/device.gdshader")
	var values := {"base": Color(spec[0]), "roughness": spec[1], "metal": spec[2], "wear_color": Color(spec[3]), "wear": spec[4],
		"grime": spec[5], "dust": spec[6], "fade": spec[7], "vary": spec[8], "coat": spec[9], "grain": spec[10],
		"glow": glow, "masks": masked, "noise": noise()}
	for key: String in values:
		out.set_shader_parameter(key, values[key])
	return out


static func _clear(spec: Array) -> StandardMaterial3D:
	var out := StandardMaterial3D.new()
	out.albedo_color = Color(spec[0])
	out.roughness = spec[1]
	out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	out.metallic_specular = 0.8
	out.rim_enabled = true
	out.rim = 0.6
	return out


static func noise() -> NoiseTexture3D:
	if _noise == null:
		var source := FastNoiseLite.new()
		source.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		source.frequency = 0.045
		source.fractal_octaves = 4
		_noise = NoiseTexture3D.new()
		_noise.width = 64
		_noise.height = 64
		_noise.depth = 64
		_noise.seamless = true
		_noise.noise = source
	return _noise


## Replaces the flat glTF materials on a model with the shared ones.
static func dress(root: Node) -> void:
	for node: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh_node: MeshInstance3D = node
		if mesh_node.mesh == null:
			continue
		for i in mesh_node.mesh.get_surface_count():
			var original := mesh_node.mesh.surface_get_material(i)
			# "ext_" materials belong to third-party props, which keep their own textures.
			if original != null and original.resource_name != "" and not original.resource_name.begins_with("ext_"):
				mesh_node.set_surface_override_material(i, named(original.resource_name))
