class_name DailyJob
extends RefCounted
## Today's seeded run. Everything follows from the date (UTC), so every machine gets the same job.

const REGIONS := ["motherboard", "junkyard"]
const CHARACTERS := ["redline", "spool", "mildew", "solder", "afterimage", "rev0"]
const FNV_START := 2166136261
const FNV_PRIME := 16777619


## The job changes at midnight UTC, at the same moment everywhere.
static func today() -> String:
	return Time.get_date_string_from_system(true)


## {date, seed, character, region, mods: [entry, entry]}
static func for_date(date: String) -> Dictionary:
	Content.ensure()
	var rng := RandomNumberGenerator.new()
	rng.seed = _number(date)
	var character: String = CHARACTERS[rng.randi() % CHARACTERS.size()]
	var region: String = REGIONS[rng.randi() % REGIONS.size()]
	return {"date": date, "seed": 1 + (rng.randi() % 2000000000), "character": character, "region": region, "mods": _pick_mods(rng)}


## FNV-1a over the text, written out so that it does not depend on the engine's own hash.
static func _number(date: String) -> int:
	var out := FNV_START
	for byte in ("lkg/daily/" + date).to_utf8_buffer():
		out = ((out ^ byte) * FNV_PRIME) & 0xFFFFFFFF
	return out


## Two modifiers that do not touch the same rule, and never two bad ones.
static func _pick_mods(rng: RandomNumberGenerator) -> Array:
	var pool := Content.daily_mods
	if pool.is_empty():
		return []
	var first: Dictionary = pool[rng.randi() % pool.size()]
	var touched: Array = first.mods.map(func(m: Dictionary) -> String: return m.mod)
	var rest := pool.filter(func(entry: Dictionary) -> bool:
		if entry.id == first.id or (first.kind == "bad" and entry.kind == "bad"):
			return false
		return entry.mods.all(func(m: Dictionary) -> bool: return not (m.mod in touched)))
	return [first] if rest.is_empty() else [first, rest[rng.randi() % rest.size()]]


static func start(date := "") -> void:
	var job := for_date(date if date != "" else today())
	Game.new_run(job.character, {"seed": job.seed, "region": job.region, "daily_date": job.date,
		"daily_mods": job.mods.map(func(m: Dictionary) -> String: return m.id)})


## Hours and minutes until the next job.
static func time_left() -> String:
	var now := Time.get_time_dict_from_system(true)
	var minutes := 24 * 60 - (int(now.hour) * 60 + int(now.minute))
	return "%d h %02d min" % [minutes / 60, minutes % 60]
