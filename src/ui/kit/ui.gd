class_name UI
extends RefCounted
## Colours, fonts, icons and small widget factories. Screens build themselves from these so everything matches.

const PUTTY := Color("#D8CDB4")
const PUTTY_LIGHT := Color("#EFE7D2")
const PUTTY_DARK := Color("#A69B82")
const YELLOWED := Color("#C9A961")
const PAPER := Color("#F2EAD6")
const INK := Color("#1B1A17")
const INK_SOFT := Color("#4A463C")
const GRAPHITE := Color("#2F3033")
const SOLDER := Color("#1F5B46")
const COPPER := Color("#B8693D")
const BRASS := Color("#B08D4A")
const ORANGE := Color("#E8632B")
const OXBLOOD := Color("#7A2A23")
const TEAL := Color("#4F7F8C")
const AMBER := Color("#FFB347")
const GREEN := Color("#A7D98A")
const FROST := Color("#C7D6D8")
const LAVENDER := Color("#9A90B5")
const MAGENTA := Color("#C2406F")
const GLASS := Color("#191B17")

const TYPE_COLORS := {"exploit": Color("#8E3A2C"), "utility": Color("#47727E"), "process": Color("#2B624C"),
	"peripheral": Color("#A17F3F"), "anomaly": Color("#9B345C"), "junk": Color("#77746B")}
const RARITY_COLORS := {"starter": Color("#A69B82"), "common": Color("#A69B82"), "uncommon": Color("#8FA3AB"),
	"rare": Color("#D9A93F"), "special": Color("#C2406F"), "boss": Color("#E8632B"), "shop": Color("#4F7F8C"), "event": Color("#9A90B5")}

const FONT_DIR := "res://assets/fonts"
const FONT_HINTS := {"regular": "Condensed-Regular", "medium": "Condensed-Medium", "bold": "Condensed-SemiBold",
	"heavy": "Condensed-Bold", "italic": "Condensed-Italic", "mono": "Departure", "display": "DelaGothic"}

static var _fonts := {}
static var _icons := {}
static var _theme: Theme


static func theme() -> Theme:
	if _theme == null:
		_theme = LkgTheme.build()
	return _theme


## Colours that carry text get stronger with the high-contrast setting.
static func tone(color: Color) -> Color:
	if not Settings.val("high_contrast"):
		return color
	return {INK_SOFT: INK, PUTTY: PUTTY_LIGHT, PAPER: Color("#FFFEFA")}.get(color, color)


## Applies a changed text size or contrast to everything that is already on screen.
static func restyle(root: Node) -> void:
	var fresh := LkgTheme.build()
	theme().clear()
	theme().merge_with(fresh)
	for node: Node in root.find_children("*", "Control", true, false):
		if node.has_meta("ui_text"):
			_style_text(node, node.get_meta("ui_text"))
		elif node.has_meta("ui_size"):
			text_size(node, node.get_meta("ui_size"))
		elif node.has_meta("ui_panel"):
			(node as Control).add_theme_stylebox_override("panel", LkgTheme.box(node.get_meta("ui_panel")))
	for view: Node in root.find_children("*", "CardView", true, false):
		(view as CardView).refresh()


## The text size of a button or an input field, kept up to date by restyle().
static func text_size(node: Control, size: int) -> void:
	node.set_meta("ui_size", size)
	node.add_theme_font_size_override("font_size", fs(size))


## `spec` is [size, colour] as asked for, before the settings are applied.
static func _style_text(node: Control, spec: Array) -> void:
	node.set_meta("ui_text", spec)
	if node is Label:
		node.add_theme_font_size_override("font_size", fs(spec[0]))
		node.add_theme_color_override("font_color", tone(spec[1]))
		return
	for key: String in ["normal_font_size", "bold_font_size", "italics_font_size", "mono_font_size"]:
		node.add_theme_font_size_override(key, fs(spec[0]))
	node.add_theme_color_override("default_color", tone(spec[1]))


static func font(weight := "regular") -> Font:
	if _fonts.has(weight):
		return _fonts[weight]
	var found: Font = ThemeDB.fallback_font
	for path in _font_files():
		if FONT_HINTS.get(weight, "display") in path.get_file():
			found = load(path)
			break
	if weight == "display" and found == ThemeDB.fallback_font:
		found = font("mono")
	_fonts[weight] = found
	return found


static func _font_files() -> Array:
	var out := []
	for sub: String in [""] + Array(DirAccess.get_directories_at(FONT_DIR)):
		var dir := FONT_DIR.path_join(sub) if sub != "" else FONT_DIR
		for file in ResourceLoader.list_directory(dir):
			if file.get_extension().to_lower() in ["ttf", "otf", "woff2"]:
				out.append(dir.path_join(file))
	return out


## "ui/cpu", "status/lag", "hardware/spare_fuse". Missing icons fall back to "ui/intent_unknown".
static func icon(name: String) -> Texture2D:
	if _icons.has(name):
		return _icons[name]
	var found: Texture2D = null
	for ext: String in ["svg", "webp", "png"]:
		var path := "res://assets/icons/%s.%s" % [name, ext]
		if ResourceLoader.exists(path):
			found = load(path)
			break
	if found == null and name != "ui/intent_unknown":
		found = icon("ui/intent_unknown")
	_icons[name] = found
	return found


static func icon_rect(name: String, size := 32.0) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = icon(name)
	rect.custom_minimum_size = Vector2(size, size)
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return rect


## Font sizes go through here so the text-size setting reaches everything.
static func fs(size: int) -> int:
	return roundi(size * float(Settings.val("text_scale")))


static func label(text: String, size := 22, color := INK, weight := "regular") -> Label:
	var out := Label.new()
	out.text = text
	out.add_theme_font_override("font", font(weight))
	_style_text(out, [size, color])
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return out


## Word-wrapped BBCode text that grows with its content.
static func rich(text: String, size := 22, color := INK, min_width := 0.0) -> RichTextLabel:
	var out := RichTextLabel.new()
	out.bbcode_enabled = true
	out.fit_content = true
	out.scroll_active = false
	out.text = text
	out.custom_minimum_size.x = min_width
	out.add_theme_font_override("normal_font", font("regular"))
	out.add_theme_font_override("bold_font", font("bold"))
	out.add_theme_font_override("italics_font", font("italic"))
	out.add_theme_font_override("mono_font", font("mono"))
	_style_text(out, [size, color])
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return out


## kind: "normal", "primary" (the one orange button per screen), "quiet", "dark".
static func button(text: String, on_press := Callable(), kind := "normal", icon_name := "") -> Button:
	var out := Button.new()
	out.text = text
	out.theme_type_variation = {"primary": "PrimaryButton", "quiet": "QuietButton", "dark": "DarkButton"}.get(kind, "")
	if icon_name != "":
		out.icon = icon(icon_name)
		out.expand_icon = false
		out.add_theme_constant_override("icon_max_width", 28)
	out.mouse_entered.connect(func() -> void:
		if not out.disabled:
			Audio.play("ui_hover"))
	out.pressed.connect(func() -> void: Audio.play("ui_click"))
	if on_press.is_valid():
		out.pressed.connect(on_press)
	return out


## kind: "window", "raised", "sunken", "paper", "glass", "plain".
static func panel(kind := "raised") -> PanelContainer:
	var out := PanelContainer.new()
	out.add_theme_stylebox_override("panel", LkgTheme.box(kind))
	out.set_meta("ui_panel", kind)
	return out


static func row(gap := 12) -> HBoxContainer:
	var out := HBoxContainer.new()
	out.add_theme_constant_override("separation", gap)
	return out


static func column(gap := 12) -> VBoxContainer:
	var out := VBoxContainer.new()
	out.add_theme_constant_override("separation", gap)
	return out


static func margin(child: Control, x := 16, y := 16) -> MarginContainer:
	var out := MarginContainer.new()
	for side: String in ["left", "right"]:
		out.add_theme_constant_override("margin_" + side, x)
	for side: String in ["top", "bottom"]:
		out.add_theme_constant_override("margin_" + side, y)
	out.add_child(child)
	return out


static func spacer(size := 0.0) -> Control:
	var out := Control.new()
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if size > 0:
		out.custom_minimum_size = Vector2(size, size)
	else:
		out.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		out.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return out


static func clear(node: Node) -> void:
	for child in node.get_children():
		node.remove_child(child)
		child.queue_free()


## Two-step snap used when windows and panels appear.
static func snap_in(control: Control) -> void:
	if Settings.val("reduce_motion"):
		return
	control.pivot_offset = control.size * 0.5
	control.scale = Vector2(0.92, 0.86)
	control.modulate.a = 0.0
	var tween := control.create_tween()
	tween.tween_property(control, "modulate:a", 1.0, 0.05)
	tween.parallel().tween_property(control, "scale", Vector2(1.015, 1.02), 0.08)
	tween.tween_property(control, "scale", Vector2.ONE, 0.05)
