class_name EventScenes
extends RefCounted
## The places events happen in, one builder per `scene` id. The subject sits around x = 0, about 4.5 m wide and
## 4 m tall; the camera is shifted so the text has the right-hand side to itself.

const SHIFT := 1.85


static func make(scene: String, character: String) -> Diorama:
	var out := Diorama.new()
	var second := {"signal": EventScenesMore.signal_mast, "office": EventScenesMore.office, "garden": EventScenesMore.garden,
		"void": EventScenesMore.void_place, "water": EventScenesMore.water, "door": EventScenesMore.door}
	var first := {"terminal": terminal, "alley": alley, "shrine": shrine, "archive": archive, "machine": machine, "crowd": crowd}
	var build: Callable = first.get(scene, second.get(scene, terminal))
	build.call(out, character)
	return out


## A help desk built into a wall.
static func terminal(d: Diorama, who: String) -> void:
	d.light({"sky": "#1B1712", "ambient": ["#B7A98A", 0.35], "key": ["#FFD9A0", 1.5, Vector3(-42, 34, 0)],
		"rim": ["#6F9FB0", 1.4, Vector3(-20, 200, 0)], "fog": ["#2A2118", 0.03], "haze": 0.03, "env": "motherboard"})
	d.floor_plane(Diorama.surface("concrete", 0.35, Color("#8C8069")))
	d.box(Vector3(34, 9, 0.3), Vector3(0, 4.5, -1.9), "putty_dark")
	for i in 16:
		d.box(Vector3(0.05, 9, 0.06), Vector3(-6.0 + i * 1.5, 4.5, -1.73), "graphite")
	d.box(Vector3(34, 0.3, 0.12), Vector3(0, 0.15, -1.72), "graphite")
	# The alcove, a desk, and a monitor that has been on for a very long time.
	d.box(Vector3(2.7, 2.6, 0.12), Vector3(0.55, 1.95, -1.72), "graphite")
	d.box(Vector3(2.9, 0.12, 1.2), Vector3(0.55, 0.98, -1.1), Diorama.surface("wood_bench", 0.6))
	d.box(Vector3(0.12, 0.95, 1.0), Vector3(-0.75, 0.48, -1.1), "dark_steel")
	d.box(Vector3(0.12, 0.95, 1.0), Vector3(1.85, 0.48, -1.1), "dark_steel")
	d.box(Vector3(1.25, 1.02, 0.85), Vector3(0.45, 1.66, -1.2), "yellowed", Vector3(0, -8, 0), null, 0.07)
	var tube := d.group(Vector3(0.45, 1.66, -1.2), Vector3(0, -8, 0))
	d.box(Vector3(1.02, 0.78, 0.06), Vector3(0, 0.04, 0.42), "black_glass", Vector3.ZERO, tube, 0.05)
	d.screen(Vector2(0.92, 0.68), Vector3(0, 0.04, 0.456), "amber", "data", Vector3.ZERO, tube)
	d.box(Vector3(0.07, 0.03, 0.02), Vector3(0.44, -0.43, 0.43), "led_green", Vector3.ZERO, tube, 0.01)
	d.lamp(Vector3(0.4, 1.7, -0.2), "#FFA840", 1.6, 3.2)
	_keyboard(d, Vector3(0.35, 1.07, -0.62))
	d.prop("desk_lamp", Vector3(1.55, 1.04, -1.2), 1.5, -130)
	d.lamp(Vector3(1.25, 2.0, -0.8), "#FFC477", 1.8, 2.6)
	# The board with one ticket on it.
	d.box(Vector3(1.5, 0.95, 0.06), Vector3(0.55, 2.86, -1.64), "card_stock")
	var ticket := d.group(Vector3(0.2, 3.1, -1.59))
	d.box(Vector3(0.42, 0.56, 0.01), Vector3(0, -0.26, 0), "paper", Vector3(0, 0, 3), ticket, 0.004)
	d.words("4", Vector3(0, -0.24, 0.012), 0.26, UI.OXBLOOD, "heavy", Vector3(0, 0, 3), ticket)
	d.ball(0.03, Vector3(0, -0.02, 0.02), "rust", ticket)
	d.animate(func(t: float) -> void: ticket.rotation.z = sin(t * 0.9) * 0.03)
	for i in 3:
		d.box(Vector3(0.3, 0.38, 0.008), Vector3(0.72 + i * 0.24, 2.9 - i % 2 * 0.12, -1.6), "sepia", Vector3(0, 0, -4 + i * 5), null, 0.004)
	d.sag(Vector3(-2.6, 3.9, -1.6), Vector3(3.2, 4.1, -1.6), 0.35, 0.035, "rubber")
	d.add_hero(who, Vector3(-1.45, 0, 0.1), true, 14.0)
	d.motes(Color(1.0, 0.85, 0.6, 0.5))
	d.look_from(Vector3(-0.3, 1.9, 7.6), Vector3(0.1, 1.62, -0.6), 35, SHIFT, 11.0)


static func _keyboard(d: Diorama, at: Vector3) -> void:
	d.box(Vector3(0.95, 0.05, 0.34), at, "putty", Vector3(4, 0, 0), null, 0.02)
	for row in 4:
		for col in 11:
			d.box(Vector3(0.065, 0.04, 0.06), at + Vector3(-0.4 + col * 0.08, 0.035 - row * 0.004, -0.11 + row * 0.075),
				"orange" if row == 3 and col == 10 else ("keycap_dark" if col in [0, 10] else "keycap"), Vector3(4, 0, 0), null, 0.012)


## Between two rows of dead tower cases, late.
static func alley(d: Diorama, who: String) -> void:
	d.light({"sky": "#1A1310", "ambient": ["#8F8272", 0.4], "key": ["#FFD0A0", 1.2, Vector3(-55, -28, 0)],
		"rim": ["#C9713C", 1.6, Vector3(-16, 172, 0)], "fog": ["#3A2C22", 0.05], "haze": 0.03, "env": "blackmarket"})
	d.floor_plane(Diorama.surface("concrete", 0.3, Color("#5E5146")))
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for side: float in [-1.0, 1.0]:
		for i in 5:
			var tall := rng.randf_range(2.6, 4.6)
			var at := Vector3(side * rng.randf_range(2.5, 2.9), tall * 0.5, (0.6 if side < 0.0 else -1.9) - i * 2.1)
			d.box(Vector3(1.5, tall, 1.9), at, ["putty_dark", "graphite", "rust", "yellowed"][rng.randi() % 4], Vector3(0, rng.randf_range(-4, 4), 0), null, 0.05)
			for bay in 4:
				d.box(Vector3(0.04, 0.16, 1.1), at + Vector3(-side * 0.76, tall * 0.5 - 0.4 - bay * 0.32, 0.1), "graphite" if bay % 2 else "putty", Vector3.ZERO, null, 0.015)
			_case_front(d, at + Vector3(0, 0, 0.96), tall)
			if i % 2 == 0:
				d.box(Vector3(0.03, 0.05, 0.05), at + Vector3(-side * 0.79, 0.35, 0.7), ["led_amber", "led_red", "led_green"][i % 3], Vector3.ZERO, null, 0.01)
	d.prop("hanging_lamp", Vector3(0.3, 2.75, -1.2), 1.5)
	var bulb := d.beam(Vector3(0.3, 3.1, -1.2), Vector3(0.35, 0, -1.0), "#FFB760", 14.0, 44.0, 9.0)
	d.animate(func(t: float) -> void: bulb.light_energy = 14.0 * (0.35 if fmod(t, 6.1) > 5.95 and not Settings.val("reduce_flashing") else 1.0))
	for i in 4:
		d.sag(Vector3(-2.4, 3.3 + i * 0.32, -0.6 - i * 1.4), Vector3(2.4, 3.6 + i * 0.2, -0.9 - i * 1.4), 0.3 + i * 0.08, 0.03, "rubber")
	d.box(Vector3(2.0, 0.03, 1.5), Vector3(1.35, 2.35, -0.4), "tarp", Vector3(4, 0, -15), null, 0.01)
	d.prop("plastic_crate", Vector3(1.15, 0, -0.55), 2.3, 14)
	d.prop("plastic_crate", Vector3(1.2, 0.61, -0.6), 2.1, -9)
	d.prop("cardboard_box", Vector3(0.45, 0, -1.6), 2.2, 32)
	d.prop("crt_tv", Vector3(1.25, 1.17, -0.6), 2.0, -24)
	d.lamp(Vector3(0.7, 1.6, 0.3), "#FFB347", 0.9, 2.2)
	d.prop("aircon_unit", Vector3(-1.75, 2.3, -2.2), 1.6, 80)
	d.add_hero(who, Vector3(-1.15, 0, 0.5), true, 10.0)
	d.motes(Color(1.0, 0.75, 0.45, 0.45), 90)
	d.look_from(Vector3(-0.1, 1.5, 7.2), Vector3(0.05, 1.6, -1.0), 36, SHIFT, 9.0)


## The end of a tower case that faces us: drive bays, a grille, a badge.
static func _case_front(d: Diorama, at: Vector3, tall: float) -> void:
	for bay in 3:
		d.box(Vector3(1.16, 0.26, 0.05), at + Vector3(0, tall * 0.5 - 0.35 - bay * 0.32, 0), "putty" if bay % 2 else "graphite", Vector3.ZERO, null, 0.02)
		d.box(Vector3(0.7, 0.03, 0.03), at + Vector3(0, tall * 0.5 - 0.35 - bay * 0.32, 0.03), "black_glass", Vector3.ZERO, null, 0.008)
	for slot in 7:
		d.box(Vector3(1.0, 0.035, 0.03), at + Vector3(0, -tall * 0.5 + 0.35 + slot * 0.09, 0), "graphite", Vector3.ZERO, null, 0.01)
	d.box(Vector3(0.2, 0.12, 0.02), at + Vector3(-0.42, 0.0, 0), "brass", Vector3.ZERO, null, 0.008)


## An altar of stacked cases with a set that still receives something.
static func shrine(d: Diorama, who: String) -> void:
	d.light({"sky": "#17120F", "ambient": ["#A08A70", 0.28], "key": ["#FFCB8A", 0.7, Vector3(-60, 20, 0)],
		"rim": ["#7A6FA0", 1.3, Vector3(-18, 188, 0)], "fog": ["#33261C", 0.04], "haze": 0.05, "env": "mainframe"})
	d.floor_plane(Diorama.surface("concrete", 0.3, Color("#6B5D4E")))
	for i in 3:
		d.box(Vector3(3.6 - i * 0.75, 0.3, 1.9 - i * 0.4), Vector3(0.45, 0.15 + i * 0.3, -1.6), ["putty_dark", "putty", "yellowed"][i], Vector3.ZERO, null, 0.04)
		for vent in 8:
			d.box(Vector3(0.18, 0.03, 0.02), Vector3(0.45 - 0.85 + vent * 0.243, 0.15 + i * 0.3, -0.64 - i * 0.2), "graphite", Vector3.ZERO, null, 0.008)
	var set_piece := d.group(Vector3(0.45, 0.9, -1.6))
	d.prop("crt_tv", Vector3.ZERO, 3.1, 0, set_piece)
	d.lamp(Vector3(0.45, 1.7, -0.5), "#FFC068", 2.2, 4.0)
	d.ring(1.0, 0.05, Vector3(0.45, 1.75, -2.25), "brass", Vector3(90, 0, 0))
	for i in 12:
		var a := TAU * i / 12.0
		d.box(Vector3(0.05, 0.34, 0.03), Vector3(0.45 + cos(a) * 1.18, 1.75 + sin(a) * 1.18, -2.25), "brass", Vector3(0, 0, rad_to_deg(a) - 90), null, 0.01)
	d.box(Vector3(34, 9, 0.2), Vector3(0.4, 4.5, -2.9), "graphite")
	for side: float in [-1.0, 1.0]:
		for i in 4:
			d.sag(Vector3(0.45 + side * (0.5 + i * 0.5), 4.5, -2.4 + i * 0.1), Vector3(0.45 + side * (0.62 + i * 0.06), 1.1, -2.1), -0.12 - i * 0.05, 0.03, ["oxblood", "rubber", "brass", "ribbon"][i])
	var flames: Array[OmniLight3D] = []
	for spot: Vector3 in [Vector3(-0.95, 0.3, -0.85), Vector3(-0.7, 0.3, -0.72), Vector3(-1.1, 0.0, -0.45), Vector3(1.75, 0.3, -0.8), Vector3(2.0, 0.0, -0.5), Vector3(1.6, 0.0, -0.35)]:
		var tall := 0.16 + absf(spot.x) * 0.12
		d.cyl(0.055, tall, spot + Vector3(0, tall * 0.5, 0), "bone")
		d.ball(0.028, spot + Vector3(0, tall + 0.045, 0), "led_amber", null, 1.9)
		flames.append(d.lamp(spot + Vector3(0, tall + 0.1, 0.05), "#FF9A3C", 0.55, 1.5))
	d.animate(func(t: float) -> void:
		for i in flames.size():
			flames[i].light_energy = 0.55 + 0.16 * sin(t * (5.0 + i) + i * 2.0) * sin(t * 2.3 + i))
	for i in 5:
		d.box(Vector3(0.3, 0.03, 0.3), Vector3(-0.1 + i * 0.27, 0.62 + (i % 2) * 0.03, -0.98), ["graphite", "teal", "oxblood", "putty", "graphite"][i], Vector3(0, i * 23, 0), null, 0.01)
	d.add_hero(who, Vector3(-1.4, 0, 0.75), true, 26.0)
	d.motes(Color(1.0, 0.8, 0.5, 0.5), 80, Vector3(0, 0.05, 0))
	d.look_from(Vector3(-0.2, 1.7, 7.4), Vector3(0.05, 1.65, -1.0), 36, SHIFT, 12.0)


## Shelves of tapes going back further than the light does.
static func archive(d: Diorama, who: String) -> void:
	d.light({"sky": "#1C1914", "ambient": ["#B7A98C", 0.5], "key": ["#FFE0B0", 2.2, Vector3(-52, 26, 0)],
		"rim": ["#86A3A8", 1.2, Vector3(-24, 205, 0)], "fog": ["#33291C", 0.05], "haze": 0.02, "env": "motherboard"})
	d.floor_plane(Diorama.surface("wood_bench", 0.3, Color("#B79F80")))
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	for side: float in [-1.0, 1.0]:
		for bay in 4:
			_shelf(d, Vector3(0.35 + side * 2.0, 0, -0.6 - bay * 1.75), side, rng)
	for side_bay in 5:
		_shelf(d, Vector3(3.9 + side_bay * 1.75, 0, -1.6), 0.0, rng)
	for i in 3:
		d.prop("hanging_lamp", Vector3(0.35, 3.1, -0.8 - i * 2.4), 1.1)
		d.beam(Vector3(0.35, 3.4, -0.8 - i * 2.4), Vector3(0.35, 0, -0.8 - i * 2.4), "#FFD08A", 16.0 - i * 3.0, 44.0, 7.0)
	d.box(Vector3(1.3, 0.75, 0.8), Vector3(0.75, 0.38, -0.55), "putty_dark", Vector3(0, -12, 0), null, 0.03)
	d.prop("film_projector", Vector3(0.7, 0.75, -0.55), 2.1, 120)
	for i in 4:
		d.box(Vector3(0.36, 0.07, 0.24), Vector3(1.15, 0.79 + i * 0.072, -0.6), ["graphite", "oxblood", "teal", "putty"][i], Vector3(0, i * 9 - 12, 0), null, 0.012)
	for i in 6:
		d.box(Vector3(0.3, 0.004, 0.42), Vector3(-0.3 + rng.randf() * 1.4, 0.01 + i * 0.002, 0.5 + rng.randf() * 0.7), "paper", Vector3(0, rng.randf() * 180, 0), null, 0.002)
	d.add_hero(who, Vector3(-0.95, 0, 0.55), true, 18.0)
	d.motes(Color(1.0, 0.9, 0.7, 0.6), 130)
	d.look_from(Vector3(-0.1, 1.75, 7.3), Vector3(0.15, 1.65, -1.0), 36, SHIFT, 9.5)


static func _shelf(d: Diorama, at: Vector3, side: float, rng: RandomNumberGenerator) -> void:
	# `side` 0 is a shelf that faces the camera.
	var into := d.group(at, Vector3(0, -90 if side == 0.0 else 0, 0))
	side = -1.0 if side == 0.0 else side
	for post: float in [-0.8, 0.8]:
		d.box(Vector3(0.62, 3.5, 0.06), Vector3(0, 1.75, post), "dark_steel", Vector3.ZERO, into, 0.01)
	for level in 6:
		d.box(Vector3(0.6, 0.04, 1.6), Vector3(0, 0.2 + level * 0.62, 0), "dark_steel", Vector3.ZERO, into, 0.01)
		var z := -0.7
		while z < 0.68:
			var wide := rng.randf_range(0.07, 0.17)
			var tall := rng.randf_range(0.36, 0.5)
			if rng.randf() < 0.86:
				var colour: String = ["putty", "bone", "graphite", "oxblood", "teal", "yellowed", "putty_dark", "sepia"][rng.randi() % 8]
				d.box(Vector3(0.42, tall, wide), Vector3(-side * 0.06, 0.22 + level * 0.62 + tall * 0.5, z + wide * 0.5), colour, Vector3.ZERO, into, 0.012)
				if wide > 0.1:
					d.box(Vector3(0.01, tall * 0.4, wide * 0.7), Vector3(-side * 0.275, 0.24 + level * 0.62 + tall * 0.55, z + wide * 0.5), "label", Vector3.ZERO, into, 0.002)
			z += wide + 0.012


## Something large that has not been told to stop.
static func machine(d: Diorama, who: String) -> void:
	d.light({"sky": "#161814", "ambient": ["#9AA08C", 0.3], "key": ["#FFE3B5", 1.7, Vector3(-46, 30, 0)],
		"rim": ["#E8894F", 1.2, Vector3(-34, 200, 0)], "fog": ["#26261E", 0.035], "haze": 0.03, "env": "mainframe"})
	d.floor_plane(Diorama.surface("dark_steel", 0.4))
	d.box(Vector3(3.7, 3.7, 1.4), Vector3(0.75, 1.95, -2.0), "putty", Vector3.ZERO, null, 0.08)
	d.box(Vector3(3.9, 0.24, 1.6), Vector3(0.75, 0.12, -2.0), "graphite", Vector3.ZERO, null, 0.04)
	d.box(Vector3(3.3, 1.5, 0.06), Vector3(0.75, 2.85, -1.3), "graphite", Vector3.ZERO, null, 0.03)
	var reels: Array[Node3D] = []
	for i in 2:
		var reel := d.group(Vector3(-0.05 + i * 1.6, 2.85, -1.22))
		d.cyl(0.6, 0.05, Vector3.ZERO, "smoke", Vector3(90, 0, 0), reel)
		d.cyl(0.44 - i * 0.12, 0.08, Vector3.ZERO, "sepia", Vector3(90, 0, 0), reel)
		d.cyl(0.13, 0.13, Vector3.ZERO, "steel", Vector3(90, 0, 0), reel)
		for spoke in 3:
			d.box(Vector3(0.07, 0.42, 0.03), Vector3(0, 0.36, 0.05).rotated(Vector3.BACK, TAU * spoke / 3.0), "bone", Vector3(0, 0, 120 * spoke), reel, 0.01)
		reels.append(reel)
	d.box(Vector3(1.1, 0.66, 0.05), Vector3(0.1, 1.62, -1.29), "black_glass", Vector3.ZERO, null, 0.03)
	d.screen(Vector2(1.0, 0.56), Vector3(0.1, 1.62, -1.258), "green", "data")
	var lights := []
	for row in 4:
		for col in 7:
			lights.append(d.ball(0.035, Vector3(1.02 + col * 0.17, 1.38 + row * 0.16, -1.28), ["led_red", "led_amber", "led_green"][(row * 3 + col) % 3]))
	for i in 3:
		var dial := d.group(Vector3(-0.35 + i * 0.5, 0.82, -1.28))
		d.cyl(0.18, 0.05, Vector3.ZERO, "brass", Vector3(90, 0, 0), dial)
		d.cyl(0.15, 0.06, Vector3.ZERO, "paper", Vector3(90, 0, 0), dial)
		var needle := d.group(Vector3(0, 0, 0.04), Vector3.ZERO, dial)
		d.box(Vector3(0.015, 0.13, 0.01), Vector3(0, 0.05, 0), "oxblood", Vector3.ZERO, needle, 0.004)
		d.animate(func(t: float) -> void: needle.rotation.z = sin(t * (1.1 + i * 0.4)) * 0.5 + sin(t * 9.0 + i) * 0.04)
	d.animate(func(t: float) -> void:
		reels[0].rotation.z = -t * 1.4
		reels[1].rotation.z = -t * 1.9
		var step := int(t * 5.0)
		for i in lights.size():
			lights[i].visible = hash(i * 7 + step / 3) % 5 > 1)
	for i in 7:
		var tall := 3.0 + (i * 5 % 4) * 0.35
		d.box(Vector3(1.9, tall, 1.2), Vector3(3.9 + i * 2.05, tall * 0.5, -2.6 - i % 2 * 0.3), ["putty_dark", "putty", "graphite"][i % 3], Vector3.ZERO, null, 0.06)
	d.box(Vector3(34, 9, 0.2), Vector3(0, 4.5, -4.2), Diorama.surface("painted_metal_scratched", 0.3, Color("#57564C")))
	for i in 4:
		d.cable([Vector3(-1.05 + i * 0.12, 3.6, -1.7), Vector3(-1.7 - i * 0.1, 3.1, -1.4), Vector3(-1.75 - i * 0.12, 1.4, -1.3), Vector3(-1.3 + i * 0.1, 0.1, -0.6 + i * 0.2)], 0.055, ["rubber", "oxblood", "ribbon", "rubber"][i])
	d.box(Vector3(0.36, 0.2, 0.3), Vector3(1.95, 0.82, -1.2), "orange", Vector3.ZERO, null, 0.05)
	d.lamp(Vector3(0.1, 1.7, -0.6), "#A7D98A", 0.8, 2.4)
	d.add_hero(who, Vector3(-1.35, 0, 0.6), true, 22.0)
	d.motes(Color(1.0, 0.9, 0.7, 0.4))
	d.look_from(Vector3(-0.4, 1.55, 7.6), Vector3(0.15, 1.85, -1.0), 36, SHIFT, 12.0)


## A small public meeting.
static func crowd(d: Diorama, who: String) -> void:
	d.light({"sky": "#221B15", "ambient": ["#B7A283", 0.45], "key": ["#FFDCA8", 2.0, Vector3(-44, 40, 0)],
		"rim": ["#D9825A", 1.8, Vector3(-22, 200, 0)], "fog": ["#4A3826", 0.045], "haze": 0.03, "env": "junkyard"})
	d.floor_plane(Diorama.surface("concrete", 0.3, Color("#8F7B63")))
	d.prop("plastic_crate", Vector3(0.95, 0, -1.7), 3.4, 6)
	var speaker := _little(d, Vector3(0.95, 0.9, -1.7), 0.85, "yellowed", "amber", -14)
	d.box(Vector3(0.05, 0.55, 0.05), Vector3(0.45, 1.2, -1.35), "steel", Vector3(0, 0, -8), null, 0.01)
	d.ball(0.07, Vector3(0.49, 1.5, -1.33), "rubber")
	for i in 18:
		d.sag(Vector3(-3.2 + i * 0.78, 3.65 + sin(i * 1.9) * 0.1, -2.4), Vector3(-2.42 + i * 0.78, 3.65 + sin((i + 1) * 1.9) * 0.1, -2.4), 0.12, 0.012, "rubber")
		d.ball(0.05, Vector3(-2.8 + i * 0.78, 3.5, -2.4), "led_amber")
	for i in 13:
		d.box(Vector3(1.3, 2.2 + (i * 37 % 13) * 0.14, 0.8), Vector3(-3.6 + i * 1.45, 1.1, -4.4), ["putty_dark", "rust", "graphite"][i % 3], Vector3(0, i * 7 - 18, 0), null, 0.05)
	var bodies: Array[Node3D] = [speaker]
	var spots := [Vector3(-0.25, 0, -1.15), Vector3(0.35, 0, -0.45), Vector3(1.9, 0, -0.75), Vector3(2.3, 0, -1.6), Vector3(-0.8, 0, -2.0), Vector3(1.25, 0, 0.15), Vector3(0.05, 0, 0.5)]
	for i in spots.size():
		var at: Vector3 = spots[i]
		# They listen, but half of them have noticed you.
		var turn: float = rad_to_deg(atan2(speaker.position.x - at.x, speaker.position.z - at.z)) if i % 2 else [-38.0, 0.0, -24.0, 0.0, 30.0, 0.0, -52.0][i]
		bodies.append(_little(d, at, 0.55 + (i * 29 % 10) * 0.035, ["putty", "teal", "graphite", "bone", "oxblood", "putty_dark", "yellowed"][i], ["amber", "green", "white"][i % 3], turn))
	d.animate(func(t: float) -> void:
		for i in bodies.size():
			var hop := maxf(0.0, sin(t * (2.0 + i * 0.13) + i * 1.7)) * (0.05 if i > 0 else 0.03)
			bodies[i].get_child(0).position.y = hop
			bodies[i].get_child(0).rotation.z = sin(t * 1.3 + i) * 0.05)
	d.add_hero(who, Vector3(-1.45, 0, 0.75), true, 16.0)
	d.motes(Color(1.0, 0.85, 0.6, 0.45))
	d.look_from(Vector3(-0.2, 1.75, 7.6), Vector3(0.1, 1.45, -0.8), 36, SHIFT, 12.0)


## A small person: a monitor on short legs.
static func _little(d: Diorama, at: Vector3, tall: float, shell: String, glow: String, turn: float) -> Node3D:
	var base := d.group(at, Vector3(0, turn, 0))
	var body := d.group(Vector3.ZERO, Vector3.ZERO, base)
	d.box(Vector3(tall * 0.95, tall * 0.72, tall * 0.75), Vector3(0, tall * 0.62, 0), shell, Vector3.ZERO, body, tall * 0.07)
	d.box(Vector3(tall * 0.78, tall * 0.55, 0.03), Vector3(0, tall * 0.64, tall * 0.37), "black_glass", Vector3.ZERO, body, 0.02)
	d.screen(Vector2(tall * 0.72, tall * 0.5), Vector3(0, tall * 0.64, tall * 0.37 + 0.02), glow, "face", Vector3.ZERO, body)
	for side: float in [-1.0, 1.0]:
		d.cyl(tall * 0.07, tall * 0.28, Vector3(side * tall * 0.24, tall * 0.13, 0), "graphite", Vector3.ZERO, base)
		d.box(Vector3(tall * 0.2, tall * 0.08, tall * 0.3), Vector3(side * tall * 0.24, tall * 0.04, tall * 0.05), "rubber", Vector3.ZERO, base, 0.02)
	for slot in 5:
		d.box(Vector3(tall * 0.5, tall * 0.025, 0.02), Vector3(0, tall * (0.5 + slot * 0.07), -tall * 0.375), "graphite", Vector3.ZERO, body, 0.004)
	d.cyl(0.01, tall * 0.4, Vector3(tall * 0.3, tall * 1.15, 0), "steel", Vector3(0, 0, -14), body)
	return base
