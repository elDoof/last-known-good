class_name CardView
extends Control
## An interactive card. Renders CardFace once into a texture and moves it like a physical object.
## The control's own size is the card's footprint; `card_scale` 1.0 is 320x448.

signal pressed(view: CardView)
signal hovered(view: CardView)
signal unhovered(view: CardView)

const PAD := Vector2(32, 32)
const MAX_TILT := 0.34
const SPRING := 16.0

var inst: CardInst
var combat: Combat
var card_scale := 0.75
var tilt_enabled := true
var show_tips := true
var is_hovered := false
var _viewport: SubViewport
var _face: CardFace
var _sprite: TextureRect
var _shadow: TextureRect
var _material: ShaderMaterial
var _tilt := Vector2.ZERO
var _tilt_goal := Vector2.ZERO
var _kick := Vector2.ZERO


static func make(card: CardInst, scale_factor := 0.75, in_combat: Combat = null) -> CardView:
	var view := CardView.new()
	view.card_scale = scale_factor
	view._build()
	view.setup(card, in_combat)
	return view


## For previews of cards that are not in a deck (rewards, vendor, database).
static func make_def(id: String, upgraded := false, corrupted := false, scale_factor := 0.75) -> CardView:
	return make(CardInst.create(Content.card(id), -1, upgraded, corrupted), scale_factor)


func _build() -> void:
	custom_minimum_size = CardFace.SIZE * card_scale
	size = custom_minimum_size
	pivot_offset = size * 0.5
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var full := CardFace.SIZE + PAD * 2.0
	_viewport = SubViewport.new()
	_viewport.transparent_bg = true
	_viewport.disable_3d = true
	_viewport.size = Vector2i(full * clampf(card_scale * 2.0, 1.0, 2.0))
	_viewport.size_2d_override = Vector2i(full)
	_viewport.size_2d_override_stretch = true
	_viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	_viewport.gui_disable_input = true
	add_child(_viewport)
	_face = CardFace.new()
	_face.theme = UI.theme()
	_face.position = PAD
	_viewport.add_child(_face)
	_shadow = _layer(full)
	_shadow.modulate = Color(0.05, 0.04, 0.03, 0.38)
	_sprite = _layer(full)
	_material = ShaderMaterial.new()
	_material.shader = load("res://src/shaders/card.gdshader")
	_material.set_shader_parameter("margin", PAD / full)
	_sprite.material = _material
	mouse_entered.connect(_set_hover.bind(true))
	mouse_exited.connect(_set_hover.bind(false))
	focus_entered.connect(func() -> void:
		if not Controls.last_was_mouse:
			_set_hover(true))
	focus_exited.connect(_set_hover.bind(false))


func _layer(full: Vector2) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = _viewport.get_texture()
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.size = full * card_scale
	rect.position = -PAD * card_scale
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	add_child(rect)
	return rect


func setup(card: CardInst, in_combat: Combat = null) -> void:
	inst = card
	combat = in_combat
	refresh()


## Redraws the face. Call when costs, numbers or the hovered target change.
func refresh(target: Unit = null) -> void:
	_face.show_card(inst, combat, target)
	_material.set_shader_parameter("foil", 1.0 if inst.def.rarity == "rare" else 0.0)
	_material.set_shader_parameter("corrupt", 1.0 if inst.corrupted else 0.0)
	_viewport.render_target_update_mode = SubViewport.UPDATE_ONCE


func set_rim(color: Color) -> void:
	_material.set_shader_parameter("rim_color", color)


func set_dim(amount: float) -> void:
	_material.set_shader_parameter("dim", amount)


## Adds an impulse to the tilt, for cards that are dealt, snapped or bumped.
func kick(amount: Vector2) -> void:
	if not Settings.val("reduce_motion"):
		_kick += amount


func lean(goal: Vector2) -> void:
	_tilt_goal = goal


func play_dissolve(seconds := 0.45) -> Tween:
	var tween := create_tween()
	tween.tween_method(func(v: float) -> void: _material.set_shader_parameter("dissolve", v), 0.0, 1.0, Settings.time(seconds))
	_shadow.visible = false
	return tween


func _set_hover(on: bool) -> void:
	if on == is_hovered:
		return
	is_hovered = on
	if on:
		Audio.play("card_hover")
		hovered.emit(self)
		if show_tips and Game.main != null:
			Game.main.tips.open(self, tip_entries())
	else:
		_tilt_goal = Vector2.ZERO
		unhovered.emit(self)
		if Game.main != null:
			Game.main.tips.close(self)


func tip_entries() -> Array:
	var out := []
	if inst.corrupted:
		out.append(Glossary.entry("Corrupt"))
	for term: String in Glossary.terms_in(CardText.describe(inst, combat)):
		if out.all(func(e: Dictionary) -> bool: return e.title != term):
			out.append(Glossary.entry(term))
	if inst.is_task():
		out.append(Glossary.entry("Process" if inst.def.type == "process" else "Peripheral"))
	if inst.def.flavor != "":
		out.append({"title": "", "body": "", "flavor": inst.def.flavor})
	return out


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed or event.is_action_pressed("ui_accept"):
		pressed.emit(self)
		accept_event()


func _process(delta: float) -> void:
	if tilt_enabled and is_hovered and not Settings.val("reduce_motion"):
		var at := (get_local_mouse_position() / size - Vector2(0.5, 0.5)).clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))
		_tilt_goal = Vector2(at.y, -at.x) * MAX_TILT
	_kick = _kick.lerp(Vector2.ZERO, 1.0 - exp(-7.0 * delta))
	_tilt = _tilt.lerp(_tilt_goal + _kick, 1.0 - exp(-SPRING * delta))
	_material.set_shader_parameter("tilt", _tilt)
	var lift := 10.0 if is_hovered else 5.0
	_shadow.position = -PAD * card_scale + Vector2(lift * 0.7 - _tilt.y * 26.0, lift + _tilt.x * 20.0)
