class_name SlotRack
extends PanelContainer
## A rack of card slots: RAM (running tasks) or Storage (saved cards).

signal slot_pressed(uid: int)

const SLOT := Vector2(118, 74)

var kind := "ram"
var _title: Label
var _grid: HBoxContainer
var _slots := {}  ## Card uid: Button.


static func make(rack_kind: String) -> SlotRack:
	var rack := SlotRack.new()
	rack.kind = rack_kind
	rack._build()
	return rack


func _build() -> void:
	add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 3.0, Vector2(10, 7), 5.0))
	var column := UI.column(5)
	add_child(column)
	var head := UI.row(6)
	head.add_child(UI.icon_rect("ui/" + kind, 24))
	_title = UI.label("", 19, UI.INK, "mono")
	head.add_child(_title)
	column.add_child(head)
	Tips.attach(head, [Glossary.entry("RAM" if kind == "ram" else "Storage")])
	_grid = UI.row(6)
	column.add_child(_grid)


## Rebuilds the rack from the cards in it. `room` is the total size in slots.
func show_cards(cards: Array, room: int) -> void:
	var at := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var selected: Variant = _slots.find_key(at)
	var was_hidden := selected != null and not at.has_focus(true)
	UI.clear(_grid)
	_slots.clear()
	var used := 0
	for inst: CardInst in cards:
		var size_in_slots := int(inst.field("size")) if kind == "ram" else 1
		used += size_in_slots
		var slot := _make_slot(inst, size_in_slots)
		_slots[inst.uid] = slot
		_grid.add_child(slot)
	_title.text = "%s %d/%d" % ["RAM" if kind == "ram" else "STORAGE", used, room]
	for i in maxi(0, room - used):
		var empty := Panel.new()
		empty.custom_minimum_size = SLOT if room <= 4 else Vector2(SLOT.x * 0.6, SLOT.y)
		empty.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.PUTTY.darkened(0.42), 3.0))
		empty.mouse_filter = Control.MOUSE_FILTER_IGNORE
		empty.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_grid.add_child(empty)
	if _slots.has(selected):
		(_slots[selected] as Button).grab_focus(was_hidden)
	reset_size()


func _make_slot(inst: CardInst, span: int) -> Button:
	var button := Button.new()
	button.custom_minimum_size = Vector2(SLOT.x * span + 6 * (span - 1), SLOT.y)
	var color: Color = UI.TYPE_COLORS.get(inst.def.type, UI.PUTTY)
	button.add_theme_stylebox_override("normal", BevelBox.make(BevelBox.Look.RAISED, color, 3.0, Vector2(4, 4)))
	button.add_theme_stylebox_override("hover", BevelBox.make(BevelBox.Look.RAISED, color.lightened(0.15), 4.0, Vector2(4, 4)))
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.clip_contents = true
	var art := TextureRect.new()
	art.texture = CardFace.art_for(inst.def.id)
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.set_anchors_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 5
	art.offset_top = 5
	art.offset_right = -5
	art.offset_bottom = -27
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(art)
	var label := UI.label(inst.display_name(), 16, UI.PAPER, "bold")
	label.clip_text = true
	label.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	label.offset_left = 6
	label.offset_right = -6
	label.offset_top = -26
	button.add_child(label)
	if inst.def.type == "peripheral" and kind == "ram":
		var charges := UI.label(str(inst.charges), 24, UI.AMBER, "mono")
		charges.add_theme_color_override("font_outline_color", UI.INK)
		charges.add_theme_constant_override("outline_size", 8)
		charges.position = Vector2(button.custom_minimum_size.x - 30, 2)
		button.add_child(charges)
	button.pressed.connect(func() -> void: slot_pressed.emit(inst.uid))
	Tips.attach(button, func() -> Array: return _tips(inst))
	return button


func _tips(inst: CardInst) -> Array:
	var action := "Select to end this task." if kind == "ram" else "Select to load this card into your hand."
	var body := CardText.describe(inst)
	if inst.def.type == "peripheral" and kind == "ram":
		body += "\n%d charges left." % inst.charges
	return [{"title": inst.display_name(), "body": body, "icon": "ui/type_" + inst.def.type}, {"title": "", "body": action}]


## The filled slots, from left to right.
func slots() -> Array:
	return _slots.values()


func slot_center(uid: int) -> Vector2:
	if _slots.has(uid):
		var slot: Button = _slots[uid]
		return slot.global_position + slot.size * 0.5
	return global_position + size * 0.5


## Small jump when a task does its work.
func pulse(uid: int) -> void:
	if not _slots.has(uid):
		return
	var slot: Button = _slots[uid]
	slot.pivot_offset = slot.size * 0.5
	slot.modulate = Color(1.7, 1.6, 1.3)
	var tween := slot.create_tween()
	tween.tween_property(slot, "scale", Vector2(1.14, 1.14), Settings.time(0.06))
	tween.tween_property(slot, "scale", Vector2.ONE, Settings.time(0.14))
	tween.parallel().tween_property(slot, "modulate", Color.WHITE, Settings.time(0.2))
