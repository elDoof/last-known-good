class_name BattleEvents
extends Node
## Plays the rules engine's events back as motion, sound and numbers, one after another.

signal idle

const POP_RISE := 74.0
## Size of the starburst for a scratch and for a killing blow, in metres.
const STAR_SMALL := 0.34
const STAR_LARGE := 0.95
const ORDINARY_HEIGHT := 1.8  ## Metres. Bigger machines get a bigger Firewall.
## Where a played card waits while its effects land: between the two sides, so it never hides the target.
const STAGE_X := 0.37
const STAGE_RISE := 450.0
const STAGE_SCALE := 0.8
const CALM := 60          ## An ordinary action or turn has fewer events than this. What goes on for longer gets faster.
const SHORTEST := 0.016   ## Waits below this are saved up until they are worth a frame.
const DRESSED_PER_FRAME := 4  ## Events in the same frame would cover each other, so only this many get effects.
const MAX_POPS := 40
const PLAYER_REACH := 0.5
## Metres an enemy lunges: this share of the way to the player, within limits. The shot covers the rest.
const ENEMY_REACH_SHARE := 0.38
const ENEMY_REACH := Vector2(1.2, 2.2)
const ENEMY_SHOT := Color("#FF5A2C")
const HEAVY := 0.18  ## Share of the Integrity from which a blow counts as heavy.

var screen: BattleScreen
var is_playing := false
var _queue: Array[Dictionary] = []
var _flying := {}  ## Card uid: CardView, for cards that have left the hand but not landed.
var _attacker := -1
var _spawns := 0
var _played := 0        ## Events since the last pause.
var _owed := 0.0        ## Seconds of waiting saved up.
var _dressed := 0       ## Events with effects in the frame `_dressed_frame`.
var _dressed_frame := -1
var shown_seconds := 0.0  ## All waits so far.


func push(events: Array[Dictionary]) -> void:
	_queue.append_array(events)
	if not is_playing:
		_run()


func _run() -> void:
	is_playing = true
	while not _queue.is_empty():
		var event: Dictionary = _queue.pop_front()
		_played += 1
		await _play(event)
	is_playing = false
	_played = 0
	_spawns = 0
	idle.emit()


## Waits in game time. The tween dies with this node, so nothing resumes on a screen that has closed.
func wait(seconds: float) -> void:
	await wait_raw(Settings.time(seconds))


## The same for a time that already takes the game speed into account. `in_full` ignores how much is going on.
func wait_raw(seconds: float, in_full := false) -> void:
	_owed += seconds * (1.0 if in_full else _pace())
	if _owed < SHORTEST:
		return
	var tween := create_tween()
	tween.tween_interval(_owed)
	shown_seconds += _owed
	_owed = 0.0
	await tween.finished


## Share of the usual time that an event gets. An endless chain has 1500 effects and more.
func _pace() -> float:
	return pow(minf(1.0, float(CALM) / maxf(1.0, _played)), 3.0)


## Whether there is room for another event with sound and effects in this frame.
func _is_dressed() -> bool:
	var frame := Engine.get_process_frames()
	if frame != _dressed_frame:
		_dressed_frame = frame
		_dressed = 0
	_dressed += 1
	return _dressed <= DRESSED_PER_FRAME


func _play(e: Dictionary) -> void:
	match str(e.t):
		"turn", "region", "lag", "phase", "move", "spawn", "death", "flee", "overheat", "overflow", "win", "lose":
			await _play_flow(e)
		"attack", "damage", "dodge", "heal", "firewall", "status":
			await _play_unit(e)
		"draw", "hand_add", "play", "replay", "discard", "delete", "install", "task_end", "store", "load", "pile_add", "steal", "card_retrieved":
			await _play_card(e)
		_:
			await _play_system(e)


# --- Cards ------------------------------------------------------------------------------------------

func _play_card(e: Dictionary) -> void:
	var hand := screen.hand
	var hud := screen.hud
	var inst := screen.combat.card_by_uid(int(e.uid))
	match str(e.t):
		"draw", "hand_add", "load", "card_retrieved":
			if inst == null:
				return
			var from := hud.pile_center("draw")
			if e.t == "load":
				from = hud.storage.slot_center(inst.uid)
			elif e.t != "draw":
				from = screen.size * Vector2(0.5, 0.45)
			hand.add_card(inst, from)
			Audio.play("card_draw", 1.0 + hand.order.size() * 0.02)
			await wait(0.06)
		"play": await _play_from_hand(e, inst)
		"discard": await _send_to(int(e.uid), "discard", inst)
		"pile_add": await _send_to(int(e.uid), "draw" if str(e.get("to", "")).begins_with("draw") else "discard", inst, 0.22)
		"delete": await _dissolve(int(e.uid))
		"install":
			await _land(int(e.uid), hud.ram.slot_center(-1))
			Audio.play("install")
			hud.sync(false)
		"store":
			await _land(int(e.uid), hud.storage.slot_center(-1))
			Audio.play("card_store")
			hud.sync(false)
		"task_end":
			Audio.play("task_end")
			hud.sync(false)
			await wait(0.05)
		"steal":
			screen.stage.rigs[int(e.src)].cast()
			var view := _take(int(e.uid), inst)
			if view != null:
				await _fly(view, screen.unit_center(int(e.src)), 0.2, 0.2)
				view.queue_free()


func _play_from_hand(e: Dictionary, inst: CardInst) -> void:
	var view := _take(int(e.uid), inst)
	if view == null:
		return
	_flying[int(e.uid)] = view
	Audio.play("card_play")
	view.set_rim(Color(UI.AMBER, 0.0))
	view.set_dim(0.0)
	view.kick(Vector2(-0.5, 0.0))
	view.z_index = 24
	await _fly(view, Vector2(screen.size.x * STAGE_X, screen.size.y - STAGE_RISE), STAGE_SCALE, 0.09)


## The view for a card, wherever it is. Creates one at the draw pile for cards played by an effect.
func _take(uid: int, inst: CardInst) -> CardView:
	if _flying.has(uid):
		var view: CardView = _flying[uid]
		_flying.erase(uid)
		return view
	var from_hand := screen.hand.release_card(uid)
	if from_hand != null:
		return from_hand
	if inst == null:
		return null
	return screen.hand.make_view(inst, screen.hud.pile_center("draw"))


func _fly(view: CardView, to: Vector2, grow: float, seconds: float) -> void:
	var tween := view.create_tween().set_parallel()
	var time := maxf(0.001, Settings.time(seconds) * _pace())
	tween.tween_property(view, "position", to - view.size * 0.5, time).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(view, "scale", Vector2.ONE * grow, time)
	tween.tween_property(view, "rotation", 0.0, time)
	await tween.finished


## Cards fly to a pile without holding up what comes next.
func _send_to(uid: int, pile: String, inst: CardInst, pause := 0.03) -> void:
	var view := _take(uid, inst)
	if view == null:
		return
	var goal := screen.hud.pile_center(pile)
	var tween := view.create_tween().set_parallel()
	var time := Settings.time(0.24)
	tween.tween_property(view, "position", goal - view.size * 0.5, time).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_property(view, "scale", Vector2.ONE * 0.16, time).set_ease(Tween.EASE_IN)
	tween.tween_property(view, "rotation", 0.7 if pile == "discard" else -0.7, time)
	tween.chain().tween_callback(func() -> void:
		screen.hud.bump_pile(pile)
		view.queue_free())
	Audio.play("card_discard")
	await wait(pause)


func _dissolve(uid: int) -> void:
	var view := _take(uid, null)
	if view == null:
		return
	Audio.play("card_delete")
	view.play_dissolve(0.4).tween_callback(view.queue_free)
	await wait(0.12)


func _land(uid: int, to: Vector2) -> void:
	var view := _take(uid, null)
	if view == null:
		return
	await _fly(view, to, 0.36, 0.16)
	view.queue_free()


# --- Units ------------------------------------------------------------------------------------------

func _play_unit(e: Dictionary) -> void:
	var plate: UnitPlate = screen.plates.get(int(e.get("dst", 0)))
	match str(e.t):
		"attack": await _attack(e)
		"damage": await _damage(e, plate)
		"dodge":
			Audio.play("dodge")
			pop(int(e.dst), "MISS", UI.LAVENDER, 34)
			await wait(0.12)
		"heal":
			if plate != null:
				_show_hp(plate, int(e.hp))
			if int(e.n) > 0:
				if _is_dressed():
					Audio.play("heal")
					pop(int(e.dst), "+%d" % e.n, UI.GREEN, 40)
				await wait(0.10)
		"firewall": await _firewall(e, plate)
		"status": await _status(e, plate)


func _attack(e: Dictionary) -> void:
	var rig: ModelRig = screen.stage.rigs.get(int(e.src))
	_attacker = int(e.src)
	if rig == null:
		return
	var again := bool(e.get("again", false))
	if _attacker != 0:
		await _enemy_blow(rig, again)
		return
	if str(e.get("by", "card")) == "card":  # Tasks and hardware fire without the machine moving.
		await wait_raw(rig.attack(PLAYER_REACH, again) * 0.8)
	var travel := 0.0
	for uid: int in screen.stage.rigs:
		var target: ModelRig = screen.stage.rigs[uid]
		if uid == int(e.dst) or (uid != 0 and bool(e.get("all", false)) and not target.is_dead):
			travel = Vfx.tracer(screen.stage, rig.point(0.6) + Vector3(0.6, 0, 0.3), target.point(0.5), screen.stage.color_of_player())
	await wait_raw(travel)


func _enemy_blow(rig: ModelRig, again: bool) -> void:
	var player: ModelRig = screen.stage.rigs[0]
	var reach := clampf((rig.position.x - player.position.x) * ENEMY_REACH_SHARE, ENEMY_REACH.x, ENEMY_REACH.y)
	await wait_raw(rig.attack(reach, again))
	if not is_instance_valid(rig) or not is_instance_valid(player):
		return
	var from := rig.mover().global_position + Vector3(0, rig.height * 0.55, 0.3)  # Where the lunge has taken it.
	await wait_raw(Vfx.tracer(screen.stage, from, player.point(0.55), ENEMY_SHOT, 0.07))


func _show_hp(plate: UnitPlate, hp: int) -> void:
	plate.hp = hp
	if plate.uid == 0:
		Game.main.run_bar.refresh_hp()


func _damage(e: Dictionary, plate: UnitPlate) -> void:
	var uid := int(e.dst)
	var rig: ModelRig = screen.stage.rigs.get(uid)
	var lost := int(e.n)
	var blocked := int(e.blocked)
	if plate == null or rig == null:
		return
	_show_hp(plate, int(e.hp))
	plate.firewall = int(e.fw)
	if _is_dressed():
		_show_blow(plate, rig, lost, blocked)
	var weight := clampf(float(lost) / maxf(1.0, plate.max_hp) * 2.2, 0.0, 1.0)
	await wait(lerpf(0.14, 0.24, weight) if lost > 0 else 0.10)  # Heavy blows get a moment to sink in.


func _show_blow(plate: UnitPlate, rig: ModelRig, lost: int, blocked: int) -> void:
	var uid := plate.uid
	var share := float(lost) / maxf(1.0, plate.max_hp)
	var away := Vector3(1 if uid != 0 else -1, 0.7, 0.3)
	if blocked > 0:
		Vfx.burst(screen.stage, rig.point(0.5), "sparks", UI.FROST, 0.6, away)
		Vfx.wall(screen.stage, rig.point(0.5), rig.facing, Vfx.Wall.HOLD if plate.firewall > 0 else Vfx.Wall.BREAK, _wall_size(rig))
		pop(uid, str(blocked), UI.TEAL.lightened(0.35), 30, Vector2(-46, 26))
	if lost > 0:
		rig.hit(share * 2.2)
		_impact(uid, rig, share, away)
		pop(uid, str(lost), UI.PAPER if uid != 0 else Color("#F0503A"), int(clampf(46.0 + lost * 0.9, 46, 92)))
		screen.stage.shake(clampf(share * 3.0, 0.14, 1.2))
		screen.stage.punch(clampf(share * 2.6, 0.12, 1.0))
		if uid == 0:
			screen.hurt(share)
	Audio.play("hit_blocked" if lost == 0 else ("hit_heavy" if share > HEAVY else "hit_light"))


func _impact(uid: int, rig: ModelRig, share: float, away: Vector3) -> void:
	var style: Array = Vfx.STYLES.get(screen.stage.player_kind, Vfx.STYLES.redline)
	if uid == 0:
		Vfx.burst(screen.stage, rig.point(0.55), "shards", UI.PUTTY, 0.9 + share * 2.0, away)
		Vfx.burst(screen.stage, rig.point(0.55), "sparks", ENEMY_SHOT, 0.6 + share * 2.0, away)
		_mark_blow(rig, share, ENEMY_SHOT)
		return
	Vfx.burst(screen.stage, rig.point(0.5), style[1], Color(style[0]), 0.8 + share * 2.0, away)
	if share > HEAVY:
		Vfx.burst(screen.stage, rig.point(0.6), "keys", UI.PUTTY, share * 2.0, away)
	_mark_blow(rig, share, Color(style[0]))


## The printed star, and a shock wave on the floor when it was a heavy one.
func _mark_blow(rig: ModelRig, share: float, color: Color) -> void:
	if share > HEAVY:
		Vfx.ring(screen.stage, rig.point(0.03), color, 1.1 + share * 1.4)
	if not Settings.val("reduce_flashing"):
		var at := rig.point(0.5) + Vector3(randf_range(-0.15, 0.15), randf_range(-0.1, 0.15), 0.6)
		Vfx.star(screen.stage, at, color, lerpf(STAR_SMALL, STAR_LARGE, clampf(share * 2.2, 0.0, 1.0)))


func _firewall(e: Dictionary, plate: UnitPlate) -> void:
	if plate == null:
		return
	plate.firewall = int(e.fw)
	var rig: ModelRig = screen.stage.rigs.get(int(e.dst))
	if int(e.n) > 0 and rig != null:
		if _is_dressed():
			Audio.play("firewall_up")
			Vfx.wall(screen.stage, rig.point(0.5), rig.facing, Vfx.Wall.RAISE, _wall_size(rig))
			pop(int(e.dst), "+%d" % e.n, UI.TEAL.lightened(0.4), 34)
		await wait(0.09)


func _wall_size(rig: ModelRig) -> float:
	return clampf(rig.height / ORDINARY_HEIGHT, 0.7, 1.5)


func _status(e: Dictionary, plate: UnitPlate) -> void:
	if plate == null:
		return
	plate.set_status(str(e.id), int(e.total))
	var n := int(e.n)
	if n <= 0:
		return
	if _is_dressed():
		_show_status(e, n)
	await wait(0.09)


func _show_status(e: Dictionary, n: int) -> void:
	var bad: bool = str(e.id) in CombatOps.DEBUFFS
	Audio.play("status_debuff" if bad else "status_buff")
	var rig: ModelRig = screen.stage.rigs.get(int(e.dst))
	if rig != null:
		Vfx.burst(screen.stage, rig.point(0.6), "bits", UI.LAVENDER if bad else UI.AMBER, 0.45)
		if e.id == "lag":
			rig.set_chill(clampf(float(e.total) / 8.0, 0.0, 0.9))
	pop(int(e.dst), "%s +%d" % [CardText.STATUS_NAMES.get(e.id, e.id), n], UI.LAVENDER.lightened(0.2) if bad else UI.AMBER, 27, Vector2(0, -34))


# --- Flow -------------------------------------------------------------------------------------------

func _play_flow(e: Dictionary) -> void:
	match str(e.t):
		"turn": await _turn(e)
		"spawn":
			screen.add_enemy(int(e.dst), _spawns * 0.1)
			_spawns += 1
			Audio.play("spawn")
			await wait(0.05)
		"move":
			var plate: UnitPlate = screen.plates.get(int(e.src))
			if plate != null:
				plate.hide_intents()
			if str(e.get("say", "")) != "":
				screen.say(int(e.src), str(e.say))
			var rig: ModelRig = screen.stage.rigs.get(int(e.src))
			if rig != null and not e.get("attack", false):
				rig.cast()
			await wait(0.26)
		"phase": await screen.boss_phase(int(e.src), str(e.get("say", "")))
		"lag":
			Audio.play("lag")
			pop(int(e.dst), "SKIPPED", UI.FROST, 40)
			await wait(0.35)
		"death": await _death(int(e.dst))
		"flee":
			Audio.play("enemy_move")
			screen.drop_plate(int(e.dst))
			await wait_raw((screen.stage.rigs[int(e.dst)] as ModelRig).flee(), true)
			screen.stage.remove(int(e.dst))
		"overheat":
			Audio.play("overheat")
			Vfx.burst(screen.stage, screen.stage.rigs[0].point(0.6), "smoke", UI.INK_SOFT, 1.5)
			Vfx.burst(screen.stage, screen.stage.rigs[0].point(0.6), "sparks", UI.ORANGE, 1.6)
			screen.banner("OVERHEAT", UI.ORANGE)
			screen.stage.shake(0.8)
			await wait(0.35)
		"overflow":
			Game.main.glitch(1.0, 1.2)
			screen.banner("STACK OVERFLOW", UI.MAGENTA)
			Audio.play("glitch_good")
			await wait(1.2)
		"win", "lose":
			_played = 0  # The end takes its time, however much came before it.
			await screen.finish(e.t == "win")


func _turn(e: Dictionary) -> void:
	var mine: bool = e.side == "player"
	screen.my_turn = mine
	if mine:
		screen.focus.expect_hand()
		if int(e.turn) > 1:
			Audio.play("turn_start")
			screen.banner("YOUR TURN", UI.AMBER)
			await wait(0.24)
	else:
		Audio.play("turn_end")
		await wait(0.18)
	screen.refresh()


func _death(uid: int) -> void:
	var rig: ModelRig = screen.stage.rigs.get(uid)
	if rig == null:
		return
	Audio.play("enemy_death")
	screen.drop_plate(uid)
	screen.stage.shake(0.45)
	Vfx.burst(screen.stage, rig.point(0.5), "sparks", UI.ORANGE, 1.6)
	Vfx.burst(screen.stage, rig.point(0.5), "keys", UI.PUTTY, 1.4)
	Vfx.burst(screen.stage, rig.point(0.5), "smoke", UI.GRAPHITE, 1.0)
	await wait_raw(rig.die(), true)
	screen.stage.remove.call_deferred(uid)
	screen.stage.arrange()


func _play_system(e: Dictionary) -> void:
	var hud := screen.hud
	match str(e.t):
		"cpu": hud.set_cpu(int(e.total))
		"heat":
			hud.set_heat(int(e.total))
			screen.show_heat(int(e.total))
			if int(e.n) > 0:
				Audio.play("heat_up", 0.9 + int(e.total) * 0.03)
		"overclock":
			Audio.play("overclock")
			screen.stage.rigs[0].flash(Color(1.0, 0.5, 0.2, 0.9), 0.3)
			Vfx.ring(screen.stage, screen.stage.rigs[0].point(0.05), UI.ORANGE, 2.0)
			await wait(0.12)
		"task_fire":
			hud.ram.pulse(int(e.uid))
			Audio.play("task_fire")
			await wait(0.08)
		"glitch":
			Game.main.glitch(0.7 if e.good else 1.0, 0.3)
			Audio.play("glitch_good" if e.good else "glitch_bad")
			pop(0, str(e.text), UI.GREEN if e.good else UI.MAGENTA, 27, Vector2(0, -60))
			await wait(0.22)
		"corrupt", "mutate", "card_changed", "lock", "charge":
			if e.t == "corrupt":
				Audio.play("corrupt")
			screen.hand.refresh()
		"shuffle":
			Audio.play("card_shuffle")
			hud.bump_pile("draw")
			await wait(0.1)
		"hardware": Game.main.run_bar.pulse(str(e.id))
		"intent": screen.refresh_intent(int(e.src))
		"scrap":
			Audio.play("scrap")
			Game.run_changed.emit()
		"note": Game.main.toast(str(e.text))
		"disk":
			Audio.play("disk_use")
			await wait(0.15)
	return


# --- Numbers ----------------------------------------------------------------------------------------

## Text that jumps off a unit and falls away.
func pop(uid: int, text: String, color: Color, font_size: int, shift := Vector2.ZERO) -> void:
	if screen.pops.get_child_count() >= MAX_POPS:
		return
	var label := UI.label(text, font_size, color, "heavy")
	label.add_theme_color_override("font_outline_color", UI.INK)
	label.add_theme_constant_override("outline_size", 12)
	screen.pops.add_child(label)
	label.reset_size()
	var at := screen.unit_center(uid) + shift + Vector2(randf_range(-24, 24), randf_range(-12, 12))
	label.position = at - label.size * 0.5
	label.pivot_offset = label.size * 0.5
	label.scale = Vector2.ONE * 1.5
	var tween := label.create_tween()
	tween.tween_property(label, "scale", Vector2.ONE, 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(label, "position:y", label.position.y - POP_RISE, 0.62).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tween.tween_property(label, "modulate:a", 0.0, 0.22)
	tween.tween_callback(label.queue_free)
