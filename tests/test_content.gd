extends TestCase
## The shipped data: valid, complete, and big enough.


func _count(char_id: String) -> int:
	return Content.cards.values().filter(func(d: CardDef) -> bool: return d.char == char_id).size()


func test_everything_validates() -> void:
	var errors := ContentValidator.new().run()
	eq(errors.size(), 0, "\n  ".join(errors.slice(0, 30)))


func test_content_targets() -> void:
	Content.ensure()
	for id: String in ["redline", "spool", "mildew", "solder", "afterimage", "rev0"]:
		eq(_count(id), 28, id + " cards")
	ok(_count("shared") >= 36, "shared cards")
	ok(_count("anomaly") >= 20, "anomalies")
	ok(Content.hardware_defs.size() >= 80, "hardware")
	ok(Content.disks.size() >= 24, "disks")
	ok(Content.events.size() >= 60, "events")
	ok(Content.lore.size() >= 40, "lore")
	ok(Content.achievements.size() >= 40, "achievements")
	var bosses := Content.enemies.values().filter(func(d: EnemyDef) -> bool: return d.tier == "boss").size()
	ok(bosses >= 12, "bosses")
	ok(Content.enemies.size() - bosses >= 40, "enemy types")


func test_card_names_are_unique() -> void:
	Content.ensure()
	var seen := {}
	for def: CardDef in Content.cards.values():
		if def.char == "test":
			continue
		ok(not seen.has(def.name), "duplicate name %s (%s, %s)" % [def.name, def.id, seen.get(def.name, "")])
		seen[def.name] = def.id


func test_every_region_has_all_encounter_pools() -> void:
	Content.ensure()
	for region: String in ["motherboard", "junkyard", "cooling", "blackmarket", "deadinternet", "mainframe"]:
		for pool: String in ["easy", "hard", "elite", "boss"]:
			ok(Content.encounters.any(func(e: Dictionary) -> bool: return e.region == region and e.pool == pool), "%s %s" % [region, pool])


func test_every_card_describes_itself() -> void:
	Content.ensure()
	for def: CardDef in Content.cards.values():
		if def.char == "test":
			continue
		for up: bool in [false, true]:
			var text := CardText.describe(CardInst.create(def, 1, up))
			ok(text != "" and not "<?" in text, "%s: %s" % [def.id, text])


# --- Licences ---------------------------------------------------------------------------------------

## Nothing may ship whose origin is unknown. A line may stand for a whole folder: assets/cards/*.webp.
func test_every_asset_is_on_a_licence_list() -> void:
	var patterns: Array = CreditFiles.rows().map(func(row: Dictionary) -> String: return str(row.file).split(" ")[0])
	var unlisted := {}
	for path in _files_in("res://assets"):
		if not (path.get_extension() in ["import", "md", "uid"]) and not patterns.any(func(pattern: String) -> bool: return path.trim_prefix("res://").match(pattern)):
			unlisted[path.get_base_dir()] = path.get_file()
	eq(unlisted, {}, "folders with files of unknown origin, with an example")


func _files_in(folder: String) -> Array[String]:
	var out: Array[String] = []
	for file in DirAccess.get_files_at(folder):
		out.append(folder.path_join(file))
	for sub in DirAccess.get_directories_at(folder):
		out.append_array(_files_in(folder.path_join(sub)))
	return out
