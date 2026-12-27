class_name ReportScreen
extends Screen
## The end of a run. The report is printed, stamped and added to the service record while the machine stands by;
## then the finds are opened one by one, and then there is a choice of what to do next.

const FEED_SECONDS := 1.9
const FEED_STEP := 34.0        ## The paper moves one hole at a time.
const COUNT_SECONDS := 1.1
const LINES_PER_CLICK := 3
const MARGIN := 34.0
const TOP := 14.0
const SIDE_MIN := 600.0
const SHRINK_MIN := 0.88       ## With large letters the sheet gets long. It is made this much smaller at most, then it scrolls.
const EYE := Vector3(0, 1.55, 7.6)
const AIM := Vector3(0, 1.18, 0)
const LEAN := 9.0             ## Degrees a stopped machine leans.
const CHADS := 110

var run: RunState
var sheet: ReportSheet
var finds: ReportFinds
var again_button: Button
var _data := {}
var _studio: MachineStudio
var _view: DioramaView
var _scroll: ScrollContainer
var _printer: Control
var _side: VBoxContainer
var _hint: Label
var _printing: Tween
var _is_done := false
var _has_landed := false


func shows_run_bar() -> bool:
	return false


func enter(data: Dictionary) -> void:
	Content.ensure()
	run = data.get("run")
	if run == null:
		Game.goto.call_deferred("desktop")
		return
	_data = data
	Audio.music("victory" if data.get("won", false) else "defeat")
	_build_scene()
	_build_sheet()
	_build_side()
	resized.connect(_arrange)
	_arrange()
	_print_out.call_deferred()


func first_focus() -> Control:
	if finds != null and finds.is_open():
		return finds.next_button
	return again_button if _is_done else null


func won() -> bool:
	return bool(_data.get("won", false))


# --- The room ---------------------------------------------------------------------------------------

func _build_scene() -> void:
	_studio = MachineStudio.open(MachineStudio.DAY if won() else MachineStudio.NIGHT)
	_studio.turns = false
	_studio.show_machine(run.character, false, false)
	_studio.rig.set_rest_mood(3.0 if won() else 4.0)
	if not won():
		_studio.rig.set_spin(0.0)
		_studio.rig.rotation_degrees.z = LEAN
	_view = DioramaView.make(_studio)
	_view.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_view)


## Stands the machine in the middle of what the paper leaves free.
func _aim(free: Rect2) -> void:
	var metres := 2.0 * EYE.z * tan(deg_to_rad(MachineStudio.FOV) * 0.5) / maxf(1.0, size.y)
	_studio.look_again(EYE, AIM, -(free.get_center().x - size.x * 0.5) * metres)


## What the punch leaves over, for a run that worked.
func _throw_chads() -> void:
	if Settings.val("reduce_motion") or not won():
		return
	var chads := CPUParticles3D.new()
	chads.amount = CHADS
	chads.one_shot = true
	chads.explosiveness = 0.72
	chads.lifetime = 4.2
	chads.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	chads.emission_box_extents = Vector3(1.7, 0.1, 0.8)
	chads.position = Vector3(0, 4.3, 0.4)
	chads.direction = Vector3.DOWN
	chads.spread = 35.0
	chads.gravity = Vector3(0, -1.15, 0)
	chads.initial_velocity_min = 0.1
	chads.initial_velocity_max = 0.9
	chads.angle_max = 360.0
	chads.particle_flag_rotate_y = true
	chads.angular_velocity_min = -260.0
	chads.angular_velocity_max = 260.0
	chads.damping_min = 0.1
	chads.damping_max = 0.5
	var chad := CylinderMesh.new()
	chad.top_radius = 0.035
	chad.bottom_radius = 0.035
	chad.height = 0.004
	chad.radial_segments = 10
	var paper := StandardMaterial3D.new()
	paper.albedo_color = UI.PAPER
	chad.material = paper
	chads.mesh = chad
	_studio.add_child(chads)
	chads.emitting = true


# --- Paper and printer ------------------------------------------------------------------------------

func _build_sheet() -> void:
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_scroll.follow_focus = true
	add_child(_scroll)
	sheet = ReportSheet.build(_data)
	sheet.deck_requested.connect(func() -> void: DeckView.open("DECK AT THE END", run.deck))
	_scroll.add_child(sheet)
	_printer = Control.new()
	_printer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_printer.draw.connect(_draw_printer)
	add_child(_printer)


## The front edge of the printer the paper comes out of.
func _draw_printer() -> void:
	var box := Rect2(Vector2.ZERO, _printer.size)
	_printer.draw_rect(Rect2(-6, -10, box.size.x + 12, 12), Color(0.05, 0.04, 0.03, 0.55))
	_printer.draw_style_box(BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 5.0, Vector2.ZERO), box.grow_individual(14, 0, 14, 30))
	_printer.draw_rect(Rect2(20, 9, box.size.x - 40, 6), UI.PUTTY_DARK.darkened(0.35))
	_printer.draw_string(UI.font("mono"), Vector2(24, 38), "GOOD PRINTER 24", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.INK_SOFT)
	_printer.draw_circle(Vector2(box.size.x - 34, 31), 6.0, UI.INK)
	_printer.draw_circle(Vector2(box.size.x - 34, 31), 4.0, UI.GREEN if _has_landed else UI.AMBER)


func _arrange() -> void:
	var tall := size.y - 44.0
	var wide := _fitting(minf(ReportSheet.WIDTH, size.x - SIDE_MIN), tall)
	_scroll.size = Vector2(ReportSheet.WIDTH, tall)
	_scroll.scale = Vector2.ONE * (wide / ReportSheet.WIDTH)
	_scroll.size.y = tall / _scroll.scale.y
	sheet.custom_minimum_size.y = _scroll.size.y - TOP / _scroll.scale.y
	var left := MARGIN + 6.0 if size.x < 2300.0 else (size.x - SIDE_MIN - wide) * 0.42
	_printer.position = Vector2(left, size.y - 46.0)
	_printer.size = Vector2(wide, 46)
	_scroll.position.x = left
	if _has_landed:
		_feed(1.0)
	var free := Rect2(left + wide + 24.0, 0, size.x - left - wide - 24.0, size.y)
	_side.position = Vector2(free.position.x + 20.0, 0)
	_side.size = Vector2(free.size.x - MARGIN - 20.0, size.y - MARGIN)
	finds.position = Vector2(free.position.x, 0)
	finds.size = free.size
	_aim(free)


## The width at which the whole sheet shows, if it does not have to become too small for that.
func _fitting(wide: float, tall: float) -> float:
	sheet.custom_minimum_size.y = 0.0
	var needed := sheet.get_combined_minimum_size().y * wide / ReportSheet.WIDTH + TOP
	return wide * clampf(tall / needed, SHRINK_MIN, 1.0)


## Pushes the paper out of the printer, 0 to 1.
func _feed(share: float) -> void:
	var is_short := sheet.get_combined_minimum_size().y * _scroll.scale.y <= size.y - 44.0
	var top := TOP if is_short else 0.0
	var from := size.y
	var y := lerpf(from, top, share)
	_scroll.position.y = y if share >= 1.0 else top + snappedf(y - top, FEED_STEP * 0.5)


func _print_out() -> void:
	if not is_inside_tree():
		return
	_arrange()  # Only now does the text know its height.
	if Settings.val("reduce_motion"):
		_land()
		return
	_feed(0.0)
	var clicks := [0]
	_printing = create_tween()
	_printing.tween_method(func(share: float) -> void:
		_feed(share)
		var click := int(share * 24.0)
		if click != clicks[0]:
			clicks[0] = click
			if click % LINES_PER_CLICK == 0:
				Audio.play("ui_type", 0.7), 0.0, 1.0, Settings.time(FEED_SECONDS))
	_printing.tween_callback(_land)


## The paper is out: stamp it, add up the points, open the finds.
func _land() -> void:
	if _has_landed:
		return
	_has_landed = true
	_feed(1.0)
	_printer.queue_redraw()
	sheet.stamp.visible = true
	sheet.stamp.land()
	_throw_chads()
	var from := sheet.track.points
	var to := int(_data.get("result", {}).get("xp", from))
	_printing = create_tween()
	_printing.tween_interval(Settings.time(0.45))
	_printing.tween_callback(_feed_on.bind(Settings.time(0.4)))
	_printing.tween_method(_count.bind(RankTrack.rank_at(from)), from, to, Settings.time(COUNT_SECONDS)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_printing.tween_interval(Settings.time(0.35))
	_printing.tween_callback(_open_finds)


## With large letters the sheet is longer than the window. Then it is fed on until the service record is out.
func _feed_on(seconds: float) -> void:
	var bar := _scroll.get_v_scroll_bar()
	var rest := int(bar.max_value - bar.page)
	if rest <= 0:
		return
	if seconds <= 0.0 or Settings.val("reduce_motion"):
		_scroll.scroll_vertical = rest
		return
	Audio.play("ui_type", 0.7)
	create_tween().tween_property(_scroll, "scroll_vertical", rest, seconds).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)


func _count(points: int, rank_before: int) -> void:
	if RankTrack.rank_at(points) > RankTrack.rank_at(sheet.track.points) and RankTrack.rank_at(points) > rank_before:
		Audio.play("charge")
	sheet.track.set_points(points)


## Any press while the paper is moving finishes it at once.
func skip() -> void:
	if _is_done or finds.is_open():
		return
	if _printing != null:
		_printing.kill()
	_land()
	_printing.kill()
	_feed_on(0.0)
	sheet.track.set_points(int(_data.get("result", {}).get("xp", sheet.track.points)))
	_open_finds()


# --- What comes after -------------------------------------------------------------------------------

func _build_side() -> void:
	_side = UI.column(12)
	_side.alignment = BoxContainer.ALIGNMENT_END
	_side.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_side)
	var quote := PanelContainer.new()
	quote.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.tone(UI.PAPER), 0.0, Vector2(18, 10)))
	quote.mouse_filter = Control.MOUSE_FILTER_IGNORE
	quote.add_child(UI.rich("[i]%s[/i]" % _last_words(), 25, UI.INK, 380))
	_side.add_child(quote)
	again_button = UI.button("Run again as %s" % Content.character(run.character).name, _run_again, "primary", "ui/app_run")
	again_button.custom_minimum_size.y = 76
	again_button.add_theme_font_size_override("font_size", UI.fs(28))
	again_button.add_theme_constant_override("icon_max_width", 40)
	_side.add_child(again_button)
	var row := UI.row(12)
	for entry: Array in [["Choose a machine", _choose, "ui/cpu"], ["Desktop", func() -> void: Game.goto("desktop"), "ui/arrow_left"]]:
		var button := UI.button(entry[0], entry[1], "normal", entry[2])
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.custom_minimum_size.y = 58
		row.add_child(button)
	_side.add_child(row)
	_hint = UI.label("Press anything to hurry it up", 21, UI.PAPER, "italic")
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_side.add_child(_hint)
	finds = ReportFinds.make(_data)
	finds.finished.connect(_finish)
	add_child(finds)
	_show_choices(false)


func _last_words() -> String:
	var story: Dictionary = Content.story.get("characters", {}).get(run.character, {})
	if won():
		return str(story.get("win_line", ""))
	var lines: Array = story.get("lose_lines", [])
	return str(lines[absi(run.seed_value + run.history.size()) % lines.size()]) if not lines.is_empty() else ""


func _show_choices(on: bool) -> void:
	for child: Control in _side.get_children():
		child.visible = on
	_hint.visible = not on


func _open_finds() -> void:
	if finds.at < 0:
		_hint.hide()
		finds.start()


func _finish() -> void:
	_is_done = true
	_show_choices(true)
	grab_first_focus.call_deferred()


func _run_again() -> void:
	if not Profile.is_unlocked(run.character):
		_choose()
		return
	var first := str(run.history[0].region) if not run.history.is_empty() else ""
	Game.new_run(run.character, {"level": mini(run.level, Profile.max_level(run.character)), "endless": run.endless and SelectOrder.endless_open(),
		"region": first if first in RunFlow.ACT1_REGIONS else str(RunFlow.ACT1_REGIONS[0])})


## A machine that has just been found is the one picked out.
func _choose() -> void:
	var fresh: Array = _data.get("result", {}).get("characters", [])
	Game.goto("select", {"character": fresh[0] if not fresh.is_empty() else run.character})


# --- Input ------------------------------------------------------------------------------------------

## While the paper is moving any press hurries it up, wherever it lands. The interface would keep clicks to itself, so this comes first.
func _input(event: InputEvent) -> void:
	if run == null or _is_done or finds.is_open() or not event.is_pressed() or event.is_echo():
		return
	if event is InputEventKey or event is InputEventMouseButton or event is InputEventJoypadButton:
		get_viewport().set_input_as_handled()
		skip()


func _unhandled_input(event: InputEvent) -> void:
	if run == null or not event.is_action_pressed("ui_cancel"):
		return
	get_viewport().set_input_as_handled()
	if finds.is_open():
		finds.skip_all()
	else:
		Game.goto.call_deferred("desktop")


func _process(delta: float) -> void:
	var stick := Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y) + Input.get_axis("ui_page_up", "ui_page_down")
	if absf(stick) > 0.25 and _scroll != null:
		_scroll.scroll_vertical += int(stick * 900.0 * delta)
