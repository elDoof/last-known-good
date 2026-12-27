class_name MetaCase
extends TestCase
## Helpers for tests of the boot screen, the desktop and its programs, with an empty or a rich profile.

const WINDOW := Vector2i(1920, 1080)
const SPEED := 12.0
const PROGRAMS := ["daily", "collection", "files", "mail", "stats", "certificates", "settings", "help", "credits", "recycle", "readme"]
const LEFTOVERS := ["{", "}", "%s", "%d", "<null>", "<Object", "[b]"]
const PATIENCE := 900  ## Frames to wait for something before giving up.


## The real main scene with the desktop in front, an empty or a rich profile and default settings.
func _desktop(is_rich: bool) -> DesktopScreen:
	Content.ensure()
	if Game.main == null:
		OS.set_environment("LKG_SHOT", "1")  # Keeps Main from opening the boot screen.
		_tree().current_scene.add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	_tree().root.size = WINDOW
	Engine.time_scale = SPEED
	for shade: Node in _modals():
		shade.remove_meta("modal")
		shade.queue_free()
	Settings.reset(Settings.DEFAULTS.keys())
	SaveManager.remove(DesktopScreen.LAYOUT_PATH)
	Game.run = null
	if is_rich:
		MetaProfile.fill_rich()
	else:
		MetaProfile.clear()
	Game.goto("desktop")
	await _frames(3)
	return Game.main.current as DesktopScreen


func _modals() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree


func _frames(n: int) -> void:
	for i in n:
		await _tree().process_frame


func _until(check: Callable) -> bool:
	for i in PATIENCE:
		if check.call():
			return true
		await _tree().process_frame
	return check.call()


func _press(root: Node, text: String) -> void:
	for button: Button in root.find_children("*", "Button", true, false):
		if button.is_visible_in_tree() and not button.is_queued_for_deletion() and button.text == text:
			button.pressed.emit()
			await _frames(3)
			return
	ok(false, "there is no button '%s'" % text)


func _words(root: Node) -> String:
	var out := ""
	for node: Node in root.find_children("*", "Control", true, false):
		if node is Label or node is Button:
			out += str(node.get("text")) + "\n"
		elif node is RichTextLabel:
			out += node.get_parsed_text() + "\n"
	return out


## Without the marks for bold text, which are meant to be there until a label has read them.
func _plain(text: String) -> String:
	return text.replace("[b]", "").replace("[/b]", "")


func _has_no_leftovers(text: String, what: String) -> void:
	for piece: String in LEFTOVERS:
		ok(not piece in text, "%s shows '%s'" % [what, piece])


func _type(code: Key) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = is_down
		_tree().root.push_input(event)
	await _frames(3)


func _escape() -> void:
	await _type(KEY_ESCAPE)


## What the control panel would write, loaded from the file by a second copy.
func _reloaded() -> Node:
	var copy: Node = (load("res://src/core/settings.gd") as GDScript).new()
	_tree().root.add_child(copy)
	copy.queue_free()
	return copy
