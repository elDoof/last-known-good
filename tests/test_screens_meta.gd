extends MetaCase
## The main menu and its programs: every window with an empty and a rich profile, the daily job, the control panel
## and the texts they are made of. The runner turns script errors into failures, so opening a window is a test in itself.

## Statistics that the game counts without a certificate for them.
const COUNTED := ["runs", "runs_won", "deaths", "best_act", "max_level", "scrap_earned", "cards_played", "cards_corrupted",
	"overheats", "cards_seen", "hardware_seen", "enemies_seen", "events_seen", "lore_found"]
const DAYS := 400
const DAY := 86400
const SOME_DAY := "2026-01-01"
const SOME_DAY_NUMBER := 2034092470  ## FNV-1a of "lkg/daily/2026-01-01", worked out outside the engine.


# --- Windows ----------------------------------------------------------------------------------------

func test_every_program_opens_and_closes_with_any_profile() -> void:
	for is_rich: bool in [false, true]:
		var desk := await _desktop(is_rich)
		for id: String in PROGRAMS:
			var what := "%s with %s profile" % [id, "a rich" if is_rich else "an empty"]
			Apps.launch(id)
			await _frames(4)
			ok(desk.windows.has(id), "%s opens" % what)
			var win := desk.windows.window_of(id)
			if win == null:
				continue
			_has_no_leftovers(_words(win), what)
			var focused := _tree().root.gui_get_focus_owner()
			ok(focused != null and win.is_ancestor_of(focused), "%s takes the focus" % what)
			await _escape()
			ok(not desk.windows.has(id), "%s closes with Escape" % what)
	var focused := _tree().root.gui_get_focus_owner()
	ok(focused != null, "the desktop has the focus back")


func test_windows_fit_the_screen_at_the_largest_text() -> void:
	var desk := await _desktop(true)
	Settings.put("text_scale", 1.25)
	for id: String in PROGRAMS:
		Apps.launch(id)
		await _frames(4)
		var win := desk.windows.window_of(id)
		ok(win != null and win.size.x <= desk.size.x and win.size.y <= desk.size.y, "%s is %s" % [id, win.size if win != null else Vector2.ZERO])
		await _escape()
	Settings.reset(["text_scale"])


func test_the_index_shows_every_kind_and_its_details() -> void:
	await _desktop(true)
	for id: String in Content.enemies:
		Profile.see("enemies", id)
	Apps.launch("collection")
	await _frames(3)
	var index: CollectionWindow = (Game.main.current as DesktopScreen).windows.window_of("collection").get_meta("owner")
	for kind: String in ["cards", "hardware", "disks", "enemies"]:
		index.show_tab(kind)
		await _frames(2)
		var ids := index._table().keys().filter(func(id: String) -> bool: return Profile.has_seen(kind, id))
		ok(index._grid.get_child_count() > 0, "%s are listed" % kind)
		for id: String in [ids[0], ids[ids.size() / 2], ids[-1]]:
			var detail := IndexDetail.open(kind, ids, id)
			await _frames(3)
			_has_no_leftovers(_words(detail), "%s %s" % [kind, id])
			await _escape()
		eq(_modals().size(), 0, "details of %s close" % kind)


func test_turning_a_page_keeps_the_place_of_keys_and_controllers() -> void:
	await _desktop(true)
	Apps.launch("collection")
	await _frames(3)
	var index: CollectionWindow = (Game.main.current as DesktopScreen).windows.window_of("collection").get_meta("owner")
	(index._grid.get_child(1) as Control).grab_focus()
	index._pager.turn(1)
	await _frames(2)
	var holder := _tree().root.gui_get_focus_owner()
	ok(holder != null and index._grid.is_ancestor_of(holder), "on a card of the new page")


func test_desktop_remembers_where_icons_were_put() -> void:
	var desk := await _desktop(false)
	var icon: DesktopIcon = desk._icons.help
	icon.position = desk._session.position + Vector2(120, 90)
	desk._on_dropped(icon)
	var kept := icon.position
	ok(not Rect2(kept, DesktopIcon.cell()).grow(-8.0).intersects(Rect2(desk._session.position, desk._session.size)), "it does not lie on the session window")
	Game.goto("desktop")
	await _frames(3)
	eq(((Game.main.current as DesktopScreen)._icons.help as DesktopIcon).position, kept, "same place next time")


# --- What the programs show ----------------------------------------------------------------------------

func test_secret_certificates_give_nothing_away() -> void:
	var desk := await _desktop(false)
	Apps.launch("certificates")
	await _frames(3)
	var words := _words(desk.windows.window_of("certificates"))
	for entry: Dictionary in Content.achievements:
		eq(str(entry.name) in words, not entry.get("hidden", false), "'%s' can be read" % entry.name)


func test_mail_waits_for_things_that_really_happen() -> void:
	Content.ensure()
	var counted := COUNTED + Content.achievements.map(func(e: Dictionary) -> String: return str(e.get("stat", "")))
	var ids := {}
	for message: Dictionary in MailWindow.all():
		ok(not ids.has(message.id), "mail '%s' exists once" % message.id)
		ids[message.id] = true
		ok(message.has("flag") or message.stat in counted, "mail '%s' waits for '%s'" % [message.id, message.get("stat", "")])
		for field: String in ["from", "subject", "body"]:
			ok(str(message.get(field, "")) != "", "mail '%s' has a %s" % [message.id, field])


func test_reading_mail_and_files_clears_the_badge() -> void:
	var desk := await _desktop(true)
	var before := MailWindow.unread()
	ok(before > 0, "there is post")
	Apps.launch("mail")
	await _frames(3)
	ok(MailWindow.unread() < before, "the open message counts as read")
	eq((desk._icons.mail as DesktopIcon)._badge_label.text, str(MailWindow.unread()), "the icon knows")


func test_bin_and_code_leave_their_marks() -> void:
	var desk := await _desktop(false)
	Apps.launch("recycle")
	await _frames(2)
	ok(Profile.flags.has("recycle_bin"), "looking into the bin counts")
	await _escape()
	for code: int in DesktopScreen.KONAMI:
		var event := InputEventKey.new()
		event.keycode = code as Key
		event.pressed = true
		desk._input(event)
	ok(Profile.flags.has("konami"), "the code counts")


func test_an_emptied_bin_is_full_again_even_if_its_window_stayed_open() -> void:
	var desk := await _desktop(false)
	Apps.launch("recycle")
	await _frames(2)
	await _press(desk, "Empty the bin")
	Apps.launch("recycle")
	await _frames(3)
	ok("restored" in _words(desk.windows.window_of("recycle")), "it says that everything came back")


func test_every_enemy_move_is_explained() -> void:
	Content.ensure()
	for enemy: EnemyDef in Content.enemies.values().filter(func(e: EnemyDef) -> bool: return e.name != e.id):
		for id: String in enemy.moves:
			var facts := EnemyHabits.facts(enemy.moves[id].get("ops", []))
			ok(facts != "", "%s, %s says what it does" % [enemy.id, id])
			_has_no_leftovers(_plain(facts), "%s, %s" % [enemy.id, id])


func test_every_borrowed_work_is_credited() -> void:
	var desk := await _desktop(false)
	Apps.launch("credits")
	await _frames(2)
	var win := desk.windows.window_of("credits")
	var about: CreditsWindow = win.get_meta("owner")
	var words := {}
	for page: Array in CreditsWindow.PAGES:
		about._show(page[0])
		await _frames(2)
		words[page[0]] = _words(win)
		_has_no_leftovers(words[page[0]], "About, %s" % page[1])
	ok(CreditFiles.rows().size() > 50, "the lists were found")
	for row: Dictionary in CreditFiles.rows():
		for field: String in ["title", "author", "license"]:
			ok(str(row.get(field, "")) != "", "%s has a %s" % [row.get("file", "a row"), field])
		if not CreditFiles.is_own(row):
			ok(words.has(row.area) and row.title in words[row.area] and row.author in words[row.area], "%s by %s is shown" % [row.title, row.author])
	ok(CreditFiles.texts().size() > 0 and CreditFiles.texts().all(func(text: Array) -> bool: return str(text[1]).length() > 500), "licence texts are complete")
	ok("Godot" in words.engine, "the engine is named")


func test_tutorial_and_manual_have_no_gaps() -> void:
	await _desktop(false)
	for device: String in ["keyboard", "controller"]:
		Settings.put("pad_glyphs", device)
		for hint: Array in Tutorial.HINTS:
			_has_no_leftovers(_plain(Tutorial._words(hint)), "hint %s, %s" % [hint[0], device])
		for page in ManualPages.PAGES.size():
			var sheet := UI.column(0)
			ManualPages.fill(page, sheet)
			ok(sheet.get_child_count() > 1, "page %d has something on it" % (page + 1))
			_has_no_leftovers(_words(sheet), "manual page %d, %s" % [page + 1, device])
			sheet.free()
	Settings.reset(["pad_glyphs"])


# --- Daily job --------------------------------------------------------------------------------------

func test_the_same_date_is_the_same_job() -> void:
	Content.ensure()
	eq(DailyJob._number(SOME_DAY), SOME_DAY_NUMBER, "the number of a date never changes")
	var start := int(Time.get_unix_time_from_datetime_string(SOME_DAY))
	var seeds := {}
	for i in DAYS:
		var date := Time.get_date_string_from_unix_time(start + i * DAY)
		var job := DailyJob.for_date(date)
		eq(DailyJob.for_date(date), job, date)
		seeds[job.seed] = true
		ok(Content.characters.has(job.character) and Content.regions.has(job.region), "%s can be played" % date)
		eq(job.mods.size(), 2, "%s has two modifiers" % date)
		ok(job.mods.any(func(m: Dictionary) -> bool: return m.kind != "bad"), "%s is not all bad news" % date)
	eq(seeds.size(), DAYS, "every day is different")


func test_daily_job_starts_and_asks_before_it_ends_a_run() -> void:
	var desk := await _desktop(true)
	MetaProfile.save_a_run()
	var records := Profile.history.size()
	Apps.launch("daily")
	await _frames(3)
	await _press(desk, "Try it again")
	eq(_modals().size(), 1, "it asks about the run on file")
	await _press(Game.main.overlay, "End it and start")
	var job := DailyJob.for_date(DailyJob.today())
	eq([Game.run.daily_date, Game.run.character, Game.run.seed_value, Game.run.region], [job.date, job.character, job.seed, job.region], "today's job")
	eq(Profile.history.size(), records + 1, "the old run is on record")
	eq(str(Profile.history[0].killer), "abandoned", "as given up")


func test_the_daily_job_files_a_won_run_as_won() -> void:
	var desk := await _desktop(true)
	MetaProfile.save_a_run()
	var won := SaveManager.load_run()
	won.screen = {"type": "ending", "id": "end_scheduler"}
	SaveManager.save_run(won)
	Game.goto("desktop")
	await _frames(3)
	desk = Game.main.current as DesktopScreen
	ok("ending" in _words(desk).to_lower(), "the desktop says what is left to do")
	Apps.launch("daily")
	await _frames(3)
	await _press(desk, "Try it again")
	await _press(Game.main.overlay, "File it and start")
	eq([Profile.history[0].won, Profile.history[0].ending], [true, "end_scheduler"], "a win stays a win")


func test_a_new_day_does_not_take_the_focus_away() -> void:
	var desk := await _desktop(true)
	Apps.launch("daily")
	await _frames(3)
	var daily: DailyWindow = desk.windows.window_of("daily").get_meta("owner")
	(daily._page.find_children("*", "Button", true, false)[-1] as Button).grab_focus()
	daily._job = DailyJob.for_date(SOME_DAY)
	daily._tick()
	await _frames(2)
	var holder := _tree().root.gui_get_focus_owner()
	ok(holder != null and daily._page.is_ancestor_of(holder), "on a button of the new page")


# --- Control panel ----------------------------------------------------------------------------------

func test_control_panel_covers_every_setting() -> void:
	var shown := []
	for tab: String in SettingsSpec.TABS:
		shown.append_array(SettingsSpec.keys_of(tab))
		for row: Dictionary in SettingsSpec.TABS[tab]:
			var standard: Variant = Settings.DEFAULTS[row.key]
			var is_offered: bool = standard >= row.slider[0] and standard <= row.slider[1] if row.has("slider") \
				else row.options.any(func(option: Array) -> bool: return ChoiceRow.is_same_value(option[0], standard))
			ok(is_offered, "the standard value of %s can be chosen" % row.key)
	shown.sort()
	var known := Settings.DEFAULTS.keys()
	known.sort()
	eq(shown, known, "one row for every setting")


func test_every_setting_survives_a_restart() -> void:
	await _desktop(false)
	for tab: String in SettingsSpec.TABS:
		for row: Dictionary in SettingsSpec.TABS[tab]:
			var values: Array = row.options.map(func(option: Array) -> Variant: return option[0]) if row.has("options") else row.slider.slice(0, 2)
			for value: Variant in values:
				Settings.put(row.key, value)
				var copy := _reloaded()
				for key: String in Settings.DEFAULTS:
					eq(copy.val(key), Settings.val(key), "%s after %s = %s" % [key, row.key, value])
		Settings.reset(SettingsSpec.keys_of(tab))
	eq(Settings._values, Settings.DEFAULTS, "resetting every page restores everything")


func test_a_damaged_settings_file_falls_back() -> void:
	SaveManager.write_json(Settings.PATH, {"quality": "ultra", "vol_music": "loud", "fps_cap": 60, "unknown": 1})
	var copy := _reloaded()
	eq(copy.val("quality"), Settings.DEFAULTS.quality, "an unknown preset")
	eq(copy.val("vol_music"), Settings.DEFAULTS.vol_music, "a word instead of a number")
	eq(copy.val("fps_cap"), 60, "the rest is kept")
	Settings.put("fps_cap", 30)  # Writes a sound file again.
	Settings.reset(["fps_cap"])


func test_damaged_bindings_fall_back_one_by_one() -> void:
	Settings._values["bindings"] = {"end_turn": 5, "overclock": {"key": "x", "pad": JOY_BUTTON_Y}, "unknown": []}
	eq(Controls.binding("end_turn", "key"), KEY_E, "a number instead of a pair")
	eq(Controls.binding("overclock", "key"), KEY_Q, "a word instead of a key")
	eq(Controls.binding("overclock", "pad"), JOY_BUTTON_Y, "the rest is kept")
	Controls.rebind("end_turn", "key", KEY_G)
	eq(Controls.binding("end_turn", "key"), KEY_G, "and can be changed again")
	Settings.reset(["bindings"])
	Controls.install()


func test_rebinding_swaps_and_survives() -> void:
	Settings.reset(["bindings"])
	var before := Controls.binding("end_turn", "key")
	var other := Controls.binding("overclock", "key")
	Controls.rebind("end_turn", "key", other)
	eq([Controls.binding("end_turn", "key"), Controls.binding("overclock", "key")], [other, before], "the two swap places")
	eq(_reloaded().val("bindings"), Settings.val("bindings"), "after a restart")
	for action: String in Controls.ACTIONS:
		ok(not Controls.binding(action, "key") in BindingList.RESERVED_KEYS, "%s keeps off the menu keys" % action)
		ok(not Controls.binding(action, "pad") in BindingList.RESERVED, "%s keeps off the menu buttons" % action)
	Settings.reset(["bindings"])
	Controls.install()
