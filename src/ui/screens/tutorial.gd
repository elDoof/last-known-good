class_name Tutorial
extends Control
## First-run hints for fights: one small note at a time, pointing at the thing it is about, when it matters.
## Never takes input away from the game. Each hint is shown once; the setting `show_tutorial` turns them off.

const FLAG := "hint_"
const WIDTH := 400.0
const GAP := 26.0
const EDGE := 16.0
const PAUSE := 0.7
const RUN_BAR := 80.0
const CORNER := 290.0      ## Everything above this height from the bottom is clear of the hand, the dials and the piles.
const PILE_TOP := 243.0     ## The same above the discard pile. Low enough to leave the plate of the last enemy in view.
const FAN_RISE := 42.0      ## How far a card in the fan stands above its own rectangle.
const PLAYER_SIDE := 372.0  ## Right of the player's plate and the draw pile.
const ENEMY_SIDE := 0.49    ## Share of the width that is usually clear of the enemies. Three of them stand further left, see _enemy_side.
const PLATE_GAP := 32.0     ## Between a note and the first health bar. The row of effects below it is a little wider than the bar.

## In order of importance: id, title, text. {name} is replaced by the key or button of that action.
## The conditions are in _is_due, the places in _anchor and _spot_for.
const HINTS := [
	["play", "Your hand", "Each card costs [b]CPU[/b], the number in its corner. Drag one onto an enemy, or click it and then click a target."],
	["intent", "What they are about to do", "The sign above an enemy is its next move. This one is going to hit you for about that much."],
	["firewall", "Firewall", "Blocks damage, then clears when your next turn starts. Put up as much as they are about to hit you for."],
	["end", "Out of CPU", "Unspent CPU is lost and the rest of your hand is discarded, so there is no point in saving up. End the turn: button or {end_turn}."],
	["overclock", "Overclock", "Once a turn: 2 more [b]CPU[/b] and a card, for 4 [b]Heat[/b]. It is a good deal, up to a point. Button or {overclock}."],
	["heat", "Mind the gauge", "If [b]Heat[/b] is at the orange line when your turn ends, you Overheat: that much damage, straight past Firewall. It cools a little each turn."],
	["ram", "Running in RAM", "Processes and peripherals stay and work every turn. Click one here to end it and free its slot."],
	["storage", "Storage", "Drag a card here to keep it, even after the fight. Or pick it up and press {save_card}. Taking it back out is free."],
]
## The same without a mouse.
const PAD_TEXTS := {
	"play": "Each card costs [b]CPU[/b], the number in its corner. Pick one with [b]A[/b], choose who gets it, and press [b]A[/b] again.",
	"ram": "Processes and peripherals stay and work every turn. Go up here and press [b]A[/b] on one to end it and free its slot.",
	"storage": "Pick up a card and press {save_card} to keep it here, even after the fight. Taking it back out is free.",
}

var battle: BattleScreen
var _id := ""
var _wait := 1.6
var _card: PanelContainer
var _spot := Rect2()


static func attach(screen: BattleScreen) -> void:
	if not Settings.val("show_tutorial") or HINTS.all(func(hint: Array) -> bool: return Profile.flags.has(FLAG + hint[0])):
		return
	var guide := Tutorial.new()
	guide.battle = screen
	screen.add_child(guide)


## Turning the setting on again brings every hint back.
static func forget() -> void:
	for hint: Array in HINTS:
		Profile.flags.erase(FLAG + hint[0])
	Profile.save()


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	if not Settings.val("show_tutorial"):
		_dismiss()
		return
	# Gone while a card is held or aimed, because the arrow runs across this part of the screen.
	visible = battle.hand.held == null
	if _id != "":
		if _is_done(_id):
			_dismiss()
		elif visible:
			_place()
		return
	if not battle.can_act() or not visible:
		_wait = maxf(_wait, PAUSE)
		return
	_wait -= delta
	if _wait > 0.0:
		return
	for hint: Array in HINTS:
		if not Profile.flags.has(FLAG + hint[0]) and _is_due(hint[0]) and _anchor(hint[0]).has_area():
			_show(hint)
			return


# --- When --------------------------------------------------------------------------------------------

func _is_due(id: String) -> bool:
	var c := battle.combat
	match id:
		"play": return not c.hand.is_empty()
		"intent": return _attacker() != null
		"firewall": return _attacker() != null and _firewall_card() != null
		"end": return not c.hand.any(func(card: CardInst) -> bool: return c.can_play(card.uid) == "")
		"overclock": return c.turn >= 2 and c.can_overclock() == ""
		"heat": return c.heat >= c.heat_cap() - 5
		"ram": return not c.tasks.is_empty()
		"storage": return c.turn >= 3 and c.hand.any(func(card: CardInst) -> bool: return c.can_save(card.uid) == "")
	return false


## True once the player has done, or can no longer do, what the hint is about.
func _is_done(id: String) -> bool:
	var c := battle.combat
	if c.phase == "won" or c.phase == "lost":
		return true
	match id:
		"play": return c.last_played != null
		"end": return not battle.my_turn
		"overclock": return c.overclocks > 0 or not battle.my_turn
		"storage": return not c.storage.is_empty() or not battle.my_turn
		"firewall": return c.player.firewall > 0 or not battle.my_turn
	return not battle.my_turn


func _attacker() -> Unit:
	for enemy in battle.combat.living():
		if battle.combat.intent_of(enemy).any(func(i: Dictionary) -> bool: return i.kind == "attack"):
			return enemy
	return null


func _firewall_card() -> CardView:
	for uid: int in battle.hand.views:
		var view: CardView = battle.hand.views[uid]
		if battle.combat.can_play(uid) == "" and view.inst.ops().any(func(op: Dictionary) -> bool: return op.op == "firewall"):
			return view
	return null


# --- Where -------------------------------------------------------------------------------------------

func _anchor(id: String) -> Rect2:
	var hud := battle.hud
	match id:
		"play": return _view_rect(battle.hand.views.get(battle.hand.order[mini(1, battle.hand.order.size() - 1)]) if not battle.hand.order.is_empty() else null)
		"firewall": return _view_rect(_firewall_card())
		"intent":
			var enemy := _attacker()
			if enemy == null or not battle.plates.has(enemy.uid):
				return Rect2()
			var intents: Control = (battle.plates[enemy.uid] as UnitPlate)._intents
			return intents.get_global_rect()
		"end": return hud.end_button.get_global_rect()
		"overclock": return hud.overclock_button.get_global_rect()
		"heat": return hud._gauge.get_global_rect()
		"ram": return hud.ram.get_global_rect()
		"storage": return hud.storage.get_global_rect()
	return Rect2()


func _view_rect(view: CardView) -> Rect2:
	if view == null:
		return Rect2()
	var box := view.get_global_rect()
	return Rect2(box.position + CardView.PAD, box.size - CardView.PAD * 2.0)


# --- The note ----------------------------------------------------------------------------------------

func _show(hint: Array) -> void:
	_id = hint[0]
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, UI.PAPER, 3.0, Vector2(18, 12), 8.0))
	_card.custom_minimum_size.x = WIDTH
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var column := UI.column(4)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var head := UI.row(10)
	var title := UI.label(hint[1], 26, UI.INK, "bold")
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	var close := Apps.box_button("ui/win_close", _dismiss)
	head.add_child(close)
	column.add_child(head)
	column.add_child(UI.rich(_words(hint), 22, UI.INK_SOFT, WIDTH - 40))
	_card.add_child(column)
	add_child(_card)
	_place()
	Audio.play("ui_open", 1.2)
	if not Settings.val("reduce_motion"):
		_card.modulate.a = 0.0
		_card.create_tween().tween_property(_card, "modulate:a", 1.0, 0.12)


func _dismiss() -> void:
	if _id == "":
		return
	Profile.flags[FLAG + _id] = true
	Profile.save()
	_id = ""
	_wait = PAUSE
	_card.queue_free()
	_card = null
	queue_redraw()


static func _words(hint: Array) -> String:
	var text: String = PAD_TEXTS.get(hint[0], hint[2]) if Controls.shows_pad() else hint[2]
	for action: String in Controls.ACTIONS:
		text = text.replace("{%s}" % action, "[b]%s[/b]" % Controls.key_name(action))
	return text


## In free space near the thing it explains, never over it, the hand or the dials.
func _place() -> void:
	var spot := _anchor(_id)
	if spot.has_area():
		_spot = spot
	var box := _card.get_combined_minimum_size()
	_card.size = box
	_card.position = _spot_for(box).clamp(Vector2(EDGE, RUN_BAR), size - box - Vector2(EDGE, EDGE))
	queue_redraw()


func _spot_for(box: Vector2) -> Vector2:
	var low := size.y - CORNER - box.y
	match _id:
		"play", "firewall": return Vector2(clampf(_spot.get_center().x - box.x * 0.5, PLAYER_SIDE, maxf(PLAYER_SIDE, _enemy_side() - box.x)), low - FAN_RISE)
		"heat", "overclock": return Vector2(PLAYER_SIDE, low)
		"end": return Vector2(size.x - EDGE - box.x, size.y - PILE_TOP - box.y)
		"ram": return Vector2(_spot.end.x + GAP, RUN_BAR)
		"storage": return Vector2(_spot.position.x - box.x - GAP, RUN_BAR)  # High enough to leave the signs above the enemies in view.
	return Vector2(_spot.get_center().x - box.x * 0.5, _spot.position.y - box.y - GAP)


func _enemy_side() -> float:
	var side := size.x * ENEMY_SIDE
	for enemy in battle.combat.living():
		if battle.plates.has(enemy.uid):
			side = minf(side, (battle.plates[enemy.uid] as UnitPlate).bar.get_global_rect().position.x - PLATE_GAP)
	return side


## A ring round the control and a line from the note to it. Cards in the hand lean and overlap, so they get an arrow instead of a ring.
func _draw() -> void:
	if _id == "" or _card == null:
		return
	var is_card := _id in ["play", "firewall"]
	var pulse := 0.0 if Settings.val("reduce_motion") else 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.005)
	var ring := _spot.grow(8.0 + pulse * 4.0)
	var path := _line_to(ring if not is_card else Rect2(_spot.position - Vector2(0, FAN_RISE + 14.0), _spot.size))
	for look: Array in [[UI.INK, 9.0], [UI.ORANGE, 4.0]]:
		if not is_card:
			draw_rect(ring, look[0], false, look[1])
		draw_polyline(path, look[0], look[1])
	if is_card:
		var tip := path[-1] + Vector2(0, 8.0 + pulse * 4.0)
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-17, -20), tip + Vector2(17, -20), tip + Vector2(0, 3)]), UI.INK)
		draw_colored_polygon(PackedVector2Array([tip + Vector2(-10, -17), tip + Vector2(10, -17), tip + Vector2(0, -3)]), UI.ORANGE)


## Straight when the note and the goal face each other, otherwise round one corner.
func _line_to(goal: Rect2) -> PackedVector2Array:
	var note := Rect2(_card.position, _card.size)
	var left := maxf(note.position.x, goal.position.x) + 24.0
	var right := minf(note.end.x, goal.end.x) - 24.0
	if left <= right:
		var x := right if _id == "end" else (left + right) * 0.5
		return PackedVector2Array([Vector2(x, note.end.y), Vector2(x, goal.position.y)] if note.end.y <= goal.position.y else [Vector2(x, note.position.y), Vector2(x, goal.end.y)])
	var top := maxf(note.position.y, goal.position.y)
	var bottom := minf(note.end.y, goal.end.y)
	var is_right := note.position.x >= goal.end.x
	if top <= bottom:
		var y := (top + bottom) * 0.5
		return PackedVector2Array([Vector2(note.position.x if is_right else note.end.x, y), Vector2(goal.end.x if is_right else goal.position.x, y)])
	if _id in ["play", "firewall"]:
		var middle := goal.get_center().x
		return PackedVector2Array([Vector2(note.position.x if is_right else note.end.x, note.get_center().y), Vector2(middle, note.get_center().y), Vector2(middle, goal.position.y)])
	var down := note.position.x + 28.0 if is_right else note.end.x - 28.0
	return PackedVector2Array([Vector2(down, note.end.y), Vector2(down, goal.get_center().y), Vector2(goal.end.x if is_right else goal.position.x, goal.get_center().y)])
