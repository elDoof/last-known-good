class_name Combat
extends RefCounted
## One fight. Pure rules: no nodes, deterministic for a given seed and list of inputs.
##
## Effects run from two lists. `_main` holds the ops of whatever is being resolved plus turn-flow steps
## (names starting with "_"). `_reactions` holds effects caused by triggers. Reactions run after the current
## card's own ops but before the next flow step. A player choice pauses the pump.

const MAX_EFFECTS := 1500
const BASE_HEAT_CAP := 10
const BASE_COOLING := 2
const BASE_CPU := 3
const BASE_RAM := 3
const BASE_DRAW := 5
const BASE_HAND := 10
const BASE_STORAGE := 1
const OVERCLOCK_HEAT := 4
const OVERCLOCK_STEP := 2
const OVERCLOCK_CPU := 2
const MAX_ENEMIES := 4
const TEMP_UID_START := 100000

var run: RunState
var rng := RandomNumberGenerator.new()
var phase := "player"
var choice := {}
var record := true

var player: Unit
var enemies: Array[Unit] = []
var hand: Array[CardInst] = []
var draw_pile: Array[CardInst] = []
var discard_pile: Array[CardInst] = []
var deleted_pile: Array[CardInst] = []
var tasks: Array[CardInst] = []
var storage: Array[CardInst] = []
var limbo: Array[CardInst] = []

var cpu := 0
var cpu_next := 0
var draw_next := 0
var heat := 0
var turn := 0
var overclocks := 0
var ram_bonus := 0
var slot_bonus := 0
var pending_locks := 0
var last_played: CardInst
var prev_played: CardInst
var extra_turn_sources := {}
var extra_turn_pending := false
var player_side := true
var stats := {}
var triggers: Triggers

var _events: Array[Dictionary] = []
var _main: Array[Dictionary] = []
var _reactions: Array[Dictionary] = []
var _effects_run := 0
var _counts := {}
var _next_unit := 1
var _next_temp := TEMP_UID_START


func _init(run_state: RunState, enemy_ids: Array, seed_value: int) -> void:
	run = run_state
	rng.seed = seed_value
	player = Unit.new()
	player.is_player = true
	player.name = "DIAG"
	player.hp = run.hp
	player.max_hp = run.max_hp
	triggers = Triggers.new(self)
	for id: String in enemy_ids:
		spawn(id)


# --- Public API -------------------------------------------------------------------------------------

func start() -> void:
	for inst in run.deck:
		var copy := inst.fight_copy()
		if inst.uid in run.storage:
			storage.append(copy)
		else:
			draw_pile.append(copy)
	shuffle(draw_pile)
	var first := draw_pile.filter(func(i: CardInst) -> bool: return i.has_keyword("autorun"))
	var rest := draw_pile.filter(func(i: CardInst) -> bool: return not i.has_keyword("autorun"))
	draw_pile.assign(first + rest)
	ev("region", {"id": run.region})
	for enemy in enemies:
		EnemyAI.enter(self, enemy)
	triggers.player("fight_start")
	push_flow(["_begin_turn"])
	pump()


func can_play(uid: int) -> String:
	if phase != "player":
		return "Not now."
	var inst := find(hand, uid)
	if inst == null:
		return "That card is not in your hand."
	if inst.locked:
		return "This card is locked for the turn."
	if inst.has_keyword("unplayable"):
		return "This card cannot be played."
	if cost_of(inst) > cpu:
		return "Not enough CPU."
	if inst.is_task() and int(inst.field("size")) > ram_max() - ram_used():
		return "Not enough RAM. End a task to free some."
	return ""


func play_card(uid: int, target_uid := -1) -> bool:
	if can_play(uid) != "":
		return false
	var inst := find(hand, uid)
	var target := unit(target_uid)
	if inst.field("target") == "enemy" and (target == null or target.is_player or not target.alive):
		return false
	var cost := cost_of(inst)
	_effects_run = 0
	cpu -= cost
	hand.erase(inst)
	ev("play", {"uid": uid, "target": target_uid, "cost": cost})
	ev("cpu", {"total": cpu})
	begin_card(inst, target, cost if inst.base_cost() == -1 else 0)
	pump()
	return true


func can_overclock() -> String:
	if phase != "player":
		return "Not now."
	if turn_count("overclock") >= 1 + int(mod("overclock_uses")):
		return "Already overclocked this turn."
	if run.scrap < int(mod("overclock_scrap")):
		return "Overclocking here costs %d scrap." % int(mod("overclock_scrap"))
	return ""


func overclock_heat() -> int:
	return maxi(0, OVERCLOCK_HEAT + OVERCLOCK_STEP * overclocks + int(mod("overclock_heat")))


func overclock_cpu() -> int:
	return maxi(0, OVERCLOCK_CPU + int(mod("overclock_cpu")))


func overclock() -> bool:
	if can_overclock() != "":
		return false
	_effects_run = 0
	var cost := overclock_heat()
	var toll := int(mod("overclock_scrap"))
	if toll > 0:
		CombatOps.gain_scrap(self, -toll)
	overclocks += 1
	count("overclock")
	stat("overclocks")
	ev("overclock", {"cost": cost})
	var ctx := make_ctx(player, null, "system")
	push_front([{"op": "cpu", "n": overclock_cpu()}, {"op": "heat", "n": cost}, {"op": "draw", "n": 1}], ctx)
	triggers.player("overclock", null, cost)
	pump()
	return true


func can_save(uid: int) -> String:
	if phase != "player":
		return "Not now."
	if find(hand, uid) == null:
		return "That card is not in your hand."
	if storage.size() >= storage_max():
		return "Storage is full."
	if find(hand, uid).get_meta("loaded_turn", -1) == turn:
		return "You loaded this card this turn."
	if turn_count("saves") >= 1 + int(mod("save_uses")):
		return "Already saved a card this turn."
	return ""


func save_card(uid: int) -> bool:
	if can_save(uid) != "":
		return false
	_effects_run = 0
	count("saves")
	CardOps.store(self, find(hand, uid))
	pump()
	return true


func load_card(uid: int) -> bool:
	var inst := find(storage, uid)
	if phase != "player" or inst == null or hand.size() >= hand_max():
		return false
	_effects_run = 0
	storage.erase(inst)
	hand.append(inst)
	inst.set_meta("loaded_turn", turn)
	ev("load", {"uid": uid})
	triggers.player("card_loaded", null, 1, {"card": inst})
	pump()
	return true


func end_task(uid: int) -> bool:
	var inst := find(tasks, uid)
	if phase != "player" or inst == null:
		return false
	_effects_run = 0
	CardOps.finish_task(self, inst, "user")
	pump()
	return true


func use_disk(slot: int, target_uid := -1) -> bool:
	if phase != "player" or slot < 0 or slot >= run.disks.size():
		return false
	var disk := Content.disk(run.disks[slot])
	var target := unit(target_uid)
	if disk.target == "enemy" and (target == null or target.is_player or not target.alive):
		return false
	_effects_run = 0
	run.disks.remove_at(slot)
	stat("disks_used")
	ev("disk", {"id": disk.id})
	push_front(disk.ops, make_ctx(player, target, "disk"))
	pump()
	return true


func resolve_choice(uids: Array) -> bool:
	if phase != "choice":
		return false
	var picked := uids.filter(func(u: Variant) -> bool: return int(u) in (choice.uids as Array))
	if picked.size() < int(choice.min) or picked.size() > int(choice.max):
		return false
	var pending := choice
	choice = {}
	phase = str(pending.resume)
	CardOps.apply_choice(self, pending.op, pending.ctx, picked)
	pump()
	return true


func end_turn() -> bool:
	if phase != "player":
		return false
	_effects_run = 0
	phase = "busy"
	triggers.player("turn_end")
	push_flow(["_end_hand", "_overheat", "_enemies_begin"])
	pump()
	return true


func take_events() -> Array[Dictionary]:
	var out := _events
	_events = []
	return out


func intent_of(enemy: Unit) -> Array:
	return Intents.of(self, enemy)


func preview(uid: int, target_uid: int) -> Dictionary:
	return CardPreview.of(self, card_by_uid(uid), unit(target_uid))


# --- Derived values ---------------------------------------------------------------------------------

func mod(name: String) -> float:
	return triggers.mod(name)


func heat_cap() -> int:
	return maxi(3, BASE_HEAT_CAP + int(mod("heat_cap")))


func cpu_max() -> int:
	return maxi(0, BASE_CPU + int(mod("cpu")))


func ram_max() -> int:
	return maxi(0, BASE_RAM + ram_bonus + int(mod("ram")))


func hand_max() -> int:
	return BASE_HAND + int(mod("hand_max"))


func storage_max() -> int:
	return maxi(0, BASE_STORAGE + slot_bonus + int(mod("storage")))


func ram_used() -> int:
	return tasks.reduce(func(sum: int, i: CardInst) -> int: return sum + int(i.field("size")), 0)


func count_tasks(kind: String) -> int:
	return tasks.filter(func(i: CardInst) -> bool: return i.def.type == kind).size()


func cost_of(inst: CardInst) -> int:
	var base := inst.base_cost()
	if base == -2:
		return 0
	if base == -1:
		return cpu
	if inst.free:
		return 0
	var cost := inst.mutated_cost if inst.mutated_cost >= 0 else base
	cost += inst.cost_turn + inst.cost_fight + inst.cost_until_played
	if inst.corrupted:
		cost -= 1
	if player.status("encrypted") > turn_count("cards"):
		cost += 1
	return maxi(0, cost)


func living() -> Array[Unit]:
	return enemies.filter(func(e: Unit) -> bool: return e.alive)


func unit(uid: int) -> Unit:
	if uid == 0:
		return player
	for enemy in enemies:
		if enemy.uid == uid:
			return enemy
	return null


func random_enemy(except: Unit = null) -> Unit:
	var options := living().filter(func(e: Unit) -> bool: return e != except)
	return null if options.is_empty() else options[rng.randi() % options.size()]


func find(pile: Array[CardInst], uid: int) -> CardInst:
	for inst in pile:
		if inst.uid == uid:
			return inst
	return null


func card_by_uid(uid: int) -> CardInst:
	for pile: Array[CardInst] in [hand, tasks, limbo, storage, draw_pile, discard_pile, deleted_pile]:
		var inst := find(pile, uid)
		if inst != null:
			return inst
	return null


func all_cards() -> Array[CardInst]:
	var out: Array[CardInst] = []
	for pile: Array[CardInst] in [hand, tasks, limbo, storage, draw_pile, discard_pile]:
		out.append_array(pile)
	return out


func turn_count(key: String) -> int:
	return _counts.get(key, 0)


func count(key: String, n := 1) -> void:
	_counts[key] = turn_count(key) + n


func reset_turn_counts() -> void:
	_counts = {}


func stat(key: String, n := 1) -> void:
	stats[key] = int(stats.get(key, 0)) + n


func shuffle(pile: Array[CardInst]) -> void:
	for i in range(pile.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var swap := pile[i]
		pile[i] = pile[j]
		pile[j] = swap


# --- Building blocks used by ops --------------------------------------------------------------------

func ev(type: String, data := {}) -> void:
	if record:
		var event := {"t": type}
		event.merge(data)
		_events.append(event)


func spawn(id: String) -> Unit:
	if living().size() >= MAX_ENEMIES:
		return null
	var def := Content.enemy(id)
	var enemy := Unit.new()
	enemy.uid = _next_unit
	_next_unit += 1
	enemy.def = def
	enemy.name = def.name
	enemy.max_hp = run.scaled_enemy_hp(def, rng.randi_range(int(def.hp[0]), int(def.hp[1])))
	enemy.hp = enemy.max_hp
	enemy.damage_pct = run.enemy_damage_pct(def)
	enemy.ai = def.ai
	enemies.append(enemy)
	return enemy


func new_card(id: String, is_upgraded := false, is_corrupted := false) -> CardInst:
	var inst := CardInst.create(Content.card(id), _next_temp, is_upgraded, is_corrupted)
	inst.temporary = true
	_next_temp += 1
	return inst


func copy_card(source: CardInst) -> CardInst:
	var inst := source.fight_copy(_next_temp)
	_next_temp += 1
	return inst


func make_ctx(src: Unit, target: Unit, kind: String, extra := {}) -> Dictionary:
	var ctx := {"src": src, "target": target, "kind": kind, "card": null, "mult": 1.0, "x": 0,
		"last_damage": 0, "last_count": 0, "killed": false, "n": 0}
	ctx.merge(extra, true)
	return ctx


func card_ctx(inst: CardInst, target: Unit, x := 0) -> Dictionary:
	return make_ctx(player, target, "card", {"card": inst, "x": x, "mult": inst.number_mult(mod("corrupt_bonus")),
		"stealth": inst.def.type == "exploit" and player.status("stealth") > 0})


## Runs `look` with this card on its way out of the hand: paid for and counted, but without any effect yet. Rules
## text and previews use it to show what the card does when it is played now. Afterwards all is as it was.
func as_played(inst: CardInst, look: Callable) -> Variant:
	if not (inst in hand):
		return look.call()
	var ahead := WhatIf.new()
	ahead.borrow(self, ["cpu", "hand", "limbo", "_counts"])
	cpu = maxi(0, cpu - cost_of(inst))
	hand.erase(inst)
	limbo.append(inst)
	count("cards")
	count(inst.def.type)
	var seen: Variant = look.call()
	ahead.give_back()
	return seen


## Starts resolving a card that has already left its pile.
func begin_card(inst: CardInst, target: Unit, x := 0) -> void:
	limbo.append(inst)
	count("cards")
	count(inst.def.type)
	stat("cards_played")
	prev_played = last_played
	last_played = inst
	var ctx := card_ctx(inst, target, x)
	if ctx.stealth:
		CombatOps.add_status(self, player, "stealth", -1, player)
	var ops := inst.ops().duplicate()
	if player.status("fork") > 0:
		CombatOps.add_status(self, player, "fork", -1, player)
		ops.append_array(inst.ops())
		if inst.is_task():
			ops.append({"op": "install", "card": inst.def.id, "upgraded": inst.upgraded})
	if inst.is_task():
		ops.push_front({"op": "_install"})
	if inst.corrupted:
		ops.push_front({"op": "glitch", "n": 1})
	ops.append({"op": "_finish_card"})
	push_front(ops, ctx)
	triggers.player("card_played", target, 1, {"card": inst})
	for enemy in living():
		triggers.enemy(enemy, "player_card_played", player, 1, {"card": inst})


func push_front(ops: Array, ctx: Dictionary) -> void:
	for i in range(ops.size() - 1, -1, -1):
		_main.push_front({"op": ops[i], "ctx": ctx})


func push_flow(names: Array) -> void:
	for step: Variant in names:
		_main.append({"op": step if step is Dictionary else {"op": step}, "ctx": make_ctx(player, null, "flow")})


func react(ops: Array, ctx: Dictionary) -> void:
	for op: Dictionary in ops:
		_reactions.append({"op": op, "ctx": ctx})


func ask(op: Dictionary, ctx: Dictionary, options: Array, request: Dictionary) -> void:
	choice = {"op": op, "ctx": ctx, "uids": options.map(func(i: CardInst) -> int: return i.uid), "resume": phase}
	choice.merge(request)
	phase = "choice"
	ev("choice")


# --- The pump ---------------------------------------------------------------------------------------

func pump() -> void:
	while phase != "choice" and phase != "won" and phase != "lost":
		if player.hp <= 0:
			_lose()
			return
		var next := _take_next()
		if next.is_empty():
			break
		_effects_run += 1
		if _effects_run > MAX_EFFECTS:
			_overflow()
			return
		_execute(next.op, next.ctx)
	if phase not in ["choice", "won", "lost"] and player.hp <= 0:
		_lose()


func _take_next() -> Dictionary:
	var main_is_flow: bool = _main.is_empty() or (str(_main[0].op.op).begins_with("_") and _main[0].op.op != "_install")
	if not main_is_flow:
		return _main.pop_front()
	if not _reactions.is_empty():
		return _reactions.pop_front()
	if living().is_empty():
		_win()
		return {}
	return {} if _main.is_empty() else _main.pop_front()


func _execute(op: Dictionary, ctx: Dictionary) -> void:
	if ctx.get("own_move", false) and not (ctx.src as Unit).alive:
		return  # Whoever breaks down in the middle of a move does not finish it.
	var name := str(op.op)
	if CombatOps.HANDLERS.has(name):
		CombatOps.run_op(self, name, op, ctx)
	elif CardOps.HANDLERS.has(name):
		CardOps.run_op(self, name, op, ctx)
	else:
		TurnFlow.run_step(self, name, op, ctx)


func _win() -> void:
	if phase == "won":
		return
	phase = "won"
	stat("turns", turn)
	ev("win")


func _lose() -> void:
	phase = "lost"
	player.alive = false
	ev("lose")


func _overflow() -> void:
	stat("stack_overflow")
	ev("overflow")
	for enemy in living():
		enemy.alive = false
		enemy.hp = 0
		ev("death", {"dst": enemy.uid})
	_main.clear()
	_reactions.clear()
	_win()
