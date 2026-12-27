class_name HandFan
extends Control
## The hand of cards. Cards are moved by springs toward goals; dragging, clicking and controller all end in play_requested.

signal play_requested(uid: int, target: int)
signal save_requested(uid: int)
signal aim_changed(view: CardView, target: int)

const CARD_SCALE := 0.64
const HOVER_SCALE := 1.32
const SPACING := 198.0    ## A usual hand of five covers none of its text. Larger hands move closer together.
const AIM_LIFT := 190.0   ## How far above the bottom edge a picked card waits for its target.
const READY_LIFT := 214.0  ## The same for a card without a target. Any higher and it hides health bars.
const FOLLOW := 15.0
const CLICK_DISTANCE := 14.0

var pick_target := Callable()   ## (Vector2) -> unit uid or -1
var target_list := Callable()   ## () -> Array of unit uids, left to right
var reason_for := Callable()    ## (uid) -> "" when playable
var over_storage := Callable()  ## (Vector2) -> bool
var button_at := Callable()     ## (Vector2) -> the Button there, or null
var enabled := true
var combat: Combat
var views := {}  ## Card uid: CardView, for cards in hand.
var order: Array[int] = []
var draw_origin := Vector2.ZERO
var discard_origin := Vector2.ZERO
var held: CardView  ## The card being dragged or aimed.
var _aim_target := -1
var _press_at := Vector2.ZERO
var _by_mouse := false
var _dragging := false
var _hover_uid := -1
var _line: Control


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_line = Control.new()
	_line.set_anchors_preset(Control.PRESET_FULL_RECT)
	_line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_line.z_index = 30
	_line.draw.connect(_draw_line)
	add_child(_line)


# --- Contents ---------------------------------------------------------------------------------------

func add_card(inst: CardInst, from: Vector2) -> CardView:
	if views.has(inst.uid):
		return views[inst.uid]
	var view := make_view(inst, from)
	views[inst.uid] = view
	order.append(inst.uid)
	view.pressed.connect(_on_pressed)
	view.hovered.connect(func(v: CardView) -> void: _hover_uid = v.inst.uid)
	view.unhovered.connect(func(v: CardView) -> void:
		if _hover_uid == v.inst.uid:
			_hover_uid = -1)
	view.kick(Vector2(0.0, 0.7))
	return view


## A loose card for flying around; the caller owns it.
func make_view(inst: CardInst, from: Vector2) -> CardView:
	var view := CardView.make(inst, CARD_SCALE, combat)
	add_child(view)
	view.position = from - view.size * 0.5
	view.scale = Vector2.ONE * 0.3
	return view


## Takes a card out of the hand without freeing it.
func release_card(uid: int) -> CardView:
	var view: CardView = views.get(uid)
	if view == null:
		return null
	views.erase(uid)
	order.erase(uid)
	if held == view:
		_let_go()
	if _hover_uid == uid:
		_hover_uid = -1
	view.focus_mode = Control.FOCUS_NONE
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return view


func refresh() -> void:
	for uid: int in views:
		var view: CardView = views[uid]
		view.refresh(combat.unit(_aim_target) if view == held and _aim_target > 0 else null)
		var playable: bool = enabled and str(reason_for.call(uid)) == ""
		view.set_rim(Color(UI.AMBER, 0.9) if playable else Color(UI.AMBER, 0.0))
		view.set_dim(0.0 if playable or not enabled else 0.55)


# --- Layout -----------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	var count := order.size()
	var follow := 1.0 - exp(-FOLLOW * delta * maxf(1.0, float(Settings.val("game_speed"))))
	var spacing := minf(SPACING, (size.x - 860.0) / maxf(1.0, count))
	var hover_at := order.find(_hover_uid) if held == null else -1
	for i in count:
		var view: CardView = views[order[i]]
		if view == held:
			_move_held(view, follow)
			continue
		var from_middle := i - (count - 1) * 0.5
		var center := Vector2(size.x * 0.5 + from_middle * spacing, size.y - 134.0 + from_middle * from_middle * 2.6)
		var turn := deg_to_rad(from_middle * 2.1)
		var grow := 1.0
		view.z_index = i
		if hover_at == i:
			center.y = size.y - view.size.y * HOVER_SCALE * 0.5 - 10.0
			turn = 0.0
			grow = HOVER_SCALE
			view.z_index = 20
		elif hover_at >= 0:
			center.x += signf(i - hover_at) * 44.0 / maxf(1.0, absf(i - hover_at))
		_ease_to(view, center, turn, grow, follow)
	_line.queue_redraw()


func _ease_to(view: CardView, center: Vector2, turn: float, grow: float, follow: float) -> void:
	view.position = view.position.lerp(center - view.size * 0.5, follow)
	view.rotation = lerp_angle(view.rotation, turn, follow)
	view.scale = view.scale.lerp(Vector2.ONE * grow, follow)


func _move_held(view: CardView, follow: float) -> void:
	view.z_index = 25
	var mouse := get_local_mouse_position()
	if needs_target(view) and (not _by_mouse or mouse.y < size.y - 330.0):
		_ease_to(view, Vector2(size.x * 0.5, size.y - AIM_LIFT), 0.0, 1.16, follow)
		return
	if not _by_mouse:
		_ease_to(view, Vector2(size.x * 0.5, size.y - READY_LIFT), 0.0, 1.2, follow)
		return
	var before := view.position
	_ease_to(view, mouse, 0.0, 1.12, minf(1.0, follow * 1.6))
	var speed := (view.position - before) * 0.02
	view.lean(Vector2(-speed.y, speed.x).clamp(Vector2(-0.4, -0.4), Vector2(0.4, 0.4)))


static func needs_target(view: CardView) -> bool:
	return view.inst.field("target") == "enemy"


# --- Input ------------------------------------------------------------------------------------------

func _on_pressed(view: CardView) -> void:
	if not enabled or held != null:
		return
	var reason := str(reason_for.call(view.inst.uid))
	_by_mouse = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	if reason != "" and not _by_mouse:
		_refuse(view, reason)
		return
	hold(view)


## Picks a card up. With a controller this also selects the first target.
func hold(view: CardView) -> void:
	held = view
	_press_at = get_global_mouse_position()
	_dragging = _by_mouse
	Audio.play("card_pick")
	Game.main.tips.clear()
	var targets: Array = target_list.call()
	if needs_target(view) and not targets.is_empty() and (not _by_mouse or targets.size() == 1):
		_set_target(targets[0])
	else:
		_set_target(-1)


## Number keys: first press picks the card up, second press plays it.
func press_index(index: int) -> void:
	if index >= order.size() or not enabled:
		return
	var view: CardView = views[order[index]]
	if held == view:
		_try_play()
		return
	if held != null:
		cancel()
	var reason := str(reason_for.call(view.inst.uid))
	if reason != "":
		_refuse(view, reason)
		return
	_by_mouse = false
	hold(view)


func _refuse(view: CardView, reason: String) -> void:
	Audio.play("ui_error")
	view.kick(Vector2(0.0, 0.5))
	Game.main.toast(reason)


func cancel() -> void:
	if held == null:
		return
	_let_go()
	Audio.play("card_discard")


func _let_go() -> void:
	if held != null:
		held.lean(Vector2.ZERO)
	held = null
	_dragging = false
	_set_target(-1)
	aim_changed.emit(null, -1)


func _input(event: InputEvent) -> void:
	if held == null:
		return
	if OsWindow.any_open() or event.is_action_pressed("top_bar"):
		cancel()  # The window in front or the top bar gets the key or button.
		return
	if event is InputEventMouseMotion:
		_by_mouse = true
		_update_mouse_target()
	elif event is InputEventMouseButton:
		_handle_button(event)
	elif event.is_action_pressed("ui_cancel"):
		cancel()
		get_viewport().set_input_as_handled()
	else:
		_handle_keys(event)


## Keys and the controller go on where the mouse left off. If it points at nobody, the first press only finds a target.
func _handle_keys(event: InputEvent) -> void:
	var step := Controls.direction(event)
	var is_yes := event.is_action_pressed("ui_accept")
	if step == Vector2i.ZERO and not is_yes:
		return
	get_viewport().set_input_as_handled()
	var was_mouse := _by_mouse
	_by_mouse = false
	_dragging = false
	if was_mouse and needs_target(held) and _aim_target < 0:
		_cycle(1)
	elif is_yes:
		_try_play()
	elif step.x != 0:
		_cycle(step.x)


func _handle_button(event: InputEventMouseButton) -> void:
	if event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
		cancel()
		get_viewport().set_input_as_handled()
		return
	if event.button_index != MOUSE_BUTTON_LEFT:
		return
	get_viewport().set_input_as_handled()
	var button: Button = button_at.call(get_global_mouse_position()) if event.pressed else null
	if button != null:  # The card is in the way of the pointer, so the click is passed on.
		cancel()
		button.pressed.emit()
	elif event.pressed:
		_drop()
	elif _dragging:
		_dragging = false
		# A plain click leaves the card in hand, following the pointer, until the next click.
		if Settings.val("hold_to_drag") and get_global_mouse_position().distance_to(_press_at) > CLICK_DISTANCE:
			_drop()


func _drop() -> void:
	var at := get_global_mouse_position()
	if bool(over_storage.call(at)):
		var uid := held.inst.uid
		_let_go()
		save_requested.emit(uid)
	elif at.y > size.y - 300.0:
		cancel()
	else:
		_update_mouse_target()
		_try_play()


func _update_mouse_target() -> void:
	if needs_target(held):
		_set_target(int(pick_target.call(get_global_mouse_position())))


func _cycle(step: int) -> void:
	var targets: Array = target_list.call()
	if needs_target(held) and not targets.is_empty():
		_set_target(targets[posmod(targets.find(_aim_target) + step, targets.size())])
		Audio.play("ui_hover")


func _set_target(uid: int) -> void:
	if uid == _aim_target and held != null and uid >= 0:
		return
	_aim_target = uid
	if held != null:
		held.refresh(combat.unit(uid) if uid > 0 else null)
		aim_changed.emit(held, uid)


func _try_play() -> void:
	var view := held
	var uid := view.inst.uid
	var reason := str(reason_for.call(uid))
	if reason != "":
		_let_go()
		_refuse(view, reason)
		return
	if needs_target(view) and _aim_target < 0:
		if not _by_mouse:
			cancel()
		return
	var target := _aim_target
	_let_go()
	play_requested.emit(uid, target)


# --- Aiming line ------------------------------------------------------------------------------------

func _draw_line() -> void:
	if held == null or not needs_target(held):
		return
	var from := held.position + held.size * 0.5 - Vector2(0, held.size.y * 0.5)
	var to := get_local_mouse_position()
	if not _by_mouse or _aim_target > 0 and to.y > size.y - 330.0:
		if _aim_target < 0:
			return
		to = Game.main.current.unit_center(_aim_target)
	elif to.y > size.y - 330.0:
		return
	var bend := Vector2(lerpf(from.x, to.x, 0.25), minf(from.y, to.y) - 90.0)
	var hot := _aim_target > 0
	var color := UI.ORANGE if hot else UI.PUTTY
	const STEPS := 17
	var last := from
	for i in STEPS:
		var t := float(i + 1) / STEPS
		var p := from.bezier_interpolate(bend, bend, to, t)
		var dir := (p - last).normalized()
		if i < STEPS - 1:
			_segment(p, dir, lerpf(7.0, 13.0, t), color)
		else:
			_arrow_head(to, dir, color)
		last = p


## Tractor-feed dashes instead of a plain line.
func _segment(at: Vector2, dir: Vector2, wide: float, color: Color) -> void:
	var side := dir.orthogonal() * wide
	var along := dir * 9.0
	_line.draw_colored_polygon(PackedVector2Array([at - side * 1.35 - along * 1.35, at + side * 1.35 - along * 1.35, at + side * 1.35 + along * 1.35, at - side * 1.35 + along * 1.35]), UI.INK)
	_line.draw_colored_polygon(PackedVector2Array([at - side - along, at + side - along, at + side + along, at - side + along]), color)


func _arrow_head(at: Vector2, dir: Vector2, color: Color) -> void:
	var side := dir.orthogonal()
	for layer: Array in [[42.0, 34.0, UI.INK, 8.0], [34.0, 25.0, color, 0.0]]:
		var tip: Vector2 = at + dir * float(layer[3])
		_line.draw_colored_polygon(PackedVector2Array([tip, at - dir * layer[0] + side * layer[1], at - dir * layer[0] - side * layer[1]]), layer[2])
