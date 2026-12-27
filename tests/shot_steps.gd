class_name ShotSteps
extends Node
## Plays a short script of real mouse, key and controller events against the running game, for tools/shot.sh meta do="...".
## Steps are separated by ";": open mail; press Reset this page; key DOWN 3; pad A; click 400 300; drag 80 90 700 400;
## wheel 900 500 4; type fire; set text_scale 1.25; call windows close_top; print saver.visible; focus; reach; wait 0.5; snap name.
## Positions are in interface units (1920 wide at the base size). Dragging needs boxed=1, see shot.gd.

const HOLD := 0.05

var snap: Callable  ## Takes a picture: func(tag).


func play(script: String) -> void:
	for line in script.split(";", false):
		var words := Array(line.strip_edges().split(" ", false))
		if not words.is_empty():
			await _step(words[0], words.slice(1))
			await _wait(0.12)


func _step(verb: String, args: Array) -> void:
	match verb:
		"open": Apps.launch(args[0])
		"goto": Game.goto(args[0])
		"set": Settings.put(args[0], JSON.parse_string(args[1]))
		"wait": await _wait(float(args[0]))
		"snap": await snap.call(args[0])
		"press": await _press(" ".join(args))
		"click": await click(_point(args))
		"move": _mouse_move(_point(args))
		"drag": await _drag(_point(args), _point(args.slice(2)))
		"wheel": await _wheel(_point(args), int(args[2]))
		"type": await _type(" ".join(args))
		"key": await _repeat(args, func(name: String) -> InputEvent: return _key(OS.find_keycode_from_string(name)))
		"pad": await _repeat(args, func(name: String) -> InputEvent: return _pad(name))
		"call": print("%s -> %s" % [" ".join(args), _target(args[0]).callv(args[1], args.slice(2).map(func(a: String) -> Variant: return str_to_var(a)))])
		"print": print("%s = %s" % [args[0], _value(args[0])])
		"run": await (load(args[0]) as GDScript).call("go", self)  # A script anywhere on disk with `static func go(steps)`.
		"focus": print("focus = ", describe(Game.main.get_viewport().gui_get_focus_owner()))
		"reach": _report_unreachable()
		_: push_error("Unknown step: " + verb)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


static func _point(args: Array) -> Vector2:
	return Vector2(float(args[0]), float(args[1]))


# --- Objects by path, starting at the current screen ("." is the screen itself) ----------------------------

func _target(path: String) -> Object:
	return Game.main.current if path == "." else _value(path)


func _value(path: String) -> Variant:
	var at: Variant = Game.main.current
	for part in path.split("."):
		at = at.get(part)
	return at


## Walks the arrow keys from the control in focus and prints everything in the same window they never get to.
func _report_unreachable() -> void:
	var start := Game.main.get_viewport().gui_get_focus_owner()
	if start == null:
		print("reach: nothing has the focus")
		return
	var found := {start: true}
	var queue: Array[Control] = [start]
	while not queue.is_empty():
		var at: Control = queue.pop_back()
		for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var next := at.find_valid_focus_neighbor(side)
			if next != null and not found.has(next):
				found[next] = true
				queue.append(next)
	var scope: Node = start
	while scope.get_parent() != null and not (scope is OsWindow) and scope != Game.main.current:
		scope = scope.get_parent()
	var missed := scope.find_children("*", "Control", true, false).filter(func(c: Control) -> bool:
		return c.is_visible_in_tree() and c.get_focus_mode_with_override() == Control.FOCUS_ALL and not found.has(c))
	print("reach: %d controls, %d out of reach" % [found.size(), missed.size()])
	for control: Control in missed.slice(0, 8):
		print("  out of reach: ", describe(control).left(140))


static func describe(control: Control) -> String:
	if control == null:
		return "nothing"
	var words := str(control.get("text")) if "text" in control else ""
	for label: Node in control.find_children("*", "Label", true, false):
		words += (" / " if words != "" else "") + (label as Label).text
	return "%s \"%s\" at %s" % [control.get_class(), words, Vector2i(control.get_global_rect().get_center())]


# --- Input --------------------------------------------------------------------------------------------------

func _send(event: InputEvent, is_pressed: bool) -> void:
	var out := event.duplicate() as InputEvent
	out.set("pressed", is_pressed)
	Input.parse_input_event(out)


func _repeat(args: Array, make: Callable) -> void:
	for i in (int(args[1]) if args.size() > 1 else 1):
		var event: InputEvent = make.call(args[0])
		_send(event, true)
		await _wait(HOLD)
		_send(event, false)
		await _wait(HOLD)


static func _key(code: int) -> InputEventKey:
	var event := InputEventKey.new()
	event.keycode = code as Key
	event.physical_keycode = code as Key
	return event


static func _pad(name: String) -> InputEventJoypadButton:
	var event := InputEventJoypadButton.new()
	event.button_index = {"A": JOY_BUTTON_A, "B": JOY_BUTTON_B, "X": JOY_BUTTON_X, "Y": JOY_BUTTON_Y, "UP": JOY_BUTTON_DPAD_UP, "DOWN": JOY_BUTTON_DPAD_DOWN,
		"LEFT": JOY_BUTTON_DPAD_LEFT, "RIGHT": JOY_BUTTON_DPAD_RIGHT, "LB": JOY_BUTTON_LEFT_SHOULDER, "RB": JOY_BUTTON_RIGHT_SHOULDER,
		"START": JOY_BUTTON_START, "BACK": JOY_BUTTON_BACK, "L3": JOY_BUTTON_LEFT_STICK, "R3": JOY_BUTTON_RIGHT_STICK}[name]
	return event


func _type(text: String) -> void:
	for letter in text:
		var event := _key(letter.to_upper().unicode_at(0))
		event.unicode = letter.unicode_at(0)
		_send(event, true)
		_send(event, false)
		await _wait(0.02)


func _mouse(event: InputEventMouse, at: Vector2) -> InputEventMouse:
	event.position = get_tree().root.get_final_transform() * at
	event.global_position = event.position
	return event


func _mouse_move(at: Vector2, held := 0) -> void:
	var event := _mouse(InputEventMouseMotion.new(), at) as InputEventMouseMotion
	event.relative = Vector2(9, 9)
	event.button_mask = held as MouseButtonMask
	Input.parse_input_event(event)


func _button(at: Vector2, index := MOUSE_BUTTON_LEFT) -> InputEventMouseButton:
	var event := _mouse(InputEventMouseButton.new(), at) as InputEventMouseButton
	event.button_index = index
	return event


func click(at: Vector2) -> void:
	_mouse_move(at)
	await _wait(HOLD)
	_send(_button(at), true)
	await _wait(HOLD)
	_send(_button(at), false)
	await _wait(HOLD)


func _drag(from: Vector2, to: Vector2) -> void:
	_mouse_move(from)
	await _wait(HOLD)
	_send(_button(from), true)
	for i in range(1, 9):
		_mouse_move(from.lerp(to, i / 8.0), MOUSE_BUTTON_MASK_LEFT)
		await _wait(0.03)
	_send(_button(to), false)


func _wheel(at: Vector2, steps: int) -> void:
	_mouse_move(at)
	for i in absi(steps):
		var notch := _button(at, MOUSE_BUTTON_WHEEL_DOWN if steps > 0 else MOUSE_BUTTON_WHEEL_UP)
		_send(notch, true)
		_send(notch, false)  # A real wheel lets go too. Without it the engine keeps holding the mouse and swallows the next click.
		await _wait(0.03)


## Clicks the last visible button whose own text, or a label inside it, starts with these words.
func _press(words: String) -> void:
	var found: Button = null
	for node: Node in get_tree().root.find_children("*", "Button", true, false):
		var button := node as Button
		if button.is_visible_in_tree() and _says(button, words):
			found = button
	if found == null:
		push_error("No button says \"%s\"" % words)
		return
	await click(found.get_global_rect().get_center())


static func _says(button: Button, words: String) -> bool:
	return button.text.begins_with(words) or button.find_children("*", "Label", true, false).any(func(l: Node) -> bool: return (l as Label).text.begins_with(words))
