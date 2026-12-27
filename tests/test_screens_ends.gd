extends TestCase
## The screens at both ends of a run: choosing a machine, the four endings and the performance report.
## Presses the buttons a player would and checks what the run and the profile look like afterwards.

const PATIENCE := 400          ## Frames to wait for something before giving up.
const WINDOW := Vector2i(1920, 1080)
const SPEED := 12.0
const LARGEST_TEXT := 1.25
const ENDINGS := ["end_shutdown", "end_scheduler", "end_restore", "end_corrupt"]


# --- Helpers ----------------------------------------------------------------------------------------

## A clean desk: the real main scene, an empty or a rich profile, no saved run and no open windows.
func _set_up(is_rich: bool) -> void:
	Content.ensure()
	if Game.main == null:
		OS.set_environment("LKG_SHOT", "1")  # Keeps Main from opening the boot screen.
		_tree().current_scene.add_child((load("res://src/main.tscn") as PackedScene).instantiate())
	_tree().root.size = WINDOW
	Engine.time_scale = SPEED
	for shade: Node in _windows():
		shade.remove_meta("modal")
		shade.queue_free()
	SaveManager.delete_run()
	SaveManager.write_json(SelectScreen.CHOICE_PATH, {})
	Game.run = null
	Settings.put("text_scale", 1.0)
	if is_rich:
		MetaProfile.fill_rich()
	else:
		MetaProfile.clear()


## Open windows only. The tooltips live on the same layer and have to stay.
func _windows() -> Array:
	return Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal") and not n.is_queued_for_deletion())


func _tree() -> SceneTree:
	return Engine.get_main_loop() as SceneTree


func _frames(n: int) -> void:
	for i in n:
		await _tree().process_frame


func _until(check: Callable) -> bool:
	for i in PATIENCE:
		if check.call():
			return true
		await _frames(1)
	return check.call()


func _reach(name: String, what: String) -> void:
	ok(await _until(func() -> bool: return Game.screen_name == name), "%s: on '%s', not '%s'" % [what, Game.screen_name, name])
	await _frames(2)


func _select(data := {}) -> SelectScreen:
	Game.goto("select", data)
	await _frames(3)
	return Game.main.current as SelectScreen


func _press(root: Node, text: String) -> void:
	for button: Button in root.find_children("*", "Button", true, false):
		if button.is_visible_in_tree() and not button.disabled and not button.is_queued_for_deletion() and text.to_lower() in button.text.to_lower():
			button.pressed.emit()
			await _frames(2)
			return
	ok(false, "there is no button '%s'" % text)


func _words(root: Node) -> String:
	var out := ""
	for node: Node in root.find_children("*", "Control", true, false):
		if node is Label:
			out += node.text + "\n"
		elif node is RichTextLabel:
			out += node.get_parsed_text() + "\n"
	return out


## A real key, down and up again, the way it arrives from the keyboard.
func _key(code: Key) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = is_down
		_tree().root.push_input(event)
	await _frames(2)


func _pad(button: JoyButton) -> void:
	for is_down: bool in [true, false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = is_down
		_tree().root.push_input(event)
	await _frames(2)


func _click(at: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.position = at
	motion.global_position = at
	_tree().root.push_input(motion)
	for is_down: bool in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = at
		event.global_position = at
		event.pressed = is_down
		_tree().root.push_input(event)
	await _frames(2)


## Points at the middle of every button that can be seen and asks the engine what the mouse would hit there.
func _check_mouse(what: String) -> void:
	for button: Button in Game.main.current.find_children("*", "Button", true, false):
		if not button.is_visible_in_tree() or button.disabled or button.mouse_filter == Control.MOUSE_FILTER_IGNORE:
			continue
		var motion := InputEventMouseMotion.new()
		motion.position = button.get_global_rect().get_center()
		motion.global_position = motion.position
		_tree().root.push_input(motion)
		var hit := _tree().root.gui_get_hovered_control()
		ok(hit != null and (hit == button or button.is_ancestor_of(hit)), "%s: the mouse reaches '%s' at %s, not %s" % [what, button.text, motion.position, hit])


func _open_ending(id: String) -> EndingScreen:
	_set_up(false)
	Game.run = MetaProfile.finished_run(true)
	Game.run.screen = {"type": "ending", "id": id}
	Game.show_run()
	await _reach("ending", id)
	return Game.main.current as EndingScreen


## Turns every page of the ending on screen, presses the key where one is asked for, and stops at the title.
func _read_ending(screen: EndingScreen) -> int:
	var keys := 0
	for guard in 60:
		if screen._is_title:
			return keys
		if screen.needs_key() and screen.key_button.visible:
			screen.key_button.pressed.emit()
			keys += 1
		else:
			screen.advance()
		await _frames(1)
	ok(false, "the ending '%s' has a last page" % screen.id)
	return keys


# --- Choosing a machine -----------------------------------------------------------------------------

func test_select_offers_every_machine_and_starts_only_the_ones_in_stock() -> void:
	for is_rich: bool in [false, true]:
		_set_up(is_rich)
		var screen: SelectScreen = await _select()
		eq(screen.roster.ids.size(), Content.characters.size(), "every machine is on the strip")
		eq(screen.character, "redline", "the first machine is chosen")
		eq(screen.first_focus(), screen.roster, "focus starts on the strip")
		for id: String in screen.roster.ids:
			screen.roster.choose(id)
			await _frames(1)
			eq(screen.order.start_button.disabled, not Profile.is_unlocked(id), "%s can be started only when it is unlocked" % id)
			eq(screen.studio.is_shadow, not Profile.is_unlocked(id), "%s is a silhouette while it is locked" % id)


func test_locked_machine_says_how_to_get_it_and_keeps_its_deck_to_itself() -> void:
	_set_up(false)
	var screen: SelectScreen = await _select()
	screen.roster.choose("spool")
	await _frames(1)
	var text := _words(screen.spec)
	ok(str(Content.character("spool").unlock_text) in text, "the condition is there")
	ok(not Content.card("spool_strike").name in text, "the deck is not")
	screen.order.start_requested.emit()
	await _frames(2)
	eq(Game.run, null, "a locked machine does not start")


func test_start_button_starts_the_run_that_was_ordered() -> void:
	_set_up(true)
	var screen: SelectScreen = await _select()
	screen.roster.choose("spool")
	screen.order._set_region("junkyard")
	screen.order.set_level(1)
	screen.order._set_length(true)
	screen.order._seed.text = "4711"
	screen.order.start_button.pressed.emit()
	await _reach("map", "after the start button")
	var run := Game.run
	eq([run.character, run.region, run.level, run.endless, run.seed_value], ["spool", "junkyard", 1, true, 4711], "the order")
	ok(SaveManager.has_run(), "the run is saved")
	SaveManager.delete_run()
	var again: SelectScreen = await _select()
	eq([again.character, again.order.region, again.order.level, again.order.endless], ["spool", "junkyard", 1, true], "the last order is remembered")


func test_select_works_from_the_keyboard_alone() -> void:
	_set_up(true)
	var screen: SelectScreen = await _select()
	await _key(KEY_RIGHT)
	eq(screen.character, screen.roster.ids[1], "right takes the next machine")
	await _key(KEY_LEFT)
	eq(screen.character, screen.roster.ids[0], "left goes back")
	await _key(KEY_ENTER)
	eq(_tree().root.gui_get_focus_owner(), screen.order.start_button, "enter moves on to the start button")
	await _key(KEY_ENTER)
	await _reach("map", "and enter again starts")
	await _select()
	await _key(KEY_ESCAPE)
	await _reach("desktop", "escape leaves")


func test_level_cannot_go_past_what_was_won() -> void:
	_set_up(true)
	var screen: SelectScreen = await _select()
	screen.order.set_level(99)
	eq(screen.order.level, Profile.max_level("redline"), "the highest open level")
	screen.order.set_level(-3)
	eq(screen.order.level, 0, "the lowest level")
	eq(screen.order._print.get_child_count(), Content.levels.size(), "every rule is listed")


func test_endless_waits_for_the_first_win() -> void:
	_set_up(false)
	eq(SelectOrder.endless_open(), false, "closed at first")
	var order := SelectOrder.make(400.0, {"endless": true})
	eq(order.options().endless, false, "an old choice does not open it")
	order.free()
	Profile.stats = {"runs_won": 1}
	eq(SelectOrder.endless_open(), true, "open after a win")


func test_seed_field_takes_numbers_words_and_nothing() -> void:
	eq(SelectOrder.seed_from("  "), 0, "empty means random")
	eq(SelectOrder.seed_from(" 123 "), 123, "a number is itself")
	eq(SelectOrder.seed_from("Volcano"), SelectOrder.seed_from("volcano "), "words ignore case and spaces")
	ok(SelectOrder.seed_from("-5") > 0 and SelectOrder.seed_from("0") > 0, "never zero or less")


func test_starting_over_a_saved_run_asks_first_and_books_the_old_one() -> void:
	_set_up(true)
	MetaProfile.save_a_run()
	var runs_before := Profile.stat("runs")
	var screen: SelectScreen = await _select()
	screen.order.start_button.pressed.emit()
	await _frames(2)
	eq(Game.screen_name, "select", "nothing has started yet")
	await _press(Game.main.overlay, "End it and start")
	await _reach("map", "after confirming")
	eq(Profile.stat("runs"), runs_before + 1, "the old run counts")
	eq(Profile.history[0].killer, "abandoned", "as one that was given up")
	eq(Game.run.history.size(), 0, "and a fresh one has begun")


func test_a_run_left_at_its_ending_is_booked_as_won() -> void:
	_set_up(true)
	MetaProfile.save_a_run()
	var won := SaveManager.load_run()
	won.screen = {"type": "ending", "id": "end_shutdown"}
	SaveManager.save_run(won)
	var before := [Profile.stat("runs_won"), Profile.stat("deaths")]
	var screen: SelectScreen = await _select()
	screen.order.start_button.pressed.emit()
	await _frames(2)
	ok(not "still running" in _words(Game.main.overlay), "it does not say the run is still going")
	await _press(Game.main.overlay, "File it and start")
	await _reach("map", "after confirming")
	eq([Profile.stat("runs_won"), Profile.stat("deaths")], [before[0] + 1, before[1]], "a win stays a win")
	eq([Profile.history[0].won, Profile.history[0].ending, Profile.history[0].killer], [true, "end_shutdown", ""], "with its ending")


func test_a_run_file_that_does_not_fit_is_kept_when_another_run_starts() -> void:
	_set_up(false)
	MetaProfile.save_a_run()
	var broken := SaveManager.load_run().to_dict()
	broken.hardware = ["part_from_the_future"]
	SaveManager.delete_run()
	SaveManager.write_json(SaveManager.RUN_PATH, broken)
	Game.new_run("redline")
	await _reach("map", "with the new run")
	var aside := SaveManager.located(SaveManager.RUN_PATH) + SaveManager.ASIDE
	ok(FileAccess.file_exists(aside), "the old file is still there for a version that can read it")
	eq(SaveManager.load_run().hardware, Game.run.hardware, "and the new run is on file")
	DirAccess.remove_absolute(aside)


func test_nothing_changes_the_order_once_it_is_placed() -> void:
	_set_up(true)
	var screen: SelectScreen = await _select()
	screen.hold_order()
	await _key(KEY_2)
	await _pad(JOY_BUTTON_RIGHT_SHOULDER)
	await _click(screen.roster.get_global_transform() * screen.roster._frame(3).get_center())
	eq(screen.character, screen.roster.ids[0], "the machine that was ordered")


func test_looking_at_another_machine_keeps_the_level() -> void:
	_set_up(true)
	Profile.levels = {"redline": 5, "spool": 1}
	var screen: SelectScreen = await _select()
	screen.order.set_level(4)
	screen.roster.choose("spool")
	eq(screen.order.level, 1, "as much as this one may do")
	screen.roster.choose("redline")
	eq(screen.order.level, 4, "and back to what was asked for")


func test_order_form_stays_on_the_page_with_the_largest_text() -> void:
	_set_up(true)
	Settings.put("text_scale", LARGEST_TEXT)
	var screen: SelectScreen = await _select()
	for id: String in screen.roster.ids:
		screen.roster.choose(id)
		await _frames(2)
		ok(screen.order.get_global_rect().end.x <= screen.size.x, "%s: the form ends at %d of %d" % [id, screen.order.get_global_rect().end.x, screen.size.x])
		ok(screen.order.start_button.get_global_rect().end.y <= screen.size.y, "%s: the start button is on the page" % id)
	Settings.put("text_scale", 1.0)


# --- Endings ----------------------------------------------------------------------------------------

func test_every_ending_can_be_read_to_the_report() -> void:
	for id: String in ENDINGS:
		for is_rich: bool in [false, true]:
			_set_up(is_rich)
			Game.run = MetaProfile.finished_run(true)
			Game.run.screen = {"type": "ending", "id": id}
			Game.show_run()
			await _reach("ending", id)
			var screen := Game.main.current as EndingScreen
			eq(screen.id, id, "the ending on screen")
			eq(await _read_ending(screen), 1 if id in ["end_shutdown", "end_restore"] else 0, "%s: keys to press" % id)
			eq(screen.first_focus(), screen.next_button, "%s: focus is on the way out" % id)
			screen.next_button.pressed.emit()
			await _reach("report", id)
			ok(Profile.flags.has(id), "%s is in the profile" % id)
			eq(Profile.history[0].ending, id, "and in the history")
			ok(not SaveManager.has_run(), "the save is gone")


## Every press does one thing: it completes the page or it turns it. It never skips the page with the key.
func test_one_press_never_turns_two_pages() -> void:
	for id: String in ENDINGS:
		var screen: EndingScreen = await _open_ending(id)
		for guard in 40:
			if screen._is_title or screen.needs_key():
				break
			var before := screen._at
			await _key(KEY_ENTER)
			ok(screen._at - before in [0, 1] or screen._is_title, "%s: from page %d to %d" % [id, before, screen._at])
		eq(screen.needs_key(), id in ["end_shutdown", "end_restore"], "%s stops at its key" % id)


## The tube counts her steps while the page is read. A fast reader must not have them printed over the morning.
func test_a_fast_reader_does_not_outrun_the_footsteps() -> void:
	var screen: EndingScreen = await _open_ending("end_restore")
	var tube: Object = screen.stage.desk.screen
	for guard in 40:
		if screen.needs_key() and screen.key_button.visible:
			break
		screen.advance()
	eq(tube.prompt, EndingNight.QUESTION, "the question is up when the key is offered")
	screen.press_key()
	eq(tube.prompt, "Good morning.", "the morning has come")
	await _tree().create_timer(6.0).timeout
	eq(tube.prompt, "Good morning.", "and it stays")


func test_centred_lines_are_even_and_lose_nothing() -> void:
	Content.ensure()
	var font := UI.font("regular")
	const WIDTH := 600.0
	for id: String in ENDINGS:
		for text: String in Content.story.endings[id].pages:
			var set_text := LineBalance.apply(text, font, 28, WIDTH)
			eq(set_text.replace("\n", " ").split(" ", false), text.replace("\n", " ").split(" ", false), "%s: the words" % id)
			eq(set_text.count("\n\n"), text.count("\n\n"), "%s: the paragraphs" % id)
			for line in set_text.split("\n"):
				ok(font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x <= WIDTH, "'%s' fits" % line)
	eq(LineBalance.apply("one two three four", font, 28, 5000.0), "one two three four", "short lines stay whole")
	eq(LineBalance.apply("", font, 28, 100.0), "", "nothing stays nothing")


func test_the_letter_itself_answers_and_so_does_the_controller() -> void:
	for entry: Array in [["end_shutdown", KEY_N, KEY_Y], ["end_restore", KEY_Y, KEY_N]]:
		for has_pad: bool in [false, true]:
			var screen: EndingScreen = await _open_ending(entry[0])
			for guard in 40:
				if screen.needs_key() and screen.key_button.visible:
					break
				await _key(KEY_ENTER)
			var at := screen._at
			await _key(entry[2])
			eq(screen._at, at, "%s: the other letter does nothing" % entry[0])
			if has_pad:
				await _pad(JOY_BUTTON_A)
			else:
				await _key(entry[1])
			eq(screen._at, at + 1, "%s: answered" % entry[0])


func test_escape_skips_an_ending_but_not_the_credit_for_it() -> void:
	var screen: EndingScreen = await _open_ending("end_restore")
	await _key(KEY_ESCAPE)
	ok(screen._is_title, "escape goes to the title")
	eq(screen.endings_seen(), 1, "the first of four")
	screen.finish()
	screen.finish()
	await _reach("report", "after skipping")
	eq(Profile.stat("runs_won"), 1, "counted once")


# --- The report -------------------------------------------------------------------------------------

func test_score_lines_add_up_to_the_score() -> void:
	Content.ensure()
	for has_won: bool in [true, false]:
		for level in [0, 3, 10]:
			var run := MetaProfile.finished_run(has_won)
			run.level = level
			run.loop = level / 3
			run.fragments = 2
			var sum := 0
			for line: Array in ReportSheet.score_lines(run, has_won):
				sum += int(line[1])
			eq(sum, RunFlow.score(run, has_won), "level %d" % level)


func test_lost_run_names_what_stopped_it_and_can_be_run_again() -> void:
	_set_up(true)
	Game.run = MetaProfile.finished_run(false)
	Game.finish_run(false)
	await _reach("report", "after losing")
	var screen := Game.main.current as ReportScreen
	eq(screen.sheet.verdict(), "FAULTY", "the stamp")
	ok(Content.enemy("chiller_knight").name in screen.sheet.summary(), "the summary names the enemy")
	ok("Cooling Chambers" in screen.sheet.summary(), "and the place")
	screen.skip()
	screen.finds.skip_all()
	await _frames(2)
	ok(screen.again_button.is_visible_in_tree(), "there is a way on")
	eq(screen.first_focus(), screen.again_button, "focus is on it")
	screen.again_button.pressed.emit()
	await _reach("map", "run again")
	eq([Game.run.character, Game.run.level, Game.run.region, Game.run.history.size()], ["redline", 1, "motherboard", 0], "the same machine from the start")


func test_first_win_reveals_everything_it_opened_one_by_one() -> void:
	_set_up(false)
	Game.run = MetaProfile.finished_run(true)
	Game.finish_run(true, "end_scheduler")
	await _reach("report", "after winning")
	var screen := Game.main.current as ReportScreen
	var result: Dictionary = screen._data.result
	screen.skip()
	eq(screen.sheet.track.points, int(result.xp), "the points are all counted")
	var kinds := screen.finds.pages.map(func(page: Dictionary) -> String: return page.kind)
	eq(kinds.count("machine"), result.characters.size(), "one page per machine")
	eq(kinds.count("card") + kinds.count("part"), result.unlocked.size(), "one page per card and part")
	ok("endless" in kinds and "level" in kinds, "endless mode and the next level open")
	var certificates := 0
	for page: Dictionary in screen.finds.pages:
		certificates += page.list.size() if page.kind == "certificates" else 0
	eq(certificates, result.achievements.size(), "every certificate is shown")
	for i in screen.finds.pages.size():
		eq(screen.finds.at, i, "page %d is up" % i)
		ok(screen.finds.is_open(), "as a window")
		await _press(screen.finds, "Good" if i == screen.finds.pages.size() - 1 else "Next")
	ok(screen.again_button.is_visible_in_tree(), "then the choices")
	await _press(screen, "Choose a machine")
	await _reach("select", "choosing")
	ok((Game.main.current as SelectScreen).character in result.characters, "a new machine is picked out")


func test_winning_a_level_again_does_not_announce_the_next_one_twice() -> void:
	_set_up(false)
	var run := MetaProfile.finished_run(true)
	for round_number in 2:
		var result := Profile.finish_run(run, true, "end_shutdown")
		var kinds := ReportFinds.plan({"run": run, "won": true, "result": result}).map(func(page: Dictionary) -> String: return page.kind)
		eq("level" in kinds, round_number == 0, "win %d" % (round_number + 1))


func test_report_prints_every_kind_of_run() -> void:
	_set_up(false)
	var short := RunState.create("rev0", 5, 0, {"region": "junkyard"})
	short.killer = "abandoned"
	var odd := MetaProfile.finished_run(false)
	odd.killer = "somebody_unknown"
	odd.region = "nowhere"
	var long := MetaProfile.finished_run(true)
	long.loop = 4
	long.endless = true
	for i in 5:
		long.history.append_array(MetaProfile.finished_run(true).history)
	for run: RunState in [short, odd, long]:
		var sheet := ReportSheet.build({"run": run, "won": run == long, "ending": "", "result": {}})
		Game.main.add_child(sheet)
		await _frames(2)
		ok(sheet.summary() != "", "it says what happened")
		eq(sheet.verdict(), "KNOWN GOOD" if run == long else ("UNPLUGGED" if run == short else "FAULTY"), "the stamp for '%s'" % run.killer)
		sheet.queue_free()


## On the paper, in the room, and on a button that is part of the paper.
func test_a_click_anywhere_hurries_the_report() -> void:
	for at: Vector2 in [Vector2(300, 300), Vector2(1600, 300), Vector2(985, 720)]:
		_set_up(true)
		Game.run = MetaProfile.finished_run(false)
		Game.finish_run(false)
		await _reach("report", "after losing")
		var screen := Game.main.current as ReportScreen
		ok(not screen._is_done, "it takes its time")
		await _click(at)
		ok(screen._is_done or screen.finds.is_open(), "a click at %s hurries it up" % at)
		ok(Game.main.overlay.get_children().filter(func(n: Node) -> bool: return n.has_meta("modal")).is_empty(), "and does nothing else")


func test_every_button_can_be_hit_with_the_mouse() -> void:
	_set_up(true)
	await _select()
	_check_mouse("select")
	for id: String in ENDINGS:
		var ending: EndingScreen = await _open_ending(id)
		_check_mouse(id)
		ending.show_title()
		await _frames(2)
		_check_mouse(id + " title")
	_set_up(false)
	Game.run = MetaProfile.finished_run(true)
	Game.finish_run(true, "end_scheduler")
	await _reach("report", "after winning")
	var report := Game.main.current as ReportScreen
	report.skip()
	await _frames(2)
	_check_mouse("a find")
	report.finds.skip_all()
	await _frames(2)
	_check_mouse("the choices")


func test_large_text_still_shows_the_whole_report() -> void:
	_set_up(false)
	Settings.put("text_scale", LARGEST_TEXT)
	Game.run = MetaProfile.finished_run(true)
	Game.finish_run(true, "end_corrupt")
	await _reach("report", "with large text")
	var screen := Game.main.current as ReportScreen
	screen.skip()
	await _frames(2)
	ok(screen.sheet.get_global_rect().position.y >= 0.0, "the headline is on screen")
	var record: Rect2 = screen.sheet.track.get_global_rect()
	ok(record.end.y <= screen.size.y and record.position.y >= 0.0, "the record is on screen, from %d to %d of %d" % [record.position.y, record.end.y, screen.size.y])
	Settings.put("text_scale", 1.0)


func test_missing_data_leads_back_to_the_desktop() -> void:
	for name: String in ["report", "ending"]:
		_set_up(false)
		Game.goto(name, {})
		await _reach("desktop", name + " without a run")


func test_leaves_a_clean_desk() -> void:
	_set_up(false)
	Engine.time_scale = 1.0
	await _frames(2)
	eq(SaveManager.has_run(), false, "no run is left behind")
