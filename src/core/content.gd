class_name Content
extends RefCounted
## Static, lazily loaded database of every definition in data/. No scene tree needed, so the rules
## engine, bots and tests all share it.

static var cards := {}
static var enemies := {}
static var hardware_defs := {}
static var disks := {}
static var events := {}
static var lore := {}
static var encounters: Array = []
static var characters := {}
static var regions := {}
static var achievements: Array = []
static var levels: Array = []
static var daily_mods: Array = []
static var story := {}
static var tips: Array = []
static var load_errors: Array[String] = []
## Above this a float can no longer hold every whole number.
const EXACT_LIMIT := 9.0e15

static var _loaded := false


static func ensure() -> void:
	if _loaded:
		return
	_loaded = true
	_load_defs("res://data/cards", cards, func() -> Def: return CardDef.new())
	_load_defs("res://data/enemies", enemies, func() -> Def: return EnemyDef.new())
	_load_defs("res://data/hardware", hardware_defs, func() -> Def: return HardwareDef.new())
	_load_defs("res://data/disks", disks, func() -> Def: return DiskDef.new())
	_load_defs("res://data/events", events, func() -> Def: return EventDef.new())
	for item: Dictionary in _items_in("res://data/lore"):
		lore[item.id] = item
	encounters = _items_in("res://data/encounters")
	for item: Dictionary in _items("res://data/characters.json"):
		characters[item.id] = item
	for item: Dictionary in _items("res://data/regions.json"):
		regions[item.id] = item
	achievements = _items("res://data/achievements.json")
	levels = _items("res://data/levels.json")
	daily_mods = _items("res://data/daily_mods.json")
	tips = _items("res://data/tips.json")
	var raw: Variant = read_json("res://data/story.json")
	story = raw if raw is Dictionary else {}


static func card(id: String) -> CardDef:
	ensure()
	return _lookup(cards, id, "card")


static func enemy(id: String) -> EnemyDef:
	ensure()
	return _lookup(enemies, id, "enemy")


static func hardware(id: String) -> HardwareDef:
	ensure()
	return _lookup(hardware_defs, id, "hardware")


static func disk(id: String) -> DiskDef:
	ensure()
	return _lookup(disks, id, "disk")


static func event(id: String) -> EventDef:
	ensure()
	return _lookup(events, id, "event")


static func character(id: String) -> Dictionary:
	ensure()
	return characters.get(id, {})


static func region(id: String) -> Dictionary:
	ensure()
	return regions.get(id, {})


static func _lookup(table: Dictionary, id: String, kind: String) -> Def:
	if not table.has(id):
		push_error("Missing %s: '%s'" % [kind, id])
		return null
	return table[id]


# --- Pools ------------------------------------------------------------------------------------------

## Cards that can be offered to a character. `rarity` and `type` narrow it down.
static func card_pool(character_id: String, rarity := "", type := "") -> Array[CardDef]:
	ensure()
	var out: Array[CardDef] = []
	for def: CardDef in cards.values():
		if def.rarity in ["starter", "special"] or not (def.char == character_id or def.char == "shared"):
			continue
		if (rarity == "" or def.rarity == rarity) and (type == "" or def.type == type):
			out.append(def)
	return out


## Resolves the pool strings used by ops ("exploit", "common", "junk", "zero_cost", "any", ...).
static func random_card_id(pool: String, character_id: String, rng: RandomNumberGenerator) -> String:
	ensure()
	var options: Array = []
	match pool:
		"anomaly", "junk":
			options = cards.values().filter(func(d: CardDef) -> bool: return d.char == pool)
		"exploit", "utility", "process", "peripheral": options = card_pool(character_id, "", pool)
		"common", "uncommon", "rare": options = card_pool(character_id, pool)
		"zero_cost": options = card_pool(character_id).filter(func(d: CardDef) -> bool: return d.cost == 0)
		_: options = card_pool(character_id)
	if options.is_empty():
		options = card_pool(character_id)
	return (options[rng.randi() % options.size()] as CardDef).id


# --- Loading ----------------------------------------------------------------------------------------

static func _load_defs(dir: String, into: Dictionary, make: Callable) -> void:
	for item: Dictionary in _items_in(dir):
		if into.has(item.get("id", "")):
			load_errors.append("%s: duplicate id '%s'" % [dir, item.id])
		into[item.id] = (make.call() as Def).fill(item)


static func _items_in(dir: String) -> Array:
	var out := []
	var names := Array(DirAccess.get_files_at(dir))
	names.sort()
	for file: String in names:
		if file.ends_with(".json"):
			out.append_array(_items(dir.path_join(file)))
	return out


static func _items(path: String) -> Array:
	if not FileAccess.file_exists(path):
		return []
	var raw: Variant = read_json(path)
	if raw is Dictionary and raw.get("items") is Array:
		return raw.items
	load_errors.append("%s: expected {\"items\": [...]}" % path)
	return []


static func read_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(path)) != OK:
		load_errors.append("%s:%d %s" % [path, parser.get_error_line(), parser.get_error_message()])
		return null
	return _tidy(parser.data)


## JSON numbers arrive as floats. Whole ones become ints so data reads naturally in GDScript.
static func _tidy(raw: Variant) -> Variant:
	if raw is float and raw == floorf(raw) and absf(raw) < EXACT_LIMIT:
		return int(raw)
	if raw is Array:
		return raw.map(func(v: Variant) -> Variant: return _tidy(v))
	if raw is Dictionary:
		var out := {}
		for key: Variant in raw:
			out[key] = _tidy(raw[key])
		return out
	return raw
