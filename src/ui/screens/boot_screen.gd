class_name BootScreen
extends Screen
## LKG/OS starting up on phosphor glass. Reads out the player's own machine, then asks its question.

const GLASS_WIDTH := 1570.0
const LINE_HEIGHT := 41.0
const FONT := 33
const MEMORY_TOP := 65536
const SLOW := 0.16

var _lines: Array = []       ## Lines still to print: [text, colour name, seconds before the next].
var _shown: Array = []
var _wait := 0.35
var _memory := 0
var _is_counting := false
var _is_asking := false
var _is_leaving := false
var _blink := 0.0
var _page: Control
var _view: SubViewport
var _answers: HBoxContainer
var _yes: Button


func shows_run_bar() -> bool:
	return false


func enter(_data: Dictionary) -> void:
	_lines = BootLog.lines()
	var black := ColorRect.new()
	black.color = Color("#0B0B09")
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(black)
	_build_glass()
	_build_answers()
	Audio.play("boot_drive")


## The text is drawn into its own viewport so the CRT shader can bend it.
func _build_glass() -> void:
	_view = SubViewport.new()
	_view.disable_3d = true
	_view.gui_disable_input = true
	_view.transparent_bg = false
	add_child(_view)
	_page = Control.new()
	_page.set_anchors_preset(Control.PRESET_FULL_RECT)
	_page.draw.connect(_draw_page)
	_view.add_child(_page)
	var glass := TextureRect.new()
	glass.texture = _view.get_texture()
	glass.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	glass.set_anchors_preset(Control.PRESET_FULL_RECT)
	glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material := ShaderMaterial.new()
	material.shader = load("res://src/shaders/crt.gdshader")
	material.set_shader_parameter("amount", float(Settings.val("crt_effects")))
	glass.material = material
	add_child(glass)
	resized.connect(_fit)
	_fit.call_deferred()


func _fit() -> void:
	_view.size = Vector2i(size.max(Vector2(64, 64)))
	_page.queue_redraw()


func _build_answers() -> void:
	_answers = UI.row(16)
	_answers.visible = false
	add_child(_answers)
	_yes = _answer("Y", _on_yes)
	_answer("N", _on_no)


func _answer(text: String, action: Callable) -> Button:
	var button := UI.button(text, action, "dark")
	button.custom_minimum_size = Vector2(96, 58)
	button.add_theme_font_override("font", UI.font("mono"))
	button.add_theme_font_size_override("font_size", UI.fs(33))
	button.add_theme_color_override("font_color", UI.AMBER)
	button.add_theme_color_override("font_hover_color", UI.AMBER)
	button.add_theme_color_override("font_focus_color", UI.AMBER)
	_answers.add_child(button)
	return button


# --- Printing ---------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_blink += delta
	_page.queue_redraw()
	if _is_asking or _is_leaving:
		return
	if _is_counting:
		_count_memory(delta)
		return
	_wait -= delta
	while _wait <= 0.0 and not _lines.is_empty() and not _is_counting:
		_print_next()
	if _lines.is_empty() and _wait <= 0.0:
		_finish_log()


func _print_next() -> void:
	var line: Array = _lines.pop_front()
	_shown.append([line[0], line[1]])
	_wait += line[2]
	if line[0] == BootLog.MEMORY:
		_is_counting = true
		_memory = 0
	elif line[1] == "beep":
		Audio.play("boot_beep")
	elif line[0] != "":
		Audio.play("ui_type", randf_range(0.9, 1.1), -8.0)


func _count_memory(delta: float) -> void:
	_memory = mini(MEMORY_TOP, _memory + int(MEMORY_TOP * delta / 0.8))
	Audio.play("ui_type", 1.6, -14.0)
	_shown[-1] = [BootLog.memory_line(_memory, false), "text"]
	if _memory >= MEMORY_TOP:
		_shown[-1] = [BootLog.memory_line(_memory, true), "text"]
		_is_counting = false
		_wait = SLOW


func _finish_log() -> void:
	if BootLog.asks():
		_ask()
	else:
		_leave_to("desktop")


## Prints everything that is left at once.
func _skip() -> void:
	if _is_counting:
		_is_counting = false
		_shown[-1] = [BootLog.memory_line(MEMORY_TOP, true), "text"]
	for line: Array in _lines:
		_shown.append([BootLog.memory_line(MEMORY_TOP, true) if line[0] == BootLog.MEMORY else line[0], line[1]])
	_lines.clear()
	_wait = 0.0
	_finish_log()


# --- The question -----------------------------------------------------------------------------------

func _ask() -> void:
	_is_asking = true
	_blink = 0.0
	Audio.play("boot_beep")
	for line: Array in BootLog.question():
		_shown.append(line)
	_answers.visible = true
	_place_answers.call_deferred()
	_yes.grab_focus.call_deferred()


func _place_answers() -> void:
	_answers.reset_size()
	_answers.position = Vector2(_left(), minf(size.y - 110.0, _top() + (_shown.size() + 0.6) * LINE_HEIGHT))


func _on_yes() -> void:
	if SaveManager.has_run():
		_is_leaving = true
		Apps.continue_run()
		if Game.screen_name == "boot":
			Game.goto("desktop")
	else:
		_leave_to("desktop")


func _on_no() -> void:
	if SaveManager.has_run():
		_leave_to("desktop")
		return
	# First launch: there is nothing else to restore, and no other session.
	_shown.append(["N", "bright"])
	_shown.append(["Noted. Restoring anyway. You were already logged in.", "dim"])
	_answers.visible = false
	_is_leaving = true
	Audio.play("ui_error")
	get_tree().create_timer(1.5).timeout.connect(func() -> void:
		if is_inside_tree():
			Game.goto("desktop"))


func _leave_to(screen: String) -> void:
	if _is_leaving:
		return
	_is_leaving = true
	Game.goto.call_deferred(screen)


func first_focus() -> Control:
	return null


func _input(event: InputEvent) -> void:
	var pressed: bool = event is InputEventKey and event.pressed and not event.echo or event is InputEventMouseButton and event.pressed or event is InputEventJoypadButton and event.pressed
	if not pressed or _is_leaving:
		return
	if not _is_asking:
		get_viewport().set_input_as_handled()
		_skip()
	elif event is InputEventKey and event.keycode in [KEY_Y, KEY_N, KEY_ESCAPE]:
		get_viewport().set_input_as_handled()
		if event.keycode == KEY_Y:
			_on_yes()
		else:
			_on_no()


# --- Drawing ----------------------------------------------------------------------------------------

func _left() -> float:
	return maxf(70.0, (size.x - GLASS_WIDTH) * 0.5)


## Scrolls once the log is longer than the glass.
func _top() -> float:
	var rows := floorf((size.y - 290.0) / LINE_HEIGHT)
	return 110.0 - maxf(0.0, _shown.size() - rows) * LINE_HEIGHT


func _draw_page() -> void:
	_page.draw_rect(Rect2(Vector2.ZERO, _page.size), Color("#12130F"))
	_draw_badge()
	var colors := {"text": UI.AMBER.darkened(0.12), "dim": UI.AMBER.darkened(0.45), "bright": Color("#FFD9A0"), "beep": UI.AMBER, "warn": UI.ORANGE.lightened(0.1)}
	var font := UI.font("mono")
	var at := Vector2(_left(), _top())
	for i in _shown.size():
		var line: Array = _shown[i]
		var color: Color = colors.get(line[1], UI.AMBER)
		if at.y > 70.0:
			_page.draw_string(font, at + Vector2(0, 1), line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, Color(color, 0.25))
			_page.draw_string(font, at, line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, color)
		if i == _shown.size() - 1 and fmod(_blink, 0.9) < 0.5:
			var wide := font.get_string_size(line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, FONT).x
			_page.draw_rect(Rect2(at + Vector2(wide + 10, -26), Vector2(18, 31)), color)
		at.y += LINE_HEIGHT


## The maker's mark in the corner, the way a BIOS shows one: a tick made of blocks.
func _draw_badge() -> void:
	const MARK := ["........##", ".......##.", "......##..", "##...##...", ".##.##....", "..###.....", "...#......"]
	var origin := Vector2(size.x - _left() - 170, 74)
	for y in MARK.size():
		for x in (MARK[y] as String).length():
			if MARK[y][x] == "#":
				_page.draw_rect(Rect2(origin + Vector2(x, y) * 17.0, Vector2(15, 15)), UI.ORANGE)
	_page.draw_string(UI.font("mono"), origin + Vector2(-2, 150), "LAST KNOWN", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.AMBER.darkened(0.12))
	_page.draw_string(UI.font("mono"), origin + Vector2(-2, 176), "GOOD  4.11", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.AMBER.darkened(0.12))
