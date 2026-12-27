class_name OsWindow
extends PanelContainer
## A draggable LKG/OS window. Add your content to `body`.

signal closed

var body: VBoxContainer
var title_label: Label
var _close: Button  ## In the title bar, unless the window has to be answered.
var _bar: PanelContainer
var _drag_from := Vector2.INF


static func make(title: String, size_hint := Vector2(800, 0), icon := "", closable := true) -> OsWindow:
	var win := OsWindow.new()
	win.custom_minimum_size = size_hint
	win._build(title, icon, closable)
	return win


func _build(title: String, icon: String, closable: bool) -> void:
	theme = UI.theme()
	var frame := BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 4.0, Vector2(8, 8), 12.0)
	add_theme_stylebox_override("panel", frame)
	var stack := UI.column(8)
	add_child(stack)
	_bar = PanelContainer.new()
	_bar.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.GRAPHITE, 0.0, Vector2(12, 5)))
	_bar.gui_input.connect(_on_bar_input)
	stack.add_child(_bar)
	var row := UI.row(10)
	_bar.add_child(row)
	if icon != "":
		row.add_child(UI.icon_rect(icon, 28))
	title_label = UI.label(title, 22, UI.PUTTY_LIGHT, "mono")
	row.add_child(title_label)
	row.add_child(_stripes())
	if closable:
		_close = Apps.box_button("ui/win_close", close_window)
		row.add_child(_close)
	body = UI.column(12)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var pad := UI.margin(body, 12, 8)
	pad.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(pad)


## Grip lines that fill the rest of the title bar.
func _stripes() -> Control:
	var grip := Control.new()
	grip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grip.custom_minimum_size.y = 22
	grip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	grip.draw.connect(func() -> void:
		for i in 4:
			var y := 4.0 + i * 5.0
			grip.draw_line(Vector2(8, y), Vector2(grip.size.x - 8, y), Color(UI.PUTTY, 0.28), 2.0))
	return grip


func _on_bar_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_drag_from = get_global_mouse_position() - global_position if event.pressed else Vector2.INF
		if event.pressed:
			move_to_front()
	elif event is InputEventMouseMotion and _drag_from != Vector2.INF and not (get_parent() is Container):
		var limit := get_viewport_rect().size - Vector2(120, 60)
		global_position = (get_global_mouse_position() - _drag_from).clamp(Vector2(120 - size.x, 0), limit)


func close_window() -> void:
	Audio.play("ui_close")
	closed.emit()
	queue_free()


## Shows the window centred over everything with a dimmed backdrop. Escape or the close box dismisses it.
func open_modal(dismissable := true) -> OsWindow:
	var shade := ColorRect.new()
	shade.color = Color(0.06, 0.055, 0.045, 0.62)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.add_child(centre)
	centre.add_child(self)
	Game.main.overlay.add_child(shade)
	Game.main.overlay.move_child(Game.main.tips, -1)
	shade.set_meta("modal", self)
	# Kept as an id: what had the focus may be gone by the time the window closes.
	var before := shade.get_viewport().gui_get_focus_owner()
	var before_id := before.get_instance_id() if before != null else 0
	var was_hidden := before != null and not before.has_focus(true)
	fence_focus()
	closed.connect(func() -> void:
		shade.remove_meta("modal")
		shade.queue_free()
		fence_focus()
		var back := instance_from_id(before_id) as Control if is_instance_id_valid(before_id) else null
		if back != null and back.is_inside_tree():
			back.grab_focus(was_hidden or Controls.last_was_mouse))
	if dismissable:
		var catcher := EscapeCatcher.new()
		catcher.window = self
		add_child(catcher)
	Audio.play("ui_open")
	UI.snap_in.call_deferred(self)
	_focus_first.call_deferred()
	return self


## True while a window is waiting in front of the screen. Nothing behind it should react to keys then.
static func any_open() -> bool:
	return not _modals().is_empty()


## True while a window waits in front of `control`, which should not react to keys then. A window does not cover
## what it contains.
static func covers(control: Control) -> bool:
	var open := _modals()
	return not open.is_empty() and not (open.back() as Node).is_ancestor_of(control)


static func _modals() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


## Gives the focus back to the topmost window. False when there is none.
static func refocus() -> bool:
	var open := _modals()
	if not open.is_empty():
		((open.back() as Node).get_meta("modal") as OsWindow)._focus_first()
	return not open.is_empty()


## Arrow keys and the controller stay inside the topmost modal.
static func fence_focus() -> void:
	var modals := _modals()
	for i in modals.size():
		(modals[i] as Control).focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED if i == modals.size() - 1 else Control.FOCUS_BEHAVIOR_DISABLED
	for behind in [Game.main.current, Game.main.run_bar]:
		if is_instance_valid(behind):
			behind.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_INHERITED if modals.is_empty() else Control.FOCUS_BEHAVIOR_DISABLED


func _focus_first() -> void:
	var target := body.find_next_valid_focus()
	if target == null or not body.is_ancestor_of(target):  # Nothing to do in here but to leave.
		target = _close
	if target != null:
		target.focus_mode = Control.FOCUS_ALL
		target.grab_focus()


class EscapeCatcher extends Node:
	var window: OsWindow

	func _input(event: InputEvent) -> void:
		if event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			window.close_window()


## A question with buttons. `options` is [["Label", Callable, "primary"], ...].
static func ask(title: String, text: String, options: Array, icon := "ui/info") -> OsWindow:
	var win := OsWindow.make(title, Vector2(620, 0))
	var row := UI.row(18)
	row.add_child(UI.icon_rect(icon, 56))
	var message := UI.rich(text, 24, UI.INK, 480)
	message.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(message)
	win.body.add_child(row)
	var buttons := UI.row(12)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	for option: Array in options:
		var action: Callable = option[1]
		buttons.add_child(UI.button(option[0], func() -> void:
			win.close_window()
			if action.is_valid():
				action.call(), option[2] if option.size() > 2 else "normal"))
	win.body.add_child(buttons)
	return win.open_modal()
