extends Node
## Everything that outlives a run (autoload "Profile"): statistics, unlocks, discoveries, achievements.
## Progression is horizontal. Ranks add new options to the pools; they never make you stronger.

signal discovered(kind: String, id: String)

const PATH := "user://profile.json"
const VERSION := 1
const RANK_XP := [150, 400, 800, 1400, 2200, 3200, 4500]
const LOCKED_UNCOMMONS := 4
const LOCKED_RARES := 3
const LOCKED_HARDWARE := {"uncommon": 8, "rare": 6}
const HISTORY_LIMIT := 60
const SEEN_KINDS := ["cards", "hardware", "enemies", "events", "lore", "disks"]
## Things a run remembers that count towards achievements.
const RUN_FLAGS := ["no_damage_boss", "no_hardware_act", "overheat_kill", "full_ram_same", "rich", "one_hp_win"]
const MAX_STATS := ["max_hit", "best_act", "max_corrupted", "endless_loops"]

var stats := {}
var seen := {}
var xp := {}
var levels := {}  ## Highest Deprecation Level unlocked per character.
var achievements := {}
var flags := {}
var history: Array = []
var daily := {}
var mail_read: Array = []


func _ready() -> void:
	load_file()


func load_file() -> void:
	for kind: String in SEEN_KINDS:
		seen[kind] = {}
	var data := SaveManager.read_json(PATH)
	if data.is_empty():
		return
	if int(data.get("version", 0)) != VERSION:
		SaveManager.put_aside(PATH)
		return
	for key: String in ["stats", "xp", "levels", "achievements", "flags", "history", "daily", "mail_read"]:
		if typeof(data.get(key)) == typeof(get(key)):
			set(key, data[key])
	var found: Dictionary = data.seen if data.get("seen") is Dictionary else {}
	for kind: String in SEEN_KINDS:
		seen[kind] = found[kind] if found.get(kind) is Dictionary else {}


func save() -> void:
	SaveManager.write_json(PATH, {"version": VERSION, "stats": stats, "seen": seen, "xp": xp, "levels": levels,
		"achievements": achievements, "flags": flags, "history": history, "daily": daily, "mail_read": mail_read})


func stat(key: String) -> int:
	match key:
		"cards_seen": return seen.cards.size()
		"hardware_seen": return seen.hardware.size()
		"enemies_seen": return seen.enemies.size()
		"events_seen": return seen.events.size()
		"lore_found": return seen.lore.size()
	return int(stats.get(key, 0))


## Marks something as discovered. Returns true the first time.
func see(kind: String, id: String) -> bool:
	if id == "" or seen[kind].has(id):
		return false
	seen[kind][id] = 1
	discovered.emit(kind, id)
	return true


func has_seen(kind: String, id: String) -> bool:
	return seen[kind].has(id)


# --- Unlocks ----------------------------------------------------------------------------------------

func rank(character: String) -> int:
	var points := int(xp.get(character, 0))
	return RANK_XP.filter(func(need: int) -> bool: return points >= need).size()


func total_ranks() -> int:
	return Content.characters.keys().reduce(func(sum: int, id: String) -> int: return sum + rank(id), 0)


func is_unlocked(character: String) -> bool:
	var need: Dictionary = Content.character(character).get("unlock", {})
	if need.is_empty() or flags.has("unlock_all"):
		return true
	var options: Array = need.get("any", [need])
	return options.any(func(o: Dictionary) -> bool: return stat(o.stat) >= int(o.gte))


## The cards a character unlocks, in order. Rank n unlocks entry n-1.
func unlock_track(character: String) -> Array:
	var own := func(rarity: String) -> Array:
		return Content.cards.values().filter(func(d: CardDef) -> bool: return d.char == character and d.rarity == rarity)
	var late: Array = own.call("uncommon").slice(-LOCKED_UNCOMMONS) + own.call("rare").slice(-LOCKED_RARES)
	return late.map(func(d: CardDef) -> String: return d.id)


func hardware_track() -> Array:
	var out := []
	for rarity: String in LOCKED_HARDWARE:
		var defs := Content.hardware_defs.values().filter(func(d: HardwareDef) -> bool: return d.rarity == rarity)
		out.append_array(defs.slice(-int(LOCKED_HARDWARE[rarity])).map(func(d: HardwareDef) -> String: return d.id))
	return out


func locked_ids() -> Array:
	if flags.has("unlock_all"):
		return []
	var out := hardware_track().slice(total_ranks())
	for id: String in Content.characters:
		out.append_array(unlock_track(id).slice(rank(id)))
	return out


func max_level(character: String) -> int:
	return 10 if flags.has("unlock_all") else mini(10, int(levels.get(character, 0)))


# --- End of a run -----------------------------------------------------------------------------------

## Folds a finished run into the profile. Returns what changed, for the performance report.
func finish_run(run: RunState, won: bool, ending: String) -> Dictionary:
	var chars_before := Content.characters.keys().filter(is_unlocked)
	var locked_before := locked_ids()
	var points := RunFlow.score(run, won)
	_merge_stats(run, won, ending)
	xp[run.character] = int(xp.get(run.character, 0)) + points
	if won and run.level >= max_level(run.character):
		levels[run.character] = mini(10, run.level + 1)
	if run.daily_date != "":
		var best := int(daily.get(run.daily_date, {}).get("score", -1))
		if points > best:
			daily[run.daily_date] = {"score": points, "won": won, "character": run.character}
	history.push_front({"character": run.character, "won": won, "ending": ending, "score": points, "act": run.act, "region": run.region,
		"level": run.level, "seed": str(run.seed_value), "seconds": int(run.seconds), "killer": run.killer, "daily": run.daily_date,
		"date": Time.get_date_string_from_system(), "deck": run.deck.size(), "floor": run.history.size()})
	history = history.slice(0, HISTORY_LIMIT)
	var locked_after := locked_ids()
	var result := {"score": points, "rank": rank(run.character), "xp": int(xp[run.character]),
		"characters": Content.characters.keys().filter(func(id: String) -> bool: return is_unlocked(id) and not (id in chars_before)),
		"unlocked": locked_before.filter(func(id: String) -> bool: return not (id in locked_after)),
		"achievements": check_achievements()}
	save()
	return result


func _merge_stats(run: RunState, won: bool, ending: String) -> void:
	for key: String in run.stats:
		if key in MAX_STATS:
			stats[key] = maxi(stat(key), int(run.stats[key]))
		elif typeof(run.stats[key]) in [TYPE_INT, TYPE_FLOAT]:
			stats[key] = int(stats.get(key, 0)) + int(run.stats[key])
	_add("runs", 1)
	_add("runs_won" if won else "deaths", 1)
	if run.daily_date != "":
		_add("daily_runs", 1)
	for flag: String in run.flags:
		if flag in RUN_FLAGS:
			flags[flag] = true
	if int(run.stats.get("stack_overflow", 0)) > 0:
		flags["stack_overflow"] = true
	if not won:
		return
	_add("won_" + run.character, 1)
	flags[ending] = true
	stats["max_level"] = maxi(stat("max_level"), run.level)
	var seconds := int(run.seconds)
	if seconds > 0 and (stat("fastest_win") == 0 or seconds < stat("fastest_win")):
		stats["fastest_win"] = seconds
	if run.deck.size() <= 10:
		flags["tiny_deck_win"] = true
	if run.deck.size() >= 40:
		flags["huge_deck_win"] = true
	if run.corrupted_count() == run.deck.size():
		flags["all_corrupted_win"] = true


func _add(key: String, n: int) -> void:
	stats[key] = stat(key) + n


func set_flag(id: String) -> void:
	if not flags.has(id):
		flags[id] = true
		check_achievements()
		save()


## Awards anything newly earned and returns those entries.
func check_achievements() -> Array:
	var fresh := []
	for entry: Dictionary in Content.achievements:
		if achievements.has(entry.id):
			continue
		var earned := flags.has(entry.flag) if entry.has("flag") else (stat(entry.stat) >= int(entry.get("gte", 1)) if not entry.has("lte") else stat(entry.stat) > 0 and stat(entry.stat) <= int(entry.lte))
		if earned:
			achievements[entry.id] = Time.get_date_string_from_system()
			fresh.append(entry)
	return fresh
