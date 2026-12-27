extends TestCase
## Saving, the profile, run flow and the sound manifest. Headless runs use a scratch folder of their own.

const PROFILE := preload("res://src/core/profile.gd")
const AUDIO := preload("res://src/core/audio.gd")
const SCRATCH := "user://services_test.json"


func _profile() -> Node:
	Content.ensure()
	var profile: Node = PROFILE.new()
	for kind: String in PROFILE.SEEN_KINDS:
		profile.seen[kind] = {}
	return profile


func _run(seed_value := 5) -> RunState:
	Content.ensure()
	return RunState.create("redline", seed_value)


# --- Saving -----------------------------------------------------------------------------------------

func test_save_falls_back_to_the_backup_when_the_file_is_damaged() -> void:
	SaveManager.write_json(SCRATCH, {"n": 1})
	SaveManager.write_json(SCRATCH, {"n": 2})
	eq(SaveManager.read_json(SCRATCH), {"n": 2}, "newest")
	var file := FileAccess.open(SaveManager.located(SCRATCH), FileAccess.WRITE)
	file.store_string("{\"n\": ")
	file.close()
	eq(SaveManager.read_json(SCRATCH), {"n": 1}, "backup")
	SaveManager.remove(SCRATCH)
	eq(SaveManager.read_json(SCRATCH), {}, "gone, backup included")


func test_headless_saves_never_touch_the_players_files() -> void:
	ok(SaveManager.located("user://run.json").begins_with("user://test/"), "redirected")


func test_a_run_continues_from_disk_exactly() -> void:
	var run := _run(77)
	RunFlow.enter(run, str(run.map.rows[0][0].id))
	SaveManager.save_run(run)
	ok(SaveManager.has_run(), "saved")
	var loaded := SaveManager.load_run()
	ok(loaded.screen.seed is int, "large whole numbers stay whole")
	eq(loaded.screen, run.screen, "screen")
	var same := RunFlow.make_combat(run)
	var again := RunFlow.make_combat(loaded)
	eq(again.hand.map(func(c: CardInst) -> String: return c.def.id), same.hand.map(func(c: CardInst) -> String: return c.def.id), "same opening hand")
	SaveManager.delete_run()
	ok(not SaveManager.has_run(), "deleted")
	eq(SaveManager.load_run(), null, "nothing to load")


# --- Profile ----------------------------------------------------------------------------------------

func test_discoveries_count_once() -> void:
	var profile := _profile()
	profile.seen.enemies["popup"] = 1
	ok(profile.has_seen("enemies", "popup"), "seen")
	ok(not profile.see("enemies", "popup"), "not new again")
	eq(profile.stat("enemies_seen"), 1, "one")
	profile.free()


func test_ranks_unlock_cards_in_order() -> void:
	var profile := _profile()
	var track: Array = profile.unlock_track("redline")
	eq(track.size(), PROFILE.RANK_XP.size(), "one card per rank")
	eq(profile.rank("redline"), 0, "starts at zero")
	ok(track[0] in profile.locked_ids(), "locked at first")
	profile.xp["redline"] = PROFILE.RANK_XP[0]
	eq(profile.rank("redline"), 1, "first rank")
	ok(not (track[0] in profile.locked_ids()), "first card open")
	ok(track[1] in profile.locked_ids(), "second still locked")
	profile.free()


func test_finishing_a_run_is_recorded() -> void:
	var profile := _profile()
	var run := _run()
	run.stats["max_hit"] = 40
	var first: Dictionary = profile.finish_run(run, true, "end_shutdown")
	run.stats["max_hit"] = 12
	profile.finish_run(run, false, "")
	eq(profile.stat("runs"), 2, "runs")
	eq(profile.stat("runs_won"), 1, "wins")
	eq(profile.stat("deaths"), 1, "deaths")
	eq(profile.stat("max_hit"), 40, "a best is kept, not added")
	eq(profile.max_level("redline"), 1, "a win opens the next level")
	eq(profile.history.size(), 2, "history")
	ok(profile.flags.has("end_shutdown"), "ending remembered")
	ok(int(first.score) > RunFlow.score(run, false), "winning scores more")
	SaveManager.remove(PROFILE.PATH)
	profile.free()


func test_every_character_can_be_unlocked() -> void:
	var profile := _profile()
	var open := Content.characters.keys().filter(func(id: String) -> bool: return id != "test" and profile.is_unlocked(id))
	ok(not open.is_empty(), "someone is playable on first launch")
	profile.flags["unlock_all"] = true
	eq(profile.locked_ids(), [], "accessibility unlock opens everything")
	profile.free()


# --- Run flow ---------------------------------------------------------------------------------------

func test_an_act_leads_to_the_next() -> void:
	var run := _run()
	run.hp = 10
	RunFlow.take_route(run, "cooling")
	eq(run.act, 2, "act")
	eq(run.region, "cooling", "region")
	eq(run.hp, 10 + ceili((run.max_hp - 10) * RunFlow.BOSS_HEAL), "partly repaired")


func test_three_fragments_open_the_hidden_fight() -> void:
	var run := _run()
	run.fragments = RunFlow.FRAGMENTS_NEEDED
	run.hp = 5
	RunFlow._finish_story(run, "mainframe_core")
	eq(run.screen, {"type": "route", "options": ["secret"]}, "the way there is shown first")
	RunFlow.take_route(run, "secret")
	eq(run.act, 4, "act four")
	eq(run.region, "secret", "region")
	eq(run.hp, ceili(run.max_hp * RunFlow.SECRET_HP), "patched up a little")
	eq(run.screen.enemies, ["session_zero"], "session zero")
	run.fragments = 0
	RunFlow._finish_story(run, "mainframe_core")
	eq(run.screen, {"type": "ending", "id": "end_shutdown"}, "ordinary ending")


func test_run_achievements_can_be_earned() -> void:
	var run := _run()
	run.flags.erase("_act_hardware")
	RunFlow.take_route(run, "cooling")
	ok(run.flags.has("no_hardware_act"), "act without hardware")
	run.flags.erase("no_hardware_act")
	run.gain_hardware(str(Content.hardware_defs.keys()[3]))
	RunFlow.take_route(run, "mainframe")
	ok(not run.flags.has("no_hardware_act"), "hardware was gained")
	run.change_scrap(RunState.RICH_SCRAP)
	ok(run.flags.has("rich"), "rich")


func test_a_new_run_has_not_gained_hardware_yet() -> void:
	ok(not _run().flags.has("_act_hardware"), "the starting part does not count")


func test_dying_to_overheat_is_remembered() -> void:
	card("t_boil", {"type": "utility", "cost": 0, "ops": [{"op": "heat", "n": 500}]})
	var c := fight(["t_boil", "t_boil", "t_boil", "t_boil", "t_boil"], [foe("f")])
	play(c, "t_boil")
	c.end_turn()
	eq(c.phase, "lost", "dead")
	ok(c.run.flags.has("overheat_kill"), "noted")


func test_filling_ram_with_one_card_is_remembered() -> void:
	card("t_same", {"type": "process", "size": 1, "cost": 0, "triggers": []})
	var c := fight(["t_same", "t_same", "t_same", "t_same", "t_same"], [foe("f")])
	play(c, "t_same")
	ok(not c.run.flags.has("full_ram_same"), "not full yet")
	for i in c.ram_max() - 1:
		play(c, "t_same")
	ok(c.run.flags.has("full_ram_same"), "full")


# --- Sound ------------------------------------------------------------------------------------------

func test_every_sound_in_the_manifest_exists() -> void:
	var manifest: Dictionary = Content.read_json("res://assets/audio/audio.json")
	for id: String in manifest.sfx:
		ok(not manifest.sfx[id].files.is_empty(), id + " has files")
		for file: String in manifest.sfx[id].files:
			ok(Audio._stream(file, "sfx") != null, "%s: %s" % [id, file])
	for id: String in manifest.music:
		for file: String in Audio._files_for(id):
			ok(Audio._stream(file, "music") != null, "%s: %s" % [id, file])


func test_every_sound_the_code_plays_is_in_the_manifest() -> void:
	var manifest: Dictionary = Content.read_json("res://assets/audio/audio.json")
	var pattern := RegEx.create_from_string("Audio\\.(play|music)\\(\"([^\"]+)\"")
	for path in _scripts("res://src"):
		for hit in pattern.search_all(FileAccess.get_file_as_string(path)):
			var group: Dictionary = manifest.sfx if hit.get_string(1) == "play" else manifest.music
			ok(group.has(hit.get_string(2)), "%s plays %s" % [path, hit.get_string(2)])


func test_the_combat_stem_plays_on_top_of_the_calm_one() -> void:
	var stream: AudioStreamSynchronized = Audio._music_stream("motherboard")
	eq(stream.stream_count, 2, "two stems")
	Audio._set_combat_level(0.0, stream)
	ok(stream.get_sync_stream_volume(1) <= AUDIO.SILENT + 0.1, "combat silent when calm")
	Audio._set_combat_level(1.0, stream)
	ok(absf(stream.get_sync_stream_volume(1)) < 0.01, "combat full")
	ok(absf(stream.get_sync_stream_volume(0)) < 0.01, "calm stays full")
	Audio._layers = null


func _scripts(folder: String) -> Array[String]:
	var out: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		if file.ends_with(".gd"):
			out.append(folder.path_join(file))
	for sub in DirAccess.get_directories_at(folder):
		out.append_array(_scripts(folder.path_join(sub)))
	return out


# --- Picture quality --------------------------------------------------------------------------------

func test_the_picture_starts_at_a_level_that_suits_the_chip() -> void:
	var own := RenderingDevice.DEVICE_TYPE_DISCRETE_GPU
	var shared := RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU
	for case: Array in [
			["NVIDIA GeForce RTX 3060", "NVIDIA", own, "high"],
			["Apple M1 Pro (Apple7)", "Apple", shared, "high"],
			["AMD Custom GPU 0405 (RADV VANGOGH)", "AMD", shared, "medium"],
			["Intel(R) Iris(R) Xe Graphics", "Intel", shared, "medium"],
			["Intel(R) UHD Graphics 620", "Intel", shared, "low"],
			["llvmpipe (LLVM 17.0.6, 256 bits)", "Mesa", RenderingDevice.DEVICE_TYPE_CPU, "low"],
			["", "", RenderingDevice.DEVICE_TYPE_OTHER, "high"]]:
		eq(Settings.quality_for(case[0], case[1], case[2]), case[3], "'%s'" % case[0])


func test_large_windows_do_not_get_more_pixels_than_needed() -> void:
	eq(AutoResolution.scale_for(Vector2i(1920, 1080), "high", 0), 1.0, "every pixel at 1080p")
	eq(AutoResolution.scale_for(Vector2i(1280, 800), "low", 0) > 0.95, true, "and on a small screen even at low quality")
	for size: Vector2i in [Vector2i(2560, 1440), Vector2i(3024, 1964), Vector2i(3840, 2160), Vector2i(5120, 1440)]:
		var scale := AutoResolution.scale_for(size, "high", 0)
		var pixels := size.x * size.y * scale * scale
		ok(scale < 1.0 and is_equal_approx(pixels, AutoResolution.PIXELS.high), "%s gets the same number as the rest" % size)


func test_a_slow_chip_gets_fewer_pixels_and_a_quick_one_keeps_them() -> void:
	var allowed := 15.0
	var auto := _auto_on_a_large_window()
	_feed(auto, 9.0, 40, allowed)
	eq(auto.steps, 0, "quick enough")
	for i in 40:  # A long frame now and then is no reason.
		_feed(auto, 60.0, 0.1, allowed)
		_feed(auto, 9.0, 0.9, allowed)
	eq(auto.steps, 0, "hiccups do not count")
	_feed(auto, 21.0, AutoResolution.SURE + 1, allowed)
	eq(auto.steps, 1, "too slow for a while")
	_feed(auto, 14.0, 60, allowed)
	eq(auto.steps, 1, "just right")
	_feed(auto, 5.0, AutoResolution.SURE, allowed)
	eq(auto.steps, 1, "a short pause changes nothing")
	_feed(auto, 5.0, 60, allowed)
	eq(auto.steps, 0, "a long one does")
	auto.free()


func test_a_bad_minute_does_not_blur_the_whole_evening() -> void:
	var root := (Engine.get_main_loop() as SceneTree).root
	var auto := _auto_on_a_large_window()
	_feed(auto, 40.0, 80, 15.0)
	var seen := range(auto.steps + 1).map(func(steps: int) -> float: return AutoResolution.scale_for(root.size, Settings.val("quality"), steps))
	for i in range(1, seen.size()):
		ok(seen[i] < seen[i - 1], "step %d makes a difference" % i)
	ok(auto.steps > 2, "%d steps down" % auto.steps)
	var samples := 0
	while auto.steps > 0 and samples < 2000:
		_feed(auto, 4.0, 1, 15.0)
		samples += 1
	ok(samples * AutoResolution.SAMPLE / 60.0 < 90.0, "sharp again after %d s" % (samples * AutoResolution.SAMPLE / 60.0))
	auto.free()


func test_the_picture_does_not_keep_changing() -> void:
	var auto := _auto_on_a_large_window()
	var changes := 0
	for i in 400:  # Too slow when sharp, room to spare when soft.
		var before := auto.steps
		_feed(auto, 16.0 if auto.steps == 0 else 7.0, 1, 15.0)
		changes += absi(auto.steps - before)
	ok(changes < 12, "%d changes in 400 samples" % changes)
	auto.free()


func _auto_on_a_large_window() -> AutoResolution:
	(Engine.get_main_loop() as SceneTree).root.size = Vector2i(1920, 1080)
	return AutoResolution.new()


## Hands over the times of `samples` times as many frames as are judged together.
func _feed(auto: AutoResolution, ms: float, samples: float, allowed: float) -> void:
	for i in roundi(AutoResolution.SAMPLE * samples):
		auto.judge(ms, allowed)
