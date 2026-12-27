class_name UpdateWindow
extends RefCounted
## Offers a new version on the desktop, shows the download and says how it went.

const MEGABYTE := 1000000.0
const BAR := Vector2(560, 34)


## Called whenever the desktop opens. Asks once per start, and never on top of another window.
static func greet() -> void:
	if Updater.last_result == "ok":
		Game.main.toast("Updated", "You now have version %s." % Updater.version(), "ui/info")
	elif Updater.last_result == "failed":
		Game.main.toast("The update did not work", "The version you had is still here.", "ui/info")
	Updater.last_result = ""
	if Updater.release.is_empty() or Updater.was_offered or Game.screen_name != "desktop" or OsWindow.any_open():
		return
	offer()


static func offer() -> OsWindow:
	Updater.was_offered = true
	var text := "Version %s is out. You have %s.\nThe download is %d MB. Your saves stay as they are, and the game starts again by itself." % [
		Updater.release.version, Updater.version(), ceili(Updater.release.size / MEGABYTE)]
	return OsWindow.ask("UPDATE", text, [["Later", Callable()], ["Update now", _start, "primary"]])


## For the button in the About window, which always gets an answer.
static func check_now() -> void:
	if not Updater.is_possible():
		Game.main.toast("No updates here", "Only a finished build can update itself.")
		return
	await Updater.check()
	if not Updater.release.is_empty():
		offer()
	elif Updater.problem != "":
		Game.main.toast("No answer", Updater.problem)
	else:
		Game.main.toast("Up to date", "%s is the newest version." % Updater.version())


static func _start() -> void:
	var win := OsWindow.make("UPDATE", Vector2(620, 0), "", false)
	var words := UI.label("", 24, UI.INK, "bold")
	win.body.add_child(words)
	var bar := ProgressBar.new()
	bar.custom_minimum_size = BAR
	bar.max_value = 1.0
	bar.step = 0.0
	bar.show_percentage = false
	bar.add_theme_stylebox_override("background", BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 4.0))
	bar.add_theme_stylebox_override("fill", BevelBox.make(BevelBox.Look.FLAT, UI.AMBER))
	win.body.add_child(bar)
	var buttons := UI.row(12)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	var stop := UI.button("Cancel", Updater.cancel)
	buttons.add_child(stop)
	win.body.add_child(buttons)
	win.open_modal(false)
	var clock := Timer.new()
	clock.wait_time = 0.1
	clock.autostart = true
	win.add_child(clock)
	var show := func() -> void:
		var share := Updater.progress()
		bar.value = share
		stop.disabled = share >= 1.0
		words.text = "Checking the download" if share >= 1.0 else "Downloading, %d%%" % int(share * 100.0)
	clock.timeout.connect(show)
	var is_ready: bool = await Updater.fetch()
	if is_instance_valid(win):
		win.close_window()
	if Updater.was_cancelled:
		return
	if not is_ready or not Updater.install():
		_apologise()


static func _apologise() -> void:
	OsWindow.ask("UPDATE", "%s\nThe version you have still works. You can also get the new one from the web page." % Updater.problem,
		[["Close", Callable()], ["Open the web page", OS.shell_open.bind(UpdateFeed.PAGE), "primary"]])
