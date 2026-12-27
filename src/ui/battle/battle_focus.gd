class_name BattleFocus
extends RefCounted
## Where arrow keys, the D-pad and the stick lead in a fight. Three rows, from top to bottom: the rule and the racks,
## the machines, the console with the hand. Above them is the top bar, which looks after itself.

var _screen: BattleScreen
var _index := 0          ## Place in the hand that was selected last.
var _wants_hand := false  ## A turn has begun and its first card is not selected yet.
var _is_in_use := false  ## The player has moved the selection in this fight.


func _init(screen: BattleScreen) -> void:
	_screen = screen


## Everything that can be selected right now, row by row, from left to right.
func rows() -> Array:
	var units := _screen.plates.values().map(func(plate: UnitPlate) -> Control: return plate.bar)
	units.sort_custom(func(a: Control, b: Control) -> bool: return a.global_position.x < b.global_position.x)
	return [_screen.hud.rack_stops(), units, _screen.hud.left_stops() + _cards() + _screen.hud.right_stops()]


func _cards() -> Array:
	return _screen.hand.order.map(func(uid: int) -> Control: return _screen.hand.views[uid])


func move(step: Vector2i) -> void:
	_is_in_use = true
	var at := _screen.get_viewport().gui_get_focus_owner()
	var all := rows()
	for y in all.size():
		var row: Array = all[y]
		var x := row.find(at)
		if x < 0:
			continue
		if step.y == 0:
			(row[posmod(x + step.x, row.size())] as Control).grab_focus()
		elif y + step.y < 0:
			Game.main.run_bar.enter()
		elif y + step.y < all.size():
			var goal: Array = all[y + step.y]
			if y + step.y == all.size() - 1 and not _cards().is_empty():
				goal = _cards()  # Down always means the hand. The console lies to its left and right.
			_nearest(goal, at).grab_focus()
		return
	start()


## The first card, or the console when there is none.
func start() -> void:
	var first := first_card()
	if first == null:
		first = _screen.hud.left_stops()[0]
	first.grab_focus()


func first_card() -> Control:
	var cards := _cards()
	return null if cards.is_empty() else cards[0]


static func _nearest(row: Array, to: Control) -> Control:
	var x := to.get_global_rect().get_center().x
	return row.reduce(func(best: Control, next: Control) -> Control:
		return next if absf(next.get_global_rect().get_center().x - x) < absf(best.get_global_rect().get_center().x - x) else best)


## Every turn begins in the hand, wherever the selection was left: on "End turn", for example.
func expect_hand() -> void:
	_wants_hand = true


## A played card or an emptied slot takes the focus with it. The card that has moved up gets it, so that one button
## plays card after card. Nobody who uses the mouse has asked for that.
func follow() -> void:
	var at := _screen.get_viewport().gui_get_focus_owner()
	if at is CardView and _screen.hand.order.has((at as CardView).inst.uid):
		_index = _screen.hand.order.find((at as CardView).inst.uid)
	if Controls.last_was_mouse or not (_is_in_use or Controls.last_was_pad):
		_wants_hand = false
		return
	if at != null and (not _wants_hand or at in Game.main.run_bar.stops()):
		return  # Whoever reads the top bar is not interrupted. The hand comes after that.
	var cards := _cards()
	if not cards.is_empty() and _screen.can_act() and _screen.hand.held == null and not OsWindow.any_open():
		_index = 0 if _wants_hand else mini(_index, cards.size() - 1)
		_wants_hand = false
		(cards[_index] as Control).grab_focus()
