class_name DeskPokes
extends Control
## Things on the 3D desk that react to a click. Sits under everything else on the desktop. Each has an invisible frame
## over it, so the mouse, the arrow keys and the controller all find it.

const FRAME := Vector2(112, 100)
## name: [point in the scene, title, line]. The console comes first and is the largest, so the others lie on top of it.
const SPOTS := {
	"tube": [Vector3(1.5, 1.0, -0.6), "Main console", "It is not asking you. It is asking whoever is sitting here."],
	"lamp": [Vector3(3.2, 2.2, 0.0), "Desk lamp", "Somebody left it on. You decide that it was for you."],
	"mug": [Vector3(DeskProps.MUG_AT.x, 0.25, DeskProps.MUG_AT.z), "Tea", "It is hot. It is always hot. Nobody has made it for some time."],
	"picture": [Vector3(0.02, 0.8, -1.7), "A picture, in crayon", "\"I do not know what you look like, so I made you tall.\""],
	"key": [Vector3(1.05, 0.2, 0.95), "The Y key", "The letter has worn off. You know which one it is."],
	"timer": [Vector3(2.62, 0.2, 0.25), "Egg timer", "Set to fourteen minutes. It goes off just before the box comes up."],
}

var desk: DesktopScreen
var _frames := {}  ## Spot: Button.


static func make(screen: DesktopScreen) -> DeskPokes:
	var out := DeskPokes.new()
	out.desk = screen
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for id: String in SPOTS:
		out._add_frame(id)
	return out


func _add_frame(id: String) -> void:
	var frame := Button.new()
	for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
		frame.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	frame.add_theme_stylebox_override("focus", BevelBox.make(BevelBox.Look.FOCUS, UI.PAPER))
	frame.size = FRAME * (2.4 if id == "tube" else 1.0)
	frame.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	frame.pressed.connect(_poke.bind(id))
	Tips.attach(frame, Tips.simple(SPOTS[id][1], ""))
	add_child(frame)
	_frames[id] = frame


## The camera moves a little with the pointer, and the frames go along. What lies behind a window is out of reach for keys as well.
func _process(_delta: float) -> void:
	for id: String in _frames:
		var frame: Button = _frames[id]
		var at := desk.scene.on_screen(SPOTS[id][0])
		frame.position = at - frame.size * 0.5
		var mode := Control.FOCUS_NONE if desk.hides(at) else Control.FOCUS_ALL
		if frame.focus_mode != mode:
			frame.focus_mode = mode


func _poke(id: String) -> void:
	match id:
		"lamp":
			desk.scene.toggle_lamp()
			Audio.play("ui_click", 0.7)
			if desk.scene.lamp_on:
				return
		"key":
			Audio.play("ui_type", 0.7)
			desk.scene.screen.reply = "Y"
			get_tree().create_timer(1.4).timeout.connect(_take_back)
			return
		"timer": Audio.play("boot_beep", 1.5)
		_: Audio.play("ui_click")
	Game.main.toast(SPOTS[id][1], SPOTS[id][2])


## The console wants a person, and it can tell.
func _take_back() -> void:
	if not is_inside_tree() or not is_instance_valid(desk.scene):
		return
	desk.scene.screen.reply = ""
	Audio.play("ui_error", 0.8)
	Game.main.toast("Not accepted", "Y needs a person. The rules are very clear about that.")
