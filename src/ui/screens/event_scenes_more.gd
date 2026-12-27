class_name EventScenesMore
extends RefCounted
## The other six event places. See EventScenes for the staging rules.

const SHIFT := EventScenes.SHIFT


## A mast on a hill, talking to nobody in particular.
static func signal_mast(d: Diorama, who: String) -> void:
	d.light({"sky": "#1A2027", "ambient": ["#8296A5", 0.4], "key": ["#C9DCE6", 1.3, Vector3(-38, 48, 0)],
		"rim": ["#8FB0C4", 1.5, Vector3(-12, 196, 0)], "fog": ["#26323E", 0.03], "haze": 0.02, "env": "cooling"})
	d.floor_plane("dust")
	d.ball(9.0, Vector3(1.0, -8.35, -4.0), "dust")
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for i in 70:
		d.ball(rng.randf_range(0.02, 0.045), Vector3(rng.randf_range(-16, 16), rng.randf_range(2.0, 14.0), -22), "led_white")
	var mast := d.group(Vector3(0.9, 0.35, -2.4))
	for level in 9:
		var wide := 0.62 - level * 0.055
		var y := level * 0.5
		for corner in 4:
			var a := TAU * corner / 4.0 + PI / 4.0
			var next := a + TAU / 4.0
			var low := Vector3(cos(a) * wide, y, sin(a) * wide)
			var high := Vector3(cos(a) * (wide - 0.055), y + 0.5, sin(a) * (wide - 0.055))
			d.cable([low, high], 0.028, "steel", mast)
			d.cable([low, Vector3(cos(next) * (wide - 0.055), y + 0.5, sin(next) * (wide - 0.055))], 0.015, "steel", mast)
	for spec: Array in [[Vector3(0.45, 2.3, 0.3), 0.55, 30.0], [Vector3(-0.42, 3.1, 0.25), 0.4, -24.0]]:
		var dish := d.group(spec[0], Vector3(-18, spec[2], 0), mast)
		d.ball(spec[1], Vector3(0, 0, -spec[1] * 0.4), "bone", dish, 1.0).scale.z = 0.35
		d.cyl(spec[1] * 0.86, 0.02, Vector3(0, 0, -spec[1] * 0.1), "putty_dark", Vector3(90, 0, 0), dish)
		d.cyl(0.02, spec[1], Vector3(0, 0, spec[1] * 0.3), "steel", Vector3(90, 0, 0), dish)
		d.ball(0.05, Vector3(0, 0, spec[1] * 0.8), "orange", dish)
	d.cyl(0.03, 1.2, Vector3(0, 5.0, 0), "steel", Vector3.ZERO, mast)
	var beacon := d.ball(0.09, Vector3(0, 5.62, 0), "led_red", mast)
	var glow := d.lamp(Vector3(0, 5.62, 0.2), "#FF3A18", 2.5, 5.0, mast)
	var waves: Array[MeshInstance3D] = []
	for i in 3:
		waves.append(d.ring(1.0, 0.012, Vector3(0.9, 5.2, -2.4), "led_amber", Vector3(78, 0, 0)))
	d.animate(func(t: float) -> void:
		var on := fmod(t, 2.4) < 1.0 or bool(Settings.val("reduce_flashing"))
		beacon.visible = on
		glow.visible = on
		for i in waves.size():
			var phase := fmod(t * 0.4 + i / 3.0, 1.0)
			waves[i].scale = Vector3.ONE * (0.3 + phase * 3.0)
			waves[i].visible = phase < 0.86)
	d.prop("boombox", Vector3(0.05, 0.42, -0.55), 1.6, 22)
	d.prop("scope_instrument", Vector3(1.95, 0.3, -0.7), 2.0, -24)
	d.sag(Vector3(0.3, 0.7, -0.6), Vector3(0.8, 1.2, -2.0), 0.3, 0.02, "rubber")
	d.sag(Vector3(1.9, 0.6, -0.8), Vector3(1.1, 1.0, -2.1), 0.3, 0.02, "oxblood")
	d.add_hero(who, Vector3(-1.35, 0.12, 0.2), true, 14.0)
	d.look_from(Vector3(-0.5, 1.1, 7.8), Vector3(0.15, 2.15, -1.0), 38, SHIFT)


## Open plan. Everyone has gone home, some time ago.
static func office(d: Diorama, who: String) -> void:
	d.light({"sky": "#23241F", "ambient": ["#B9BBA6", 0.5], "key": ["#F2F0D8", 1.3, Vector3(-68, 18, 0)],
		"rim": ["#6E93A5", 1.2, Vector3(-20, 205, 0)], "fog": ["#3E4036", 0.045], "env": "motherboard"})
	d.floor_plane(Diorama.surface("cloth", 0.9, Color("#6E7468")))
	for i in 9:
		d.box(Vector3(2.4, 1.55, 0.09), Vector3(-2.6 + i * 2.45, 0.78, -2.7), "teal" if i % 2 else "putty_dark", Vector3.ZERO, null, 0.03)
		d.box(Vector3(2.46, 0.07, 0.13), Vector3(-2.6 + i * 2.45, 1.57, -2.7), "putty", Vector3.ZERO, null, 0.02)
	d.box(Vector3(44, 9, 0.2), Vector3(0, 4.5, -6.5), "putty_dark")
	for i in 6:
		d.box(Vector3(1.9, 0.06, 0.3), Vector3(-1.8 + i * 2.3, 3.75, -1.8 - i % 2 * 1.5), "led_white", Vector3.ZERO, null, 0.02)
	var tube := d.lamp(Vector3(0.6, 3.4, -1.5), "#F0F2DC", 2.4, 5.5, null, true)
	d.animate(func(t: float) -> void: tube.light_energy = 0.9 if fmod(t, 5.3) > 5.12 and not Settings.val("reduce_flashing") else 2.4)
	d.box(Vector3(2.5, 0.09, 1.15), Vector3(0.85, 1.0, -1.35), "bone", Vector3(0, -4, 0), null, 0.03)
	for x: float in [-0.3, 2.0]:
		d.box(Vector3(0.09, 0.96, 1.0), Vector3(x, 0.48, -1.3), "graphite", Vector3(0, -4, 0), null, 0.02)
	d.prop("laptop", Vector3(1.4, 1.05, -1.45), 1.5, -14)
	_telephone(d, Vector3(0.35, 1.05, -1.15))
	_blue_chair(d, Vector3(1.55, 0, -0.1), 212.0)
	d.box(Vector3(0.85, 2.0, 0.8), Vector3(2.55, 1.0, -2.2), "putty", Vector3.ZERO, null, 0.03)
	for i in 4:
		d.box(Vector3(0.74, 0.42, 0.04), Vector3(2.55, 0.32 + i * 0.47, -1.79), "putty_dark", Vector3.ZERO, null, 0.02)
		d.box(Vector3(0.2, 0.04, 0.05), Vector3(2.55, 0.4 + i * 0.47, -1.75), "steel", Vector3.ZERO, null, 0.01)
	var calendar := d.group(Vector3(-0.35, 1.2, -2.63))
	d.box(Vector3(0.6, 0.6, 0.02), Vector3.ZERO, "paper", Vector3.ZERO, calendar, 0.004)
	d.box(Vector3(0.6, 0.15, 0.025), Vector3(0, 0.23, 0), "oxblood", Vector3.ZERO, calendar, 0.004)
	d.words("14", Vector3(0, -0.06, 0.02), 0.3, UI.INK, "heavy", Vector3.ZERO, calendar)
	for i in 5:
		d.box(Vector3(0.14, 0.14, 0.006), Vector3(1.0 + (i * 31 % 7) * 0.16, 1.2 + (i * 17 % 5) * 0.06, -2.64), ["yellowed", "orange", "paper"][i % 3], Vector3(0, 0, i * 9 - 16), null, 0.003)
	d.add_hero(who, Vector3(-1.45, 0, 0.1), true, 14.0)
	d.motes(Color(0.95, 0.95, 0.85, 0.35), 40)
	d.look_from(Vector3(-0.2, 1.95, 7.5), Vector3(0.1, 1.5, -0.8), 35, SHIFT, 11.0)


static func _telephone(d: Diorama, at: Vector3) -> void:
	var phone := d.group(at, Vector3(0, 16, 0))
	d.box(Vector3(0.42, 0.12, 0.4), Vector3(0, 0.06, 0), "yellowed", Vector3(8, 0, 0), phone, 0.04)
	for i in 12:
		d.box(Vector3(0.05, 0.02, 0.045), Vector3(0.02 + (i % 3) * 0.065, 0.135 - (i / 3) * 0.007, -0.08 + (i / 3) * 0.06), "keycap", Vector3(8, 0, 0), phone, 0.008)
	var handset := d.group(Vector3(-0.13, 0.17, 0), Vector3.ZERO, phone)
	d.box(Vector3(0.08, 0.05, 0.42), Vector3(0, 0.03, 0), "yellowed", Vector3.ZERO, handset, 0.025)
	for z: float in [-0.18, 0.18]:
		d.box(Vector3(0.1, 0.07, 0.1), Vector3(0, 0, z), "yellowed", Vector3.ZERO, handset, 0.03)
	d.animate(func(t: float) -> void:
		var ringing := fmod(t, 3.2) < 1.1
		handset.rotation.z = sin(t * 60.0) * 0.05 if ringing else 0.0
		handset.position.y = 0.17 + (absf(sin(t * 60.0)) * 0.012 if ringing else 0.0))


static func _blue_chair(d: Diorama, at: Vector3, turn: float) -> void:
	var chair := d.group(at, Vector3(0, turn, 0))
	d.box(Vector3(0.75, 0.12, 0.7), Vector3(0, 0.68, 0), "pcb_navy", Vector3.ZERO, chair, 0.05)
	d.box(Vector3(0.7, 0.8, 0.12), Vector3(0, 1.2, -0.34), "pcb_navy", Vector3(-8, 0, 0), chair, 0.05)
	d.cyl(0.05, 0.5, Vector3(0, 0.4, 0), "dark_steel", Vector3.ZERO, chair)
	for i in 5:
		var a := TAU * i / 5.0
		d.box(Vector3(0.42, 0.05, 0.07), Vector3(cos(a) * 0.2, 0.13, sin(a) * 0.2), "graphite", Vector3(0, -rad_to_deg(a), 0), chair, 0.02)
		d.ball(0.05, Vector3(cos(a) * 0.4, 0.05, sin(a) * 0.4), "rubber", chair)
	d.animate(func(t: float) -> void: chair.rotation_degrees.y = turn + sin(t * 0.35) * 14.0)


## Things that grow when nobody weeds the cabling.
static func garden(d: Diorama, who: String) -> void:
	d.light({"sky": "#26301F", "ambient": ["#B9C49A", 0.5], "key": ["#FFE9B8", 2.4, Vector3(-46, 42, 0)],
		"rim": ["#9FC98A", 1.6, Vector3(-24, 200, 0)], "fog": ["#4C5A36", 0.04], "haze": 0.035, "env": "motherboard"})
	d.floor_plane(Diorama.surface("dust", 0.4, Color("#8A7D58")))
	for i in 16:
		d.box(Vector3(0.1, 1.5, 0.07), Vector3(-2.8 + i * 1.05, 0.75, -3.4), "bone", Vector3(0, 0, sin(i * 3.0) * 3), null, 0.02)
	d.box(Vector3(18, 0.09, 0.05), Vector3(5.5, 1.0, -3.36), "bone", Vector3.ZERO, null, 0.02)
	for i in 9:
		d.box(Vector3(1.6, 1.6 + (i * 7 % 5) * 0.5, 1.0), Vector3(-4.0 + i * 1.9, 0.8, -6.5 - i % 2), ["pcb_green", "teal", "putty_dark"][i % 3], Vector3(0, i * 11, 0), null, 0.06)
	var stems: Array[Node3D] = []
	var beds := [[Vector3(-0.35, 0, -1.7), "putty", 5], [Vector3(0.75, 0, -2.1), "yellowed", 7], [Vector3(1.95, 0, -1.6), "teal", 5], [Vector3(1.2, 0, -0.6), "graphite", 4]]
	for bed: Array in beds:
		_planter(d, bed[0], bed[1], bed[2], stems)
	# A spider plant with real spiders' manners: ribbon-cable leaves that arch and hang.
	var fern := d.group(Vector3(0.55, 0.05, 0.1))
	d.cyl(0.26, 0.42, Vector3(0, 0.21, 0), "rust", Vector3.ZERO, fern, 0.33)
	for i in 14:
		var a := TAU * i / 14.0
		var out := Vector3(cos(a), 0, sin(a))
		var reach := 0.5 + (i * 7 % 5) * 0.09
		d.cable([Vector3(0, 0.4, 0), out * reach * 0.4 + Vector3(0, 0.85, 0), out * reach * 0.85 + Vector3(0, 0.8, 0), out * reach * 1.1 + Vector3(0, 0.42, 0)], 0.022, "pcb_green" if i % 3 else "teal", fern)
	stems.append(fern)
	var can := d.group(Vector3(1.75, 0, 0.35), Vector3(0, 150, 0))
	d.cyl(0.2, 0.34, Vector3(0, 0.17, 0), "orange", Vector3.ZERO, can, 0.17)
	d.cable([Vector3(0.18, 0.1, 0), Vector3(0.4, 0.3, 0), Vector3(0.5, 0.42, 0)], 0.03, "orange", can)
	d.ring(0.16, 0.03, Vector3(-0.2, 0.24, 0), "orange", Vector3(90, 0, 0), can)
	d.animate(func(t: float) -> void:
		for i in stems.size():
			stems[i].rotation.z = sin(t * 0.8 + i * 1.3) * 0.035
			stems[i].rotation.x = sin(t * 0.6 + i) * 0.02)
	d.add_hero(who, Vector3(-1.4, 0, 0.45), true, 16.0)
	d.motes(Color(1.0, 0.95, 0.6, 0.7), 110, Vector3(0.03, 0.03, 0), 0.025)
	d.look_from(Vector3(-0.2, 1.75, 7.4), Vector3(0.1, 1.3, -0.8), 35, SHIFT, 11.0)


## A case on its back, full of soil and stems with lit flowers.
static func _planter(d: Diorama, at: Vector3, shell: String, count: int, stems: Array[Node3D]) -> void:
	d.box(Vector3(1.05, 0.5, 0.65), at + Vector3(0, 0.25, 0), shell, Vector3.ZERO, null, 0.05)
	d.box(Vector3(0.93, 0.05, 0.53), at + Vector3(0, 0.5, 0), "toner", Vector3.ZERO, null, 0.02)
	for i in count:
		var x := -0.4 + 0.8 * i / maxf(1.0, count - 1.0)
		var tall := 0.7 + (i * 13 % 7) * 0.17
		var stem := d.group(at + Vector3(x, 0.5, sin(i * 2.0) * 0.15))
		var lean := Vector3(sin(i * 5.0) * 0.18, tall, cos(i * 3.0) * 0.1)
		d.cable([Vector3.ZERO, lean * Vector3(0.2, 0.5, 0.2), lean], 0.018, "pcb_green", stem)
		for leaf: float in [0.35, 0.6]:
			d.box(Vector3(0.26, 0.012, 0.09), lean * leaf + Vector3(0.12 if i % 2 else -0.12, 0.05, 0), "pcb_green", Vector3(0, 0, 28 if i % 2 else -28), stem, 0.005)
		var bloom := d.group(lean, Vector3(35, i * 40, 0), stem)
		for petal in 6:
			var a := TAU * petal / 6.0
			d.ball(0.055, Vector3(cos(a) * 0.085, 0, sin(a) * 0.085), ["bone", "magenta", "lavender", "yellowed"][i % 4], bloom, 0.45)
		d.ball(0.045, Vector3(0, 0.02, 0), ["led_amber", "led_green", "led_white"][i % 3], bloom)
		stems.append(stem)


## Where pages go. Nothing here is attached to anything.
static func void_place(d: Diorama, who: String) -> void:
	d.light({"sky": "#1D1A26", "ambient": ["#A49DB8", 0.5], "key": ["#EDE4F2", 1.6, Vector3(-34, 40, 0)],
		"rim": ["#C2406F", 1.1, Vector3(-14, 195, 0)], "fog": ["#3A344C", 0.06], "haze": 0.02, "env": "deadinternet"})
	d.cyl(1.5, 0.22, Vector3(-1.35, -0.11, 0.2), "lavender", Vector3.ZERO, null, 1.6)
	d.cyl(1.35, 1.5, Vector3(-1.35, -0.95, 0.2), "sepia", Vector3.ZERO, null, 1.45).scale = Vector3(1, 1, 1)
	d.cyl(0.95, 0.18, Vector3(1.1, 0.25, -2.0), "lavender", Vector3.ZERO, null, 1.05)
	d.cyl(0.6, 1.2, Vector3(1.1, -0.42, -2.0), "sepia", Vector3.ZERO, null, 0.92)
	EventScenesMore._blue_chair(d, Vector3(1.1, 0.34, -2.0), -20.0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	var floating: Array[Node3D] = []
	for i in 13:
		var at := Vector3(rng.randf_range(-3.0, 3.4), rng.randf_range(0.2, 4.4), rng.randf_range(-7.0, -2.6))
		var frame := d.group(at, Vector3(rng.randf_range(-20, 20), rng.randf_range(-40, 40), rng.randf_range(-22, 22)))
		_page(d, frame, rng, i)
		floating.append(frame)
	d.animate(func(t: float) -> void:
		for i in floating.size():
			floating[i].position.y += sin(t * 0.5 + i * 1.7) * 0.0009
			floating[i].rotation.y += 0.0007 * (1.0 if i % 2 else -1.0))
	for i in 5:
		d.cable([Vector3(-1.9 + i * 0.3, -0.2, 0.4), Vector3(-1.7 + i * 0.35, -1.2, 0.2), Vector3(-2.0 + i * 0.5, -2.6, 0.5)], 0.03, "ribbon")
	d.add_hero(who, Vector3(-1.4, 0, 0.3), true, 20.0)
	d.motes(Color(0.85, 0.8, 0.95, 0.6), 140, Vector3(0, 0.03, 0), 0.03)
	d.look_from(Vector3(-0.4, 1.55, 7.8), Vector3(0.05, 1.35, -1.0), 37, SHIFT)


static func _page(d: Diorama, into: Node3D, rng: RandomNumberGenerator, index: int) -> void:
	var size := Vector2(rng.randf_range(0.7, 1.6), rng.randf_range(0.5, 1.1))
	d.box(Vector3(size.x, size.y, 0.05), Vector3.ZERO, "putty" if index % 3 else "bone", Vector3.ZERO, into, 0.02)
	d.box(Vector3(size.x * 0.94, 0.11, 0.03), Vector3(0, size.y * 0.5 - 0.09, 0.02), ["lavender", "magenta", "teal"][index % 3], Vector3.ZERO, into, 0.01)
	d.box(Vector3(size.x * 0.94, size.y - 0.22, 0.02), Vector3(0, -0.06, 0.02), "paper", Vector3.ZERO, into, 0.01)
	if index % 4 == 0:
		d.words(["404", "BACK SOON", "NEXT >", "0000001"][index / 4 % 4], Vector3(0, -0.05, 0.035), size.y * 0.24, UI.INK, "mono", Vector3.ZERO, into)
		return
	for line in int((size.y - 0.35) / 0.1):
		d.box(Vector3(size.x * rng.randf_range(0.35, 0.8), 0.03, 0.01), Vector3(-size.x * 0.06, size.y * 0.5 - 0.26 - line * 0.1, 0.035), "sepia", Vector3.ZERO, into, 0.004)


## The bottom of a coolant tank.
static func water(d: Diorama, who: String) -> void:
	d.light({"sky": "#1B2A30", "ambient": ["#8FB3BC", 0.42], "key": ["#DDF0F5", 1.7, Vector3(-60, 24, 0)],
		"rim": ["#6FC0D0", 1.8, Vector3(-16, 196, 0)], "fog": ["#33505A", 0.06], "haze": 0.05, "env": "cooling"})
	d.floor_plane(Diorama.surface("concrete", 0.3, Color("#5F747A"))).position.y = -0.9
	var pool := StandardMaterial3D.new()
	pool.albedo_color = Color(0.10, 0.25, 0.29, 0.82)
	pool.roughness = 0.05
	pool.metallic = 0.3
	pool.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pool.normal_enabled = true
	pool.normal_texture = load("res://assets/textures/ice_normal.webp")
	pool.normal_scale = 0.35
	pool.uv1_scale = Vector3(9, 7, 1)
	d.floor_plane(pool)
	d.animate(func(t: float) -> void: pool.uv1_offset = Vector3(t * 0.012, sin(t * 0.3) * 0.02, 0))
	_pipe_wall(d)
	d.cyl(0.42, 1.7, Vector3(1.55, 2.95, -4.3), "steel", Vector3(90, 0, 0))
	d.ring(0.5, 0.12, Vector3(1.55, 2.95, -3.45), "dark_steel", Vector3(90, 0, 0))
	var drip := d.cable([Vector3(1.55, 2.7, -3.5), Vector3(1.56, 2.0, -3.2), Vector3(1.55, 0.0, -3.1)], 0.07, "ice")
	d.animate(func(t: float) -> void: drip.scale = Vector3(1.0 + sin(t * 7.0) * 0.012, 1, 1))
	var ripples: Array[MeshInstance3D] = []
	for i in 4:
		ripples.append(d.ring(1.0, 0.03, Vector3(1.55, 0.01, -3.1), "frost"))
	var tv := d.group(Vector3(0.75, -0.42, -1.2), Vector3(-14, -22, 12))
	d.box(Vector3(1.35, 1.1, 1.0), Vector3(0, 0.55, 0), "putty", Vector3.ZERO, tv, 0.08)
	d.box(Vector3(1.1, 0.84, 0.05), Vector3(0, 0.58, 0.49), "black_glass", Vector3.ZERO, tv, 0.03)
	d.screen(Vector2(1.0, 0.74), Vector3(0, 0.58, 0.525), "green", "face", Vector3.ZERO, tv)
	d.lamp(Vector3(0.6, 0.5, 0.0), "#9EE0B0", 1.3, 3.0)
	var buoy := d.group(Vector3(2.0, 0, -0.3))
	d.cyl(0.2, 0.3, Vector3(0, 0.05, 0), "orange", Vector3.ZERO, buoy, 0.14)
	d.ball(0.06, Vector3(0, 0.27, 0), "led_amber", buoy)
	d.animate(func(t: float) -> void:
		buoy.rotation.z = sin(t * 1.1) * 0.14
		buoy.position.y = sin(t * 0.9) * 0.03
		tv.position.y = -0.42 + sin(t * 0.7) * 0.02
		for i in ripples.size():
			var phase := fmod(t * 0.35 + i * 0.25, 1.0)
			ripples[i].scale = Vector3(0.2 + phase * 1.9, 0.15, 0.2 + phase * 1.9)
			ripples[i].visible = phase < 0.85)
	d.box(Vector3(2.6, 0.2, 1.7), Vector3(-1.8, 0.05, 0.4), "dark_steel", Vector3.ZERO, null, 0.03)
	for i in 9:
		d.box(Vector3(0.05, 0.03, 1.6), Vector3(-2.95 + i * 0.29, 0.16, 0.4), "graphite", Vector3.ZERO, null, 0.01)
	d.add_hero(who, Vector3(-1.45, 0.16, 0.35), true, 14.0)
	d.motes(Color(0.85, 0.95, 1.0, 0.5), 90, Vector3(0, -0.02, 0))
	d.look_from(Vector3(-0.3, 1.75, 7.6), Vector3(0.1, 1.35, -1.0), 36, SHIFT)


static func _pipe_wall(d: Diorama) -> void:
	d.box(Vector3(44, 9, 0.3), Vector3(0, 3.5, -5.5), Diorama.surface("painted_metal", 0.25, Color("#A9BFC2")))
	for i in 4:
		var y := 1.3 + i * 0.75
		d.cyl(0.16, 44, Vector3(0, y, -5.1), "steel" if i % 2 else "teal", Vector3(0, 0, 90))
		for x in 9:
			d.cyl(0.23, 0.1, Vector3(-4.5 + x * 3.0, y, -5.1), "dark_steel", Vector3(0, 0, 90))


## A door with a very firm idea of who it is for.
static func door(d: Diorama, who: String) -> void:
	d.light({"sky": "#151412", "ambient": ["#9A9484", 0.28], "key": ["#FFE7C2", 0.9, Vector3(-52, 32, 0)],
		"rim": ["#7F95A0", 1.1, Vector3(-18, 205, 0)], "fog": ["#2B2722", 0.035], "haze": 0.05, "env": "mainframe"})
	d.floor_plane(Diorama.surface("dark_steel", 0.35))
	var wall := Diorama.surface("painted_metal_scratched", 0.4, Color("#6D675A"))
	d.box(Vector3(15, 9, 0.4), Vector3(-8.35, 4.5, -2.2), wall)
	d.box(Vector3(25, 9, 0.4), Vector3(14.65, 4.5, -2.2), wall)
	d.box(Vector3(3.2, 5.2, 0.4), Vector3(0.65, 6.4, -2.2), wall)
	d.box(Vector3(0.22, 3.95, 0.6), Vector3(-0.78, 1.95, -2.05), "dark_steel")
	d.box(Vector3(0.22, 3.95, 0.6), Vector3(2.08, 1.95, -2.05), "dark_steel")
	d.box(Vector3(3.08, 0.22, 0.6), Vector3(0.65, 3.9, -2.05), "dark_steel")
	d.plane(Vector2(3, 4), Vector3(0.65, 2.0, -3.4), "led_amber")
	var leaf := d.group(Vector3(2.0, 0, -2.1), Vector3(0, 13, 0))
	d.box(Vector3(2.62, 3.7, 0.22), Vector3(-1.33, 1.88, 0), "putty_dark", Vector3.ZERO, leaf, 0.04)
	for panel: Array in [[1.0, 1.35], [2.75, 1.45]]:
		d.box(Vector3(2.0, panel[1], 0.08), Vector3(-1.33, panel[0], 0.1), "putty", Vector3.ZERO, leaf, 0.05)
	for y in 7:
		for x: float in [-2.5, -0.16]:
			d.ball(0.05, Vector3(x, 0.35 + y * 0.5, 0.12), "brass", leaf, 0.7)
	d.box(Vector3(1.3, 0.34, 0.03), Vector3(-1.33, 2.95, 0.16), "oxblood", Vector3.ZERO, leaf, 0.01)
	d.words("STAFF ONLY", Vector3(-1.33, 2.95, 0.18), 0.17, UI.PAPER, "mono", Vector3.ZERO, leaf)
	d.cable([Vector3(-2.36, 1.55, 0.14), Vector3(-2.36, 1.6, 0.3), Vector3(-2.36, 2.1, 0.3), Vector3(-2.36, 2.15, 0.14)], 0.045, "brass", leaf)
	var glow := d.beam(Vector3(-0.35, 2.1, -3.3), Vector3(-1.3, 0.1, 1.6), "#FFBE62", 26.0, 40.0, 9.0)
	d.box(Vector3(0.36, 0.56, 0.16), Vector3(-1.35, 1.65, -1.95), "graphite", Vector3.ZERO, null, 0.04)
	d.box(Vector3(0.22, 0.03, 0.03), Vector3(-1.35, 1.58, -1.86), "black_glass", Vector3.ZERO, null, 0.005)
	var led := d.ball(0.035, Vector3(-1.35, 1.8, -1.86), "led_red")
	d.lamp(Vector3(-1.3, 1.8, -1.6), "#FF4A28", 0.7, 1.4)
	d.prop("security_camera", Vector3(-1.55, 3.1, -1.75), 2.0, 24)
	d.animate(func(t: float) -> void:
		leaf.rotation_degrees.y = 13.0 + sin(t * 0.5) * 1.6
		glow.light_energy = 26.0 + sin(t * 1.7) * 2.0
		led.visible = fmod(t, 1.6) < 1.1)
	d.add_hero(who, Vector3(-1.15, 0, 0.75), true, 20.0)
	d.motes(Color(1.0, 0.85, 0.55, 0.6), 110)
	d.look_from(Vector3(-0.3, 1.6, 7.6), Vector3(0.15, 1.85, -1.0), 37, SHIFT)
