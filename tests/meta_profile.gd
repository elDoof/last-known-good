class_name MetaProfile
extends RefCounted
## Made-up player progress for tests and screenshots of the menus. Runs only against the scratch save folder.


static func clear() -> void:
	for key: String in ["stats", "xp", "levels", "achievements", "flags", "daily"]:
		Profile.set(key, {})
	Profile.history = []
	Profile.mail_read = []
	for kind: String in Profile.SEEN_KINDS:
		Profile.seen[kind] = {}
	SaveManager.delete_run()


## About fifteen runs in: some characters, some wins, two thirds of the content seen.
static func fill_rich() -> void:
	clear()
	Content.ensure()
	Profile.stats = {"runs": 17, "runs_won": 3, "deaths": 14, "fights": 148, "elites": 19, "bosses": 14, "cards_played": 2874, "damage": 24310,
		"max_hit": 84, "overheats": 22, "overclocks": 131, "tasks_started": 143, "glitches": 61, "cards_corrupted": 33, "cards_stored": 88,
		"cards_deleted": 204, "scrap_earned": 6120, "infection_applied": 412, "hits_phased": 9, "turns": 902, "fastest_win": 2417, "max_level": 1,
		"best_act": 3, "daily_runs": 2, "perfect_fights": 17, "won_redline": 2, "won_spool": 1, "beat_southbridge": 5, "beat_mainframe_core": 2,
		"beat_the_scheduler": 1, "max_corrupted": 3}
	Profile.xp = {"redline": 1630, "spool": 890, "mildew": 310, "solder": 90}
	Profile.levels = {"redline": 2, "spool": 1}
	Profile.flags = {"end_shutdown": true, "end_scheduler": true, "recycle_bin": true}
	for pair: Array in [["cards", Content.cards], ["hardware", Content.hardware_defs], ["enemies", Content.enemies], ["events", Content.events], ["lore", Content.lore], ["disks", Content.disks]]:
		var i := 0
		for id: String in pair[1]:
			i += 1
			if i % 3 != 0:
				Profile.seen[pair[0]][id] = 1
	var dead := ["southbridge", "loan_shark", "laserjet_rex", "chiller_knight", "the_fence"]
	var characters := ["redline", "spool", "redline", "mildew", "redline", "solder"]
	var today := int(Time.get_unix_time_from_system())
	for i in 17:
		var won := i in [3, 8, 14]
		Profile.history.append({"character": characters[i % 6], "won": won, "ending": "end_shutdown" if won else "", "score": 410 if won else 90 + i * 11, "act": 3 if won else 1 + i % 3,
			"region": "mainframe" if won else "motherboard", "level": i % 2, "seed": str(88123 + i * 977), "seconds": 1300 + i * 131, "killer": "" if won else dead[i % 5], "daily": "",
			"date": Time.get_date_string_from_unix_time(today - 86400 * (i + 2)), "deck": 14 + i, "floor": 33 if won else 8 + i})
	Profile.daily = {DailyJob.today(): {"score": 212, "won": false, "character": "spool"}}
	Profile.check_achievements()


## A run in progress, saved, so that "Restore session" appears.
static func save_a_run(character := "redline") -> RunState:
	var run := RunState.create(character, 7, 1, {"region": "motherboard"})
	run.enter_act(2, "cooling")
	run.hp = 41
	run.scrap = 133
	for id in ["redline_strike", "redline_block"]:
		run.add_card(id)
	SaveManager.save_run(run)
	return run


## A finished run with a path, a deck and some history, for the endings and the report.
static func finished_run(won: bool) -> RunState:
	var run := RunState.create("redline", 88123, 1, {"region": "motherboard"})
	var kinds := ["combat", "event", "combat", "shop", "combat", "elite", "cache", "combat", "rest", "combat", "rest", "boss"]
	var hp := 70
	for act in (3 if won else 2):
		for i in kinds.size() if act == 0 or won else 7:
			hp = clampi(hp + [-7, 0, -5, 0, -9, -13, 0, -6, 22, -4, 22, -15][i], 3, 76)
			run.history.append({"act": act + 1, "region": ["motherboard", "cooling", "mainframe"][act], "type": kinds[i], "hp": hp})
	run.act = 3 if won else 2
	run.region = "mainframe" if won else "cooling"
	run.hp = hp if won else 0
	run.killer = "" if won else "chiller_knight"
	run.scrap = 87
	var pool := Content.card_pool("redline")
	for i in 11:
		run.add_card(pool[i * 5 % pool.size()].id, i % 3 == 0, i % 5 == 2)
	for def: HardwareDef in Content.hardware_defs.values().slice(8, 15):
		run.hardware.append(def.id)
	run.stats = {"fights": 14, "elites": 2, "bosses": 3 if won else 1, "cards_played": 236, "damage": 1874, "damage_taken": 151, "max_hit": 63, "overclocks": 17, "overheats": 2, "turns": 71, "perfect_fights": 3, "tasks_started": 28, "glitches": 6, "best_act": 3}
	run.seconds = 2511.0
	run.screen = {"type": "ending", "id": "end_shutdown"}
	return run
