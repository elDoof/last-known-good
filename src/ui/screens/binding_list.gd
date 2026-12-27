class_name BindingList
extends VBoxContainer
## Key and controller assignments. Choosing one waits for the next press; a button already in use swaps places.

const PAD_ICONS := {JOY_BUTTON_A: "pad_a", JOY_BUTTON_B: "pad_b", JOY_BUTTON_X: "pad_x", JOY_BUTTON_Y: "pad_y", JOY_BUTTON_BACK: "pad_select",
	JOY_BUTTON_START: "pad_start", JOY_BUTTON_LEFT_STICK: "pad_stick", JOY_BUTTON_RIGHT_STICK: "pad_stick", JOY_BUTTON_LEFT_SHOULDER: "pad_lb",
	JOY_BUTTON_RIGHT_SHOULDER: "pad_rb"}
## The buttons that move around menus cannot be given away.
const RESERVED := [JOY_BUTTON_A, JOY_BUTTON_B, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT]
## Neither can the keys that do: they would do two things at once.
const RESERVED_KEYS := [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_TAB, KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN,
	KEY_0, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9]

var _buttons := {}  ## "action/kind": Button
var _listener: Listener


static func make() -> BindingList:
	var out := BindingList.new()
	out._build()
	return out


func _build() -> void:
	add_theme_constant_override("separation", 6)
	var head := UI.row(12)
	var title := UI.label("Action", 20, UI.INK_SOFT, "bold")
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	for text: String in ["Keyboard", "Controller"]:
		var label := UI.label(text, 20, UI.INK_SOFT, "bold")
		label.custom_minimum_size.x = 234
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		head.add_child(label)
	add_child(head)
	for action: String in Controls.ACTIONS:
		var row := UI.row(12)
		var label := UI.label(Controls.ACTIONS[action][0], 24, UI.INK, "bold")
		label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(label)
		for kind: String in ["key", "pad"]:
			var button := UI.button("", _listen.bind(action, kind))
			button.custom_minimum_size = Vector2(234, 50)
			_buttons[action + "/" + kind] = button
			row.add_child(button)
		add_child(row)
	add_child(UI.rich("Cards are also on [b]1[/b] to [b]0[/b]: once to pick up, again to play. Arrow keys or the D-pad choose a target. [b]A[/b] and [b]B[/b] always mean yes and back.", 20, UI.INK_SOFT))
	refresh()


func refresh() -> void:
	for id: String in _buttons:
		var parts := id.split("/")
		var button: Button = _buttons[id]
		var code := Controls.binding(parts[0], parts[1])
		button.icon = null
		if parts[1] == "key":
			button.text = Controls.key_label(code) if code >= 0 else "Not set"
		else:
			button.text = Controls.pad_name(code) if code >= 0 else "Not set"
			if PAD_ICONS.has(code):
				button.icon = UI.icon("ui/" + PAD_ICONS[code])
				button.add_theme_constant_override("icon_max_width", 30)


func _listen(action: String, kind: String) -> void:
	if is_instance_valid(_listener):
		return
	(_buttons[action + "/" + kind] as Button).text = "Press a key" if kind == "key" else "Press a button"
	_listener = Listener.new()
	_listener.kind = kind
	_listener.done.connect(_on_heard.bind(action, kind))
	# Last in the overlay, so it hears the press before any window does.
	Game.main.overlay.add_child(_listener)
	tree_exiting.connect(_listener.queue_free)


func _on_heard(code: int, action: String, kind: String) -> void:
	if code >= 0 and not (code in (RESERVED if kind == "pad" else RESERVED_KEYS)):
		Controls.rebind(action, kind, code)
		Audio.play("ui_type")
	else:
		Audio.play("ui_error")
		if code >= 0:
			Game.main.toast("%s is taken" % (Controls.pad_name(code) if kind == "pad" else Controls.key_label(code)), "It moves around menus or picks cards, and cannot do two things at once.")
	refresh()


class Listener extends Node:
	signal done(code: int)

	var kind := "key"

	func _input(event: InputEvent) -> void:
		var code := -2
		if event is InputEventKey and event.pressed and not event.echo:
			code = event.physical_keycode if kind == "key" else -1
			if kind == "key" and event.physical_keycode == KEY_ESCAPE:
				code = -1
		elif event is InputEventJoypadButton and event.pressed:
			code = event.button_index if kind == "pad" else -1
		elif event is InputEventMouseButton and event.pressed:
			code = -1
		if code == -2:
			return
		get_viewport().set_input_as_handled()
		done.emit(code)
		queue_free()
