extends BattleCase
## Plays cards in a real fight with mouse, keyboard and controller events, the way a player would.

const LONGEST_CHAIN := 14.0  ## Seconds.


# --- Mouse ------------------------------------------------------------------------------------------

func test_dragging_an_attack_hits_the_enemy_under_the_pointer() -> void:
	await _fight("redline_strike")
	await _steps._drag(_card_at(2), _foe_at(FAR_RIGHT))
	ok(await _until(func() -> bool: return _hurt(FAR_RIGHT)), "the right enemy is hit")
	ok(not _hurt(FAR_LEFT), "the left enemy is not")
	eq(screen.combat.cpu, 2, "CPU is spent once")
	_done()


func test_click_a_card_then_click_an_enemy() -> void:
	await _fight("redline_strike")
	await _steps.click(_card_at(1))
	ok(screen.hand.held != null, "the card follows the pointer")
	await _steps.click(_foe_at(FAR_LEFT))
	ok(await _until(func() -> bool: return _hurt(FAR_LEFT)), "the left enemy is hit")
	_done()


func test_dropping_a_card_back_or_right_clicking_plays_nothing() -> void:
	await _fight("redline_strike")
	await _steps._drag(_card_at(0), _card_at(3))
	await _steps._wait(0.3)
	eq(screen.combat.hand.size(), 5, "dropped back into the hand")
	await _steps.click(_card_at(1))
	_steps._send(_steps._button(_foe_at(FAR_LEFT), MOUSE_BUTTON_RIGHT), true)
	await _steps._wait(0.3)
	ok(screen.hand.held == null, "right click lets go")
	eq(screen.combat.hand.size(), 5, "nothing was played")
	_done()


func test_a_card_without_a_target_is_played_by_dragging_it_up() -> void:
	await _fight("redline_block")
	await _steps._drag(_card_at(2), Vector2(960, 420))
	ok(await _until(func() -> bool: return screen.combat.player.firewall > 0), "firewall is up")
	_done()


func test_dropping_a_card_on_storage_saves_it() -> void:
	await _fight("redline_strike")
	await _steps._drag(_card_at(2), screen.hud.storage.get_global_rect().get_center())
	ok(await _until(func() -> bool: return screen.combat.storage.size() == 1), "it sits in Storage")
	_done()


# --- Keyboard and controller ------------------------------------------------------------------------

func test_a_stored_card_comes_back_with_one_click() -> void:
	await _fight("spool_strike", "spool")
	await _pad("RIGHT")
	await _key("S")
	ok(await _until(func() -> bool: return screen.hud.storage.slots().size() == 1 and screen.is_up_to_date()), "a card is stored")
	var uid := screen.combat.storage[0].uid
	await _steps.click((screen.hud.storage.slots()[0] as Control).get_global_rect().get_center())
	ok(await _until(func() -> bool: return screen.hand.order.has(uid) and screen.is_up_to_date()), "it is back in the hand")
	eq(screen.hud.storage.slots().size(), 0, "and the slot is free")
	_done()


func test_ending_a_task_asks_first() -> void:
	await _fight("software_rot", "mildew")
	await _key("1")
	await _key("1")
	ok(await _until(func() -> bool: return screen.hud.ram.slots().size() == 1 and screen.is_up_to_date()), "a task is running")
	for answer: String in ["Let it run", "End task"]:
		await _steps.click((screen.hud.ram.slots()[0] as Control).get_global_rect().get_center())
		ok(OsWindow.any_open(), "a window asks")
		eq(screen.combat.tasks.size(), 1, "and nothing has happened yet")
		await _steps._press(answer)
		await _until(func() -> bool: return not OsWindow.any_open() and screen.is_up_to_date())
		eq(screen.combat.tasks.size(), 1 if answer == "Let it run" else 0, answer)
	eq(screen.hud.ram.slots().size(), 0, "its RAM is free")
	_done()


func test_a_lost_fight_ends_the_run() -> void:
	await _fight("redline_strike")
	ok(SaveManager.has_run(), "the run is on file")
	screen.combat.player.hp = 1
	screen._request_end_turn()
	ok(not SaveManager.has_run(), "it is over as soon as the rules say so, whatever is still being shown")
	ok(await _until(func() -> bool: return Game.screen_name == "report"), "the report follows")
	eq(Game.run, null, "nothing can be continued")
	var words: Array = Game.main.current.find_children("*", "RichTextLabel", true, false).map(func(l: RichTextLabel) -> String: return l.get_parsed_text())
	ok(Content.enemy("popup").name in " ".join(words), "and names who did it")
	_done()


func test_number_key_twice_plays_the_card() -> void:
	await _fight("redline_strike")
	await _steps._step("key", ["1"])
	ok(screen.hand.held != null, "first press picks it up")
	await _steps._step("key", ["1"])
	ok(await _until(func() -> bool: return _hurt(FAR_LEFT) or _hurt(FAR_RIGHT)), "second press plays it")
	_done()


func test_controller_picks_a_card_a_target_and_plays() -> void:
	await _fight("redline_strike")
	await _steps._step("pad", ["RIGHT"])
	ok(_tree().root.gui_get_focus_owner() is CardView, "a card has focus")
	await _steps._step("pad", ["A"])
	ok(screen.hand.held != null, "A picks it up")
	var first := screen.hand._aim_target
	await _steps._step("pad", ["RIGHT"])
	ok(screen.hand._aim_target != first, "right moves to the other enemy")
	var target := screen.combat.unit(screen.hand._aim_target)
	await _steps._step("pad", ["A"])
	ok(await _until(func() -> bool: return target != null and target.hp < target.max_hp), "A plays it there")
	_done()


func test_keys_for_overclock_saving_and_ending_the_turn() -> void:
	await _fight("redline_strike")
	await _steps._step("key", ["Q"])
	ok(await _until(func() -> bool: return screen.combat.cpu > 3), "Q overclocks")
	await _steps._step("key", ["RIGHT"])
	await _steps._step("key", ["S"])
	ok(await _until(func() -> bool: return screen.combat.storage.size() == 1), "S saves the selected card")
	await _steps._step("key", ["E"])
	ok(await _until(func() -> bool: return screen.combat.turn == 2), "E ends the turn")
	_done()


# --- What is shown ----------------------------------------------------------------------------------

func test_top_bar_never_runs_ahead_of_the_fight() -> void:
	await _fight("redline_strike")
	var before := screen.combat.player.hp
	screen._request_end_turn()
	ok(screen.combat.player.hp < before, "the rules already know the damage")
	var shown := {}
	for i in PATIENCE:
		var plate: UnitPlate = screen.plates[0]
		shown[plate.hp] = true
		if Game.main.run_bar._hp.text != "%d/%d" % [plate.hp, Game.run.max_hp]:
			ok(false, "top bar says %s while %d is shown" % [Game.main.run_bar._hp.text, plate.hp])
			break
		if screen.can_act() and not screen._events.is_playing:
			break
		await _tree().process_frame
	ok(shown.size() > 1, "the damage was shown along the way")
	eq((screen.plates[0] as UnitPlate).hp, screen.combat.player.hp, "both agree in the end")
	_done()


func test_parts_show_how_far_they_have_counted() -> void:
	await _fight("mildew_strike", "mildew")
	eq(_count_of("starter_mildew"), "1", "it counts turns")
	screen._request_end_turn()
	eq(Game.run.counted("starter_mildew"), 2, "the rules are ahead")
	eq(_count_of("starter_mildew"), "1", "what is shown is not")
	await _until(func() -> bool: return screen.can_act() and not screen._events.is_playing)
	eq(_count_of("starter_mildew"), "2", "the next turn")
	screen._request_end_turn()
	await _until(func() -> bool: return screen.can_act() and not screen._events.is_playing)
	eq(_count_of("starter_mildew"), "0", "on the third it acts and starts over")
	eq(Game.run.counted("forgotten_mug"), -1, "most parts do not count")
	_done()


func _count_of(part: String) -> String:
	return (Game.main.run_bar._icons[part] as PartIcon).count_text()


func test_signs_are_never_hidden_by_the_racks() -> void:
	await _fight("spool_strike", "spool", ["third_party_cookie", "chain_letter", "spambot"])
	var racks := [screen.hud.storage.get_global_rect(), screen.hud.ram.get_global_rect()]
	ok(racks.all(func(rack: Rect2) -> bool: return rack.has_area()), "both racks are on screen")
	var seen := 0
	for unit in screen.combat.living():
		var sign_area := (screen.plates[unit.uid] as UnitPlate)._intents.get_global_rect()
		seen += int(sign_area.has_area())
		for rack: Rect2 in racks:
			ok(not rack.intersects(sign_area), "%s keeps its sign clear of the rack" % unit.name)
	eq(seen, 3, "every enemy shows a sign")
	_done()


func test_a_click_on_a_button_lets_go_of_the_card() -> void:
	await _fight("redline_block")
	await _steps.click(_card_at(1))
	ok(screen.hand.held != null, "the card follows the pointer")
	await _steps.click((Game.main.run_bar.stops()[-1] as Control).get_global_rect().get_center())
	await _steps._wait(0.4)
	ok(screen.hand.held == null, "the card is let go")
	eq(screen.combat.hand.size(), 5, "nothing was played")
	ok(OsWindow.any_open(), "and the button did its work")
	Game.quit_to_desktop()
	await _until(func() -> bool: return not OsWindow.any_open())
	_done()


func test_a_note_covers_neither_rack() -> void:
	await _fight("redline_strike")
	Game.main.toast("Hand is full.")
	await _steps._wait(0.2)
	var note := (Game.main._toasts.get_child(-1) as Control).get_global_rect()
	for rack: Control in [screen.hud.ram, screen.hud.storage]:
		ok(not note.intersects(rack.get_global_rect()), "a note leaves the rack in view")
	for uid: int in screen.combat.living().map(func(foe: Unit) -> int: return foe.uid):
		ok(not note.intersects((screen.plates[uid] as UnitPlate)._intents.get_global_rect()), "and what they are about to do")
	_done()


func test_a_window_closed_with_the_mouse_leaves_no_tooltip() -> void:
	await _fight("redline_strike")
	var deck: Button = Game.main.run_bar._deck
	await _steps.click(deck.get_global_rect().get_center())
	await _steps._wait(0.4)
	var window := OsWindow._modals().back().get_meta("modal") as OsWindow
	var close := window.find_children("*", "Button", true, false)[0] as Button
	await _steps.click(close.get_global_rect().get_center())
	await _steps._wait(0.4)
	ok(not OsWindow.any_open(), "the window is closed")
	ok(not Game.main.tips.visible, "nothing explains a button that nobody points at")
	_done()


func test_nothing_happens_behind_a_boss_introduction() -> void:
	await _open_fight("redline_strike", "redline", ["southbridge"], [], "boss")
	ok(await _until(func() -> bool: return screen.my_turn and not screen._events.is_playing), "the turn has begun behind it")
	ok(not screen.can_act(), "but nothing can be done yet")
	await _key("1")
	ok(screen.hand.held == null, "no card is picked up")
	await _key("E")
	eq(screen.combat.turn, 1, "the turn does not end")
	await _key("A")
	ok(not OsWindow.any_open(), "no pile can be looked through")
	await _key("SPACE")
	ok(screen.can_act(), "Space skips the introduction")
	eq(screen.hud.modulate.a, 1.0, "and everything can be seen")
	await _key("E")
	ok(await _until(func() -> bool: return screen.combat.turn == 2), "now E ends the turn")
	_done()


func test_a_boss_introduction_ends_by_itself() -> void:
	await _open_fight("redline_strike", "redline", ["southbridge"], [], "boss")
	ok(await _until(func() -> bool: return screen.can_act()), "the fight begins")
	await _steps._wait(1.0)
	eq(screen.hand.modulate.a, 1.0, "with everything in sight")
	_done()


func test_a_chain_without_end_is_over_soon() -> void:
	await _fight("redline_strike")
	var chain: Array[Dictionary] = []
	for i in Combat.MAX_EFFECTS:
		chain.append({"t": "firewall", "dst": 0, "n": 1, "fw": i + 1})
	var started := screen._events.shown_seconds
	screen._events.push(chain)
	ok(await _until(func() -> bool: return not screen._events.is_playing), "it comes to an end")
	var took := screen._events.shown_seconds - started
	ok(took > 3.0 and took < LONGEST_CHAIN, "in %.1f seconds" % took)
	eq((screen.plates[0] as UnitPlate).firewall, screen.combat.player.firewall, "and the plate shows what the rules say")
	ok(screen.pops.get_child_count() <= BattleEvents.MAX_POPS, "without burying the screen in numbers")
	_done()


func test_a_long_chain_leaves_time_for_its_end() -> void:
	await _fight("redline_strike", "redline", ["popup"])
	var foe := _enemy(FAR_LEFT)
	foe.hp = 1
	var fight := screen
	var chain: Array[Dictionary] = []
	for i in 400:
		chain.append({"t": "firewall", "dst": 0, "n": 1, "fw": i + 1})
	fight._events.push(chain)
	fight._play(fight.hand.order[0], foe.uid)
	var rig := fight.stage.rigs[foe.uid] as ModelRig
	ok(await _until(func() -> bool: return not is_instance_valid(fight) or not fight.plates.has(foe.uid)), "the enemy falls after all of that")
	if not is_instance_valid(fight):
		return ok(false, "in front of everybody")
	var clock := 0.0
	var last_seen := 0.0
	while is_instance_valid(fight) and Game.main.current == fight:
		await _tree().process_frame
		clock += _steps.get_process_delta_time()
		if is_instance_valid(rig) and rig.is_visible_in_tree():
			last_seen = clock
	ok(last_seen > 0.55, "it falls apart for %.2f s" % last_seen)
	ok(clock > 1.1, "and the next screen comes after %.2f s" % clock)
	_done()


func test_help_does_not_come_later_with_every_call() -> void:
	await _fight("redline_strike")
	eq(screen._events._spawns, 0, "the next to arrive does not wait for those who are here")
	_done()


func test_key_caps_follow_the_device_in_use() -> void:
	await _fight("redline_strike")
	var cap := screen.hud.end_button.find_children("*", "KeyCap", true, false)[0] as KeyCap
	_press(ShotSteps._key(KEY_SHIFT))
	eq(cap.text, Controls.key_label(Controls.binding("end_turn", "key")), "key after the keyboard was used")
	_press(ShotSteps._pad("L3"))
	eq(cap.text, Controls.pad_name(Controls.binding("end_turn", "pad")), "button after the controller was used")
	_press(ShotSteps._key(KEY_SHIFT))
	eq(cap.text, Controls.key_label(Controls.binding("end_turn", "key")), "back to the key")
	_done()


func _press(event: InputEvent) -> void:
	Settings.note_device(event)


func test_open_windows_keep_keys_from_the_fight() -> void:
	await _fight("redline_strike")
	var hand := screen.combat.hand.size()
	PauseMenu.open()
	await _steps._wait(0.4)
	ok(OsWindow.any_open(), "the menu is open")
	for key: String in ["1", "1", "Q", "E"]:
		await _steps._step("key", [key])
	await _steps._wait(0.4)
	eq(screen.combat.hand.size(), hand, "no card was played")
	eq(screen.combat.turn, 1, "and the turn goes on")
	eq(screen.combat.cpu, 3, "without overclocking")
	Game.quit_to_desktop()
	await _until(func() -> bool: return not OsWindow.any_open())
	ok(not OsWindow.any_open(), "a window closes with its screen")
	_done()
