class_name BossPlate
extends Button
## The top of the map: who is waiting, printed on the sheet in its own ink.

const SIZE := Vector2(820, 296)
const PORTRAIT := Vector2(430, 226)
const NAME_SIZE := 62
const PRINT := preload("res://src/ui/screens/print.gdshader")

var state := MapNode.State.AHEAD
var enemy: EnemyDef
var is_wrong := false  ## A heavily corrupted deck wakes something else up. The sheet no longer matches.
var _look: Dictionary


static func make(run: RunState, region: String) -> BossPlate:
	var out := BossPlate.new()
	out._look = MapLayout.style(region)
	out.is_wrong = not RunFlow._boss_override(run).is_empty()
	out.size = SIZE
	out.pivot_offset = SIZE * 0.5
	for box: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]:
		out.add_theme_stylebox_override(box, StyleBoxEmpty.new())
	var ids: Array = run.map.get("boss", [])
	if not ids.is_empty():
		out.enemy = Content.enemy(ids[0])
		out._add_portrait(str(ids[0]))
	for change: Signal in [out.mouse_entered, out.mouse_exited, out.focus_entered, out.focus_exited]:
		change.connect(out.queue_redraw)
	return out


func set_state(value: MapNode.State) -> void:
	state = value
	queue_redraw()


## The name as printed. Digits creep in when the wrong thing is up there.
func printed_name() -> String:
	var name := enemy.name if enemy != null else "UNKNOWN"
	if is_wrong:
		for pair: Array in [["E", "3"], ["A", "4"], ["I", "1"], ["O", "0"], ["S", "5"]]:
			name = name.replace(pair[0], pair[1])
	return name


func _add_portrait(id: String) -> void:
	var place := Node3D.new()
	var rig := ModelRig.create("enemies", id, false)
	place.add_child(rig)
	for spec: Array in [[Vector3(-34, 38, 0), 1.35], [Vector3(-10, -140, 0), 1.1]]:
		var sun := DirectionalLight3D.new()
		sun.rotation_degrees = spec[0]
		sun.light_energy = spec[1]
		place.add_child(sun)
	var eye := Camera3D.new()
	eye.fov = 24.0
	eye.current = true
	var reach := maxf(rig.height, rig.width * PORTRAIT.y / PORTRAIT.x)
	eye.position = Vector3(0, rig.height * 0.62, reach * 2.75)
	eye.rotation.x = deg_to_rad(-3.0)
	var picture := DioramaView.make(place, eye)
	picture.view.transparent_bg = true
	picture.size = PORTRAIT
	picture.position = Vector2((SIZE.x - PORTRAIT.x) * 0.5, 2)
	var ink := ShaderMaterial.new()
	ink.shader = PRINT
	ink.set_shader_parameter("ink", Color(_look.ink))
	ink.set_shader_parameter("light_ink", 1.0 if Color(_look.ink).get_luminance() > Color(_look.paper).get_luminance() else 0.0)
	ink.set_shader_parameter("slip", 1.0 if is_wrong else 0.0)
	picture.material = ink
	add_child(picture)


func _draw() -> void:
	var text := printed_name()
	var font := UI.font("display")
	var px := NAME_SIZE
	while px > 30 and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > SIZE.x - 70.0:
		px -= 2
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var at := Vector2((SIZE.x - wide) * 0.5, SIZE.y - 18.0)
	var is_open := state == MapNode.State.OPEN
	var band := Rect2(at.x - 26.0, SIZE.y - 76.0, wide + 52.0, 74.0)
	draw_rect(Rect2(band.position + Vector2(5, 7), band.size), Color(0, 0, 0, 0.3))
	draw_rect(band.grow(3.0), UI.INK)
	draw_rect(band, UI.ORANGE if is_open else UI.PAPER)
	if is_wrong:
		draw_string(font, at + Vector2(5, 3), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.MAGENTA)
		draw_string(font, at + Vector2(-4, -2), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.TEAL)
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.INK)
	if is_open:
		_brackets(band.grow(16.0))
	if has_focus() and Controls.uses_keys:
		draw_rect(band.grow(28.0), UI.PAPER, false, 6.0)
		draw_dashed_line(band.grow(28.0).position, band.grow(28.0).position + Vector2(band.size.x + 56.0, 0), UI.INK, 6.0, 12.0)


func _brackets(box: Rect2) -> void:
	for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		var at := box.position + box.size * corner
		var inward := Vector2(1, 1) - corner * 2.0
		for pass_index in 2:
			var wide := 11.0 if pass_index == 0 else 6.0
			var ink := UI.INK if pass_index == 0 else UI.ORANGE
			var more := 2.5 if pass_index == 0 else 0.0
			draw_line(at - Vector2(inward.x * (3.0 + more), 0), at + Vector2(inward.x * (30.0 + more), 0), ink, wide)
			draw_line(at - Vector2(0, inward.y * (3.0 + more)), at + Vector2(0, inward.y * (30.0 + more)), ink, wide)
