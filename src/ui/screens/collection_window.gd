class_name CollectionWindow
extends RefCounted
## The card index: every card, part, disk and machine. What has not been met yet is blacked out.

const SIZE := Vector2(1640, 940)
const TABS := [["cards", "Cards", "ui/deck"], ["hardware", "Hardware", "ui/ram"], ["disks", "Disks", "ui/disk"], ["enemies", "Machines", "ui/node_combat"]]
const CARD_SCALE := 0.64
const CARD_SCALE_MIN := 0.56  ## They may shrink this far where that makes room for a second row.
const ANY := "any"
const RARITIES := ["starter", "common", "uncommon", "rare", "boss", "shop", "event", "special"]
const TIERS := ["normal", "elite", "boss", "minion"]
const TIER_ICONS := {"normal": "ui/node_combat", "elite": "ui/node_elite", "boss": "ui/node_boss", "minion": "ui/intent_summon"}

var _win: OsWindow
var _tab := "cards"
var _filters := {}
var _search := ""
var _filter_row: HFlowContainer
var _room: Control  ## What the grid has to fit into.
var _grid: GridContainer
var _fitted := Vector2i.ZERO
var _printed_at := 0.0  ## The card scale in use.
var _pager: Pager
var _count: Label
var _empty: Label
var _found: Array = []


static func open() -> OsWindow:
	Content.ensure()
	return Apps.present(CollectionWindow.new()._build(), "collection")


func _build() -> OsWindow:
	_win = Apps.window("CARD INDEX", SIZE, "ui/app_collection")
	_win.set_meta("owner", self)
	var top := UI.row(18)
	var tabs := ChoiceRow.make(TABS, _tab, 130.0, 24)
	tabs.chosen.connect(func(id: String) -> void: show_tab(id))
	top.add_child(tabs)
	top.add_child(UI.spacer())
	_count = UI.label("", 24, UI.INK, "bold")
	top.add_child(_count)
	var field := LineEdit.new()
	field.placeholder_text = "Search"
	field.custom_minimum_size.x = 240
	field.clear_button_enabled = true
	field.add_theme_icon_override("clear", _small_cross())
	field.text_changed.connect(func(text: String) -> void:
		_search = text.strip_edges().to_lower()
		_refresh())
	top.add_child(field)
	_win.body.add_child(top)
	_filter_row = HFlowContainer.new()
	_filter_row.add_theme_constant_override("h_separation", 22)
	_filter_row.add_theme_constant_override("v_separation", 8)
	_win.body.add_child(_filter_row)
	var well := UI.panel("sunken")
	well.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_win.body.add_child(well)
	_room = Control.new()
	_room.clip_contents = true
	_room.resized.connect(func() -> void:
		if _space() != _fitted or not is_equal_approx(_card_scale(), _printed_at):
			_refresh())
	well.add_child(_room)
	var middle := CenterContainer.new()
	middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	_room.add_child(middle)
	_grid = GridContainer.new()
	middle.add_child(_grid)
	_empty = UI.label("Nothing matches.", 26, UI.INK_SOFT)
	middle.add_child(_empty)
	_pager = Pager.new()
	_pager.turned.connect(func(_page: int) -> void: _fill())
	_win.body.add_child(_pager)
	show_tab("cards")
	return _win


static func _small_cross() -> Texture2D:
	var image := UI.icon("ui/win_close").get_image()
	image.resize(18, 18, Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(image)


func show_tab(id: String) -> void:
	_tab = id
	_filters = {}
	UI.clear(_filter_row)
	match id:
		"cards":
			var owners := [[ANY, "All"]]
			for owner: String in Content.characters:
				owners.append([owner, str(Content.characters[owner].name)])
			_add_filter("char", owners + [["shared", "Shared"], ["special", "Special"]])
			_add_filter("type", [[ANY, "All"], ["exploit", "", "ui/type_exploit"], ["utility", "", "ui/type_utility"], ["process", "", "ui/type_process"], ["peripheral", "", "ui/type_peripheral"], ["anomaly", "", "ui/type_anomaly"], ["junk", "", "ui/type_junk"]])
			_add_filter("rarity", [[ANY, "All"], ["starter", "Starter"], ["common", "Common"], ["uncommon", "Uncommon"], ["rare", "Rare"]])
		"hardware": _add_filter("rarity", [[ANY, "All"], ["starter", "Starter"], ["common", "Common"], ["uncommon", "Uncommon"], ["rare", "Rare"], ["boss", "Boss"], ["shop", "Vendor"], ["event", "Event"]])
		"disks": _add_filter("rarity", [[ANY, "All"], ["common", "Common"], ["uncommon", "Uncommon"], ["rare", "Rare"]])
		"enemies":
			var regions := [[ANY, "All"]]
			for region: String in Content.regions:
				regions.append([region, str(Content.regions[region].name).trim_prefix("THE ").capitalize()])
			_add_filter("region", regions)
			_add_filter("tier", [[ANY, "All"], ["normal", "Normal"], ["elite", "Elite"], ["boss", "Boss"], ["minion", "Minion"]])
	_refresh()


func _add_filter(key: String, options: Array) -> void:
	_filters[key] = ANY
	var row := ChoiceRow.make(options, ANY, 0.0, 20)
	for button in row.get_children():
		if button.get_meta("value") != ANY and (button as Button).text == "":
			Tips.attach(button, Tips.simple(str(button.get_meta("value")).capitalize(), ""))
	row.chosen.connect(func(value: String) -> void:
		_filters[key] = value
		_refresh())
	_filter_row.add_child(row)


# --- Finding ----------------------------------------------------------------------------------------

func _table() -> Dictionary:
	return {"cards": Content.cards, "hardware": Content.hardware_defs, "disks": Content.disks, "enemies": Content.enemies}[_tab]


func _matches(def: Def) -> bool:
	for key: String in _filters:
		var want: String = _filters[key]
		var has := str(def.get(key))
		if key == "char" and str(def.get("rarity")) == "special":
			has = "special"
		if want != ANY and has != want:
			return false
	if _search == "":
		return true
	return Profile.has_seen(_tab, def.id) and (_search in def.name.to_lower() or _search in _text_of(def).to_lower())


func _text_of(def: Def) -> String:
	match _tab:
		"cards": return CardText.describe(CardInst.create(def, -1))
		"hardware": return CardText.describe_hardware(def)
		"disks": return CardText.describe_disk(def)
	return def.desc


func _refresh() -> void:
	_found = _table().values().filter(_matches)
	_found.sort_custom(func(a: Def, b: Def) -> bool: return _order(a) < _order(b))
	var seen := _found.filter(func(def: Def) -> bool: return Profile.has_seen(_tab, def.id)).size()
	_count.text = "%d of %d found" % [seen, _found.size()]
	_fitted = _space()
	_pager.set_pages(ceili(float(_found.size()) / (_fitted.x * _fitted.y)))
	_empty.visible = _found.is_empty()
	_fill()


## The order somebody would file them in: by owner or place, then by rarity or rank, then by cost.
func _order(def: Def) -> Array:
	match _tab:
		"cards": return [(Content.characters.keys() + ["shared", "anomaly", "junk"]).find(def.get("char")), RARITIES.find(def.get("rarity")), int(def.get("cost")), def.name]
		"enemies": return [Content.regions.keys().find(def.get("region")), TIERS.find(def.get("tier")), def.name]
	return [RARITIES.find(def.get("rarity")), def.name]


## Columns and rows that fit the window. Before the first layout this goes by the size the window asks for.
func _space() -> Vector2i:
	var room := _room_size()
	var cell := _cell()
	var gap := _gap()
	return Vector2i(maxi(2, int((room.x + gap.x) / (cell.x + gap.x))), maxi(1, int((room.y + gap.y) / (cell.y + gap.y))))


func _room_size() -> Vector2:
	return _room.size if _room.size.y > 40.0 else _win.custom_minimum_size - Vector2(90, 340)


func _card_scale() -> float:
	var for_two := (_room_size().y - _gap().y) * 0.5 / CardFace.SIZE.y
	return minf(for_two, CARD_SCALE) if for_two >= CARD_SCALE_MIN else CARD_SCALE


func _gap() -> Vector2:
	return Vector2(24, 18) if _tab == "cards" else Vector2(10, 10)


func _cell() -> Vector2:
	match _tab:
		"cards": return CardFace.SIZE * _card_scale()
	return Vector2(362, 72) * Vector2(1.0, float(Settings.val("text_scale")))


func _fill() -> void:
	Apps.refill(_grid, _lay_out)


func _lay_out() -> void:
	_printed_at = _card_scale()
	Game.main.tips.clear()
	_grid.columns = _fitted.x
	_grid.add_theme_constant_override("h_separation", int(_gap().x))
	_grid.add_theme_constant_override("v_separation", int(_gap().y))
	var per_page := _fitted.x * _fitted.y
	for def: Def in _found.slice(_pager.page * per_page, (_pager.page + 1) * per_page):
		var is_seen := Profile.has_seen(_tab, def.id)
		if _tab == "cards":
			_grid.add_child(_card_tile(def, is_seen))
		else:
			_grid.add_child(_plate(def, is_seen))


# --- Tiles ------------------------------------------------------------------------------------------

func _card_tile(def: CardDef, is_seen: bool) -> Control:
	if not is_seen:
		return RedactedCard.make(def, _card_scale())
	var view := CardView.make_def(def.id, false, false, _card_scale())
	view.pressed.connect(func(_v: CardView) -> void: IndexDetail.open("cards", _seen_ids(), def.id))
	return view


func _plate(def: Def, is_seen: bool) -> Control:
	var row := UI.row(14)
	var picture: String = TIER_ICONS.get(def.get("tier"), "ui/node_combat") if _tab == "enemies" else {"hardware": "hardware/", "disks": "disks/"}[_tab] + def.id
	var icon := UI.icon_rect(picture, 40 if _tab == "enemies" else 52)
	if not is_seen:
		icon.modulate = Color(0.06, 0.055, 0.05, 0.75 if _tab == "enemies" else 1.0)
	row.add_child(icon)
	var words := UI.column(0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if is_seen:
		var name := UI.label(def.name, 23, UI.INK, "bold")
		name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		words.add_child(name)
	else:
		words.add_child(RedactedCard.bar(def.name.length() * 10.0))
	words.add_child(UI.label(_caption(def), 19, UI.INK_SOFT))
	row.add_child(words)
	var button := Apps.list_button(row, func() -> void: _open_plate(def, is_seen))
	button.custom_minimum_size = _cell()
	return button


func _caption(def: Def) -> String:
	if _tab == "enemies":
		return "%s, %s" % [str(Content.regions.get(def.get("region"), {}).get("name", "Somewhere")).trim_prefix("THE ").capitalize(), str(def.get("tier"))]
	return str(def.get("rarity")).capitalize()


func _open_plate(def: Def, is_seen: bool) -> void:
	if is_seen:
		IndexDetail.open(_tab, _seen_ids(), def.id)
	else:
		Audio.play("ui_error")
		Game.main.toast("No record", "You have not met this one yet.")


func _seen_ids() -> Array:
	return _found.filter(func(def: Def) -> bool: return Profile.has_seen(_tab, def.id)).map(func(def: Def) -> String: return def.id)
