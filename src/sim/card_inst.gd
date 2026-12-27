class_name CardInst
extends RefCounted
## One physical copy of a card. Permanent fields are saved with the run; the rest last a fight or a turn.

var uid: int
var def: CardDef
var upgraded := false
var corrupted := false

# Fight-scoped.
var temporary := false
var made_volatile := false
var free := false
var cost_fight := 0
var cost_until_played := 0
var charges := 0
var locked := false

# Turn-scoped.
var cost_turn := 0
var mutated_cost := -1
var mutated_mult := 1.0


static func create(card_def: CardDef, new_uid: int, is_upgraded := false, is_corrupted := false) -> CardInst:
	var inst := CardInst.new()
	inst.def = card_def
	inst.uid = new_uid
	inst.upgraded = is_upgraded and not card_def.up.is_empty()
	inst.corrupted = is_corrupted
	return inst


func fight_copy(new_uid := -1) -> CardInst:
	var inst := CardInst.create(def, uid if new_uid < 0 else new_uid, upgraded, corrupted)
	inst.temporary = new_uid >= 0
	return inst


func field(key: String) -> Variant:
	if upgraded and def.up.has(key):
		return def.up[key]
	return def.get(key)


func ops() -> Array:
	return field("ops")


func base_cost() -> int:
	return field("cost")


func has_keyword(keyword: String) -> bool:
	if keyword == "volatile" and made_volatile:
		return true
	if keyword == "unplayable" and base_cost() == -2:
		return true
	return keyword in (field("keywords") as Array)


func is_task() -> bool:
	return def.type == "process" or def.type == "peripheral"


func number_mult(corrupt_bonus := 0.0) -> float:
	return mutated_mult * ((1.5 + corrupt_bonus) if corrupted else 1.0)


func display_name() -> String:
	return def.name + ("+" if upgraded else "")


func end_turn_reset() -> void:
	cost_turn = 0
	mutated_cost = -1
	mutated_mult = 1.0
	locked = false


func to_dict() -> Dictionary:
	return {"uid": uid, "id": def.id, "up": upgraded, "cor": corrupted}


static func from_dict(data: Dictionary) -> CardInst:
	var card_def := Content.card(str(data.get("id", "")))
	if card_def == null:
		return null
	return CardInst.create(card_def, int(data.uid), bool(data.get("up", false)), bool(data.get("cor", false)))
