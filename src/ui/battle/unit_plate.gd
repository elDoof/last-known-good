class_name UnitPlate
extends Control
## What floats around one unit: intent above, Integrity and statuses below, damage preview while aiming.
## Shows the values from played-back events, which can trail the rules by a moment.

const BAR := Vector2(190, 20)
const LAG_FLASH := 0.3
const SIGN_GAP := 10.0  ## Between a rack and a sign that had to move below it.
const OWN_PANELS := 3   ## More statuses than this share one panel of the tooltip.

var uid := 0
var hp := 1
var max_hp := 1
var firewall := 0
var statuses := {}
var is_target := false
var _unit: Unit
var _shown_hp := 1.0
var _trail_hp := 1.0
var _preview := {}
var bar: Control  ## What arrow keys and the controller select.
var _intents: HBoxContainer
var _plan: Array = []  ## What the signs show.
var _status_row: HFlowContainer
var _name: Label
var _head := Vector2.ZERO
var _foot := Vector2.ZERO
var _area := Rect2()


static func make(unit: Unit) -> UnitPlate:
	var plate := UnitPlate.new()
	plate._unit = unit
	plate.uid = unit.uid
	plate._build()
	plate.sync()
	plate._shown_hp = unit.hp
	plate._trail_hp = unit.hp
	return plate


func _build() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar = Control.new()
	bar.custom_minimum_size = Vector2(_bar_width(), BAR.y + 12)
	bar.size = bar.custom_minimum_size
	bar.draw.connect(_draw_bar)
	add_child(bar)
	Tips.attach(bar, _unit_tips)
	FocusRing.attach(bar)
	_intents = UI.row(8)
	_intents.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(_intents)
	_status_row = HFlowContainer.new()
	_status_row.add_theme_constant_override("h_separation", 4)
	_status_row.add_theme_constant_override("v_separation", 2)
	_status_row.alignment = FlowContainer.ALIGNMENT_CENTER
	_status_row.custom_minimum_size.x = _bar_width() + 40
	add_child(_status_row)
	_name = UI.label(_unit.name, 20, UI.PUTTY_LIGHT, "bold")
	_name.add_theme_color_override("font_outline_color", UI.INK)
	_name.add_theme_constant_override("outline_size", 8)
	_name.visible = false
	add_child(_name)


func _bar_width() -> float:
	return {"boss": 420.0, "elite": 260.0}.get(_unit.tier() if not _unit.is_player else "", BAR.x)


## Called every frame with where the model is on screen. Signs keep clear of the `taken` parts of the screen.
func place(area: Rect2, head: Vector2, foot: Vector2, taken: Array[Rect2] = []) -> void:
	_area = area
	_head = head
	_foot = foot
	bar.position = Vector2(foot.x - bar.size.x * 0.5, foot.y + 12).round()
	_status_row.position = Vector2(foot.x - _status_row.size.x * 0.5, foot.y + 48).round()
	_intents.reset_size()
	var lift := sin(Time.get_ticks_msec() * 0.0022 + uid) * 3.0 if not Settings.val("reduce_motion") else 0.0
	_intents.position = _clear_of(Vector2(head.x - _intents.size.x * 0.5, maxf(76.0, head.y - _intents.size.y - 16 + lift)), taken).round()
	_name.reset_size()
	_name.position = Vector2(foot.x - _name.size.x * 0.5, foot.y - 18).round()


func _clear_of(spot: Vector2, taken: Array[Rect2]) -> Vector2:
	for box in taken:
		if box.intersects(Rect2(spot, _intents.size)):
			return Vector2(spot.x, box.end.y + SIGN_GAP)
	return spot


func area() -> Rect2:
	return _area.merge(Rect2(bar.position, bar.size)).grow(14)


## Copies the real values. Used at the start and when playback has caught up.
func sync() -> void:
	hp = _unit.hp
	max_hp = _unit.max_hp
	firewall = _unit.firewall
	statuses = _unit.statuses.duplicate()
	_refresh_statuses()
	bar.queue_redraw()


func set_status(id: String, total: int) -> void:
	if total == 0:
		statuses.erase(id)
	else:
		statuses[id] = total
	_refresh_statuses()


func _refresh_statuses() -> void:
	UI.clear(_status_row)
	for id: String in statuses:
		if int(statuses[id]) == 0:
			continue
		var chip := UI.row(1)
		var icon := UI.icon_rect("status/" + id, 30)
		chip.add_child(icon)
		var text := "%d/%d" % [statuses[id], _unit.lag_limit()] if id == "lag" and not _unit.is_player else str(statuses[id])
		var label := UI.label(text, 19, UI.PAPER, "bold")
		label.add_theme_color_override("font_outline_color", UI.INK)
		label.add_theme_constant_override("outline_size", 7)
		chip.add_child(label)
		_status_row.add_child(chip)
		Tips.attach(chip, [Glossary.status_entry(id, int(statuses[id]))])


# --- Intents ----------------------------------------------------------------------------------------

func show_intents(list: Array) -> void:
	_plan = list
	UI.clear(_intents)
	for intent: Dictionary in list:
		var chip := UI.row(2)
		chip.add_child(UI.icon_rect("ui/intent_" + str(intent.kind), 46))
		if intent.kind in ["attack", "attack_flat"] or (int(intent.get("n", 0)) > 0 and intent.kind in ["firewall", "heal", "lag"]):
			var times := int(intent.get("times", 1))
			var text := str(int(intent.n)) + ("×%d" % times if times > 1 else "")
			var label := UI.label(text, 30, UI.PAPER, "heavy")
			label.add_theme_color_override("font_outline_color", UI.INK)
			label.add_theme_constant_override("outline_size", 10)
			chip.add_child(label)
		_intents.add_child(chip)
		Tips.attach(chip, [_intent_entry(intent)])


func hide_intents() -> void:
	show_intents([])


static func _intent_entry(intent: Dictionary) -> Dictionary:
	return {"title": str(intent.get("name", "")), "body": _intent_text(intent), "icon": "ui/intent_" + str(intent.kind)}


static func _intent_text(intent: Dictionary) -> String:
	var n := int(intent.get("n", 0))
	var times := int(intent.get("times", 1))
	match str(intent.kind):
		"attack": return "Will attack for %d%s." % [n, " %d times" % times if times > 1 else ""]
		"attack_flat": return "Will take %d Integrity, ignoring Firewall." % (n * times)
		"firewall": return "Will gain Firewall."
		"buff": return "Will strengthen itself or its allies."
		"debuff": return "Will weaken you."
		"junk": return "Will add Junk to your deck."
		"summon": return "Will call for help."
		"heal": return "Will repair Integrity."
		"steal": return "Will steal from you."
		"charge": return "Is preparing something big."
		"lag": return "Will slow you down."
		"flee": return "Will leave the fight."
	return "Its plans are unclear."


func _unit_tips() -> Array:
	var out := [{"title": _unit.name, "body": "%d of %d Integrity." % [maxi(0, hp), max_hp] + (" %d Firewall." % firewall if firewall > 0 else "")}]
	if not _unit.is_player and _unit.def != null and _unit.def.desc != "":
		out[0]["flavor"] = _unit.def.desc
	return out + _plan.map(_intent_entry) + _status_entries()


func _status_entries() -> Array:
	var active := statuses.keys().filter(func(id: String) -> bool: return int(statuses[id]) != 0)
	var each := active.map(func(id: String) -> Dictionary: return Glossary.status_entry(id, int(statuses[id])))
	if each.size() <= OWN_PANELS:
		return each
	return [{"title": "", "body": "\n".join(each.map(func(e: Dictionary) -> String: return "[b]%s[/b] %s" % [e.title, e.body]))}]


# --- Bar --------------------------------------------------------------------------------------------

func set_preview(data: Dictionary) -> void:
	_preview = data
	bar.queue_redraw()


func set_target(on: bool) -> void:
	is_target = on
	_name.visible = on
	queue_redraw()


func _process(delta: float) -> void:
	var goal := float(maxi(0, hp))
	_shown_hp = move_toward(_shown_hp, goal, max_hp * delta * 6.0)
	_trail_hp = maxf(_shown_hp, move_toward(_trail_hp, goal, max_hp * delta * 0.55))
	bar.queue_redraw()
	if is_target:
		queue_redraw()


func _draw() -> void:
	if not is_target:
		return
	# Registration marks around the target, like a printer's crop.
	var r := _area.grow(16.0 + 3.0 * sin(Time.get_ticks_msec() * 0.008))
	const ARM := 26.0
	for corner: Array in [[r.position, 1, 1], [Vector2(r.end.x, r.position.y), -1, 1], [r.end, -1, -1], [Vector2(r.position.x, r.end.y), 1, -1]]:
		var p: Vector2 = corner[0]
		for pass_width: Array in [[9.0, UI.INK], [5.0, UI.ORANGE]]:
			draw_line(p, p + Vector2(ARM * corner[1], 0), pass_width[1], pass_width[0])
			draw_line(p, p + Vector2(0, ARM * corner[2]), pass_width[1], pass_width[0])


func _draw_bar() -> void:
	var width := bar.size.x
	var frame := Rect2(0, 6, width, BAR.y)
	var full := float(maxi(1, max_hp))
	bar.draw_rect(frame.grow(3), UI.INK)
	bar.draw_rect(frame, UI.GLASS)
	bar.draw_rect(Rect2(frame.position, Vector2(width * _trail_hp / full, BAR.y)), UI.PAPER)
	var fill := Color("#5F8F9C") if firewall > 0 else (Color("#6E9E57") if _unit.is_player else UI.OXBLOOD.lightened(0.12))
	var length := width * _shown_hp / full
	bar.draw_rect(Rect2(frame.position, Vector2(length, BAR.y)), fill)
	bar.draw_rect(Rect2(frame.position, Vector2(length, 4)), fill.lightened(0.35))
	_draw_preview(frame, full)
	var font := UI.font("bold")
	var text := "%d/%d" % [maxi(0, hp), max_hp]
	var at := Vector2(0, frame.position.y + 17)
	bar.draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, width, 19, 7, UI.INK)
	bar.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, width, 19, UI.PAPER)
	if firewall > 0:
		_draw_firewall(font)


func _draw_firewall(font: Font) -> void:
	var c := Vector2(-6, 16)
	bar.draw_colored_polygon(PackedVector2Array([c + Vector2(-23, -20), c + Vector2(23, -20), c + Vector2(23, 8), c + Vector2(0, 26), c + Vector2(-23, 8)]), UI.INK)
	bar.draw_colored_polygon(PackedVector2Array([c + Vector2(-19, -16), c + Vector2(19, -16), c + Vector2(19, 6), c + Vector2(0, 21), c + Vector2(-19, 6)]), UI.TEAL.lightened(0.12))
	bar.draw_string_outline(font, c + Vector2(-23, 7), str(firewall), HORIZONTAL_ALIGNMENT_CENTER, 46, 22, 6, UI.INK)
	bar.draw_string(font, c + Vector2(-23, 7), str(firewall), HORIZONTAL_ALIGNMENT_CENTER, 46, 22, UI.PAPER)


func _draw_preview(frame: Rect2, full: float) -> void:
	var lost := clampi(int(_preview.get("lost", 0)), 0, maxi(0, hp))
	var dodged := int(_preview.get("dodged", 0))
	if lost + dodged + int(_preview.get("damage", 0)) <= 0:
		return
	var from := frame.size.x * float(hp - lost) / full
	var blink := 0.65 + 0.35 * sin(Time.get_ticks_msec() * 0.012)
	bar.draw_rect(Rect2(from, frame.position.y, frame.size.x * lost / full, frame.size.y), Color(UI.AMBER, blink))
	var font := UI.font("heavy")
	var text := "LETHAL" if _preview.get("lethal", false) else "-%d" % lost
	if lost == 0:
		text = "DODGED" if dodged > 0 else "BLOCKED"
	bar.draw_string_outline(font, Vector2(0, -8), text, HORIZONTAL_ALIGNMENT_CENTER, frame.size.x, 28, 10, UI.INK)
	bar.draw_string(font, Vector2(0, -8), text, HORIZONTAL_ALIGNMENT_CENTER, frame.size.x, 28, UI.ORANGE if _preview.get("lethal", false) else UI.AMBER)
