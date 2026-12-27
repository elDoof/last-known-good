class_name AutoResolution
extends Node
## Decides how finely the 3D scene is drawn while "3D resolution" is set to Automatic. Cards and text are always sharp.
## A fight never gets more pixels than are worth drawing behind a hand of cards, and gets fewer when the graphics chip
## is too slow for 60 pictures a second.

const PIXELS := {"low": 1.0e6, "medium": 2.1e6, "high": 2.6e6}  ## The most that each quality level gets.
const FEWEST := 0.45e6
const STEP := 0.74       ## Share of the pixels that is left after one step down.
const SAMPLE := 45       ## Frames judged together. Their median counts, so a long frame now and then does not.
const SURE := 3          ## Samples in a row that have to be too slow before anything changes.
const ROOM := 0.55       ## Share of the time allowed. Whoever needs less can afford the next step up.
const FIRST_CAUTION := 4 ## How much longer than SURE a step up takes. Doubled whenever one turns out to have been too much.
const MOST_CAUTION := 64 ## About two and a half minutes.
const TARGET := 60       ## Pictures a second.
const SAFETY := 0.9      ## Share of a frame that the graphics chip may take.

var steps := 0  ## Taken down so far.
var _times: Array[float] = []
var _slow := 0
var _quick := 0
var _caution := FIRST_CAUTION
var _has_gone_up := false  ## The last change was a step up.


func _ready() -> void:
	get_tree().root.size_changed.connect(start_over)
	Settings.changed.connect(func(key: String) -> void:
		if key in ["quality", "render_scale"]:
			start_over())
	start_over()


func start_over() -> void:
	steps = 0
	_caution = FIRST_CAUTION
	_has_gone_up = false
	apply()


static func is_on() -> bool:
	return float(Settings.val("render_scale")) <= 0.0


## Share of the width and the height of the window.
static func scale_for(size: Vector2i, quality: String, steps_down: int) -> float:
	var all := maxf(1.0, float(size.x) * size.y)
	return clampf(sqrt(maxf(FEWEST, minf(PIXELS[quality], all) * pow(STEP, steps_down)) / all), 0.25, 1.0)


func apply() -> void:
	var root := get_tree().root
	var by_hand := clampf(float(Settings.val("render_scale")), 0.5, 1.0)
	var scale := scale_for(root.size, Settings.val("quality"), steps) if is_on() else by_hand
	# FSR keeps edges crisp when it has at least half the width to work with. Only the largest renderer has it.
	var has_fsr := RenderingServer.get_current_rendering_method() == "forward_plus" and scale >= 0.5
	root.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if has_fsr and scale < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	root.scaling_3d_scale = scale
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), is_on())


func _process(_delta: float) -> void:
	var root := get_tree().root
	if not is_on() or root.get_camera_3d() == null:
		return
	var ms := RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())
	var cap := int(Settings.val("fps_cap"))
	var allowed := SAFETY * 1000.0 / (TARGET if cap == 0 else mini(cap, TARGET))
	if ms > 0.0 and judge(ms, allowed):  # Some drivers do not measure.
		apply()


## Takes the time one frame took to draw, in milliseconds. True when the resolution has to change.
func judge(ms: float, allowed: float) -> bool:
	_times.append(ms)
	if _times.size() < SAMPLE:
		return false
	_times.sort()
	var usual := _times[SAMPLE / 2]
	_times.clear()
	_slow = _slow + 1 if usual > allowed else 0
	_quick = _quick + 1 if usual < allowed * ROOM else 0
	if _slow >= SURE and _can_go_down():
		steps += 1
		if _has_gone_up:
			_caution = mini(_caution * 2, MOST_CAUTION)
		_has_gone_up = false
	elif steps > 0 and _quick >= SURE * _caution:
		steps -= 1
		_has_gone_up = true
	else:
		return false
	_slow = 0
	_quick = 0
	return true


## Below FEWEST another step would change nothing, and would have to be climbed again later.
func _can_go_down() -> bool:
	var size := (Engine.get_main_loop() as SceneTree).root.size
	var quality: String = Settings.val("quality")
	return scale_for(size, quality, steps + 1) < scale_for(size, quality, steps)
