class_name SelectRoster
extends Control
## The contact strip: one small picture per machine on a length of film, the chosen one ringed in grease pencil.
## It is a single stop for keyboard and controller. Left and right choose, A goes on to the start button.

signal chosen(id: String)
signal confirmed

const FRAME := Vector2(122, 96)
const GAP := 10.0
const EDGE := 25.0          ## Film above and below the pictures, where the holes are.
const HOLE := Vector2(11, 9)
const HOLE_STEP := 23.0
const SIDE := 42.0          ## Blank film at both ends, with a way to the next picture.
const FILM := Color("#171411")
const PENCIL := Color("#FFE27A")

var ids: Array = []
var current := ""
var _hovered := -1
var _pencil: Control
var _pictures: Array[DioramaView] = []


static func make() -> SelectRoster:
	var out := SelectRoster.new()
	out.ids = Content.characters.keys().filter(func(id: String) -> bool: return Content.story.get("characters", {}).has(id))
	out.custom_minimum_size = Vector2(SIDE * 2.0 + out.ids.size() * (FRAME.x + GAP) - GAP, FRAME.y + EDGE * 2.0)
	out.size = out.custom_minimum_size
	out.focus_mode = Control.FOCUS_ALL
	out.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	out._pencil = Control.new()
	out._pencil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out._pencil.set_anchors_preset(Control.PRESET_FULL_RECT)
	out._pencil.draw.connect(out._draw_pencil)
	out.add_child(out._pencil)
	out.focus_entered.connect(out._pencil.queue_redraw)
	out.focus_exited.connect(out._pencil.queue_redraw)
	out.mouse_exited.connect(out._set_hover.bind(-1))
	out.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return out


func _ready() -> void:
	_develop.call_deferred()


## Adds the pictures one per frame, so that opening the screen does not wait for six models.
func _develop() -> void:
	for i in ids.size():
		if not is_inside_tree():
			return
		var picture := MachineStudio.portrait(ids[i], not Profile.is_unlocked(ids[i]))
		picture.position = _frame(i).position
		picture.size = FRAME
		add_child(picture)
		_pictures.append(picture)
		move_child(_pencil, -1)
		_freeze(picture)
		await get_tree().process_frame


func _freeze(picture: DioramaView) -> void:
	await get_tree().create_timer(0.7).timeout
	if is_instance_valid(picture):
		picture.view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		picture.view.process_mode = Node.PROCESS_MODE_DISABLED


# --- Choosing ---------------------------------------------------------------------------------------

func choose(id: String) -> void:
	if id == current or not id in ids:
		return
	current = id
	_pencil.queue_redraw()
	chosen.emit(id)


## Next or previous machine, round the ends.
func step(by: int) -> void:
	choose(ids[posmod(ids.find(current) + by, ids.size())])


func _frame(i: int) -> Rect2:
	return Rect2(Vector2(SIDE + i * (FRAME.x + GAP), EDGE), FRAME)


func _frame_at(at: Vector2) -> int:
	for i in ids.size():
		if _frame(i).grow(GAP * 0.5).has_point(at):
			return i
	return -1


func _set_hover(i: int) -> void:
	if i == _hovered:
		return
	_hovered = i
	if i >= 0:
		Audio.play("ui_hover")
	_pencil.queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_set_hover(_frame_at(event.position))
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var i := _frame_at(event.position)
		if i >= 0:
			choose(ids[i])
		else:
			step(-1 if event.position.x < size.x * 0.5 else 1)
		accept_event()
	elif event.is_action_pressed("ui_accept"):
		confirmed.emit()
		accept_event()
	else:
		var way := Controls.direction(event).x
		if way < 0 and current != ids[0] or way > 0 and current != ids[-1]:
			step(way)
			accept_event()


# --- Drawing ----------------------------------------------------------------------------------------

func _draw() -> void:
	draw_rect(Rect2(Vector2(7, 9), size), Color(0.05, 0.04, 0.03, 0.45))
	draw_rect(Rect2(Vector2.ZERO, size), FILM)
	var x := 9.0
	while x < size.x - HOLE.x:
		for y: float in [5.0, size.y - 5.0 - HOLE.y]:
			draw_rect(Rect2(Vector2(x, y), HOLE), Color(UI.PUTTY, 0.80))
		x += HOLE_STEP
	for i in ids.size():
		draw_rect(_frame(i).grow(1), Color("#2A2620"))


func _draw_pencil() -> void:
	for i in ids.size():
		var box := _frame(i)
		if not Profile.is_unlocked(ids[i]):
			var lock := UI.icon("ui/lock_light")
			_pencil.draw_rect(Rect2(box.end - Vector2(32, 32), Vector2(32, 32)), Color(FILM, 0.82))
			_pencil.draw_texture_rect(lock, Rect2(box.end - Vector2(28, 28), Vector2(24, 24)), false)
		_pencil.draw_rect(Rect2(box.position, Vector2(22, 24)), Color(FILM, 0.82))
		_pencil.draw_string(UI.font("mono"), box.position + Vector2(6, 19), str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, PENCIL if ids[i] == current else UI.PUTTY)
		if ids[i] == current:
			_ring(box)
		elif i == _hovered:
			_pencil.draw_rect(box.grow(1), UI.PUTTY_LIGHT, false, 3.0)
		else:
			_pencil.draw_rect(box, Color(FILM, 0.16))
	for side: int in [0, 1]:
		var arrow := UI.icon(["ui/pad_lb", "ui/pad_rb"][side] if Controls.shows_pad() else ["ui/arrow_left_light", "ui/arrow_right_light"][side])
		var span := Vector2(32, 32) if Controls.shows_pad() else Vector2(24, 24)
		_pencil.draw_texture_rect(arrow, Rect2(Vector2(lerpf(SIDE * 0.5, size.x - SIDE * 0.5, side), size.y * 0.5) - span * 0.5, span), false)
	if has_focus():
		_focus_box(_frame(maxi(0, ids.find(current))).grow(9))


## Twice round by hand, not quite meeting.
func _ring(box: Rect2) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(current)
	for lap in 2:
		var points := PackedVector2Array()
		for i in 41:
			var angle := TAU * i / 38.0 - 2.3
			var way := Vector2(cos(angle), sin(angle))
			# A squared-off oval that follows the frame.
			var reach := 1.0 / pow(pow(absf(way.x), 5.0) + pow(absf(way.y), 5.0), 0.2)
			points.append(box.get_center() + way * reach * (box.size * 0.5 + Vector2(3, 3) - Vector2.ONE * lap * 3.0) + Vector2(rng.randf_range(-1.3, 1.3), rng.randf_range(-1.3, 1.3)))
		_pencil.draw_polyline(points, Color(PENCIL, 0.95 - lap * 0.35), 4.5 - lap * 1.5, true)


func _focus_box(box: Rect2) -> void:
	_pencil.draw_rect(box, UI.PUTTY_LIGHT, false, 3.0)
	var corners := [box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)]
	for i in 4:
		_pencil.draw_dashed_line(corners[i], corners[(i + 1) % 4], UI.INK, 3.0, 8.0)
