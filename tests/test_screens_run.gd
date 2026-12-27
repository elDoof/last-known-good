extends TestCase
## Drives the real screens between fights without a window: map, reward, route, event and pause.
## Presses the same buttons a player would, reloads from disk in the middle, and checks what the run looks like after.

const RunDiff := preload("res://tests/run_diff.gd")
const SEEDS := [3, 11, 29]
const PATIENCE := 240  ## Frames to wait for something before giving up.
const SPEED := 12.0
const WINDOW := Vector2i(1920, 1080)
const LARGEST_TEXT := 1.25
const READABLE := 110.0  ## Height of about three lines.

var run: RunState:
	get: return Game.run


# --- Helpers ----------------------------------------------------------------------------------------

func _start(seed_value: int, region := "motherboard", character := "redline") -> void:
	Content.ensure()
	if Game.main == null:
		OS.set_environment("LKG_SHOT", "1")  # Keeps Main from opening the boot screen.
		(Engine.get_main_loop() as SceneTree).current_scene.add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	(Engine.get_main_loop() as SceneTree).root.size = WINDOW  # Without a display it is square, and everything fits.
	Engine.time_scale = SPEED
	_close_windows()
	Game.new_run(character, {"seed": seed_value, "region": region})
	await _frames(2)


func _frames(n: int) -> void:
	for i in n:
		await (Engine.get_main_loop() as SceneTree).process_frame


## Waits until `check` is true. Returns whether it ever was.
func _until(check: Callable) -> bool:
	for i in PATIENCE:
		if check.call():
			return true
		await _frames(1)
	return check.call()


func _show(screen: Dictionary) -> void:
	run.screen = screen
	Game.commit()
	await _frames(2)


## Loads the run from disk and shows it again, the way the desktop's Continue does.
func _reload() -> void:
	_close_windows()
	ok(Game.continue_run(), "the save loads")
	await _frames(2)


func _windows() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


func _close_windows() -> void:
	for shade: Node in _windows():
		shade.remove_meta("modal")
		shade.queue_free()


func _top() -> Node:
	var windows := _windows()
	return Game.main.current if windows.is_empty() else windows.back()


func _buttons() -> Array:
	return _top().find_children("*", "Button", true, false).filter(func(b: Button) -> bool:
		return b.is_visible_in_tree() and not b.disabled and not b.is_queued_for_deletion())


func _press(text: String) -> bool:
	for button: Button in _buttons():
		if text.to_lower() in button.text.to_lower():
			button.pressed.emit()
			await _frames(2)
			return true
	ok(false, "no button '%s' among %s" % [text, _buttons().map(func(b: Button) -> String: return b.text)])
	return false


## Answers whatever windows are open: takes the first card, carries on, closes files.
func _answer_windows() -> void:
	for guard in 24:
		if _windows().is_empty():
			return
		var cards := _top().find_children("*", "CardView", true, false).filter(func(v: CardView) -> bool: return v.is_visible_in_tree() and v.focus_mode != Control.FOCUS_NONE)
		var ready := _buttons().filter(func(b: Button) -> bool: return b.text != "")
		if not cards.is_empty() and not ready.any(func(b: Button) -> bool: return b.theme_type_variation == "PrimaryButton"):
			(cards[guard % cards.size()] as CardView).pressed.emit(cards[guard % cards.size()])
		elif not ready.is_empty():
			var main := ready.filter(func(b: Button) -> bool: return b.theme_type_variation == "PrimaryButton")
			(ready[0] if main.is_empty() else main[0] as Button).pressed.emit()
		await _frames(3)
	ok(_windows().is_empty(), "windows can be answered")


func _screen_is(name: String, what: String) -> void:
	ok(await _until(func() -> bool: return Game.screen_name == name), "%s: on '%s', not '%s'" % [what, Game.screen_name, name])


# --- Map ----------------------------------------------------------------------------------------------

func test_map_shows_every_stop_and_opens_the_reachable_ones() -> void:
	for s: int in SEEDS:
		await _start(s, ["motherboard", "junkyard"][s % 2])
		for row in MapGen.ROWS + 1:
			var screen := Game.main.current as MapScreen
			ok(screen != null and screen.is_map(), "the map is up")
			var board: MapBoard = screen._board
			var open := board._nodes.values().filter(func(n: MapNode) -> bool: return n.state == MapNode.State.OPEN).map(func(n: MapNode) -> String: return n.node.id)
			var goal := run.reachable()
			if goal == [MapGen.BOSS_ID]:
				eq(board._boss.state, MapNode.State.OPEN, "the boss is open")
				eq(screen.first_focus(), board._boss, "focus starts on the boss")
				break
			open.sort()
			goal.sort()
			eq(open, goal, "open stops in row %d" % row)
			ok(screen.first_focus() is MapNode, "focus starts on a stop")
			for id: String in board._nodes:
				board.preview(id)
				ok(not board._tip(id, board._nodes[id].node.type)[0].body.is_empty(), "tooltip")
			run.travel(goal[(s + row) % goal.size()])
			await _show({"type": "map"})
		eq(run.visited.size(), MapGen.ROWS, "one stop in every row")


func test_map_travels_to_the_stop_that_was_pressed() -> void:
	await _start(5)
	var board: MapBoard = (Game.main.current as MapScreen)._board
	var id: String = run.reachable()[0]
	ok(await _until(func() -> bool: return board._arrival == null and board._is_in_view(id)), "the camera comes to rest")
	board._press("1:0")
	eq(run.node, "", "far stops do nothing")
	(board._nodes[id] as Button).pressed.emit()
	(board._nodes[id] as Button).pressed.emit()
	await _screen_is("fight", "after travelling")
	eq(run.visited, [id], "travelled once")


func test_map_press_on_a_stop_that_is_not_in_view_only_shows_it() -> void:
	await _start(SEEDS[0])
	var board: MapBoard = (Game.main.current as MapScreen)._board
	var first: String = run.reachable()[0]
	board.arrive()  # The camera is up at the boss now, while the keys are already on the first stop.
	board._nodes[first].pressed.emit()
	await _frames(3)
	eq(run.visited.size(), 0, "nobody is sent to a stop they have not seen")
	ok(await _until(func() -> bool: return board._is_in_view(first)), "the press ends the camera move")
	board._nodes[first].pressed.emit()
	ok(await _until(func() -> bool: return run.visited == [first]), "the next press goes there")


func test_map_names_the_boss_that_will_be_fought() -> void:
	for s: int in SEEDS:
		await _start(s)
		var name := (Game.main.current as MapScreen)._board._boss.printed_name()
		RunFlow.start_fight(run, "boss")
		eq(Content.enemy(run.screen.enemies[0]).name, name, "boss")
	run.act = 3
	for i in RunFlow.Y2K_CORRUPTED:
		run.add_card("starter_strike" if Content.cards.has("starter_strike") else run.deck[0].def.id, false, true)
	ok(BossPlate.make(run, "mainframe").is_wrong, "a corrupted deck changes the entry")


## An animation can end in the same frame in which the player quits.
func test_what_comes_after_quitting_is_ignored() -> void:
	await _start(SEEDS[1])
	var stop: String = run.reachable()[0]
	Game.quit_to_desktop()
	Game.enter_node(stop)
	Game.leave_node()
	Game.commit()
	Game.finish_run(true, "end_shutdown")
	eq(Game.screen_name, "desktop", "the desktop stays")
	ok(SaveManager.load_run() != null, "and so does the saved run")
	ok(Game._outcome.is_empty(), "nothing counts as won")


func test_map_window_opens_where_you_are() -> void:
	for with_keys: bool in [false, true]:
		await _start(SEEDS[1])
		for i in 3:
			run.travel(run.reachable()[0])
		await _show({"type": "event", "id": Content.events.keys()[0], "page": "start"})
		Controls.uses_keys = with_keys
		MapView.open_window()
		await _frames(6)
		var board: MapBoard = _top().find_children("*", "MapBoard", true, false)[0]
		ok(board._is_in_view(run.node), "your own stop is in view, with keys: %s" % with_keys)
		ok(not board._is_in_view(MapGen.BOSS_ID), "and not the boss, with keys: %s" % with_keys)
		_close_windows()
	Controls.uses_keys = false


func test_map_window_opens_over_other_screens_and_toggles() -> void:
	await _start(4)
	await _show({"type": "event", "id": Content.events.keys()[0], "page": "start"})
	MapView.open_window()
	await _frames(2)
	eq(_windows().size(), 1, "map window")
	MapView.open_window()
	await _frames(2)
	eq(_windows().size(), 0, "closed again")


# --- Reward -------------------------------------------------------------------------------------------

func _loot(tier: String, extra := {}) -> void:
	var loot := Rewards.for_fight(run, tier)
	loot.merge(extra, true)
	await _show({"type": "reward", "loot": loot})


func _tray() -> RewardScreen:
	return Game.main.current as RewardScreen


func test_reward_pays_once_and_moves_on() -> void:
	for s: int in SEEDS:
		await _start(s)
		run.travel(run.reachable()[0])
		var scrap := run.scrap
		var cards := run.deck.size()
		await _loot("combat", {"disk": "", "lore": ""})
		var pay := int(run.screen.loot.scrap)
		ok(await _until(func() -> bool: return run.scrap == scrap + pay), "scrap goes by itself")
		await _reload()
		await _frames(20)
		eq(run.scrap, scrap + pay, "not paid again after a reload")
		_tray()._offer.views[s % 3].pressed.emit(_tray()._offer.views[s % 3])
		await _frames(4)
		await _answer_windows()
		eq(run.deck.size(), cards + 1, "one card")
		await _reload()
		eq(_tray()._offer, null, "no second card after a reload")
		await _press("Continue")
		await _screen_is("map", "after the loot")


func test_reward_takes_everything_with_one_button() -> void:
	await _start(8)
	run.travel(run.reachable()[0])
	run.fragment_acts = [1]
	var owned := run.hardware.size()
	await _loot("elite", {"disk": Content.disks.keys()[0], "lore": Content.lore.keys()[0]})
	await _press("Take the loot")
	await _answer_windows()
	await _frames(4)
	await _answer_windows()
	eq(run.disks.size(), 1, "disk")
	ok(run.hardware.size() > owned, "hardware")
	ok(Profile.has_seen("lore", Content.lore.keys()[0]), "file")
	await _press("Leave the cards")
	await _screen_is("map", "after leaving the cards")


func test_reward_offers_a_fragment_instead_of_hardware_once_per_act() -> void:
	await _start(8)
	run.travel(run.reachable()[0])
	var owned := run.hardware.duplicate()
	await _loot("elite", {"disk": "", "lore": ""})
	ok(run.screen.loot.fragment, "offered")
	(_tray()._slots.fragment as Button).pressed.emit()
	await _frames(4)
	eq(run.fragments, 1, "fragment")
	eq(run.hardware, owned, "no hardware")
	ok((_tray()._slots[run.screen.loot.hardware[0]] as LootSlot).is_done, "the part stays behind")
	await _reload()
	eq(run.fragments, 1, "still one after a reload")
	ok((_tray()._slots.fragment as LootSlot).is_done, "still taken after a reload")
	await _press("Leave the cards")
	await _screen_is("map", "after the elite")
	ok(not Rewards.for_fight(run, "elite").fragment, "not offered twice in one act")


func test_reward_boss_gives_one_part_of_three_then_the_route() -> void:
	await _start(12)
	run.node = MapGen.BOSS_ID
	run.visited.append(MapGen.BOSS_ID)
	var owned := run.hardware.size()
	await _loot("boss", {"disk": "", "lore": ""})
	var ids: Array = run.screen.loot.hardware
	eq(ids.size(), 3, "three parts")
	(_tray()._slots[ids[1]] as Button).pressed.emit()
	await _frames(2)
	await _answer_windows()
	await _frames(2)
	await _answer_windows()
	ok(ids[1] in run.hardware, "the chosen part")
	ok(not (ids[0] in run.hardware) and not (ids[2] in run.hardware), "only that one")
	ok(run.hardware.size() >= owned + 1, "installed")
	await _press("Leave the cards")
	await _screen_is("route", "after the boss")


func test_reward_full_drives_ask_what_to_throw_away() -> void:
	for keep: bool in [true, false]:
		await _start(9)
		run.travel(run.reachable()[0])
		var names := Content.disks.keys()
		while run.disks.size() < run.disk_slots():
			run.gain_disk(names[run.disks.size()])
		var before := run.disks.duplicate()
		await _loot("combat", {"disk": names[-1], "lore": ""})
		(_tray()._slots.disk as Button).pressed.emit()
		await _frames(2)
		eq(_windows().size(), 1, "asked")
		if keep:
			await _press("Leave it")
			eq(run.disks, before, "nothing changed")
		else:
			var swap := _top().find_children("*", "ChoiceButton", true, false)
			(swap[0] as Button).pressed.emit()
			await _frames(2)
			eq(run.disks, [names[-1]] + before.slice(1), "swapped, in the same place")
		ok((_tray()._slots.disk as LootSlot).is_done, "settled")


func test_reward_after_an_event_fight_returns_to_the_event() -> void:
	await _start(6)
	run.travel(run.reachable()[0])
	var id: String = Content.events.keys()[0]
	var back := {"type": "event", "id": id, "page": "start"}
	run.screen = {"type": "reward", "loot": RunFlow.event_loot(run, {"scrap": 20}), "resume": back}
	Game.commit()
	var scrap := run.scrap
	ok(await _until(func() -> bool: return run.scrap == scrap + 20), "paid")
	await _press("Continue")
	await _screen_is("event", "back in the event")
	eq(run.screen.id, id, "the same one")


func test_reward_with_nothing_in_it_moves_on_by_itself() -> void:
	await _start(6)
	run.travel(run.reachable()[0])
	run.screen = {"type": "reward", "loot": RunFlow.event_loot(run, {}), "resume": {}}
	Game.commit()
	await _screen_is("map", "nothing to take")


func test_hardware_reacts_to_a_won_fight_once() -> void:
	gear("t_after", {"on_run": [{"on": "fight_won", "ops": [{"op": "scrap", "n": 8}]}]})
	await _start(6)
	run.travel(run.reachable()[0])
	run.gain_hardware("t_after")
	var scrap := run.scrap
	run.screen = {"type": "reward", "loot": RunFlow.event_loot(run, {"scrap": 20}), "resume": {}}
	Game.commit()
	await _until(func() -> bool: return run.scrap == scrap + 20)
	await _press("Continue")
	await _screen_is("map", "after the loot")
	eq(run.scrap, scrap + 28, "fired once")
	Content.hardware_defs.erase("t_after")


# --- Route --------------------------------------------------------------------------------------------

func test_route_takes_you_where_you_pointed() -> void:
	await _start(10)
	run.hp = 20
	await _show({"type": "route", "options": ["cooling", "deadinternet"]})
	var screen := Game.main.current as RouteScreen
	ok(screen._go.disabled, "nothing picked yet")
	screen._posters[0].pressed.emit()
	screen._posters[1].pressed.emit()
	await _reload()
	screen = Game.main.current as RouteScreen
	eq(run.act, 1, "looking is free")
	screen._posters[1].pressed.emit()
	await _press("Go to the Dead Internet")
	await _screen_is("map", "arrived")
	eq([run.act, run.region, run.node], [2, "deadinternet", ""], "where")
	ok(run.hp > 20, "repaired on the way")


func test_route_with_one_option_is_already_picked() -> void:
	await _start(10)
	run.act = 2
	await _show({"type": "route", "options": ["mainframe"]})
	await _press("Go to the Mainframe")
	await _screen_is("map", "arrived")
	eq(run.region, "mainframe", "region")


# --- Events -------------------------------------------------------------------------------------------

## Opens every event and follows one choice on every page it leads to.
func test_every_event_can_be_walked_to_its_end() -> void:
	await _start(21)
	var turn := 0
	for id: String in Content.events:
		turn += 1
		run.hp = 40
		run.scrap = 900
		run.node = "0:0"
		await _show({"type": "event", "id": id, "page": "start"})
		for step in 14:
			await _answer_windows()
			if Game.screen_name != "event" or str(run.screen.get("id", "")) != id:
				break
			var screen := Game.main.current as EventScreen
			if screen._typing:
				screen._finish_typing()
			var open := screen._choices.get_children().filter(func(b: Button) -> bool: return not b.disabled and not b.is_queued_for_deletion())
			ok(not open.is_empty(), "%s: a way on from '%s'" % [id, run.screen.page])
			if open.is_empty():
				break
			(open[(turn + step) % open.size()] as Button).pressed.emit()
			await _frames(4)
		ok(Game.screen_name in ["map", "fight"], "%s: ended on '%s'" % [id, Game.screen_name])
		_close_windows()


## Quitting while an event waits for an answer asks again, and answers count once.
func test_event_question_survives_a_reload() -> void:
	await _start(14)
	run.node = "0:0"
	await _show({"type": "event", "id": Content.events.keys()[0], "page": "start"})
	var before := run.deck.size()
	run.screen["page"] = "end"
	(Game.main.current as EventScreen).ops.start([{"op": "remove_card", "mode": "choose"}, {"op": "scrap", "n": 5}], (Game.main.current as EventScreen)._after)
	await _frames(2)
	eq(_windows().size(), 1, "asked")
	var scrap := run.scrap
	await _reload()
	eq(_windows().size(), 1, "asked again")
	eq(run.deck.size(), before, "nothing removed yet")
	await _answer_windows()
	await _screen_is("map", "done")
	eq(run.deck.size(), before - 1, "one card")
	eq(run.scrap, scrap + 5, "paid once")


func test_event_choices_that_cannot_be_paid_say_why() -> void:
	await _start(15)
	for key: String in ["scrap_gte", "hp_pct_gte", "hp_pct_lte", "corrupted_gte", "deck_gte", "fragments_gte"]:
		ok(EventScreen.requirement({key: 1}) != "", key)
	ok("Needs" in EventScreen.requirement({"hardware": Content.hardware_defs.keys()[0]}), "hardware")


# --- Files and the menu -------------------------------------------------------------------------------

## Whether all of a control can be seen, below the run bar and above the bottom edge.
func _on_screen(control: Control, what: String) -> void:
	var view: Rect2 = Game.main.get_viewport().get_visible_rect()
	var box := control.get_global_rect()
	ok(box.position.y >= RunScreen.TOP - 20.0 and box.end.y <= view.end.y + 0.5 and box.end.x <= view.end.x + 0.5,
		"%s is on the screen: %s in %s" % [what, box, view.size])


## The most text a tray can hold: the parts and the disk with the longest descriptions, and a recovered file.
func _wordiest_loot(tier: String) -> Dictionary:
	var by_length := func(defs: Array, describe: Callable) -> Array:
		defs.sort_custom(func(a: Variant, b: Variant) -> bool: return str(describe.call(a)).length() > str(describe.call(b)).length())
		return defs.map(func(def: Variant) -> String: return def.id)
	var is_boss := tier == "boss"
	var parts: Array = Content.hardware_defs.values().filter(func(def: HardwareDef) -> bool: return (def.rarity == "boss") == is_boss)
	parts = by_length.call(parts, CardText.describe_hardware)
	var disks: Array = by_length.call(Content.disks.values(), CardText.describe_disk)
	return {"hardware": parts.slice(0, {"boss": 3, "elite": 1}.get(tier, 0)), "disk": disks[0], "lore": Content.lore.keys()[0]}


## Takes one thing after another and checks that the button has not moved off the screen, or anywhere else.
func _empty_the_tray(what: String) -> void:
	var tray := _tray()
	var at := tray._next.global_position
	for key: String in tray._slots.keys():
		var slot: LootSlot = tray._slots[key]
		if slot.is_done:
			continue
		slot.pressed.emit()
		await _answer_windows()
		await _frames(4)
		if _tray() != tray:
			return
		_on_screen(tray._next, "the button of a %s after taking %s" % [what, key])
		eq(tray._next.global_position, at, "the button of a %s stays put after taking %s" % [what, key])


func test_the_way_on_stays_on_the_screen_at_every_text_size() -> void:
	for text_scale: float in [1.0, LARGEST_TEXT]:
		await _start(SEEDS[0], "junkyard")
		Settings.put("text_scale", text_scale)
		for tier: String in ["combat", "elite", "boss"]:
			run.fragment_acts = []
			await _loot(tier, _wordiest_loot(tier))
			await _frames(6)
			_on_screen(_tray()._next, "the button of a %s reward at %s" % [tier, text_scale])
			await _empty_the_tray("%s reward at %s" % [tier, text_scale])
		for options: Array in [["cooling", "deadinternet"], ["blackmarket", "cooling"], ["mainframe"], [RunFlow.SECRET_REGION]]:
			await _show({"type": "route", "options": options})
			await _frames(6)
			_on_screen((Game.main.current as RouteScreen)._go, "the button of the route to %s at %s" % [options, text_scale])
	Settings.put("text_scale", 1.0)


func test_changing_the_text_size_rearranges_the_open_screen() -> void:
	await _start(SEEDS[1], "junkyard")
	await _loot("boss", _wordiest_loot("boss"))
	await _frames(6)
	Settings.put("text_scale", LARGEST_TEXT)
	await _frames(8)
	_on_screen(_tray()._next, "the button of a reward after the text has grown")
	Settings.put("text_scale", 1.0)
	await _show({"type": "route", "options": ["blackmarket", "cooling"]})
	await _frames(6)
	Settings.put("text_scale", LARGEST_TEXT)
	await _frames(8)
	_on_screen((Game.main.current as RouteScreen)._go, "the button of the route after the text has grown")
	Settings.put("text_scale", 1.0)


func test_every_event_can_be_read_at_the_largest_text_size() -> void:
	await _start(SEEDS[0])
	Settings.put("text_scale", LARGEST_TEXT)
	for id: String in Content.events:
		for page: String in Content.event(id).pages:
			await _show({"type": "event", "id": id, "page": page})
			await _frames(4)
			var screen := Game.main.current as EventScreen
			if screen == null:
				continue  # A page that only has effects has already moved on.
			_on_screen(screen._choices, "choices of %s, page %s" % [id, page])
			ok(screen._scroll.size.y >= READABLE, "%s, page %s leaves %d px for its text" % [id, page, screen._scroll.size.y])
			eq(screen._scroll.is_reading, screen._text.size.y > screen._scroll.size.y + 1.0, "%s, page %s is a stop for the keys only if it scrolls" % [id, page])
	Settings.put("text_scale", 1.0)


## What is different about the run after quitting to the desktop and continuing.
func _changed_by_reload() -> Array[String]:
	var before := run.to_dict()
	Game.quit_to_desktop()
	await _frames(2)
	await _reload()
	return RunDiff.changed(before, run.to_dict())


func test_continuing_leaves_every_screen_as_it_was() -> void:
	for value: int in SEEDS:
		await _start(value)
		eq(await _changed_by_reload(), [] as Array[String], "map, seed %d" % value)
		await _loot("combat")
		await _frames(60)
		eq(await _changed_by_reload(), [] as Array[String], "reward, seed %d" % value)
		for id: String in ["ticket_four", "intake_room", "clock_tower"]:
			await _show({"type": "event", "id": id, "page": "start"})
			eq(await _changed_by_reload(), [] as Array[String], "event %s, seed %d" % [id, value])
		await _show({"type": "route", "options": ["cooling", "blackmarket"]})
		eq(await _changed_by_reload(), [] as Array[String], "route, seed %d" % value)


func test_every_file_can_be_read() -> void:
	await _start(2)
	for id: String in Content.lore:
		var win := LoreWindow.open(id)
		await _frames(1)
		ok(win.is_inside_tree() and Profile.has_seen("lore", id), id)
		win.close_window()
	await _frames(2)
	eq(_windows().size(), 0, "all closed")


func _hit_key(code: Key) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = is_down
		Input.parse_input_event(event)
		await _frames(2)


## Every key is tried twice: behind a window it does nothing, in front it works.
func test_no_key_reaches_the_screen_behind_a_window() -> void:
	await _start(21)
	run.travel(run.reachable()[0])
	await _loot("combat", {"disk": "", "lore": ""})
	await _until(func() -> bool: return _tray()._offer != null and _tray()._offer.is_visible_in_tree())
	await _frames(40)
	var cards := run.deck.size()
	Game.main.run_bar._show_deck()
	for key: Key in [KEY_1, KEY_2, KEY_E]:
		await _hit_key(key)
	eq(run.screen.type, "reward", "the loot waits")
	eq(run.deck.size(), cards, "no card was taken")
	_close_windows()
	await _frames(2)
	await _hit_key(KEY_1)
	await _frames(4)
	eq(run.deck.size(), cards + 1, "without the window the key takes a card")

	await _show({"type": "event", "id": Content.events.keys()[0], "page": "start"})
	var event := Game.main.current as EventScreen
	await _until(func() -> bool: return not event._typing)
	Game.main.run_bar._show_deck()
	await _hit_key(KEY_1)
	ok(not event._busy, "nothing was chosen")
	_close_windows()
	await _frames(2)
	await _hit_key(KEY_1)
	ok(event._busy or run.screen.get("page", "") != "start", "without the window the key chooses")
	_close_windows()


func test_the_menu_key_opens_and_closes() -> void:
	await _start(2)
	for expected: int in [1, 0, 1]:
		PauseMenu.open()
		await _frames(1)
		eq(_windows().size(), expected, "menus")
	await _press("Settings")
	var open := _windows().size()
	PauseMenu.open()
	await _frames(1)
	eq(_windows().size(), open, "stays while the settings are in front of it")
	_close_windows()


func test_pause_menu_resumes_quits_and_abandons() -> void:
	await _start(2)
	PauseMenu.open()
	await _frames(1)
	eq(_windows().size(), 1, "one menu")
	await _press("Resume")
	eq(_windows().size(), 0, "resumed")
	PauseMenu.open()
	await _press("Abandon this run")
	eq(_windows().size(), 2, "asks first")
	await _press("Keep going")
	ok(Game.run != null, "still going")
	await _press("Save and return")
	await _screen_is("desktop", "at the desktop")
	ok(Game.continue_run(), "can be continued")
	await _frames(2)
	PauseMenu.open()
	await _press("Abandon this run")
	await _press("Abandon the run")
	await _screen_is("report", "abandoned")
	ok(Game.run == null, "the run is over")
