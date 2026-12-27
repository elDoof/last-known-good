class_name DesktopIcon
extends Button
## A program on the desktop: click to run it, drag to move it.

signal dropped(icon: DesktopIcon)

const CELL := Vector2(136, 128)
const PICTURE := 72.0
const DRAG_START := 8.0

var id := ""
var badge := 0
var _grab := Vector2.INF
var _is_dragging := false
var _badge_label: Label
var _badge_box: PanelContainer
var _picture: TextureRect


static func make(program: String) -> DesktopIcon:
	var icon := DesktopIcon.new()
	icon.id = program
	icon._build()
	return icon


## The grid the icons stand on. Wider when the text is, so that names stay apart.
static func cell() -> Vector2:
	return Vector2(Apps.roomy(CELL.x), CELL.y)


## Takes up one cell, whatever size that is now.
func fit() -> void:
	custom_minimum_size = cell()
	size = cell()
	_picture.position = Vector2((cell().x - PICTURE) * 0.5, 8)


func _build() -> void:
	for state: String in ["normal", "pressed", "disabled"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())
	var glow := BevelBox.make(BevelBox.Look.FLAT, Color(UI.PUTTY_LIGHT, 0.16), 0.0)
	glow.outline = 0.0
	add_theme_stylebox_override("hover", glow)
	_picture = UI.icon_rect(Apps.icon_of(id), PICTURE)
	if id == "readme":
		_picture.texture = DeskText.page_icon()
		_picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picture.size = Vector2(PICTURE, PICTURE)
	add_child(_picture)
	fit()
	var plate := PanelContainer.new()
	var ink := BevelBox.make(BevelBox.Look.FLAT, Color(UI.INK, 0.82), 0.0, Vector2(7, 1))
	ink.outline = 0.0
	plate.add_theme_stylebox_override("panel", ink)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.add_child(UI.label(Apps.title_of(id), 20, UI.PUTTY_LIGHT, "medium"))
	add_child(plate)
	plate.set_anchors_preset(Control.PRESET_CENTER_TOP)
	plate.grow_horizontal = Control.GROW_DIRECTION_BOTH
	plate.offset_top = 86
	_build_badge()
	Tips.attach(self, Tips.simple(Apps.title_of(id), Apps.LIST[id][2]))
	mouse_entered.connect(func() -> void: Audio.play("ui_hover"))


func _build_badge() -> void:
	_badge_box = PanelContainer.new()
	_badge_box.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.FLAT, UI.OXBLOOD, 0.0, Vector2(8, 0)))
	_badge_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_badge_label = UI.label("", 20, UI.PAPER, "bold")
	_badge_box.add_child(_badge_label)
	_badge_box.position = Vector2(90, 2)
	add_child(_badge_box)
	set_badge(0)


## A number on the corner: unread mail, unread files.
func set_badge(count: int) -> void:
	badge = count
	_badge_label.text = str(count)
	_badge_box.visible = count > 0


func set_picture(name: String) -> void:
	_picture.texture = UI.icon(name)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_grab = get_global_mouse_position() - global_position
			_is_dragging = false
		elif _is_dragging:
			_is_dragging = false
			_grab = Vector2.INF
			modulate.a = 1.0
			z_index = 0
			dropped.emit(self)
			# Swallow the release, or the button would also count it as a click. Disabling clears its press.
			accept_event()
			disabled = true
			set_deferred("disabled", false)
		else:
			_grab = Vector2.INF
	elif event is InputEventMouseMotion and _grab != Vector2.INF:
		var target := get_global_mouse_position() - _grab
		if not _is_dragging and target.distance_to(global_position) > DRAG_START:
			_is_dragging = true
			modulate.a = 0.75
			z_index = 5
			Game.main.tips.clear()
			Audio.play("card_pick")
		if _is_dragging:
			global_position = target

