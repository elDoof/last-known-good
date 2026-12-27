extends TestCase
## What must never happen to a player's files: lost runs, half-saved fights, crashes on damaged data.

const PROFILE := preload("res://src/core/profile.gd")
const NOTES := "user://saving_test.json"


## A run standing in front of its first fight, saved the way the game saves it.
func _run_in_a_fight() -> RunState:
	Content.ensure()
	var run := RunState.create("redline", 77)
	run.disks = [Content.disks.keys()[0]]
	RunFlow.start_fight(run, "combat", ["popup"])
	Game.run = run
	SaveManager.save_run(run)
	return run


func _clean_up() -> void:
	SaveManager.delete_run()
	Game._outcome = {}
	Game.run = null


# --- Fights -----------------------------------------------------------------------------------------

func test_leaving_in_the_middle_of_a_fight_keeps_nothing_of_it() -> void:
	var run := _run_in_a_fight()
	var before := run.to_dict()
	run.scrap += 30
	run.max_hp -= 1
	run.disks.clear()
	run.counters["some_part"] = 2
	Game.save()
	var loaded := SaveManager.load_run()
	eq([loaded.scrap, loaded.max_hp, loaded.disks, loaded.counters], [before.scrap, before.max_hp, before.disks, before.counters], "as before the fight")
	_clean_up()


func test_outside_fights_saving_keeps_everything() -> void:
	var run := _run_in_a_fight()
	run.screen = {"type": "map"}
	run.scrap += 30
	Game.save()
	eq(SaveManager.load_run().scrap, run.scrap, "saved")
	_clean_up()


func test_a_lost_run_is_gone_before_the_last_animation() -> void:
	_run_in_a_fight()
	var deaths := Profile.stat("deaths")
	Game.close_run(false)
	ok(not SaveManager.has_run(), "file removed")
	eq(Profile.stat("deaths"), deaths + 1, "counted")
	Game.close_run(false)
	Game.save()
	eq(Profile.stat("deaths"), deaths + 1, "counted once")
	ok(not SaveManager.has_run(), "and never written again")
	_clean_up()


# --- Damaged files ----------------------------------------------------------------------------------

func test_the_backup_is_used_when_the_newest_run_does_not_fit() -> void:
	var run := _run_in_a_fight()
	var broken := run.to_dict()
	broken.erase("deck")
	SaveManager.write_json(SaveManager.RUN_PATH, broken)
	var loaded := SaveManager.load_run()
	ok(loaded != null and loaded.scrap == run.scrap, "the older copy is fine")
	_clean_up()


func test_a_run_that_does_not_fit_is_put_aside_not_deleted() -> void:
	var broken := _run_in_a_fight().to_dict()
	broken.hardware = ["part_from_the_future"]
	SaveManager.delete_run()
	SaveManager.write_json(SaveManager.RUN_PATH, broken)
	ok(not Game.continue_run(), "cannot be continued")
	ok(not SaveManager.has_run(), "no longer offered")
	var aside := SaveManager.located(SaveManager.RUN_PATH) + SaveManager.ASIDE
	ok(FileAccess.file_exists(aside), "still there for a later version")
	DirAccess.remove_absolute(aside)
	_clean_up()


func test_run_data_that_would_break_the_game_is_refused() -> void:
	var good := _run_in_a_fight().to_dict()
	ok(RunState.from_dict(good.duplicate(true)) != null, "the untouched data loads")
	var cases := {
		"no seed": func(d: Dictionary) -> void: d.erase("seed_value"),
		"no deck": func(d: Dictionary) -> void: d.erase("deck"),
		"deck is text": func(d: Dictionary) -> void: d.deck = "cards",
		"unknown card": func(d: Dictionary) -> void: d.deck[0].id = "nope",
		"card without a number": func(d: Dictionary) -> void: d.deck[0].erase("uid"),
		"two cards with one number": func(d: Dictionary) -> void: d.deck[0].uid = d.deck[1].uid,
		"unknown disk": func(d: Dictionary) -> void: d.disks = ["nope"],
		"unknown part": func(d: Dictionary) -> void: d.hardware = ["nope"],
		"unknown region": func(d: Dictionary) -> void: d.region = "nope",
		"no screen": func(d: Dictionary) -> void: d.screen = {},
		"unknown screen": func(d: Dictionary) -> void: d.screen = {"type": "nope"},
		"unknown enemy": func(d: Dictionary) -> void: d.screen.enemies = ["nope"],
		"nobody to fight": func(d: Dictionary) -> void: d.screen.enemies = [],
		"unknown event": func(d: Dictionary) -> void: d.screen = {"type": "event", "id": "nope", "page": "start"},
		"Integrity is text": func(d: Dictionary) -> void: d.hp = "lots",
		"map is a list": func(d: Dictionary) -> void: d.map = [],
		"stop that is not on the map": func(d: Dictionary) -> void: d.node = "99:99",
		"stored card that is not in the deck": func(d: Dictionary) -> void: d.storage = [987654],
	}
	for name: String in cases:
		var damaged: Dictionary = good.duplicate(true)
		(cases[name] as Callable).call(damaged)
		eq(RunState.from_dict(damaged), null, name)
	_clean_up()


func test_every_screen_of_a_run_can_be_saved_and_loaded() -> void:
	Content.ensure()
	var run := RunState.create("spool", 12)
	var screens := [{"type": "map"}, {"type": "shop", "stock": Rewards.shop_stock(run)}, {"type": "rest", "used": false},
		{"type": "cache", "hardware": Rewards.random_hardware(run, run.rng("cache"))}, {"type": "event", "id": Content.events.keys()[0], "page": "start"},
		{"type": "reward", "loot": Rewards.for_fight(run, "elite")}, {"type": "reward", "loot": Rewards.for_fight(run, "boss")},
		{"type": "route", "options": ["cooling", "blackmarket"]}, {"type": "ending", "id": "end_shutdown"}]
	for screen: Dictionary in screens:
		run.screen = screen
		SaveManager.save_run(run)
		var loaded := SaveManager.load_run()
		ok(loaded != null, "%s loads" % screen.type)
		if loaded != null:
			eq(loaded.screen, screen, "%s is the same" % screen.type)
	SaveManager.delete_run()


# --- Writing ----------------------------------------------------------------------------------------

func test_a_failed_write_leaves_both_copies_alone() -> void:
	SaveManager.write_json(NOTES, {"n": 1})
	SaveManager.write_json(NOTES, {"n": 2})
	var blocker := SaveManager.located(NOTES) + ".tmp"
	DirAccess.make_dir_absolute(blocker)  # Stands in for a disk that refuses the file.
	ok(not SaveManager.write_json(NOTES, {"n": 3}), "reported")
	DirAccess.remove_absolute(blocker)
	eq(SaveManager.read_json(NOTES), {"n": 2}, "newest copy")
	DirAccess.remove_absolute(SaveManager.located(NOTES))
	eq(SaveManager.read_json(NOTES), {"n": 1}, "backup")
	SaveManager.remove(NOTES)


func test_a_profile_from_another_version_is_kept() -> void:
	SaveManager.write_json(PROFILE.PATH, {"version": 99, "stats": {"runs": 12}})
	var profile: Node = PROFILE.new()
	profile.load_file()
	eq(profile.stat("runs"), 0, "not used")
	profile.save()
	profile.save()
	var aside := SaveManager.located(PROFILE.PATH) + SaveManager.ASIDE
	var kept: Variant = JSON.parse_string(FileAccess.get_file_as_string(aside)) if FileAccess.file_exists(aside) else null
	ok(kept is Dictionary and int(kept.stats.runs) == 12, "still on disk")
	DirAccess.remove_absolute(aside)
	SaveManager.remove(PROFILE.PATH)
	profile.free()


func test_a_damaged_profile_field_does_not_take_the_rest_with_it() -> void:
	SaveManager.write_json(PROFILE.PATH, {"version": PROFILE.VERSION, "stats": {"runs": 12}, "xp": "lots", "seen": {"cards": []}})
	var profile: Node = PROFILE.new()
	profile.load_file()
	eq(profile.stat("runs"), 12, "good part is used")
	eq(profile.xp, {}, "bad part starts empty")
	eq(profile.stat("cards_seen"), 0, "no crash on the wrong type")
	SaveManager.remove(PROFILE.PATH)
	profile.free()
