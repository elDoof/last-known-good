extends Node
## Player preferences (autoload "Settings"). Read with val(), change with put().

signal changed(key: String)

const PATH := "user://settings.json"
const DEFAULTS := {
	# Video
	"window_mode": "fullscreen", "vsync": true, "fps_cap": 0, "quality": "high", "render_scale": 0.0, "shadows": true,
	"fog": true, "depth_of_field": true, "ui_scale": 1.0,
	# Audio
	"vol_master": 0.8, "vol_music": 0.7, "vol_sfx": 0.85, "vol_ui": 0.7, "mute_unfocused": true,
	# Gameplay
	"game_speed": 1.0, "confirm_end_turn": true, "skip_boot": false, "show_tutorial": true, "fast_travel": false,
	"screen_tips": true, "check_updates": true,
	# Accessibility
	"screen_shake": 1.0, "reduce_flashing": false, "reduce_motion": false, "crt_effects": 1.0, "text_scale": 1.0,
	"high_contrast": false, "hold_to_drag": true, "card_text_large": false,
	# Controls
	"bindings": {}, "pad_glyphs": "auto",
}
const QUALITY := {
	"low": {"shadows": false, "fog": false, "depth_of_field": false, "render_scale": 0.0},
	"medium": {"shadows": true, "fog": false, "depth_of_field": false, "render_scale": 0.0},
	"high": {"shadows": true, "fog": true, "depth_of_field": true, "render_scale": 0.0},
}
const VIDEO_KEYS := ["window_mode", "vsync", "fps_cap", "ui_scale"]

var _values := {}


func _ready() -> void:
	_values = _fresh()
	var saved := SaveManager.read_json(PATH)
	for key: String in DEFAULTS:
		if saved.has(key) and typeof(saved[key]) == typeof(DEFAULTS[key]) or (saved.get(key) is int and DEFAULTS[key] is float):
			_values[key] = saved[key]
	if not QUALITY.has(_values.quality):  # An edited or newer file. Everything else falls back by itself.
		_values.quality = DEFAULTS.quality
	Controls.install()
	apply_video()
	add_child(AutoResolution.new())
	get_tree().root.window_input.connect(note_device)


## What applies as long as nobody has changed anything. The picture starts at a level that suits the graphics chip.
func _fresh() -> Dictionary:
	var out := DEFAULTS.duplicate(true)
	out.quality = quality_for(RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_vendor(), RenderingServer.get_video_adapter_type())
	out.merge(QUALITY[out.quality], true)
	return out


## Chips that share the memory of the computer are slower, except Apple's. The name is empty without a display.
static func quality_for(chip: String, vendor: String, type: RenderingDevice.DeviceType) -> String:
	if chip == "" or vendor == "Apple" or type == RenderingDevice.DEVICE_TYPE_DISCRETE_GPU:
		return "high"
	return "low" if type == RenderingDevice.DEVICE_TYPE_CPU or "HD Graphics" in chip else "medium"


## Prompts follow the device that was used last. The window reports every event, also those that a screen keeps to itself.
func note_device(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		Controls.uses_keys = false
		return
	var is_pad := Controls.is_pad(event)
	if not is_pad and not event is InputEventKey and not event is InputEventMouseButton:
		return
	Controls.last_was_mouse = event is InputEventMouseButton
	Controls.uses_keys = not Controls.last_was_mouse
	if Controls.last_was_pad == is_pad:
		return
	Controls.last_was_pad = is_pad
	changed.emit("pad_glyphs")


func val(key: String) -> Variant:
	return _values[key]


func put(key: String, value: Variant) -> void:
	# Choosing a preset again must also undo changes to its parts.
	if _values[key] == value and (key != "quality" or is_preset()):
		return
	_values[key] = value
	if key == "quality":
		for sub: String in QUALITY[value]:
			put(sub, QUALITY[value][sub])
	if key in VIDEO_KEYS:
		apply_video()
	changed.emit(key)
	SaveManager.write_json(PATH, _values)


## False once a part of the quality preset has been changed by hand.
func is_preset() -> bool:
	var parts: Dictionary = QUALITY[val("quality")]
	return parts.keys().all(func(key: String) -> bool: return _values[key] == parts[key])


func reset(keys: Array) -> void:
	var fresh := _fresh()
	for key: String in keys:
		put(key, fresh[key])


## Seconds scaled by game speed. Reduced motion shortens decorative movement further.
func time(seconds: float) -> float:
	return seconds / maxf(0.25, float(val("game_speed")))


func shake() -> float:
	return 0.0 if val("reduce_motion") else float(val("screen_shake"))


func apply_video() -> void:
	if DisplayServer.get_name() == "headless":
		return
	if not OS.has_environment("LKG_SHOT"):
		var mode: DisplayServer.WindowMode = {"fullscreen": DisplayServer.WINDOW_MODE_FULLSCREEN,
			"exclusive": DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN}.get(val("window_mode"), DisplayServer.WINDOW_MODE_WINDOWED)
		if DisplayServer.window_get_mode() != mode:
			DisplayServer.window_set_mode(mode)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if val("vsync") else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = int(val("fps_cap"))
	get_tree().root.content_scale_factor = clampf(float(val("ui_scale")), 0.8, 1.3)
