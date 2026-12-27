class_name BattleScreen
extends Screen
## A fight. Holds the rules (Combat), the 3D stage and the interface, and turns input into rule calls.

const INTRO_SECONDS := 2.4

var combat: Combat
var stage: BattleStage
var hud: BattleHud
var hand: HandFan
var plates := {}  ## Unit uid: UnitPlate.
var pops: Control
var focus: BattleFocus
var my_turn := false
var _events: BattleEvents
var _plate_layer: Control
var _hurt: ColorRect
var _tier := "combat"
var _bubble: Control
var _intro: Tween  ## Runs while a boss is introduced.
var _strip: Control  ## Its name and first words.
var _over := false
var _is_booked := false  ## The result is already in the run and on disk.
var _choice_open := false
var _wants_end := false  ## "End turn" was pressed while something was still playing out.


func enter(_data: Dictionary) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var run := Game.run
	_tier = str(run.screen.tier)
	combat = RunFlow.make_combat(run)
	stage = BattleStage.create(run.region)
	Game.main.world.add_child(stage)
	stage.add_player(run.character)
	_build()
	_play_music()
	combat.start()
	Tutorial.attach(self)
	hud.set_cpu(combat.cpu)
	_flush()
	_book_result()
	if _tier == "boss":
		_introduce_boss()


func leave() -> void:
	stage.queue_free()


func _build() -> void:
	_plate_layer = _layer()
	hud = BattleHud.make(combat, Content.region(Game.run.region))
	add_child(hud)
	hand = HandFan.new()
	hand.combat = combat
	hand.pick_target = _unit_at
	hand.target_list = _target_list
	hand.reason_for = combat.can_play
	hand.over_storage = func(at: Vector2) -> bool: return hud.storage.get_global_rect().grow(20).has_point(at)
	hand.button_at = _button_at
	add_child(hand)
	pops = _layer()
	_hurt = ColorRect.new()
	_hurt.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hurt.color = Color(UI.OXBLOOD, 0.0)
	_hurt.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hurt)
	_events = BattleEvents.new()
	_events.screen = self
	add_child(_events)
	_events.idle.connect(_on_idle)
	_add_plate(combat.player)
	hand.play_requested.connect(_play)
	hand.save_requested.connect(_save)
	hand.aim_changed.connect(_on_aim)
	hud.end_turn_pressed.connect(_request_end_turn)
	hud.overclock_pressed.connect(_overclock)
	hud.pile_pressed.connect(_show_pile)
	hud.ram.slot_pressed.connect(_ask_to_end_task)
	hud.storage.slot_pressed.connect(_load_card)
	hud.sync(false)
	focus = BattleFocus.new(self)


func _layer() -> Control:
	var out := Control.new()
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(out)
	return out


func _play_music() -> void:
	if Game.run.region == "secret" or str(Game.run.screen.enemies[0]) == "mainframe_core":
		Audio.music("final_boss")
	elif _tier == "boss":
		Audio.music("boss_a" if Game.run.act == 1 else "boss_b")
	else:
		Audio.music(Game.run.region, 1.0 if _tier == "elite" else 0.8)


# --- Rule calls -------------------------------------------------------------------------------------

func _flush() -> void:
	_events.push(combat.take_events())


## False while the screen still shows how it came to what the rules already know.
func is_up_to_date() -> bool:
	return _events != null and not _events.is_playing


## True when the player may act. Animations of earlier plays do not block the next one.
func can_act() -> bool:
	return my_turn and combat.phase == "player" and not _over and not _choice_open and _intro == null


func _play(uid: int, target: int) -> void:
	if can_act() and combat.play_card(uid, target):
		_after_action()


func _save(uid: int) -> void:
	var reason := combat.can_save(uid)
	if reason != "":
		Audio.play("ui_error")
		Game.main.toast(reason)
	elif can_act() and combat.save_card(uid):
		_after_action()


func _load_card(uid: int) -> void:
	if can_act() and combat.load_card(uid):
		_after_action()


## There is no way back, and the slot is also there to be read.
func _ask_to_end_task(uid: int) -> void:
	if not can_act():
		return
	var inst := combat.card_by_uid(uid)
	var text := "%s is still responding. Ending it frees %d RAM for something else." % [inst.display_name(), int(inst.field("size"))]
	OsWindow.ask("END TASK", text, [["Let it run", Callable()], ["End task", _end_task.bind(uid), "primary"]])


func _end_task(uid: int) -> void:
	if can_act() and combat.end_task(uid):
		_after_action()


func _overclock() -> void:
	if can_act() and combat.overclock():
		_after_action()


func use_disk(slot: int, target := -1) -> void:
	if can_act() and combat.use_disk(slot, target):
		_after_action()


## Asks first when ending now looks like a slip: an Overheat, or CPU left with something to spend it on.
func _request_end_turn() -> void:
	if can_act() and _events.is_playing:
		_wants_end = true  # The last card is still landing. Asked again as soon as it has.
		return
	if not can_act() or not Settings.val("confirm_end_turn"):
		end_turn()
		return
	var playable := combat.hand.filter(func(i: CardInst) -> bool: return combat.can_play(i.uid) == "")
	var warning := ""
	if combat.heat >= combat.heat_cap():
		warning = "You will Overheat and take %d damage." % combat.heat
	elif combat.cpu > 0 and not playable.is_empty():
		warning = "You have %d CPU left and %d %s you can play." % [combat.cpu, playable.size(), "card" if playable.size() == 1 else "cards"]
	if warning == "":
		end_turn()
		return
	OsWindow.ask("END TURN", warning, [["Keep playing", Callable()], ["End turn", end_turn, "primary"]])


func end_turn() -> void:
	if not can_act() or _events.is_playing:
		return
	hand.cancel()
	my_turn = false
	combat.end_turn()
	_after_action()


func _after_action() -> void:
	_wants_end = false
	for uid: int in plates:
		(plates[uid] as UnitPlate).set_preview({})
	_flush()
	_book_result()
	Game.run_changed.emit()


## A fight counts from the moment the rules have decided it. The animations only catch up.
func _book_result() -> void:
	if _is_booked or not (combat.phase in ["won", "lost"]):
		return
	_is_booked = true
	if combat.phase == "won":
		RunFlow.fight_won(Game.run, combat)
		Game.save()
		return
	Game.run.killer = _killer()
	Game.run.finish_fight(combat)
	Game.close_run(false)


func _on_idle() -> void:
	if _over:
		return
	for uid: int in plates:
		(plates[uid] as UnitPlate).sync()
		refresh_intent(uid)
	hud.set_cpu(combat.cpu)
	hud.set_heat(combat.heat)
	Game.main.run_bar.refresh_counts()
	refresh()
	var ends_now := _wants_end
	_wants_end = false
	if combat.phase == "choice" and not _choice_open:
		_ask()
	elif ends_now:
		_request_end_turn()


## Updates everything that depends on whose turn it is and what can be played.
func refresh() -> void:
	hand.enabled = my_turn and combat.phase == "player" and _intro == null
	hand.refresh()
	hud.sync(hand.enabled)
	hud.suggest_end(hand.enabled and combat.hand.all(func(i: CardInst) -> bool: return combat.can_play(i.uid) != ""))


func _ask() -> void:
	_choice_open = true
	var request := combat.choice
	var cards: Array = (request.uids as Array).map(combat.card_by_uid)
	DeckView.open(str(request.prompt), cards, {"pick": int(request.max), "min": int(request.min), "combat": combat, "sort": false,
		"on_done": func(uids: Array) -> void:
			_choice_open = false
			combat.resolve_choice(uids)
			_after_action()})


# --- Units ------------------------------------------------------------------------------------------

func _add_plate(unit: Unit) -> void:
	var plate := UnitPlate.make(unit)
	plates[unit.uid] = plate
	_plate_layer.add_child(plate)


func add_enemy(uid: int, delay: float) -> void:
	var unit := combat.unit(uid)
	if unit == null or plates.has(uid):
		return
	stage.add_enemy(uid, unit.def.id, delay)
	_add_plate(unit)
	Profile.see("enemies", unit.def.id)


func drop_plate(uid: int) -> void:
	if plates.has(uid) and uid != 0:
		(plates[uid] as UnitPlate).queue_free()
		plates.erase(uid)


func refresh_intent(uid: int) -> void:
	var unit := combat.unit(uid)
	if uid != 0 and plates.has(uid) and unit != null and unit.alive:
		(plates[uid] as UnitPlate).show_intents(combat.intent_of(unit))


func unit_center(uid: int) -> Vector2:
	return stage.screen_point(uid, 0.55, self)


func _process(_delta: float) -> void:
	var racks: Array[Rect2] = [Rect2(hud.ram.position, hud.ram.size), Rect2(hud.storage.position, hud.storage.size)]
	for uid: int in plates:
		if stage.rigs.has(uid):
			(plates[uid] as UnitPlate).place(stage.screen_rect(uid, self), stage.screen_point(uid, 1.0, self), stage.screen_point(uid, 0.0, self), racks)
	focus.follow()


func _target_list() -> Array:
	var out := combat.living().map(func(u: Unit) -> int: return u.uid).filter(func(u: int) -> bool: return plates.has(u))
	out.sort_custom(func(a: int, b: int) -> bool: return unit_center(a).x < unit_center(b).x)
	return out


## The enemy under the pointer, or the nearest one if the pointer is roughly on the enemy side.
func _unit_at(at: Vector2) -> int:
	var best := -1
	var best_distance := 260.0
	for uid: int in _target_list():
		var box := (plates[uid] as UnitPlate).area()
		if box.has_point(at):
			return uid
		var distance := at.distance_to(at.clamp(box.position, box.end))
		if distance < best_distance:
			best_distance = distance
			best = uid
	return best


## The button of the console or the top bar at this point. The racks do not count, because cards are dropped there.
func _button_at(at: Vector2) -> Button:
	for control: Control in hud.left_stops() + hud.right_stops() + Game.main.run_bar.stops():
		if control is Button and control.get_global_rect().has_point(at):
			return control
	return null


func _on_aim(view: CardView, target: int) -> void:
	var hits_all := view != null and _hits_everyone(view.inst)
	for uid: int in plates:
		var plate: UnitPlate = plates[uid]
		var aimed: bool = view != null and uid != 0 and (uid == target or hits_all)
		plate.set_target(aimed)
		plate.set_preview(combat.preview(view.inst.uid, uid) if aimed else {})


static func _hits_everyone(inst: CardInst) -> bool:
	return inst.ops().any(func(op: Dictionary) -> bool: return op.op == "damage" and op.get("target", "") == "all")


# --- Dressing ---------------------------------------------------------------------------------------

func show_heat(value: int) -> void:
	var ratio := float(value) / combat.heat_cap()
	var rig: ModelRig = stage.rigs[0]
	rig.set_spin(1.0 + ratio * 2.5)
	rig.set_heat(ratio)
	rig.set_rest_mood(1.0 if ratio >= 1.0 else 0.0)


func hurt(share: float) -> void:
	if Settings.val("reduce_flashing"):
		return
	_hurt.color.a = clampf(0.12 + share, 0.0, 0.4)
	create_tween().tween_property(_hurt, "color:a", 0.0, 0.3)


func banner(text: String, color: Color) -> void:
	var label := UI.label(text, 62, color, "mono")
	label.add_theme_color_override("font_outline_color", UI.INK)
	label.add_theme_constant_override("outline_size", 18)
	pops.add_child(label)
	label.reset_size()
	label.position = Vector2((size.x - label.size.x) * 0.5, size.y * 0.24)
	var tween := label.create_tween()
	tween.tween_interval(Settings.time(0.5))
	tween.tween_property(label, "modulate:a", 0.0, Settings.time(0.25))
	tween.tween_callback(label.queue_free)


## A line of dialogue next to a unit.
func say(uid: int, text: String) -> void:
	if is_instance_valid(_bubble):
		_bubble.queue_free()
	var bubble := UI.panel("tip")
	_bubble = bubble
	bubble.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bubble.add_child(UI.rich(text, 22, UI.INK, 260))
	pops.add_child(bubble)
	bubble.reset_size()
	var at := stage.screen_point(uid, 1.0, self) + Vector2(-330, -40)
	bubble.position = at.clamp(Vector2(20, 150), size - Vector2(320, 500))
	var tween := bubble.create_tween()
	tween.tween_interval(1.4 + text.length() * 0.03)
	tween.tween_property(bubble, "modulate:a", 0.0, 0.25)
	tween.tween_callback(bubble.queue_free)


func boss_phase(uid: int, line: String) -> void:
	Audio.play("phase_change")
	Game.main.glitch(0.8, 0.6)
	stage.shake(1.0)
	var rig: ModelRig = stage.rigs.get(uid)
	if rig != null:
		rig.flash(Color(1.0, 0.45, 0.2, 1.0), 0.6)
		rig.set_rest_mood(1.0)
		Vfx.ring(stage, rig.point(0.05), UI.ORANGE, 4.0, 0.7)
	if line != "":
		say(uid, line)
	await _events.wait(0.9)


func _introduce_boss() -> void:
	var boss: Unit = combat.enemies[0]
	Audio.play("boss_intro")
	stage.introduce(boss.uid, INTRO_SECONDS)
	_strip = _boss_strip(boss)
	add_child(_strip)
	_intro = create_tween()
	_intro.tween_property(_strip, "modulate:a", 1.0, 0.15).from(0.0)
	_intro.tween_interval(INTRO_SECONDS)
	_intro.tween_property(_strip, "modulate:a", 0.0, 0.3)
	for layer: CanvasItem in [hud, hand, _plate_layer]:
		layer.modulate.a = 0.0
		_intro.parallel().tween_property(layer, "modulate:a", 1.0, 0.35)
	_intro.tween_callback(_end_introduction)


## The fight starts here. Before that nothing can be done, because nothing can be seen.
func _end_introduction() -> void:
	_intro.kill()
	_intro = null
	_strip.queue_free()
	for layer: CanvasItem in [hud, hand, _plate_layer]:
		layer.modulate.a = 1.0
	refresh()


func _skip_introduction(event: InputEvent) -> void:
	if (event is InputEventMouseButton and event.pressed) or event.is_action_pressed("ui_accept") or event.is_action_pressed("ui_cancel"):
		stage.skip_introduction()
		_end_introduction()
		get_viewport().set_input_as_handled()


static func _boss_strip(boss: Unit) -> ColorRect:
	var strip := ColorRect.new()
	strip.color = Color(UI.INK, 0.86)
	strip.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	strip.offset_top = -330
	strip.offset_bottom = -110
	strip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	strip.z_index = 40
	var text := UI.column(4)
	text.position = Vector2(110, 28)
	text.add_child(UI.label(boss.name.to_upper(), 74, UI.ORANGE, "heavy"))
	var line := UI.label(boss.def.intro, 28, UI.PUTTY_LIGHT)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line.custom_minimum_size.x = 1500
	text.add_child(line)
	strip.add_child(text)
	return strip


# --- End --------------------------------------------------------------------------------------------

func finish(won: bool) -> void:
	_over = true
	hand.enabled = false
	hand.cancel()
	if won:
		Audio.music("victory")
		stage.rigs[0].set_rest_mood(3.0)
		banner("CLEARED", UI.GREEN)
		await _events.wait(0.9)
		Game.commit.call_deferred()
		return
	Audio.music("defeat")
	Game.main.glitch(1.0, 1.4)
	stage.rigs[0].die()
	await _events.wait(1.5)
	Game.finish_run.call_deferred(false)


func _killer() -> String:
	var alive := combat.living()
	return alive[0].def.id if not alive.is_empty() else str(Game.run.screen.enemies[0])


func _show_pile(kind: String) -> void:
	var cards: Array = {"draw": combat.draw_pile, "discard": combat.discard_pile, "deleted": combat.deleted_pile}[kind]
	var note := "In no particular order." if kind == "draw" else ""
	DeckView.open({"draw": "DRAW PILE", "discard": "DISCARD PILE", "deleted": "DELETED THIS FIGHT"}[kind], cards, {"note": note, "combat": combat} if note != "" else {"combat": combat})


# --- Keyboard and controller ------------------------------------------------------------------------

func first_focus() -> Control:
	return focus.first_card()


## Between the two racks and left of the enemies. The corners are taken.
func notes_across() -> float:
	return 0.42


func _input(event: InputEvent) -> void:
	if OsWindow.any_open():
		return
	if _intro != null:
		_skip_introduction(event)
		return
	var step := Controls.direction(event)
	if step != Vector2i.ZERO:
		focus.move(step)
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if OsWindow.any_open() or _intro != null:
		return
	if event.is_action_pressed("end_turn"):
		_request_end_turn()
	elif event.is_action_pressed("overclock"):
		_overclock()
	elif event.is_action_pressed("save_card"):
		var focus := get_viewport().gui_get_focus_owner()
		if focus is CardView:
			_save((focus as CardView).inst.uid)
	elif event.is_action_pressed("view_draw"):
		_show_pile("draw")
	elif event.is_action_pressed("view_discard"):
		_show_pile("discard")
	else:
		for i in 10:
			if event.is_action_pressed("card_%d" % (i + 1)):
				hand.press_index(i)
