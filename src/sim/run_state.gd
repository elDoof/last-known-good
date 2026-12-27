class_name RunState
extends RefCounted
## Everything about the current run. Serialises to plain JSON for autosave.

const RICH_SCRAP := 500
const SAVE_VERSION := 1
const BASE_DISK_SLOTS := 3
const START_SCRAP := 60
const LOOP_HP := 0.6
const LOOP_DAMAGE := 0.3
const CARD_UID_START := 1000

var seed_value := 0
var character := "redline"
var level := 0
var daily_date := ""
var daily_mods: Array = []
var endless := false
var loop := 0

var act := 1
var region := "motherboard"
var map := {}
var node := ""  ## "row:col" of the current node, "" before the first move.
var visited: Array = []
var screen := {"type": "map"}  ## What to show on resume: {"type", ...data}.

var hp := 70
var max_hp := 70
var scrap := START_SCRAP
var deck: Array[CardInst] = []
var hardware: Array = []
var disks: Array = []
var storage: Array = []  ## uids of deck cards sitting in Storage between fights.
var counters := {}
var fragments := 0
var fragment_acts: Array = []
var flags := {}
var seen_events: Array = []
var removals := 0
var fights_this_act := 0
var rare_pity := 0
var locked: Array = []  ## Card and hardware ids not yet unlocked when the run began.
var stats := {}
var history: Array = []
var seconds := 0.0
var killer := ""

var _next_uid := CARD_UID_START
var _streams := {}


static func create(character_id: String, run_seed: int, deprecation := 0, options := {}) -> RunState:
	var run := RunState.new()
	var info := Content.character(character_id)
	run.character = character_id
	run.seed_value = run_seed
	run.level = deprecation
	run.daily_date = options.get("daily_date", "")
	run.daily_mods = options.get("daily_mods", [])
	run.endless = options.get("endless", false)
	run.locked = options.get("locked", [])
	run.max_hp = int(info.hp)
	for id: String in info.deck:
		for i in int(info.deck[id]):
			run.add_card(id)
	var starter := "starter_" + character_id
	if Content.hardware_defs.has(starter):
		run.gain_hardware(starter)
		run.flags.erase("_act_hardware")
	run.max_hp += int(run.rule("max_hp"))
	run.hp = maxi(1, floori(run.max_hp * (1.0 + run.rule("start_hp_pct"))))
	for i in int(run.rule("start_junk")):
		run.add_card("bad_sector")
	var rng := run.rng("start")
	for i in int(run.rule("start_corrupt")):
		var clean := run.deck.filter(func(c: CardInst) -> bool: return not c.corrupted and c.def.char != "junk")
		if not clean.is_empty():
			clean[rng.randi() % clean.size()].corrupted = true
	run.enter_act(1, options.get("region", "motherboard"))
	return run


## A generator for one purpose. Each call advances that stream only, so choices in one system never
## change the outcomes of another, and a reload repeats exactly.
func rng(stream: String) -> RandomNumberGenerator:
	var n := int(_streams.get(stream, 0))
	_streams[stream] = n + 1
	var out := RandomNumberGenerator.new()
	out.seed = hash("%d/%s/%d" % [seed_value, stream, n])
	return out


func enter_act(new_act: int, new_region: String) -> void:
	act = new_act
	region = new_region
	map = MapGen.generate(rng("map"), int(rule("extra_elites")))
	map["boss"] = Rewards.boss_encounter(self)
	node = ""
	visited = []
	fights_this_act = 0
	screen = {"type": "map"}


# --- Modifiers --------------------------------------------------------------------------------------

func rule_mods() -> Array:
	var out := []
	for entry: Dictionary in Content.levels:
		if int(entry.level) <= level:
			out.append_array(entry.mods)
	for entry: Dictionary in Content.daily_mods:
		if entry.id in daily_mods:
			out.append_array(entry.mods)
	return out


func rule(name: String) -> float:
	return _sum(rule_mods(), name)


## Passive modifier outside fights: character, hardware, region and rules, unconditional entries only.
func mod(name: String) -> float:
	var total := rule(name) + _sum(Content.character(character).get("mods", []), name)
	total += _sum(Content.region(region).get("mods", []), name)
	for id: String in hardware:
		total += _sum(Content.hardware(id).mods, name)
	return total


static func _sum(mods: Array, name: String) -> float:
	var total := 0.0
	for entry: Dictionary in mods:
		if entry.mod == name and not entry.has("if"):
			total += float(entry.n)
	return total


func scaled_enemy_hp(def: EnemyDef, base: int) -> int:
	var pct := rule("enemy_hp_pct") + LOOP_HP * loop
	if def.tier == "elite" or def.tier == "boss":
		pct += rule(def.tier + "_hp_pct")
	return maxi(1, roundi(base * (1.0 + pct)))


func enemy_damage_pct(def: EnemyDef) -> float:
	var pct := rule("enemy_dmg_pct") + LOOP_DAMAGE * loop
	if def.tier == "elite" or def.tier == "boss":
		pct += rule(def.tier + "_dmg_pct")
	return pct


## How far a part that acts every so many times has counted. -1 for any other part.
func counted(id: String) -> int:
	var at := Content.hardware(id).triggers.find_custom(func(trigger: Dictionary) -> bool: return trigger.has("every"))
	return -1 if at < 0 else int(counters.get("%s:%d" % [id, at], 0))


func disk_slots() -> int:
	return maxi(0, BASE_DISK_SLOTS + int(mod("potion_slots")))


# --- Changing the run -------------------------------------------------------------------------------

func add_card(id: String, upgraded := false, corrupted := false) -> CardInst:
	var def := Content.card(id)
	if def == null:
		return null
	var inst := CardInst.create(def, _next_uid, upgraded, corrupted)
	_next_uid += 1
	deck.append(inst)
	return inst


func remove_card(uid: int) -> void:
	deck = deck.filter(func(c: CardInst) -> bool: return c.uid != uid)
	storage.erase(uid)


func card_by_uid(uid: int) -> CardInst:
	for inst in deck:
		if inst.uid == uid:
			return inst
	return null


func gain_hardware(id: String) -> void:
	if id in hardware:
		return
	hardware.append(id)
	flags["_act_hardware"] = true
	for entry: Dictionary in Content.hardware(id).mods:
		if entry.mod == "max_hp":
			change_max_hp(int(entry.n))


func lose_hardware(id: String) -> void:
	hardware.erase(id)


func gain_disk(id: String) -> bool:
	if disks.size() >= disk_slots():
		return false
	disks.append(id)
	return true


func change_scrap(n: int) -> void:
	scrap = maxi(0, scrap + n)
	if n > 0:
		count("scrap_earned", n)
	note_scrap()


func note_scrap() -> void:
	if scrap >= RICH_SCRAP:
		flags["rich"] = true


## Never kills outside a fight: events leave you with at least 1.
func change_hp(n: int) -> void:
	if n > 0:
		n = floori(n * (1.0 + mod("heal_pct")))
	hp = clampi(hp + n, 1, max_hp)


func change_max_hp(n: int) -> void:
	max_hp = maxi(1, max_hp + n)
	hp = clampi(hp + maxi(0, n), 1, max_hp)


func corrupted_count() -> int:
	return deck.filter(func(c: CardInst) -> bool: return c.corrupted).size()


func count(key: String, n := 1) -> void:
	stats[key] = int(stats.get(key, 0)) + n


func finish_fight(combat: Combat) -> void:
	hp = maxi(0, combat.player.hp)
	storage = combat.storage.filter(func(c: CardInst) -> bool: return not c.temporary).map(func(c: CardInst) -> int: return c.uid)
	for key: String in combat.stats:
		if key == "max_hit":
			stats[key] = maxi(int(stats.get(key, 0)), int(combat.stats[key]))
		elif key != "scrap_earned":
			count(key, int(combat.stats[key]))
	stats["max_corrupted"] = maxi(int(stats.get("max_corrupted", 0)), corrupted_count())


# --- Map --------------------------------------------------------------------------------------------

func current_node() -> Dictionary:
	return MapGen.node_at(map, node)


func reachable() -> Array:
	return MapGen.next_ids(map, node)


func travel(id: String) -> Dictionary:
	node = id
	visited.append(id)
	return current_node()


func at_boss() -> bool:
	return node == MapGen.BOSS_ID


func meets(req: Dictionary) -> bool:
	for key: String in req:
		var v: Variant = req[key]
		var ok := true
		match key:
			"scrap_gte": ok = scrap >= int(v)
			"hp_pct_lte": ok = float(hp) / max_hp <= float(v)
			"hp_pct_gte": ok = float(hp) / max_hp >= float(v)
			"char": ok = character == v
			"corrupted_gte": ok = corrupted_count() >= int(v)
			"flag": ok = flags.has(v)
			"not_flag": ok = not flags.has(v)
			"hardware": ok = v in hardware
			"deck_gte": ok = deck.size() >= int(v)
			"act": ok = act == int(v)
			"act_gte": ok = act >= int(v)
			"level_gte": ok = level >= int(v)
			"fragments_gte": ok = fragments >= int(v)
			_: push_error("Unknown requirement: " + key)
		if not ok:
			return false
	return true


# --- Saving -----------------------------------------------------------------------------------------

const PLAIN_FIELDS := ["seed_value", "character", "level", "daily_date", "daily_mods", "endless", "loop", "act", "region",
	"map", "node", "visited", "screen", "hp", "max_hp", "scrap", "hardware", "disks", "storage", "counters", "fragments",
	"fragment_acts", "flags", "seen_events", "removals", "fights_this_act", "rare_pity", "locked", "stats", "history",
	"seconds", "killer", "_next_uid", "_streams"]


func to_dict() -> Dictionary:
	var out := {"version": SAVE_VERSION}
	for key: String in PLAIN_FIELDS:
		var v: Variant = get(key)
		out[key] = v.duplicate(true) if v is Array or v is Dictionary else v
	# JSON cannot hold 64-bit integers exactly.
	out["seed_value"] = str(seed_value)
	out["deck"] = deck.map(func(c: CardInst) -> Dictionary: return c.to_dict())
	return out


## Returns null when the save is from another version, damaged, or refers to content that no longer exists.
static func from_dict(data: Dictionary) -> RunState:
	Content.ensure()
	var problem := RunCheck.problem(data)
	if problem != "":
		push_warning("This run cannot be continued: " + problem)
		return null
	var run := RunState.new()
	for key: String in PLAIN_FIELDS:
		if data.has(key):
			run.set(key, data[key])
	run.seed_value = str(data.seed_value).to_int()
	for entry: Dictionary in data.deck:
		run.deck.append(CardInst.from_dict(entry))
	return run
