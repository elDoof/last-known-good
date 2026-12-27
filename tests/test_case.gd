class_name TestCase
extends RefCounted
## Minimal assertions. Methods starting with "test_" are run by run_tests.gd.

var failures: Array[String] = []
var checks := 0
var current := ""


func eq(actual: Variant, expected: Variant, what := "") -> void:
	checks += 1
	if actual != expected:
		failures.append("%s: %s expected %s, got %s" % [current, what, expected, actual])


func ok(condition: bool, what := "") -> void:
	checks += 1
	if not condition:
		failures.append("%s: %s" % [current, what])


## Registers a throwaway card so rules can be tested without depending on balance data.
func card(id: String, data: Dictionary) -> String:
	Content.ensure()
	var full := {"id": id, "name": id, "char": "test", "rarity": "special", "up": {}}
	full.merge(data, true)
	Content.cards[id] = CardDef.new().fill(full)
	return id


func foe(id: String, data := {}) -> String:
	Content.ensure()
	var full := {"id": id, "name": id, "tier": "normal", "hp": [50, 50],
		"moves": {"hit": {"name": "Hit", "ops": [{"op": "damage", "n": 5}]}}, "ai": {"type": "cycle", "order": ["hit"]}}
	full.merge(data, true)
	Content.enemies[id] = EnemyDef.new().fill(full)
	return id


func gear(id: String, data: Dictionary) -> String:
	Content.ensure()
	var full := {"id": id, "name": id, "rarity": "event"}
	full.merge(data, true)
	Content.hardware_defs[id] = HardwareDef.new().fill(full)
	return id


## A fight in a region without rules, with a character without a passive.
func fight(deck: Array, foes: Array, hardware := []) -> Combat:
	Content.ensure()
	Content.characters["test"] = {"id": "test", "hp": 70, "mods": [], "triggers": [], "deck": {}}
	var run := RunState.new()
	run.character = "test"
	run.region = "secret"
	run.hardware = hardware
	run.seed_value = 7
	for id: String in deck:
		run.add_card(id)
	var c := Combat.new(run, foes, 7)
	c.start()
	return c


func play(c: Combat, id: String, target := 1) -> bool:
	for inst in c.hand:
		if inst.def.id == id:
			return c.play_card(inst.uid, target)
	return false
