extends Node
## Looks at region sets without the rest of the game: real stage, real fighters, stand-in interface.
## Run through view.sh. Args: output folder, then regions=a,b foes=x,y ui=1 time=2 char=redline quality=high calm=1 tag=_x
## (calm: reduced motion and flashing)
## bench=1 measures frames=480 frames; off=ssao,glow,dof,msaa,shadow,set,fighters,lamps also reports what each of those costs.

const LAPS := 6

var _options := {"regions": "junkyard", "foes": "feral_inkjet,drive_spider", "ui": "1", "time": "1.6", "bench": "0", "char": "redline", "tag": "", "off": "", "quality": "high", "frames": "480", "calm": "0"}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	for arg in args.slice(1):
		var pair := arg.split("=")
		_options[pair[0]] = pair[1]
	Settings._values.merge(Settings.QUALITY[_options.quality], true)
	Settings._values.quality = _options.quality
	for key: String in ["reduce_motion", "reduce_flashing"]:
		Settings._values[key] = _options.calm == "1"
	get_window().scaling_3d_scale = Settings.val("render_scale")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for region: String in _options.regions.split(","):
		var stage := BattleStage.create(region)
		add_child(stage)
		stage.add_player(_options.char)
		var uid := 1
		for foe: String in _options.foes.split(",", false):
			stage.add_enemy(uid, foe)
			uid += 1
		var ui := _interface(stage)
		await get_tree().create_timer(float(_options.time)).timeout
		await RenderingServer.frame_post_draw
		var path := "%s/%s%s.png" % [args[0], region, _options.tag]
		get_viewport().get_texture().get_image().save_png(path)
		print("saved ", path)
		if _options.bench == "1":
			await _bench(region, stage)
		ui.queue_free()
		stage.queue_free()
		await get_tree().process_frame
	get_tree().quit()


## Switches one thing off (or back on) to find out what it costs.
func _toggle(stage: BattleStage, what: String, on: bool) -> void:
	var air := stage.set_dressing.environment
	match what:
		"ssao": air.ssao_enabled = on
		"glow": air.glow_enabled = on
		"dof":
			(stage.camera.attributes as CameraAttributesPractical).dof_blur_far_enabled = on
			(stage.camera.attributes as CameraAttributesPractical).dof_blur_near_enabled = on
		"msaa": get_viewport().msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED
		"shadow": stage.set_dressing.key_light.shadow_enabled = on
		"lamps":
			for material: ShaderMaterial in stage.set_dressing._materials:
				material.set_shader_parameter("lamp_count", (material.get_shader_parameter("lamp_at") as PackedVector4Array).size() if on else 0)
		"set": stage.camera.cull_mask = 0xFFFFF if on else RegionSet.FIGHTERS
		"fighters": stage.camera.cull_mask = 0xFFFFF if on else RegionSet.SETTING


func _sample(frames: int) -> Array[float]:
	var view := get_viewport().get_viewport_rid()
	for i in 6:
		await get_tree().process_frame
	var out: Array[float] = []
	for i in frames:
		await get_tree().process_frame
		out.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
	return out


## Other programs share the graphics chip, so the fastest frames are the honest cost and the median shows the load.
func _bench(region: String, stage: BattleStage) -> void:
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var times := {"all": []}
	var tris := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	var draws := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	var parts := str(_options.off).split(",", false)
	var lap_frames := int(_options.frames) / LAPS
	for part in parts:
		times[part] = []
	for lap in LAPS:  # Interleaved, so a burst of load elsewhere hits every variant.
		times.all.append_array(await _sample(lap_frames))
		for part in parts:
			_toggle(stage, part, false)
			times[part].append_array(await _sample(lap_frames))
			_toggle(stage, part, true)
	times.all.sort()
	var full: float = times.all[times.all.size() / 50]
	print("BENCH %s %s %s gpu_min=%.2fms gpu_p2=%.2fms gpu_median=%.2fms cpu=%.2fms tris=%d draws=%d" % [region, _options.quality, get_viewport().get_visible_rect().size, times.all[0], full, times.all[times.all.size() / 2],
		RenderingServer.viewport_get_measured_render_time_cpu(view) + RenderingServer.get_frame_setup_time_cpu(), tris, draws])
	for part in parts:
		times[part].sort()
		print("  %s costs %.2fms" % [part, full - float(times[part][times[part].size() / 50])])


## Boxes where the interface sits, and the game's own finishing pass.
func _interface(stage: BattleStage) -> CanvasLayer:
	var layer := CanvasLayer.new()
	add_child(layer)
	var post := ColorRect.new()
	post.set_anchors_preset(Control.PRESET_FULL_RECT)
	var finish := ShaderMaterial.new()
	finish.shader = load("res://src/shaders/post.gdshader")
	post.material = finish
	layer.add_child(post)
	if _options.ui != "1":
		return layer
	var wide := get_viewport().get_visible_rect().size.x
	for box: Array in [[Rect2(0, 0, wide, 64), "#D8CDB4"], [Rect2(26, 148, 386, 116), "#D8CDB4"], [Rect2(wide - 206, 148, 182, 116), "#D8CDB4"],
			[Rect2(26, 710, 62, 345), "#D8CDB4"], [Rect2(104, 844, 150, 130), "#D8CDB4"], [Rect2(wide - 243, 968, 212, 74), "#E8632B"], [Rect2(wide * 0.5 - 430, 802, 860, 278), "#D8CDB4"]]:
		var rect := ColorRect.new()
		rect.position = box[0].position
		rect.size = box[0].size
		rect.color = Color(box[1])
		layer.add_child(rect)
	return layer
