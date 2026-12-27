extends Node
## Root of the game. Owns the layers: 3D world, screens, run bar, overlays (tips, toasts, dialogs), post effects.

const WIPE := 0.16
const SAVE_WARNING_PAUSE := 60000  ## Milliseconds between two warnings that saving failed.
const TOAST_WIDTH := 436.0
const TOAST_EDGE := 24.0  ## Between a note in the corner and the edge of the screen.

var world: Node3D          ## 3D stage lives here. Screens that need it add to it.
var screens: CanvasLayer
var bar: CanvasLayer
var overlay: CanvasLayer
var post: ColorRect
var tips: Tips
var current: Screen
var run_bar: Control
var _wipe: ColorRect
var _toasts: VBoxContainer
var _warned_at := -1


func _ready() -> void:
	Game.main = self
	world = Node3D.new()
	add_child(world)
	screens = _layer(1)
	bar = _layer(5)
	overlay = _layer(10)
	_wipe = ColorRect.new()
	_wipe.color = UI.INK
	_wipe.set_anchors_preset(Control.PRESET_FULL_RECT)
	_wipe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_wipe.modulate.a = 0.0
	_layer(8).add_child(_wipe)
	_build_toasts()
	tips = Tips.new()
	overlay.add_child(tips)
	_build_post()
	if ResourceLoader.exists("res://src/ui/kit/run_bar.gd"):
		run_bar = (load("res://src/ui/kit/run_bar.gd") as GDScript).new()
		run_bar.theme = UI.theme()
		bar.add_child(run_bar)
	Settings.changed.connect(func(key: String) -> void:
		_apply_post()
		if key in ["text_scale", "high_contrast"]:
			UI.restyle(get_tree().root))
	_apply_post()
	SaveManager.write_failed.connect(_warn_about_saving)
	if not OS.has_environment("LKG_SHOT"):
		Game.goto("desktop" if Settings.val("skip_boot") else "boot")


func _layer(index: int) -> CanvasLayer:
	var layer := CanvasLayer.new()
	layer.layer = index
	add_child(layer)
	return layer


func show_screen(name: String, data: Dictionary) -> void:
	tips.clear()
	_drop_windows()
	if current != null:
		current.leave()
		current.queue_free()
		current = null
	get_viewport().gui_release_focus()  # The top bar outlives the screen and would keep it.
	_flash_wipe()
	var path: String = Game.SCREENS[name]
	current = (load(path) as GDScript).new()
	current.theme = UI.theme()
	current.set_anchors_preset(Control.PRESET_FULL_RECT)
	screens.add_child(current)
	if run_bar != null:
		run_bar.visible = Game.run != null and current.shows_run_bar()
	_place_toasts(current.notes_across())
	current.enter(data)
	current.grab_first_focus.call_deferred()


## Windows belong to the screen they were opened on.
func _drop_windows() -> void:
	for shade in overlay.get_children():
		if shade.has_meta("modal"):
			shade.remove_meta("modal")
			shade.queue_free()
	OsWindow.fence_focus()


## The first key press selects something when nothing is selected yet, or not any more.
func _unhandled_input(event: InputEvent) -> void:
	if current == null or get_viewport().gui_get_focus_owner() != null:
		return
	if Controls.direction(event) == Vector2i.ZERO and not event.is_action_pressed("ui_accept") and not event.is_action_pressed("ui_focus_next"):
		return
	if not OsWindow.refocus():
		current.grab_first_focus()
	get_viewport().set_input_as_handled()


func _flash_wipe() -> void:
	if Settings.val("reduce_motion"):
		return
	_wipe.modulate.a = 1.0
	create_tween().tween_property(_wipe, "modulate:a", 0.0, WIPE)


# --- Toasts -----------------------------------------------------------------------------------------

## Said once a minute at most. The game itself goes on.
func _warn_about_saving() -> void:
	var now := Time.get_ticks_msec()
	if _warned_at >= 0 and now - _warned_at < SAVE_WARNING_PAUSE:
		return
	_warned_at = now
	toast("Saving failed", "The disk may be full or read-only. Your last good save is untouched.", "ui/info")


func _build_toasts() -> void:
	_toasts = VBoxContainer.new()
	_toasts.offset_top = 96
	_place_toasts(1.0)
	_toasts.theme = UI.theme()
	_toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.add_child(_toasts)


func _place_toasts(across: float) -> void:
	var left_of_it := TOAST_WIDTH + TOAST_EDGE if across >= 1.0 else TOAST_WIDTH * 0.5
	_toasts.anchor_left = across
	_toasts.anchor_right = across
	_toasts.offset_left = -left_of_it
	_toasts.offset_right = TOAST_WIDTH - left_of_it


## A small notice from the operating system, bottom of the queue leaves first.
func toast(title: String, body := "", icon := "ui/info") -> void:
	var panel := UI.panel("window")
	var row := UI.row(12)
	row.add_child(UI.icon_rect(icon, 40))
	var col := UI.column(2)
	col.add_child(UI.label(title, 22, UI.INK, "bold"))
	if body != "":
		var text := UI.label(body, 19)
		text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text.custom_minimum_size.x = 320
		col.add_child(text)
	row.add_child(col)
	panel.add_child(row)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toasts.add_child(panel)
	var tween := create_tween()
	tween.tween_interval(3.6)
	tween.tween_property(panel, "modulate:a", 0.0, 0.25)
	tween.tween_callback(panel.queue_free)


# --- Post effects -----------------------------------------------------------------------------------

func _build_post() -> void:
	post = ColorRect.new()
	post.set_anchors_preset(Control.PRESET_FULL_RECT)
	post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material := ShaderMaterial.new()
	material.shader = load("res://src/shaders/post.gdshader")
	post.material = material
	_layer(100).add_child(post)


func _apply_post() -> void:
	var amount := float(Settings.val("crt_effects"))
	post.visible = amount > 0.01
	(post.material as ShaderMaterial).set_shader_parameter("amount", amount)


## Misprint burst used for corruption and system failures. Honours the flashing setting.
func glitch(strength := 1.0, seconds := 0.35) -> void:
	if Settings.val("reduce_flashing") or not post.visible:
		return
	var material: ShaderMaterial = post.material
	material.set_shader_parameter("misprint", strength)
	var tween := create_tween()
	tween.tween_method(func(v: float) -> void: material.set_shader_parameter("misprint", v), strength, 0.0, seconds)
