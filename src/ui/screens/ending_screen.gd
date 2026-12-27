class_name EndingScreen
extends Screen
## The last pages of a run. Each ending has its own place and its own medium; two of them wait for a key.
## A press completes the page, the next one turns it, and Escape goes straight to the title.

## "title" is where its name stands: the middle and the baseline, as shares of the window, in the calmest part of the picture.
const STAGES := {
	"end_shutdown": {"look": EndingPage.Look.FILM, "key": "N", "key_page": 1, "title": Vector2(0.30, 0.265)},
	"end_restore": {"look": EndingPage.Look.FILM, "key": "Y", "key_page": 4, "title": Vector2(0.33, 0.42)},
	"end_scheduler": {"look": EndingPage.Look.CALENDAR, "title": Vector2(0.5, 0.885)},
	"end_corrupt": {"look": EndingPage.Look.CARD, "title": Vector2(0.5, 0.825), "count_above": true},
}
const COUNT_BOX := Vector2(18, 48)   ## Space left and right of "Ending 1 of 4", and the height of its strip.
const KEY_PAUSE := 1.1       ## Seconds between a pressed key and the next page.
const KEY_CAP := 104.0
const MARGIN := 40.0

var id := ""
var stage: Node3D
var page: EndingPage
var next_button: Button
var key_button: Button
var _pages: Array = []
var _at := -1
var _is_title := false
var _is_over := false
var _is_waiting := false      ## A key was pressed and the scene is answering.
var _view: DioramaView
var _corner: HBoxContainer
var _title: Control


func shows_run_bar() -> bool:
	return false


func enter(data: Dictionary) -> void:
	Content.ensure()
	id = str(data.get("id", Game.run.screen.get("id", "") if Game.run != null else ""))
	var story: Dictionary = Content.story.get("endings", {}).get(id, {})
	if Game.run == null or story.is_empty():
		push_warning("There is no ending called '%s' to show." % id)
		Game.goto.call_deferred("desktop")
		return
	_pages = story.pages
	Audio.music("ending")
	stage = _stage_for(id)
	_view = DioramaView.make(stage)
	_view.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_view)
	page = EndingPage.make(STAGES[id].look)
	if page.look == EndingPage.Look.FILM:
		page.bar_moved.connect(func(height: float) -> void: stage.make_room(height / size.y))
	add_child(page)
	_build_corner()
	mouse_filter = Control.MOUSE_FILTER_STOP
	advance.call_deferred()


static func _stage_for(ending: String) -> Node3D:
	var hero: String = Game.run.character
	match ending:
		"end_scheduler": return EndingWeekend.open(hero)
		"end_corrupt": return Ending1900.open()
	return EndingNight.open("y" if ending == "end_restore" else "n")


func first_focus() -> Control:
	for button: Button in [key_button, next_button]:
		if button != null and button.visible:
			return button
	return null


# --- Turning pages ----------------------------------------------------------------------------------

func _build_corner() -> void:
	_corner = UI.row(16)
	_corner.alignment = BoxContainer.ALIGNMENT_END
	_corner.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_corner.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_corner.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_corner.position = Vector2(-MARGIN, -MARGIN)
	add_child(_corner)
	key_button = _key_cap(str(STAGES[id].get("key", "")))
	key_button.visible = false
	add_child(key_button)
	next_button = UI.button("", advance, "dark", "ui/arrow_right_light")
	next_button.custom_minimum_size = Vector2(72, 56)
	_corner.add_child(next_button)


## A key from the keyboard on the night desk. The Y key is the orange one.
func _key_cap(letter: String) -> Button:
	var out := UI.button(letter, press_key, "primary" if letter == "Y" else "normal")
	out.custom_minimum_size = Vector2(KEY_CAP, KEY_CAP)
	out.add_theme_font_override("font", UI.font("display"))
	out.add_theme_font_size_override("font_size", 48)
	out.anchor_left = 0.5
	out.anchor_right = 0.5
	out.anchor_top = 1.0
	out.anchor_bottom = 1.0
	out.offset_left = -KEY_CAP * 0.5
	out.offset_right = KEY_CAP * 0.5
	return out


func needs_key() -> bool:
	return STAGES[id].has("key") and _at == int(STAGES[id].key_page)


## Completes the page that is being typed, or turns to the next one.
func advance() -> void:
	if _is_over or _is_waiting or not is_inside_tree():
		return
	if _is_title:
		finish()
	elif page.is_typing():
		page.finish_typing()
		_offer_key()
	elif not needs_key():
		_turn()


func _turn() -> void:
	_at += 1
	if _at >= _pages.size():
		show_title()
		return
	page.show_text(_at, str(_pages[_at]))
	stage.turn_to(_at)
	next_button.visible = not needs_key()
	key_button.visible = false
	if needs_key():
		if page.is_typing():
			page._typing.tween_callback(_offer_key)
		else:
			_offer_key()
	elif _at > 0:
		Audio.play("ui_click")
	grab_first_focus.call_deferred()


## Shows the key above the subtitles once the page has been read out.
func _offer_key() -> void:
	if not needs_key() or key_button.visible:
		return
	key_button.offset_bottom = -page.bar - 26.0
	key_button.offset_top = key_button.offset_bottom - KEY_CAP
	key_button.visible = true
	stage.ask()
	UI.snap_in(key_button)
	grab_first_focus()


func press_key() -> void:
	if _is_waiting or not needs_key():
		return
	page.finish_typing()
	_is_waiting = true
	key_button.visible = false
	Audio.play("boot_drive")
	stage.answer()
	if DisplayServer.get_name() == "headless":
		_answered()
		return
	get_tree().create_timer(Settings.time(KEY_PAUSE)).timeout.connect(_answered)


func _answered() -> void:
	_is_waiting = false
	if is_inside_tree() and not _is_title:
		_turn()


# --- The title --------------------------------------------------------------------------------------

## How many endings this profile has reached, the one on screen included.
func endings_seen() -> int:
	return STAGES.keys().filter(func(other: String) -> bool: return other == id or Profile.flags.has(other)).size()


func show_title() -> void:
	if _is_title or _is_over:
		return
	_is_title = true
	key_button.visible = false
	page.put_away()
	stage.close()
	if page.look == EndingPage.Look.FILM:
		page.open_wide(Settings.time(1.4) if not Settings.val("reduce_motion") else 0.0)
	_title = _title_card(str(Content.story.endings[id].title))
	add_child(_title)
	move_child(_title, _corner.get_index())
	next_button.visible = true
	next_button.text = "To the report"
	next_button.icon = UI.icon("ui/arrow_right")
	UI.snap_in(next_button)
	_make_primary(next_button)
	Audio.play("lore_found")
	if is_inside_tree():
		grab_first_focus()
		if not Settings.val("reduce_motion"):
			_title.modulate.a = 0.0
			create_tween().tween_property(_title, "modulate:a", 1.0, Settings.time(0.9))


static func _make_primary(button: Button) -> void:
	var like := UI.button("", func() -> void: pass, "primary")
	for state: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]:
		if like.has_theme_stylebox_override(state):
			button.add_theme_stylebox_override(state, like.get_theme_stylebox(state))
	button.theme_type_variation = like.theme_type_variation
	for state: String in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		button.add_theme_color_override(state, UI.INK)
	like.free()


## The name of the ending, printed across the picture in two plates that do not quite meet.
func _title_card(text: String) -> Control:
	var out := Control.new()
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.draw.connect(_draw_title.bind(out, text, "Ending %d of %d" % [endings_seen(), STAGES.size()]))
	return out


func _draw_title(on: Control, text: String, count: String) -> void:
	var font := UI.font("display")
	var px := mini(300, int((on.size.x - 260.0) / maxf(1.0, font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 100).x) * 100.0))
	var middle: Vector2 = on.size * STAGES[id].title
	var at := middle - Vector2(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x * 0.5, 0)
	on.draw_string(font, at + Vector2(px, px) * 0.035, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.OXBLOOD)
	on.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.PAPER)
	var small := UI.font("mono")
	var width := small.get_string_size(count, HORIZONTAL_ALIGNMENT_LEFT, -1, 33).x + COUNT_BOX.x * 2.0
	var top := middle.y - px * 0.72 - COUNT_BOX.y - 24.0 if STAGES[id].has("count_above") else middle.y + 40.0
	var box := Rect2(middle.x - width * 0.5, top, width, COUNT_BOX.y)
	on.draw_rect(box, EndingPage.BLACK)
	on.draw_string(small, box.position + Vector2(COUNT_BOX.x, 36), count, HORIZONTAL_ALIGNMENT_LEFT, -1, 33, UI.AMBER)


func finish() -> void:
	if _is_over:
		return
	_is_over = true
	Game.finish_run(true, id)


# --- Input ------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and not _is_title:
		accept_event()
		advance()


func _unhandled_input(event: InputEvent) -> void:
	if page == null or _is_over or OsWindow.covers(self):
		return
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		show_title()
	elif event is InputEventKey and event.pressed and not event.echo and needs_key() and OS.get_keycode_string(event.keycode) == str(STAGES[id].key):
		get_viewport().set_input_as_handled()
		press_key()
	elif event.is_action_pressed("ui_accept") and not _is_button_focused():
		get_viewport().set_input_as_handled()
		advance()


## A focused button acts on the same press by itself, when it is let go.
func _is_button_focused() -> bool:
	var owner_now := get_viewport().gui_get_focus_owner()
	return owner_now != null and owner_now.is_visible_in_tree()
