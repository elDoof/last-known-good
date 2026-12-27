extends Node
## Writes docs/CONTENT.md from the game data, so the reference can never disagree with the rules.
## Run it with tools/content_reference.sh after changing anything in data/.

const PATH := "res://docs/CONTENT.md"
const RARITIES := ["starter", "common", "uncommon", "rare", "boss", "shop", "event", "special"]
const TIERS := ["normal", "elite", "boss", "minion"]
const POOL_TITLES := {"shared": "Shared by everyone", "junk": "Junk and malware"}

var _lines: PackedStringArray = []


func _ready() -> void:
	Content.ensure()
	_add("# Content reference")
	_add("Generated from the game data by `tools/content_reference.sh`. Do not edit it by hand.\n\n**Contains spoilers.**")
	_overview()
	_characters()
	_cards()
	_hardware()
	_disks()
	_regions()
	_events()
	_table("Deprecation levels", ["Level", "Name", "Rule (added to all lower levels)"], Content.levels.map(func(l: Dictionary) -> Array: return [int(l.level), l.name, l.desc]))
	_table("Daily modifiers", ["Name", "Rule"], Content.daily_mods.map(func(m: Dictionary) -> Array: return [m.name, m.desc]))
	_table("Certificates (achievements)", ["Name", "How"], Content.achievements.map(func(a: Dictionary) -> Array: return [a.name, a.desc]))
	var failed := _write()
	get_tree().quit(1 if failed else 0)


func _write() -> bool:
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	if file == null:
		push_error("Cannot write %s: %s" % [PATH, error_string(FileAccess.get_open_error())])
		return true
	file.store_string("\n\n".join(_lines) + "\n")
	print("wrote ", PATH)
	return false


# --- Sections ---------------------------------------------------------------------------------------

func _overview() -> void:
	var enemies := Content.enemies.values()
	var bosses := enemies.filter(func(e: EnemyDef) -> bool: return e.tier == "boss").size()
	_table("In numbers", ["What", "How many"], [
		["Characters", Content.characters.size()], ["Cards", Content.cards.size()], ["Hardware", Content.hardware_defs.size()],
		["Disks", Content.disks.size()], ["Enemies, bosses included", enemies.size()], ["Bosses", bosses], ["Encounters", Content.encounters.size()],
		["Events", Content.events.size()], ["Documents to find", Content.lore.size()], ["Certificates", Content.achievements.size()],
		["Deprecation levels", Content.levels.size()], ["Daily modifiers", Content.daily_mods.size()]])


func _characters() -> void:
	_table("Characters", ["Name", "Role", "Integrity", "Passive", "Unlock"], Content.characters.values().map(
		func(c: Dictionary) -> Array: return [c.name, c.title, int(c.hp), "**%s:** %s" % [c.passive, c.passive_text], c.unlock_text]))


func _cards() -> void:
	_add("## Cards")
	var pools := {}
	for def: CardDef in Content.cards.values():
		pools.get_or_add(def.char, []).append(def)
	for pool: String in pools:
		var title: String = POOL_TITLES.get(pool, Content.characters[pool].name if Content.characters.has(pool) else pool.capitalize())
		var rows: Array = pools[pool]
		rows.sort_custom(func(a: CardDef, b: CardDef) -> bool: return _rank(RARITIES, a) < _rank(RARITIES, b))
		_table("%s (%d)" % [title, rows.size()], ["Card", "Rarity", "Type", "CPU", "Rules", "Patched"], rows.map(_card_row), "###")


func _card_row(def: CardDef) -> Array:
	var base := CardInst.create(def, 1, false)
	var patched := CardInst.create(def, 2, true)
	var better := "" if def.up.is_empty() else CardText.describe(patched)
	if better != "" and patched.base_cost() != base.base_cost():
		better = "Costs %d. %s" % [patched.base_cost(), better]
	return [def.name, def.rarity, def.type, base.base_cost() if base.base_cost() >= 0 else "-", CardText.describe(base), better]


func _hardware() -> void:
	var rows := Content.hardware_defs.values()
	rows.sort_custom(func(a: HardwareDef, b: HardwareDef) -> bool: return _rank(RARITIES, a) < _rank(RARITIES, b))
	_table("Hardware", ["Part", "Rarity", "For", "Effect"], rows.map(func(def: HardwareDef) -> Array:
		return [def.name, def.rarity, Content.characters[def.char].name if Content.characters.has(def.char) else "anyone", CardText.describe_hardware(def)]))


func _disks() -> void:
	_table("Disks", ["Disk", "Rarity", "Effect (single use)"], Content.disks.values().map(
		func(def: DiskDef) -> Array: return [def.name, def.rarity, CardText.describe_disk(def)]))


func _regions() -> void:
	_add("## Regions and enemies")
	for id: String in Content.regions:
		var region: Dictionary = Content.regions[id]
		_add("### %s\n\n**%s:** %s" % [region.name, region.rule, region.rule_text])
		var rows := Content.enemies.values().filter(func(e: EnemyDef) -> bool: return e.region == id)
		rows.sort_custom(func(a: EnemyDef, b: EnemyDef) -> bool: return _rank(TIERS, a, "tier") < _rank(TIERS, b, "tier"))
		if not rows.is_empty():
			_add(_grid(["Enemy", "Tier", "Integrity", "Moves"], rows.map(_enemy_row)))


func _enemy_row(def: EnemyDef) -> Array:
	var moves := def.moves.values().map(func(move: Dictionary) -> String: return "**%s:** %s" % [move.name, EnemyHabits.facts(move.ops)])
	var hp := "%d" % def.hp[0] if def.hp[0] == def.hp[1] else "%d to %d" % def.hp
	return [def.name, def.tier, hp, "\n".join(moves)]


func _events() -> void:
	_table("Events", ["Event", "Where", "Can repeat"], Content.events.values().map(func(def: EventDef) -> Array:
		var where := def.regions.map(func(id: String) -> String: return Content.regions[id].name if Content.regions.has(id) else id)
		return [def.title, ", ".join(where), "no" if def.once else "yes"]))


# --- Markdown ---------------------------------------------------------------------------------------

func _add(text: String) -> void:
	_lines.append(text)


func _table(title: String, head: Array, rows: Array, level := "##") -> void:
	_add("%s %s" % [level, title])
	_add(_grid(head, rows))


func _grid(head: Array, rows: Array) -> String:
	var out: PackedStringArray = [_row(head), _row(head.map(func(_h: String) -> String: return "---"))]
	for row: Array in rows:
		out.append(_row(row))
	return "\n".join(out)


func _row(cells: Array) -> String:
	return "| %s |" % " | ".join(cells.map(_cell))


## Rules text uses BBCode and line breaks. Table cells need neither.
func _cell(raw: Variant) -> String:
	var tag := RegEx.create_from_string("\\[/?(color|i|img|url|hint)[^\\]]*\\]")
	var text := tag.sub(str(raw), "", true).replace("[b]", "**").replace("[/b]", "**")
	return text.replace("****", "").replace("|", "\\|").strip_edges().replace("\n", "<br>")


func _rank(order: Array, def: Def, key := "rarity") -> int:
	var place := order.find(def.get(key))
	return place if place >= 0 else order.size()
