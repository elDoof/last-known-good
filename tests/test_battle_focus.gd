extends BattleCase
## Everything a mouse can do or read in a fight can be done and read with the arrow keys and a controller.

const PUSHES := [1.0, 0.9, 0.95, 1.0]  ## A stick held to one side keeps sending slightly different values.


func test_disks_can_be_used_with_a_controller() -> void:
	await _fight("redline_strike", "redline", ["popup", "popup"], ["disk_benchmark"])
	await _pad("R3")
	eq(_focus(), Game.main.run_bar.stops()[0], "the right stick selects the first disk")
	ok("Benchmark Suite" in _tip_text(), "and says what it does")
	var left := _enemy(FAR_LEFT)
	var right := _enemy(FAR_RIGHT)
	await _pad("A")
	ok(OsWindow.any_open(), "A asks what to do with it")
	await _steps._wait(0.3)
	eq(_window_buttons().slice(0, 2), ["Use on %s, left" % left.name, "Use on %s, right" % right.name], "two of a kind can be told apart")
	await _pad("A")
	ok(await _until(func() -> bool: return left.hp < left.max_hp), "the left one is hit")
	eq(right.hp, right.max_hp, "the right one is not")
	eq(Game.run.disks.size(), 0, "and the disk is gone")
	ok(await _until(func() -> bool: return screen.hand.views.values().has(_focus())), "back to the cards")
	_done()


func test_a_held_card_is_let_go_on_the_way_to_the_top_bar() -> void:
	await _fight("redline_strike", "redline", ["popup", "popup"], ["disk_benchmark"])
	await _pad("RIGHT")
	await _pad("A")
	ok(screen.hand.held != null, "a card is held")
	await _pad("R3")
	eq(_focus(), Game.main.run_bar.stops()[0], "the disk is selected")
	ok(screen.hand.held == null, "and the card back in the hand")
	await _pad("A")
	ok(OsWindow.any_open(), "so A is meant for the disk")
	eq(screen.combat.hand.size(), 5, "and plays nothing")
	Game.quit_to_desktop()
	await _until(func() -> bool: return not OsWindow.any_open())
	_done()


func test_a_selected_slot_stays_selected_while_the_panels_change() -> void:
	await _fight("spool_strike", "spool")
	await _pad("RIGHT")
	await _key("S")
	ok(await _until(func() -> bool: return not screen.hud.storage.slots().is_empty() and not screen._events.is_playing), "a card is stored")
	(screen.hud.storage.slots()[0] as Control).grab_focus()
	screen.refresh()
	await _steps._wait(0.2)
	eq(_focus(), screen.hud.storage.slots()[0], "still the stored card")
	ok(_focus().has_focus(true), "for everybody to see")
	_done()


func test_escape_opens_the_menu_as_often_as_it_is_pressed() -> void:
	await _fight("redline_strike")
	await _steps.click((Game.main.run_bar.stops()[-1] as Control).get_global_rect().get_center())
	await _steps._wait(0.4)
	for i in 3:
		ok(OsWindow.any_open(), "open")
		await _key("ESCAPE")
		await _steps._wait(0.4)
		ok(not OsWindow.any_open(), "closed")
		await _key("ESCAPE")
		await _steps._wait(0.4)
	Game.quit_to_desktop()
	await _until(func() -> bool: return not OsWindow.any_open())
	_done()


func _window_buttons() -> Array:
	if not OsWindow.any_open():
		return []
	var window := OsWindow._modals().back().get_meta("modal") as OsWindow
	return window.body.find_children("*", "Button", true, false).map(func(b: Button) -> String: return b.text)


func test_up_leads_to_the_machines_the_racks_and_the_top_bar() -> void:
	await _fight("redline_strike")
	var foe_seen := _enemy(FAR_LEFT)
	foe_seen.statuses["lag"] = 3
	var plate: UnitPlate = screen.plates[foe_seen.uid]
	plate.sync()
	await _pad("RIGHT")
	ok(_focus() is CardView, "a card first")
	await _pad("UP")
	ok(_focus().get_parent() is UnitPlate, "then a machine")
	for i in screen.plates.size():
		if _focus() != plate.bar:
			await _pad("RIGHT")
	eq(_focus(), plate.bar, "every machine can be selected")
	var words := _tip_text()
	ok(foe_seen.name in words, "its name")
	ok("Will " in words, "what it is about to do")
	ok("Lag 3" in words, "and what it has")
	await _pad("UP")
	eq(_focus(), screen.hud.rack_stops()[0], "then the rule of the region")
	ok(_tip_text() != "", "which explains itself")
	await _pad("UP")
	ok(_focus() in Game.main.run_bar.stops(), "then the top bar")
	await _pad("DOWN")
	eq(_focus(), screen.hud.rack_stops()[0], "down goes back to where it came from")
	_done()


func test_arrow_keys_miss_nothing() -> void:
	await _fight("redline_strike", "redline", ["popup", "popup"], ["disk_benchmark"])
	var found := []
	for row: Array in screen.focus.rows():
		found.append_array(row)
	found.append_array(Game.main.run_bar.stops())
	for part: Control in [screen.hud, Game.main.run_bar]:
		for button: Button in part.find_children("*", "Button", true, false):
			ok(button.disabled or not button.is_visible_in_tree() or button in found, "'%s' can be reached" % button.text)
	for stop: Control in found:
		eq(stop.get_focus_mode_with_override(), Control.FOCUS_ALL, "%s takes the focus" % stop)
	await _key("RIGHT")
	var row: Array = screen.focus.rows()[-1]
	var first := _focus()
	for i in row.size():
		eq(_focus(), row[posmod(row.find(first) + i, row.size())], "right goes along the console, stop %d" % i)
		await _key("RIGHT")
	eq(_focus(), first, "and round to the start")
	_done()


func test_one_button_plays_card_after_card() -> void:
	await _fight("redline_block")
	await _pad("RIGHT")
	for left: int in [2, 1]:
		await _pad("A")
		await _pad("A")
		ok(await _until(func() -> bool: return screen.combat.cpu == left), "a card is played, %d CPU left" % left)
		ok(await _until(func() -> bool: return screen.hand.views.values().has(_focus())), "the next card is selected")
	_done()


func test_a_stick_counts_once_per_push() -> void:
	await _fight("redline_strike")
	await _pad("RIGHT")
	var before := _place_in_hand()
	await _hold_stick()
	eq(_place_in_hand(), before + 1, "one card further")
	await _pad("A")
	var target := screen.hand._aim_target
	await _hold_stick()
	ok(screen.hand._aim_target != target, "one enemy further, not round and back again")
	_done()


func _place_in_hand() -> int:
	return screen.hand.order.find((_focus() as CardView).inst.uid) if _focus() is CardView else -1


## Pushes the left stick to the right and lets go.
func _hold_stick() -> void:
	for value: float in PUSHES + [0.0]:
		var event := InputEventJoypadMotion.new()
		event.axis = JOY_AXIS_LEFT_X
		event.axis_value = value
		Input.parse_input_event(event)
		await _tree().process_frame


func test_a_nudged_mouse_does_not_stop_the_controller() -> void:
	await _fight("redline_strike")
	await _pad("RIGHT")
	await _pad("A")
	_steps._mouse_move(Vector2(700, 300))
	await _steps._wait(0.1)
	await _pad("RIGHT")
	ok(screen.hand._aim_target > 0, "a target is chosen again")
	var target := screen.combat.unit(screen.hand._aim_target)
	await _pad("A")
	ok(await _until(func() -> bool: return target != null and target.hp < target.max_hp), "and hit")
	_done()


func test_a_window_keeps_the_arrow_keys_from_the_top_bar() -> void:
	await _fight("redline_strike", "redline", ["popup", "popup"], ["disk_benchmark"])
	PauseMenu.open()
	await _steps._wait(0.4)
	for name: String in ["T", "UP", "UP", "UP"]:
		await _key(name)
		ok(_focus() != null and not Game.main.run_bar.is_ancestor_of(_focus()), "%s stays in the window" % name)
	for stop: Control in Game.main.run_bar.stops():
		eq(stop.get_focus_mode_with_override(), Control.FOCUS_NONE, "the top bar waits")
	Game.quit_to_desktop()
	await _until(func() -> bool: return not OsWindow.any_open())
	_done()


func test_a_window_with_nothing_in_it_can_be_left() -> void:
	await _fight("redline_strike")
	screen._show_pile("discard")
	await _steps._wait(0.4)
	ok(_focus() is Button, "the close box is selected")
	await _pad("A")
	ok(await _until(func() -> bool: return not OsWindow.any_open()), "and closes the window")
	_done()


func test_a_rebuilt_top_bar_keeps_the_selection() -> void:
	await _fight("redline_strike", "redline", ["popup", "popup"], ["disk_benchmark"])
	await _key("T")
	await _key("RIGHT")
	var at: int = Game.main.run_bar.stops().find(_focus())
	eq(at, 1, "the second thing is selected")
	Game.run_changed.emit()
	await _tree().process_frame
	eq(Game.main.run_bar.stops().find(_focus()), at, "and still is after a change")
	await _key("T")
	ok(_focus() != null and not Game.main.run_bar.is_ancestor_of(_focus()), "the same key leads back")
	_done()


func test_whoever_comes_with_keys_finds_something_selected() -> void:
	await _fight("redline_strike")
	await _key("RIGHT")
	Game.run.screen = {"type": "map"}
	Game.show_run()
	await _until(func() -> bool: return Game.screen_name == "map" and _focus() != null)
	ok(_focus() != null and Game.main.current.is_ancestor_of(_focus()), "a stop is selected at once")
	_done()


func test_lost_focus_is_found_again_on_any_screen() -> void:
	await _fight("redline_strike")
	_steps._mouse_move(Vector2(700, 300))
	Game.run.screen = {"type": "map"}
	Game.show_run()
	await _until(func() -> bool: return Game.screen_name == "map")
	eq(_focus(), null, "a mouse needs no selection")
	await _hold_stick()
	ok(Game.main.current.is_ancestor_of(_focus()), "the stick selects a stop")
	ok(Controls.uses_keys, "and the stop shows it")
	_focus().release_focus()
	await _key("DOWN")
	ok(Game.main.current.is_ancestor_of(_focus()), "an arrow key finds it again")
	await _pad("R3")
	ok(Game.main.run_bar.is_ancestor_of(_focus()), "the top bar can be reached from here too")
	await _pad("B")
	ok(Game.main.current.is_ancestor_of(_focus()), "and left again")
	_done()


func _is_turn(number: int) -> bool:
	return screen.combat.turn == number and screen.can_act() and not screen._events.is_playing and screen.hand.order.size() == 5


func test_a_new_turn_starts_in_the_hand_after_the_end_turn_button() -> void:
	await _fight("redline_block")
	await _pad("RIGHT")
	screen.hud.end_button.grab_focus()
	await _pad("A")
	ok(await _until(_is_turn.bind(2)), "the second turn is on")
	eq(_place_in_hand(), 0, "the first card is selected")
	await _pad("RIGHT")
	eq(_place_in_hand(), 1, "and right leads to the second")
	_done()


func test_a_push_during_the_enemies_turn_does_not_lose_the_hand() -> void:
	await _fight("redline_block")
	await _pad("RIGHT")
	screen.end_turn()
	ok(await _until(func() -> bool: return not screen.my_turn and screen.hand.order.is_empty()), "the hand is gone")
	await _pad("RIGHT")
	ok(await _until(_is_turn.bind(2)), "the second turn is on")
	eq(_place_in_hand(), 0, "the first card is selected")
	_done()


func test_down_from_any_machine_leads_to_a_card() -> void:
	await _fight("redline_strike")
	for plate: UnitPlate in screen.plates.values():
		plate.bar.grab_focus()
		await _pad("DOWN")
		ok(_focus() is CardView, "a card, not a button of the console")
	_done()


func test_a_new_turn_selects_nothing_for_the_mouse() -> void:
	await _fight("redline_block")
	await _steps.click(screen.hud.end_button.get_global_rect().get_center())
	ok(await _until(_is_turn.bind(2)), "the second turn is on")
	ok(not _focus() is CardView, "no card is selected")
	_done()


func test_a_new_turn_waits_for_whoever_reads_the_top_bar() -> void:
	await _fight("redline_block", "redline", ["popup", "popup"], ["disk_benchmark"])
	await _pad("RIGHT")
	screen.end_turn()
	await _pad("R3")
	ok(await _until(_is_turn.bind(2)), "the second turn is on")
	eq(_focus(), Game.main.run_bar.stops()[0], "the disk is still selected")
	await _pad("R3")
	ok(await _until(func() -> bool: return _place_in_hand() == 0), "then comes the first card")
	_done()
