class_name HardwareInstall
extends RefCounted
## The moment a new part goes in: a board drops into a slot, locks, and its light comes on. Used wherever
## hardware is gained. `play` opens the window; `board` builds the part itself for other scenes.

const SHELLS := {"common": "pcb_green", "uncommon": "pcb_navy", "rare": "graphite", "boss": "oxblood", "shop": "teal", "event": "lavender", "starter": "yellowed"}
const RARITY_NAMES := {"common": "Common part", "uncommon": "Uncommon part", "rare": "Rare part", "boss": "Boss part", "shop": "Vendor special", "event": "One of a kind", "starter": "Original equipment"}
const HOVER := Vector3(0, 2.35, 0)
const SEATED := Vector3(0, 0.62, 0)


## Shows one part being fitted, then calls `then`.
static func play(id: String, then := Callable()) -> OsWindow:
	Profile.see("hardware", id)
	var def := Content.hardware(id)
	var win := OsWindow.make("NEW HARDWARE FOUND", Vector2(1000, 0), "ui/info", false)
	var place := _bench()
	var part := board(place, id, HOVER)
	var view := DioramaView.make(place)
	view.custom_minimum_size = Vector2(940, 430)
	var frame := UI.panel("glass")
	frame.add_child(view)
	win.body.add_child(frame)
	win.body.add_child(describe(def))
	var go := UI.button("Carry on", func() -> void:
		win.close_window()
		if then.is_valid():
			then.call(), "primary")
	go.size_flags_horizontal = Control.SIZE_SHRINK_END
	win.body.add_child(go)
	# The picture is a large, obvious thing to click, so it carries on as well.
	frame.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			go.pressed.emit())
	win.open_modal(false)
	_seat(place, part)
	return win


## Name, rarity, effect and the line on the box.
static func describe(def: HardwareDef, width := 900.0) -> Control:
	var col := UI.column(4)
	var head := UI.row(14)
	head.add_child(UI.label(def.name, 38, UI.INK, "heavy"))
	var tag := UI.label(str(RARITY_NAMES.get(def.rarity, "Part")).to_upper(), 20, UI.RARITY_COLORS.get(def.rarity, UI.INK_SOFT).darkened(0.35), "mono")
	tag.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(tag)
	col.add_child(head)
	col.add_child(UI.rich(CardText.describe_hardware(def), 25, UI.INK, width))
	if def.flavor != "":
		col.add_child(UI.rich("[i]%s[/i]" % def.flavor, 21, UI.INK_SOFT, width))
	return col


## An expansion board with the part's picture on its label. The origin is the middle of the board.
static func board(d: Diorama, id: String, at: Vector3, into: Node3D = null) -> Node3D:
	var def := Content.hardware(id)
	var part := d.group(at, Vector3.ZERO, into)
	d.box(Vector3(2.1, 1.05, 0.05), Vector3.ZERO, SHELLS.get(def.rarity, "pcb_green"), Vector3.ZERO, part, 0.015)
	d.box(Vector3(0.05, 1.35, 0.32), Vector3(-1.08, 0.06, 0.05), "steel", Vector3.ZERO, part, 0.01)
	d.box(Vector3(1.0, 0.86, 0.1), Vector3(-0.42, 0.02, 0.06), "putty", Vector3.ZERO, part, 0.04)
	d.box(Vector3(0.88, 0.74, 0.02), Vector3(-0.42, 0.02, 0.112), "label", Vector3.ZERO, part, 0.006)
	d.picture(UI.icon("hardware/" + id), 0.62, Vector3(-0.42, 0.02, 0.128), Vector3.ZERO, part)
	for i in 3:
		d.box(Vector3(0.22, 0.3, 0.07), Vector3(0.32 + i * 0.28, 0.26, 0.05), "graphite", Vector3.ZERO, part, 0.01)
		d.cyl(0.055, 0.17, Vector3(0.3 + i * 0.2, -0.12, 0.1), ["copper", "steel", "teal"][i], Vector3.ZERO, part)
	d.box(Vector3(0.16, 0.12, 0.09), Vector3(0.93, -0.1, 0.05), "orange", Vector3.ZERO, part, 0.02)
	for i in 22:
		d.box(Vector3(0.045, 0.14, 0.062), Vector3(-0.62 + i * 0.066, -0.58, 0), "gold_pin", Vector3.ZERO, part, 0.004)
	d.box(Vector3(1.5, 0.12, 0.045), Vector3(0.07, -0.57, 0), SHELLS.get(def.rarity, "pcb_green"), Vector3.ZERO, part, 0.004)
	var led := d.ball(0.045, Vector3(0.93, 0.42, 0.05), "led_green", part)
	led.name = "power"
	led.visible = false
	return part


static func _bench() -> Diorama:
	var d := Diorama.new()
	d.light({"sky": "#1A1814", "ambient": ["#B5A88C", 0.45], "key": ["#FFE3B8", 2.6, Vector3(-46, 34, 0)],
		"rim": ["#7FA8B5", 1.8, Vector3(-22, 200, 0)], "fog": ["#2A2620", 0.01], "env": "motherboard"})
	d.box(Vector3(14, 0.12, 7), Vector3(0, -0.06, -0.8), Diorama.surface("pcb", 0.42))
	for i in 4:
		var z := 0.0 if i == 0 else -0.9 * i
		d.box(Vector3(1.9, 0.16, 0.22), Vector3(0.07, 0.08, z), "graphite" if i else "bone", Vector3.ZERO, null, 0.02)
		d.box(Vector3(1.6, 0.02, 0.06), Vector3(0.07, 0.165, z), "black_glass", Vector3.ZERO, null, 0.004)
	board(d, "starter_redline", Vector3(0, 0.62, -1.8)).get_node("power").visible = true
	for i in 9:
		d.box(Vector3(0.05, 0.6, 1.1), Vector3(-3.4 + i * 0.13, 0.3, -0.9), "steel", Vector3.ZERO, null, 0.01)
	for i in 5:
		d.cyl(0.15, 0.5, Vector3(2.3 + (i % 3) * 0.38, 0.25, -0.4 - (i / 3) * 0.5), ["teal", "graphite", "copper"][i % 3])
	d.box(Vector3(1.0, 0.12, 1.0), Vector3(3.6, 0.06, -1.9), "graphite", Vector3(0, 0, 0), null, 0.02)
	_case_wall(d)
	d.lamp(Vector3(-1.4, 2.4, 2.0), "#FFD9A0", 1.2, 6.0)
	d.look_from(Vector3(0.75, 2.5, 5.0), Vector3(0.0, 0.95, -0.2), 30)
	return d


## The side of the case behind the board: vents, a fan and a loom of cables.
static func _case_wall(d: Diorama) -> void:
	d.box(Vector3(16, 7, 0.1), Vector3(0, 3.2, -4.3), Diorama.surface("brushed_steel", 0.3, Color("#6E6A60")))
	for column in 2:
		for i in 9:
			d.box(Vector3(1.5, 0.08, 0.06), Vector3(-3.6 + column * 1.8, 1.0 + i * 0.24, -4.22), "black_glass", Vector3.ZERO, null, 0.02)
	d.ring(1.05, 0.1, Vector3(2.7, 2.0, -4.18), "graphite", Vector3(90, 0, 0))
	for i in 7:
		d.box(Vector3(0.34, 0.8, 0.03), Vector3(2.7, 2.0, -4.2) + Vector3(0, 0.52, 0).rotated(Vector3.BACK, TAU * i / 7.0), "bone", Vector3(0, 24, rad_to_deg(TAU * i / 7.0)), null, 0.02)
	d.cyl(0.24, 0.08, Vector3(2.7, 2.0, -4.12), "graphite", Vector3(90, 0, 0))
	for i in 4:
		d.sag(Vector3(-0.9 + i * 0.16, 4.4, -3.9), Vector3(0.7 + i * 0.12, 0.1, -3.4 + i * 0.1), 0.5, 0.045, ["orange", "teal", "graphite", "yellowed"][i])


static func _seat(d: Diorama, part: Node3D) -> void:
	var led: Node3D = part.get_node("power")
	if Settings.val("reduce_motion"):
		part.position = SEATED
		led.visible = true
		Audio.play("install")
		return
	part.rotation_degrees = Vector3(0, -26, 5)
	Audio.play("hardware_get")
	var tween := d.create_tween()
	tween.tween_property(part, "rotation_degrees", Vector3.ZERO, Settings.time(0.38)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(part, "position", Vector3(0, 1.3, 0), Settings.time(0.38)).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_interval(Settings.time(0.08))
	tween.tween_property(part, "position", SEATED, Settings.time(0.09)).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tween.tween_callback(func() -> void:
		Audio.play("install")
		d.shake(0.9)
		_dust(d))
	tween.tween_interval(Settings.time(0.16))
	tween.tween_callback(func() -> void:
		led.visible = true
		d.lamp(SEATED + Vector3(0.93, 0.42, 0.3), "#8FE86A", 1.6, 1.8)
		Audio.play("boot_beep"))


static func _dust(d: Diorama) -> void:
	for i in 14:
		var side := -1.0 if i % 2 else 1.0
		var speck := d.ball(randf_range(0.02, 0.05), Vector3(randf_range(-0.9, 0.9), 0.1, side * 0.1), "dust")
		var goal := speck.position + Vector3(randf_range(-0.5, 0.5), randf_range(0.1, 0.5), side * randf_range(0.3, 0.9))
		var tween := speck.create_tween()
		tween.tween_property(speck, "position", goal, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tween.parallel().tween_property(speck, "scale", Vector3.ZERO, 0.4)
		tween.tween_callback(speck.queue_free)
