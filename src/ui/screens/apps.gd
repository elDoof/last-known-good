class_name Apps
extends RefCounted
## The programs of LKG/OS, and how their windows open: loose on the desktop, modal anywhere else.

const EDGE := Vector2(48, 96)
## id: [title, icon, line for the tooltip]
const LIST := {
	"run": ["Find the fault", "ui/app_run", "Start a new run."],
	"continue": ["Restore session", "ui/app_continue", "Go on where you left off."],
	"daily": ["Daily Job", "ui/app_daily", "One seeded run a day. The same for everybody."],
	"collection": ["Card index", "ui/app_collection", "Every card, part, disk and machine you have met."],
	"files": ["Recovered files", "ui/app_files", "Other people's post."],
	"mail": ["Mail", "ui/app_mail", "Messages for the night desk."],
	"stats": ["Performance", "ui/app_stats", "Statistics and past runs."],
	"certificates": ["Certificates", "ui/app_certificates", "Achievements. Suitable for framing."],
	"settings": ["Control panel", "ui/app_settings", "Video, audio, gameplay, accessibility, controls."],
	"help": ["Manual", "ui/app_help", "How to play, in eight short pages."],
	"credits": ["About", "ui/app_credits", "Who made what."],
	"recycle": ["Recycle bin", "ui/app_recycle_full", "Nothing important."],
	"readme": ["README.TXT", "ui/app_files", "Please read."],
	"shutdown": ["Shut down", "ui/app_shutdown", "Close the game."],
}


static func title_of(id: String) -> String:
	return LIST[id][0]


static func icon_of(id: String) -> String:
	return LIST[id][1]


## Runs a program by id.
static func launch(id: String) -> void:
	match id:
		"run": Game.goto("select")
		"continue": Apps.continue_run()
		"daily": DailyWindow.open()
		"collection": CollectionWindow.open()
		"files": FilesWindow.open()
		"mail": MailWindow.open()
		"stats": StatsWindow.open()
		"certificates": CertificatesWindow.open()
		"settings": SettingsWindow.open()
		"help": HelpWindow.open()
		"credits": CreditsWindow.open()
		"recycle": RecycleWindow.open()
		"readme": TextWindow.open("README.TXT", DeskText.readme(), "readme")
		"shutdown": Apps.ask_shutdown()


static func continue_run() -> void:
	if not Game.continue_run():
		Game.main.toast("That session is gone", "The save was made by another version. A new run starts clean.")
		if Game.main.current is DesktopScreen:
			Game.goto("desktop")


static func ask_shutdown() -> void:
	OsWindow.ask("SHUT DOWN", "It is safe to turn off the game. Your run and your progress are saved.\n[color=#4A463C]The rest of the building stays on.[/color]",
		[["Stay", Callable()], ["Shut down", Game.quit, "primary"]], "ui/app_shutdown")


## A width or height that has to grow with the text in it.
static func roomy(amount: float) -> float:
	return amount * maxf(1.0, float(Settings.val("text_scale")))


## A label of several lines. It needs a width of its own, or the first layout wraps every letter and the window grows.
static func wrapped(text: String, size: int, color: Color, weight: String, wide: float) -> Label:
	var out := UI.label(text, size, color, weight)
	out.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	out.custom_minimum_size.x = wide
	out.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	return out


## A window no larger than the screen allows.
static func window(title: String, wanted: Vector2, icon := "") -> OsWindow:
	var view := Game.main.get_viewport().get_visible_rect().size
	return OsWindow.make(title, wanted.min(view - EDGE), icon)


## Only one session fits. Asks about the one on file, closes it properly and goes on with `then`.
static func ask_to_replace(saved: RunState, then: Callable) -> void:
	var place := RunRecord.region_name(saved.region).replace("The ", "the ")
	var text := "%s is still running in %s. Only one session fits. Starting this one ends that one; its score still counts." % [RunRecord.machine_name(saved.character), place]
	var ways := ["Go back to it", "End it and start"]
	if Game.is_at_ending(saved):
		text = "%s has won, and the ending is still waiting to be read. Starting this one files that run as won, without it." % RunRecord.machine_name(saved.character)
		ways = ["Read the ending", "File it and start"]
	var go := func() -> void:
		Game.close_saved(saved)
		then.call()
	OsWindow.ask("ONE SESSION AT A TIME", text, [[ways[0], continue_run], [ways[1], go, "primary"]], "ui/app_continue")


## Shows a finished window. `id` keeps one window per program on the desktop.
static func present(win: OsWindow, id: String) -> OsWindow:
	var desk := Game.main.current as DesktopScreen
	if desk != null and desk.windows != null and not has_modal():
		return desk.windows.add(win, id)
	return win.open_modal()


static func has_modal() -> bool:
	return OsWindow.any_open()


## The usual scrolling column that fills the rest of a window. Returns the column to fill.
## `is_reading` is for text without buttons, so that keys and controllers can scroll it.
static func scroll_column(into: Control, gap := 10, is_reading := false) -> VBoxContainer:
	var scroll := KeyScroll.new()
	scroll.is_reading = is_reading
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	into.add_child(scroll)
	var column := UI.column(gap)
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var pad := UI.margin(column, 6, 6)
	pad.add_theme_constant_override("margin_right", 18)
	pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pad.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_child(pad)
	return column


## Fills a list again without losing the keyboard: the row in the same place takes the focus back.
static func refill(list: Control, fill: Callable) -> void:
	var at := -1
	for i in list.get_child_count():
		if (list.get_child(i) as Control).has_focus():
			at = i
	UI.clear(list)
	fill.call()
	if at >= 0 and list.get_child_count() > 0:
		(list.get_child(mini(at, list.get_child_count() - 1)) as Control).grab_focus()


## Gives a button its own look in every state. A state that is left out keeps the padding of the theme, and the button jumps.
static func skin(button: Button, idle: StyleBox, hover: StyleBox) -> void:
	for state: String in ["normal", "pressed", "disabled"]:
		button.add_theme_stylebox_override(state, idle)
	for state: String in ["hover", "hover_pressed"]:
		button.add_theme_stylebox_override(state, hover)


## The small square keys in a title bar.
static func box_button(icon: String, action: Callable) -> Button:
	var button := UI.button("", action, "normal", icon)
	button.custom_minimum_size = Vector2(38, 34)
	button.add_theme_constant_override("icon_max_width", 16)
	skin(button, BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY, 2.0, Vector2(8, 4)), BevelBox.make(BevelBox.Look.RAISED, UI.PUTTY_LIGHT, 2.0, Vector2(8, 4)))
	button.focus_mode = Control.FOCUS_NONE
	return button


## A list entry: a flat paper row that can hold any content and still be focused and pressed.
static func list_button(content: Control, on_press: Callable, is_on := false) -> Button:
	var button := Button.new()
	button.toggle_mode = false
	var idle := BevelBox.make(BevelBox.Look.FLAT, UI.AMBER.lerp(UI.PAPER, 0.35) if is_on else UI.tone(UI.PAPER), 0.0, Vector2(12, 8))
	idle.outline = 2.0 if is_on else 1.0
	idle.edge = UI.INK if is_on else UI.PUTTY_DARK
	var hover := BevelBox.make(BevelBox.Look.FLAT, UI.AMBER.lerp(UI.PAPER, 0.6), 0.0, Vector2(12, 8))
	skin(button, idle, hover)
	content.set_anchors_preset(Control.PRESET_FULL_RECT)
	content.offset_left = 12
	content.offset_right = -12
	content.offset_top = 6
	content.offset_bottom = -6
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(content)
	var fit := func() -> void: button.custom_minimum_size.y = content.get_combined_minimum_size().y + 14
	content.minimum_size_changed.connect(fit)
	fit.call()
	button.mouse_entered.connect(func() -> void: Audio.play("ui_hover"))
	button.pressed.connect(func() -> void: Audio.play("ui_click"))
	button.pressed.connect(on_press)
	return button


## Dark plate with phosphor text: the head of a window that shows a figure.
static func figure(value: String, caption: String, min_width := 190.0) -> PanelContainer:
	var plate := UI.panel("glass")
	plate.custom_minimum_size.x = min_width
	var column := UI.column(0)
	column.add_child(UI.label(value, 33, UI.AMBER, "mono"))
	column.add_child(UI.label(caption, 19, UI.PUTTY_DARK.lightened(0.25)))
	plate.add_child(column)
	return plate
