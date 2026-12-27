class_name LkgTheme
extends RefCounted
## Builds the LKG/OS 4.11 theme.

const R := BevelBox.Look.RAISED
const S := BevelBox.Look.SUNKEN
const F := BevelBox.Look.FLAT


static func box(kind: String) -> StyleBox:
	var putty := UI.tone(UI.PUTTY)
	var out: BevelBox
	match kind:
		"window": out = BevelBox.make(R, putty, 4.0, Vector2(18, 16), 10.0)
		"raised": out = BevelBox.make(R, putty, 3.0, Vector2(14, 10))
		"sunken": out = BevelBox.make(S, putty.darkened(0.08), 3.0, Vector2(14, 12))
		"paper": out = BevelBox.make(S, UI.tone(UI.PAPER), 2.0, Vector2(18, 14))
		"glass": out = BevelBox.make(S, UI.GLASS, 4.0, Vector2(16, 12))
		"tip": out = BevelBox.make(F, UI.tone(UI.PAPER), 0.0, Vector2(14, 10), 6.0)
		_: return StyleBoxEmpty.new()
	if Settings.val("high_contrast"):
		out.outline = 3.0
	return out


static func build() -> Theme:
	var theme := Theme.new()
	theme.default_font = UI.font("regular")
	theme.default_font_size = UI.fs(22)
	_buttons(theme, "Button", UI.tone(UI.PUTTY), UI.INK)
	for entry: Array in [["PrimaryButton", UI.ORANGE, UI.INK], ["QuietButton", UI.PUTTY.darkened(0.05), UI.tone(UI.INK_SOFT)], ["DarkButton", UI.GRAPHITE, UI.PUTTY_LIGHT]]:
		theme.set_type_variation(entry[0], "Button")
		_buttons(theme, entry[0], entry[1], entry[2])
	theme.set_stylebox("panel", "PanelContainer", box("raised"))
	theme.set_stylebox("panel", "Panel", box("raised"))
	theme.set_color("font_color", "Label", UI.INK)
	theme.set_color("default_color", "RichTextLabel", UI.INK)
	_inputs(theme)
	_scrollbars(theme)
	_tabs(theme)
	return theme


static func _buttons(theme: Theme, type: String, fill: Color, ink: Color) -> void:
	var pad := Vector2(20, 10)
	theme.set_stylebox("normal", type, BevelBox.make(R, fill, 3.0, pad))
	theme.set_stylebox("hover", type, BevelBox.make(R, fill.lightened(0.13), 4.0, pad))
	var down := BevelBox.make(S, fill.darkened(0.08), 3.0, pad)
	down.content_margin_top += 2
	down.content_margin_bottom -= 2
	theme.set_stylebox("pressed", type, down)
	theme.set_stylebox("hover_pressed", type, down)
	var off := BevelBox.make(R, fill.lerp(UI.PUTTY_DARK, 0.6), 1.0, pad)
	theme.set_stylebox("disabled", type, off)
	theme.set_stylebox("focus", type, BevelBox.make(BevelBox.Look.FOCUS, fill))
	for state: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		theme.set_color(state, type, ink)
	theme.set_color("font_disabled_color", type, UI.INK_SOFT)
	theme.set_font("font", type, UI.font("bold"))
	theme.set_font_size("font_size", type, UI.fs(24))
	theme.set_constant("h_separation", type, 10)


static func _inputs(theme: Theme) -> void:
	theme.set_stylebox("normal", "LineEdit", box("paper"))
	theme.set_stylebox("focus", "LineEdit", BevelBox.make(BevelBox.Look.FOCUS, UI.PAPER))
	theme.set_color("font_color", "LineEdit", UI.INK)
	theme.set_color("font_placeholder_color", "LineEdit", UI.INK_SOFT)
	theme.set_color("caret_color", "LineEdit", UI.ORANGE)
	theme.set_font("font", "LineEdit", UI.font("mono"))
	for type: String in ["OptionButton", "CheckBox", "CheckButton"]:
		_buttons(theme, type, UI.PUTTY, UI.INK)
	var track := BevelBox.make(S, UI.PUTTY.darkened(0.25), 2.0, Vector2(4, 5))
	theme.set_stylebox("slider", "HSlider", track)
	theme.set_stylebox("grabber_area", "HSlider", BevelBox.make(F, UI.ORANGE, 0.0, Vector2(4, 5)))
	theme.set_stylebox("grabber_area_highlight", "HSlider", BevelBox.make(F, UI.ORANGE.lightened(0.15), 0.0, Vector2(4, 5)))
	theme.set_stylebox("background", "ProgressBar", BevelBox.make(S, UI.GLASS, 3.0, Vector2(4, 4)))
	theme.set_stylebox("fill", "ProgressBar", BevelBox.make(F, UI.AMBER, 0.0, Vector2(4, 4)))
	theme.set_stylebox("panel", "PopupMenu", box("window"))
	theme.set_stylebox("hover", "PopupMenu", BevelBox.make(F, UI.ORANGE, 0.0, Vector2(8, 4)))
	theme.set_color("font_color", "PopupMenu", UI.INK)
	theme.set_color("font_hover_color", "PopupMenu", UI.INK)


static func _scrollbars(theme: Theme) -> void:
	for type: String in ["VScrollBar", "HScrollBar"]:
		theme.set_stylebox("scroll", type, BevelBox.make(S, UI.PUTTY.darkened(0.12), 2.0, Vector2(11, 11)))
		theme.set_stylebox("grabber", type, BevelBox.make(R, UI.PUTTY, 3.0, Vector2(8, 8)))
		theme.set_stylebox("grabber_highlight", type, BevelBox.make(R, UI.PUTTY_LIGHT, 3.0, Vector2(8, 8)))
		theme.set_stylebox("grabber_pressed", type, BevelBox.make(R, UI.ORANGE, 3.0, Vector2(8, 8)))


static func _tabs(theme: Theme) -> void:
	theme.set_stylebox("tab_selected", "TabContainer", BevelBox.make(R, UI.PUTTY_LIGHT, 3.0, Vector2(20, 10)))
	theme.set_stylebox("tab_unselected", "TabContainer", BevelBox.make(R, UI.PUTTY.darkened(0.14), 2.0, Vector2(20, 8)))
	theme.set_stylebox("tab_hovered", "TabContainer", BevelBox.make(R, UI.PUTTY, 3.0, Vector2(20, 8)))
	theme.set_stylebox("panel", "TabContainer", box("raised"))
	theme.set_color("font_selected_color", "TabContainer", UI.INK)
	theme.set_color("font_unselected_color", "TabContainer", UI.INK_SOFT)
	theme.set_font("font", "TabContainer", UI.font("bold"))
	theme.set_font_size("font_size", "TabContainer", UI.fs(23))
