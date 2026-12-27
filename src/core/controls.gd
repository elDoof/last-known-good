class_name Controls
extends RefCounted
## Game actions with their default keys and controller buttons, and rebinding.
## Saved overrides look like {"end_turn": {"key": 69, "pad": 3}} under Settings "bindings".

## action: [label, key, controller button]. -1 means none.
const ACTIONS := {
	"end_turn": ["End turn", KEY_E, JOY_BUTTON_Y],
	"overclock": ["Overclock", KEY_Q, JOY_BUTTON_X],
	"save_card": ["Save selected card", KEY_S, JOY_BUTTON_LEFT_STICK],
	"view_draw": ["Draw pile", KEY_A, JOY_BUTTON_LEFT_SHOULDER],
	"view_discard": ["Discard pile", KEY_D, JOY_BUTTON_RIGHT_SHOULDER],
	"view_deck": ["Your deck", KEY_F, -1],
	"view_map": ["Network map", KEY_M, JOY_BUTTON_BACK],
	"top_bar": ["Disks and hardware", KEY_T, JOY_BUTTON_RIGHT_STICK],
	"pause": ["Menu", KEY_ESCAPE, JOY_BUTTON_START],
}
const DIRECTIONS := {"ui_left": Vector2i.LEFT, "ui_right": Vector2i.RIGHT, "ui_up": Vector2i.UP, "ui_down": Vector2i.DOWN}
const MOVE := {"ui_left": JOY_BUTTON_DPAD_LEFT, "ui_right": JOY_BUTTON_DPAD_RIGHT, "ui_up": JOY_BUTTON_DPAD_UP,
	"ui_down": JOY_BUTTON_DPAD_DOWN, "ui_accept": JOY_BUTTON_A, "ui_cancel": JOY_BUTTON_B}


static func install() -> void:
	for action: String in ACTIONS:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		InputMap.action_erase_events(action)
		_add_key(action, binding(action, "key"))
		_add_pad(action, binding(action, "pad"))
	for action: String in MOVE:
		var has_pad := InputMap.action_get_events(action).any(func(e: InputEvent) -> bool: return e is InputEventJoypadButton)
		if not has_pad:
			_add_pad(action, MOVE[action])
	for i in 10:
		var name := "card_%d" % (i + 1)
		if not InputMap.has_action(name):
			InputMap.add_action(name)
			_add_key(name, KEY_0 + (i + 1) % 10)


static func binding(action: String, kind: String) -> int:
	var fallback: int = ACTIONS[action][1 if kind == "key" else 2]
	var code: Variant = _changes(Settings.val("bindings"), action).get(kind, fallback)
	return int(code) if code is int or code is float else fallback


## What the player has changed about one action. An edited settings file may hold anything there.
static func _changes(saved: Dictionary, action: String) -> Dictionary:
	var entry: Variant = saved.get(action)
	return entry if entry is Dictionary else {}


## Whether a controller sent this. A stick that merely rests a little off its centre does not count.
static func is_pad(event: InputEvent) -> bool:
	return event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.5)


## Which way an arrow key, the D-pad or a stick points, ZERO for every other event. A stick counts once per push.
static func direction(event: InputEvent) -> Vector2i:
	for action: String in DIRECTIONS:
		if event.is_action_pressed(action, true) and (not event is InputEventJoypadMotion or Input.is_action_just_pressed_by_event(action, event)):
			return DIRECTIONS[action]
	return Vector2i.ZERO


## Assigns a button. If another action already uses it, the two swap.
static func rebind(action: String, kind: String, code: int) -> void:
	var saved: Dictionary = (Settings.val("bindings") as Dictionary).duplicate(true)
	var old := binding(action, kind)
	for other: String in ACTIONS:
		if other != action and binding(other, kind) == code:
			saved[other] = _changes(saved, other).merged({kind: old}, true)
	saved[action] = _changes(saved, action).merged({kind: code}, true)
	Settings.put("bindings", saved)
	install()


static func _add_key(action: String, code: int) -> void:
	if code < 0:
		return
	var event := InputEventKey.new()
	event.physical_keycode = code as Key
	InputMap.action_add_event(action, event)


static func _add_pad(action: String, button: int) -> void:
	if button < 0:
		return
	var event := InputEventJoypadButton.new()
	event.button_index = button as JoyButton
	event.device = -1
	InputMap.action_add_event(action, event)


## True once a controller was used last. Settings keeps this up to date.
static var last_was_pad := false
## True once the mouse was clicked last. Then nobody has to be shown what the arrow keys would select.
static var last_was_mouse := false
## True while the player steers with keys or a controller. Moving the mouse ends it.
static var uses_keys := false

const PAD_NAMES := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "Select",
	JOY_BUTTON_START: "Start", JOY_BUTTON_LEFT_STICK: "L3", JOY_BUTTON_RIGHT_STICK: "R3", JOY_BUTTON_LEFT_SHOULDER: "LB",
	JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_DPAD_UP: "Up", JOY_BUTTON_DPAD_DOWN: "Down", JOY_BUTTON_DPAD_LEFT: "Left",
	JOY_BUTTON_DPAD_RIGHT: "Right"}


## Whether prompts should name controller buttons ("pad_glyphs": auto, keyboard, controller).
static func shows_pad() -> bool:
	var mode := str(Settings.val("pad_glyphs"))
	return last_was_pad if mode == "auto" else mode == "controller"


## What to press for an action, on the device in use.
static func key_name(action: String) -> String:
	if shows_pad() and binding(action, "pad") >= 0:
		return pad_name(binding(action, "pad"))
	var code := binding(action, "key")
	return key_label(code) if code >= 0 else "-"


## What is printed on a key. Bindings are positions, so the letter depends on the keyboard layout in use.
static func key_label(code: int) -> String:
	if DisplayServer.get_name() == "headless":
		return OS.get_keycode_string(code)
	return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(code as Key))


static func pad_name(button: int) -> String:
	return PAD_NAMES.get(button, "-" if button < 0 else "Button %d" % button)


static func pad_connected() -> bool:
	return not Input.get_connected_joypads().is_empty()
