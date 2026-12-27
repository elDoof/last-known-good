class_name BattleHud
extends Control
## The control panel around the fight: CPU, Heat, Overclock, piles, RAM, Storage and End turn.

signal end_turn_pressed
signal overclock_pressed
signal pile_pressed(kind: String)

const HEAT_SEGMENTS_MAX := 24
const SHADE_HEIGHT := 380.0
const SHADE_DEPTH := 0.82

var combat: Combat
var ram: SlotRack
var storage: SlotRack
var end_button: Button
var overclock_button: Button
var cpu := 0
var heat := 0
var _heat_shown := 0.0
var _cpu_dial: Control
var _gauge: Control
var _piles := {}
var _rule: PanelContainer
var _turn: Label


static func make(in_combat: Combat, region: Dictionary) -> BattleHud:
	var hud := BattleHud.new()
	hud.combat = in_combat
	hud._build(region)
	return hud


func _build(region: Dictionary) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build_shade()
	_build_left()
	_build_right()
	_build_racks()
	_build_rule(region)


func _corner(control: Control, right: bool, from_edge: float, from_bottom: float, dimensions: Vector2) -> void:
	control.anchor_top = 1.0
	control.anchor_bottom = 1.0
	control.anchor_left = 1.0 if right else 0.0
	control.anchor_right = control.anchor_left
	control.offset_top = -from_bottom
	control.offset_bottom = -from_bottom + dimensions.y
	control.offset_left = -from_edge if right else from_edge
	control.offset_right = control.offset_left + dimensions.x
	add_child(control)


## A shadow under the hand and the console, so that they lift off the floor of the scene.
func _build_shade() -> void:
	var fade := Gradient.new()
	fade.set_color(0, Color(UI.INK, 0.0))
	fade.set_color(1, Color(UI.INK, SHADE_DEPTH))
	var texture := GradientTexture2D.new()
	texture.gradient = fade
	texture.width = 4
	texture.fill_to = Vector2(0, 1)
	var shade := TextureRect.new()
	shade.texture = texture
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	shade.offset_top = -SHADE_HEIGHT
	add_child(shade)


func _build_left() -> void:
	_cpu_dial = Control.new()
	_cpu_dial.draw.connect(_draw_cpu)
	_corner(_cpu_dial, false, 104, 236, Vector2(150, 132))
	Tips.attach(_cpu_dial, [Glossary.entry("CPU")])
	FocusRing.attach(_cpu_dial)
	_gauge = Control.new()
	_gauge.draw.connect(_draw_gauge)
	_corner(_gauge, false, 26, 372, Vector2(62, 348))
	Tips.attach(_gauge, _heat_tips)
	FocusRing.attach(_gauge)
	overclock_button = UI.button("OVERCLOCK", func() -> void: overclock_pressed.emit(), "dark")
	_corner(overclock_button, false, 104, 94, Vector2(214, 56))
	Tips.attach(overclock_button, _overclock_tips)
	KeyCap.attach(overclock_button, "overclock")
	_add_pile("draw", "Draw pile", false, 262, 236)
	KeyCap.attach(_piles.draw, "view_draw")


func _build_right() -> void:
	end_button = UI.button("END TURN", func() -> void: end_turn_pressed.emit(), "primary")
	end_button.add_theme_font_size_override("font_size", UI.fs(30))
	_corner(end_button, true, 244, 112, Vector2(214, 74))
	KeyCap.attach(end_button, "end_turn")
	_add_pile("discard", "Discard pile", true, 244, 236)
	KeyCap.attach(_piles.discard, "view_discard")
	_add_pile("deleted", "Deleted cards", true, 136, 236)
	_turn = UI.label("", 20, UI.PUTTY, "mono")
	_turn.add_theme_color_override("font_outline_color", UI.INK)
	_turn.add_theme_constant_override("outline_size", 8)
	_corner(_turn, true, 244, 282, Vector2(214, 26))


func _add_pile(kind: String, label: String, right: bool, x: float, y: float) -> void:
	var button := UI.button("0", func() -> void: pile_pressed.emit(kind), "normal", "ui/%s_pile" % kind)
	button.add_theme_constant_override("icon_max_width", 44)
	button.add_theme_constant_override("h_separation", 6)
	button.vertical_icon_alignment = VERTICAL_ALIGNMENT_CENTER
	_corner(button, right, x, y, Vector2(98, 64))
	Tips.attach(button, Tips.simple(label, "Select to look through it."))
	_piles[kind] = button


func _build_racks() -> void:
	ram = SlotRack.make("ram")
	ram.position = Vector2(26, 148)
	add_child(ram)
	storage = SlotRack.make("storage")
	storage.anchor_left = 1.0
	storage.anchor_right = 1.0
	storage.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	storage.offset_right = -26
	storage.offset_top = 148
	add_child(storage)


func _build_rule(region: Dictionary) -> void:
	_rule = PanelContainer.new()
	_rule.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.INK, 0.0, Vector2(14, 6)))
	var row := UI.row(10)
	row.add_child(UI.label(str(region.get("name", "")), 19, UI.AMBER, "mono"))
	row.add_child(UI.label(str(region.get("rule", "")), 20, UI.PUTTY_LIGHT, "bold"))
	_rule.add_child(row)
	_rule.position = Vector2(26, 94)
	add_child(_rule)
	Tips.attach(_rule, Tips.simple(str(region.get("rule", "")), str(region.get("rule_text", ""))))
	FocusRing.attach(_rule)


# --- What keys and a controller can select, from left to right -----------------------------------------------

func left_stops() -> Array:
	return [_gauge, _cpu_dial, overclock_button, _piles.draw].filter(_is_on)


func right_stops() -> Array:
	return [_piles.discard, end_button, _piles.deleted].filter(_is_on)


func rack_stops() -> Array:
	return [_rule] + ram.slots() + storage.slots()


static func _is_on(control: Control) -> bool:
	return control.visible and not (control is Button and (control as Button).disabled)


# --- State ------------------------------------------------------------------------------------------

func pile_center(kind: String) -> Vector2:
	var button: Button = _piles[kind]
	return button.global_position + button.size * 0.5


func bump_pile(kind: String) -> void:
	var button: Button = _piles[kind]
	button.pivot_offset = button.size * 0.5
	var tween := button.create_tween()
	tween.tween_property(button, "scale", Vector2(1.12, 1.12), Settings.time(0.05))
	tween.tween_property(button, "scale", Vector2.ONE, Settings.time(0.1))


func set_heat(value: int) -> void:
	heat = value


func set_cpu(value: int) -> void:
	cpu = value
	_cpu_dial.queue_redraw()


## Reads everything that is not animated from the rules.
func sync(is_my_turn: bool) -> void:
	ram.show_cards(combat.tasks, combat.ram_max())
	storage.show_cards(combat.storage, combat.storage_max())
	(_piles.draw as Button).text = str(combat.draw_pile.size())
	(_piles.discard as Button).text = str(combat.discard_pile.size())
	(_piles.deleted as Button).text = str(combat.deleted_pile.size())
	(_piles.deleted as Button).visible = not combat.deleted_pile.is_empty()
	overclock_button.disabled = not is_my_turn or combat.can_overclock() != ""
	overclock_button.text = "OVERCLOCK +%d" % combat.overclock_heat()
	end_button.disabled = not is_my_turn
	end_button.text = "END TURN" if is_my_turn else "WAIT"
	_turn.text = "TURN %d" % combat.turn
	_cpu_dial.queue_redraw()


## Draws attention to End turn once nothing else can be done.
func suggest_end(on: bool) -> void:
	end_button.modulate = Color(1.18, 1.12, 1.0) if on else Color(0.88, 0.86, 0.84)


func _heat_tips() -> Array:
	var cap := combat.heat_cap()
	var out := [{"title": "Heat %d/%d" % [heat, cap], "body": Glossary.TERMS.Heat, "icon": "ui/heat"}, Glossary.entry("Overheat")]
	if heat >= cap:
		out.push_front({"title": "Over the limit", "body": "End your turn now and you take %d damage." % heat, "icon": "ui/heat", "color": UI.OXBLOOD})
	return out


func _overclock_tips() -> Array:
	var body := "Gain %d CPU and draw 1 card. Adds %d Heat. Each use in a fight costs %d Heat more." % [combat.overclock_cpu(), combat.overclock_heat(), Combat.OVERCLOCK_STEP]
	var reason := combat.can_overclock()
	if reason != "":
		body += "\n[b]%s[/b]" % reason
	return [{"title": "Overclock (%s)" % Controls.key_name("overclock"), "body": body, "icon": "ui/overclock"}]


func _process(delta: float) -> void:
	var before := _heat_shown
	_heat_shown = move_toward(_heat_shown, heat, delta * maxf(8.0, absf(heat - _heat_shown) * 7.0))
	if before != _heat_shown or heat >= combat.heat_cap():
		_gauge.queue_redraw()


# --- Drawing ----------------------------------------------------------------------------------------

func _draw_cpu() -> void:
	var r := Rect2(Vector2.ZERO, _cpu_dial.size)
	_cpu_dial.draw_style_box(BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 4.0, Vector2.ZERO, 6.0), r)
	var glass := r.grow_individual(-12, -12, -12, -34)
	_cpu_dial.draw_style_box(BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 4.0), glass)
	var font := UI.font("mono")
	var maximum := combat.cpu_max()
	var color := UI.AMBER if cpu > 0 else UI.AMBER.darkened(0.6)
	_cpu_dial.draw_string(font, Vector2(glass.position.x, glass.position.y + 64), str(cpu), HORIZONTAL_ALIGNMENT_CENTER, glass.size.x * 0.62, 66, color)
	_cpu_dial.draw_string(font, Vector2(glass.position.x + glass.size.x * 0.52, glass.position.y + 64), "/%d" % maximum, HORIZONTAL_ALIGNMENT_LEFT, -1, 33, UI.AMBER.darkened(0.35))
	_cpu_dial.draw_string(font, Vector2(14, r.size.y - 10), "CPU", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UI.INK)
	for i in mini(6, maxi(maximum, cpu)):
		var pin := Rect2(62 + i * 13, r.size.y - 25, 9, 14)
		_cpu_dial.draw_rect(pin.grow(1), UI.INK)
		_cpu_dial.draw_rect(pin, UI.AMBER if i < cpu else UI.PUTTY_DARK)


func _draw_gauge() -> void:
	var r := Rect2(Vector2.ZERO, _gauge.size)
	var cap := combat.heat_cap()
	var top := maxi(cap + 4, ceili(_heat_shown))
	_gauge.draw_style_box(BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 4.0, Vector2.ZERO, 6.0), r)
	var glass := r.grow_individual(-12, -12, -12, -58)
	_gauge.draw_style_box(BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 4.0), glass)
	var inner := glass.grow(-6)
	var step := inner.size.y / top
	var over := heat >= cap
	var pulse := 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.012)
	for i in top:
		var cell := Rect2(inner.position.x, inner.end.y - (i + 1) * step + 1.5, inner.size.x, step - 3.0)
		var lit := i + 0.5 < _heat_shown
		var hue := UI.AMBER.lerp(UI.ORANGE, clampf(float(i) / cap, 0.0, 1.0)) if i < cap else Color("#E23A22")
		if over and lit:
			hue = hue * pulse
			hue.a = 1.0
		_gauge.draw_rect(cell, hue if lit else Color(hue, 0.13))
	var limit_y := inner.end.y - cap * step
	_gauge.draw_line(Vector2(6, limit_y), Vector2(r.size.x - 6, limit_y), UI.INK, 6.0)
	_gauge.draw_line(Vector2(6, limit_y), Vector2(r.size.x - 6, limit_y), UI.ORANGE, 3.0)
	var font := UI.font("bold")
	_gauge.draw_string(font, Vector2(0, r.size.y - 32), "%d/%d" % [heat, cap], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 21, UI.OXBLOOD if over else UI.INK)
	_gauge.draw_string(UI.font("mono"), Vector2(0, r.size.y - 12), "HEAT", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, UI.INK)
