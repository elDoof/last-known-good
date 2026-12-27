class_name RewardScreen
extends RunScreen
## What the last fight left behind, laid out in a foam tray. Everything taken is marked in run.screen.loot
## before anything else happens, so a reload never pays twice.

const TRAY_WIDTH := 1230.0
const SIDE_GAP := 48.0
const FOAM := Color("#34363A")
const PLEASED := 3.0
const BOTTOM_GAP := 18.0
const WELL_EDGE := 36.0  ## Padding above and below the cards.
const CARD_SCALES := Vector2(0.5, 1.0)  ## Smallest and largest. What the rest of the tray leaves decides, see _fit_cards().

var _loot: Dictionary
var _slots := {}      ## key: LootSlot. Keys are scrap, disk, lore, fragment and hardware ids.
var _offer: CardOffer
var _column: VBoxContainer
var _heading: Control
var _text_scale := 0.0  ## The text size the tray has been laid out for.
var _well: PanelContainer  ## Holds the cards, and a note once they are gone.
var _card_note: Label
var _next: Button
var _busy := false


func _open() -> void:
	_loot = run.screen.loot
	if not _loot.has("lore"):
		_loot["lore"] = LoreWindow.find_unread(run, str(_loot.get("tier", "combat")))
	Audio.music(run.region)
	var place := BattleStage.create(run.region)
	set_stage(place)
	place.add_player(run.character)
	(place.rigs[0] as ModelRig).set_rest_mood(PLEASED)
	_build()
	if ops.has_todo():
		_busy = true
		ops.resume(_settled)
	elif _is_empty():
		_leave.call_deferred()
	else:
		Audio.play("reward")
		# Scrap has never been refused by anybody, so it goes by itself.
		var tween := create_tween()
		tween.tween_interval(Settings.time(0.35))
		tween.tween_callback(_take_scrap)


# --- What is in it ------------------------------------------------------------------------------------

func _has(key: String) -> bool:
	return key in _loot.get("claimed", [])


func _mark(key: String) -> void:
	_loot["claimed"] = _loot.get("claimed", []) + [key]


func _is_empty() -> bool:
	return int(_loot.scrap) == 0 and _loot.disk == "" and _loot.lore == "" and _loot.cards.is_empty() and _loot.hardware.is_empty() and not _loot.fragment


## Hardware comes as one part, one part or a Key Fragment, or one of three.
func _is_choice() -> bool:
	return bool(_loot.fragment) or (_loot.hardware as Array).size() > 1


# --- Building -----------------------------------------------------------------------------------------

func _build() -> void:
	_column = UI.column(14)
	_column.alignment = BoxContainer.ALIGNMENT_CENTER
	_column.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	_column.offset_right = -SIDE_GAP
	_column.offset_top = TOP
	_column.offset_bottom = -BOTTOM_GAP
	add_child(_column)
	_widen_tray()
	var tray := PanelContainer.new()
	tray.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.RAISED, FOAM, 5.0, Vector2(20, 18), 14.0))
	_column.add_child(tray)
	var stack := UI.column(12)
	tray.add_child(stack)
	_add_loose(stack)
	_add_parts(stack)
	_add_cards(stack)
	_next = UI.button("", _on_next, "primary")
	_next.custom_minimum_size = Vector2(360, 60)
	_next.size_flags_horizontal = Control.SIZE_SHRINK_END
	_column.add_child(_next)
	_column.modulate.a = 0.0  # Unseen for the one frame until _settle_layout() knows how large the cards can be.
	_refresh()


## Scrap, a disk and a recovered file, side by side.
func _add_loose(stack: VBoxContainer) -> void:
	var row := UI.row(12)
	if int(_loot.scrap) > 0:
		_put(row, "scrap", LootSlot.make("ui/scrap", "%d scrap" % int(_loot.scrap), "", _take_scrap), "Picked up")
	if _loot.disk != "":
		var disk := Content.disk(_loot.disk)
		Profile.see("disks", disk.id)
		_put(row, "disk", LootSlot.make("disks/" + disk.id, disk.name, CardText.describe_disk(disk), _take_disk, {"width": 260}), "In the drive")
	if _loot.lore != "":
		_put(row, "lore", LootSlot.make("ui/app_files", "Recovered file", "Somebody left this open.", _take_file), "Filed")
	if row.get_child_count() > 0:
		stack.add_child(row)


func _put(row: Control, key: String, slot: LootSlot, done_note: String) -> void:
	slot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_slots[key] = slot
	row.add_child(slot)
	if _has(key):
		slot.finish(done_note)


func _add_parts(stack: VBoxContainer) -> void:
	var ids: Array = _loot.hardware
	if ids.is_empty() and not _loot.fragment:
		return
	if _is_choice():
		stack.add_child(RewardHeading.tape("Take one of these"))
	var row := UI.row(12)
	stack.add_child(row)
	for id: String in ids:
		var def := Content.hardware(id)
		Profile.see("hardware", id)
		var wide := {1: 760.0, 2: 420.0}.get(ids.size() + int(_loot.fragment), 235.0) as float
		var slot := LootSlot.make("hardware/" + id, def.name, CardText.describe_hardware(def), _take_part.bind(id), {"size": 92, "width": wide})
		_put(row, id, slot, "")
	if _loot.fragment:
		var text := "Fragment %d of %d. All of them together open a door at the end." % [run.fragments + int(not _has("fragment")), RunFlow.FRAGMENTS_NEEDED]
		_put(row, "fragment", LootSlot.make("ui/key_fragment", "Key Fragment", text, _take_fragment, {"size": 92, "width": 420}), "")
	_close_parts()


## Once one part is taken, the others stay where they are.
func _close_parts() -> void:
	var taken := str(_loot.get("part", ""))
	if taken == "":
		return
	for key: String in _loot.hardware + ["fragment"]:
		if _slots.has(key):
			(_slots[key] as LootSlot).finish("Installed" if key == taken and key != "fragment" else ("Kept" if key == taken else "Left behind"), key != taken)


func _add_cards(stack: VBoxContainer) -> void:
	if _loot.cards.is_empty():
		return
	stack.add_child(RewardHeading.tape("Take one card"))
	_well = PanelContainer.new()
	_well.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, LootSlot.HOLE, 4.0, Vector2(20, 18)))
	stack.add_child(_well)
	_card_note = UI.label("", 24, UI.PUTTY_DARK, "italic")
	_card_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card_note.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_card_note.visible = false
	_well.add_child(_card_note)
	if _has("card"):
		_show_card_note()
	else:
		_put_cards(CARD_SCALES.x)
		_offer.deal()


func _put_cards(card_scale: float) -> void:
	if _offer != null:
		_well.remove_child(_offer)
		_offer.queue_free()
	_offer = CardOffer.make(_loot.cards, card_scale)
	_offer.picked.connect(_take_card)
	_well.add_child(_offer)


## Larger text gets a wider tray, or long descriptions would take the height that the cards need.
func _widen_tray() -> void:
	_text_scale = float(Settings.val("text_scale"))
	var wide := TRAY_WIDTH * (1.0 + 0.5 * maxf(0.0, _text_scale - 1.0))
	_column.offset_left = -wide - SIDE_GAP
	if _heading != null:
		_heading.queue_free()
	_heading = RewardHeading.make(str(_loot.get("tier", "")), run.map.get("boss", []), size.x - wide - SIDE_GAP * 3.0)
	add_child(_heading)


func _settle_layout() -> void:
	if _text_scale != float(Settings.val("text_scale")):
		_widen_tray()
		_queue_layout()  # The words have to be wrapped again first.
		return
	for key: String in _slots:
		(_slots[key] as LootSlot).hold_height()
	if _well != null:
		_fit_cards()
	_column.modulate.a = 1.0


## Makes the cards as large as the rest of the tray allows, so that the way out is always on the screen.
func _fit_cards() -> void:
	var others := _column.get_combined_minimum_size().y - _well.get_combined_minimum_size().y + WELL_EDGE
	var best := clampf((size.y - TOP - BOTTOM_GAP - others) / CardFace.SIZE.y, CARD_SCALES.x, CARD_SCALES.y)
	_card_note.custom_minimum_size.y = CardFace.SIZE.y * best
	if _offer != null and absf(_offer.card_scale - best) > 0.01:
		_put_cards(best)
		if _column.modulate.a == 0.0:
			_offer.deal()


# --- Taking things --------------------------------------------------------------------------------------

func _take_scrap() -> void:
	if _has("scrap") or not _slots.has("scrap"):
		return
	_mark("scrap")
	run.change_scrap(int(_loot.scrap))
	SaveManager.save_run(run)
	var slot: LootSlot = _slots.scrap
	var from := slot.picture.get_global_rect()
	slot.finish("Picked up")
	fly(UI.icon("ui/scrap"), from, "scrap", func() -> void:
		Audio.play("scrap")
		Game.run_changed.emit())
	_refresh()


func _take_disk() -> void:
	if _has("disk") or _busy:
		return
	if run.gain_disk(_loot.disk):
		_disk_taken(true)
	else:
		DiskSwap.open(run, _loot.disk, _disk_taken)


func _disk_taken(is_in: bool) -> void:
	_mark("disk")
	if not is_in:
		(_slots.disk as LootSlot).finish("Left behind", true)
		Game.save()
		_refresh()
		return
	SaveManager.save_run(run)
	var slot: LootSlot = _slots.disk
	fly(slot.picture.texture, slot.picture.get_global_rect(), "disks", func() -> void:
		Audio.play("card_store")
		Game.run_changed.emit())
	slot.finish("In the drive")
	_refresh()


func _take_file() -> void:
	if _has("lore"):
		return
	_mark("lore")
	(_slots.lore as LootSlot).finish("Filed")
	Game.save()
	LoreWindow.open(_loot.lore)
	_refresh()


func _take_part(id: String) -> void:
	if _busy or str(_loot.get("part", "")) != "":
		return
	_busy = true
	HardwareInstall.play(id, func() -> void:
		_choose_part(id)
		ops.gain_hardware(id, _settled))


func _take_fragment() -> void:
	if _busy or str(_loot.get("part", "")) != "":
		return
	_busy = true
	var slot: LootSlot = _slots.fragment
	fly(slot.picture.texture, slot.picture.get_global_rect(), "hardware", func() -> void: Audio.play("achievement"))
	_choose_part("fragment")
	ops.start([{"op": "fragment"}], _settled)


func _choose_part(key: String) -> void:
	_loot["part"] = key
	_close_parts()


func _take_card(index: int, view: CardView) -> void:
	if _busy or _has("card"):
		return
	_busy = true
	_mark("card")
	_loot["card"] = Content.card(_loot.cards[index].id).name
	Audio.play("card_pick")
	fly_control(view, "deck", func() -> void: Audio.play("card_store"))
	_clear_offer()
	ops.gain_card(_loot.cards[index], _settled)


## The cards that were not chosen drop out of the tray.
func _clear_offer() -> void:
	var rest := _offer
	_offer = null
	rest.process_mode = Node.PROCESS_MODE_DISABLED
	var tween := create_tween()
	tween.tween_property(rest, "modulate:a", 0.0, Settings.time(0.12))
	tween.tween_callback(func() -> void:
		rest.queue_free()
		_show_card_note())


func _show_card_note() -> void:
	_card_note.visible = true
	_card_note.text = "%s is in your deck now." % _loot.card if str(_loot.get("card", "")) != "" else "You left the cards where they were."


## After an effect has run its course.
func _settled(notes: Array) -> void:
	_busy = false
	toast_notes(notes.filter(func(n: Dictionary) -> bool: return not (n.kind in ["card", "hardware"])))
	if bool(run.screen.get("fired", false)):
		_go.call_deferred()
	else:
		_refresh()


# --- Leaving ----------------------------------------------------------------------------------------------

## Things that cost nothing to take and are still in the tray.
func _untaken() -> Array:
	var out := ["scrap", "disk", "lore"].filter(func(key: String) -> bool: return _slots.has(key) and not _has(key))
	if not _is_choice() and not _loot.hardware.is_empty() and str(_loot.get("part", "")) == "":
		out.append(_loot.hardware[0])
	return out


func _refresh() -> void:
	var cards_left: bool = not _loot.cards.is_empty() and not _has("card")
	var part_left: bool = _is_choice() and str(_loot.get("part", "")) == ""
	if not _untaken().is_empty():
		_next.text = "Take the loot"
	elif part_left:
		_next.text = "Leave the parts" if not cards_left else "Leave the rest"
	else:
		_next.text = "Leave the cards" if cards_left else "Continue"
	if Controls.uses_keys and get_viewport().gui_get_focus_owner() == null:
		grab_first_focus()


func _on_next() -> void:
	if _busy:
		return
	var left := _untaken()
	if left.is_empty():
		_leave()
		return
	for key: String in left:
		match key:
			"scrap": _take_scrap()
			"disk": _take_disk()
			"lore": _take_file()
			_: _take_part(key)


## Hardware that reacts to a won fight has its say, then the run moves on.
func _leave() -> void:
	if bool(run.screen.get("fired", false)):
		return
	_busy = true
	run.screen["fired"] = true
	if _loot.fragment and not (run.act in run.fragment_acts):
		run.fragment_acts.append(run.act)
	ops.fire("fight_won", _settled)


func _go() -> void:
	var back: Dictionary = run.screen.get("resume", {})
	if back.is_empty():
		Game.leave_node()
	else:
		run.screen = back
		Game.commit()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("end_turn") and not OsWindow.covers(self):
		get_viewport().set_input_as_handled()
		_on_next()


func first_focus() -> Control:
	for key: String in _slots:
		if not (_slots[key] as LootSlot).is_done:
			return _slots[key]
	return _next
