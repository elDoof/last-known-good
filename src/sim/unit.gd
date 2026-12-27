class_name Unit
extends RefCounted
## A combatant. The player is uid 0.

const LAG_LIMIT := {"normal": 5, "minion": 5, "elite": 8, "boss": 12}

var uid := 0
var is_player := false
var def: EnemyDef
var name := ""
var hp := 1
var max_hp := 1
var firewall := 0
var statuses := {}
var fresh := {}  ## Debuffs received during the enemy phase skip their first decay.
var alive := true
var fled := false

# Enemy brain.
var move_id := ""
var forced_move := ""
var move_history: Array[String] = []
var cycle_index := 0
var phase_index := 0
var ai := {}
var damage_pct := 0.0
var stolen_cards: Array = []
var stolen_scrap := 0


func status(id: String) -> int:
	return statuses.get(id, 0)


func tier() -> String:
	return "player" if is_player else def.tier


func lag_limit() -> int:
	return LAG_LIMIT.get(tier(), 5)


func move() -> Dictionary:
	return {} if is_player else def.moves.get(move_id, {})


func hp_ratio() -> float:
	return float(hp) / maxf(1.0, max_hp)
