extends MetaCase
## The first thing anybody sees: the machine starts, asks its question and hands over to the desktop. After that, every
## button of every program gets pressed once. The runner turns script errors into failures.

const LEAVES_THE_GAME := ["Open the web page", "Shut down"]
const MOST_BUTTONS := 45  ## Per program. Long lists of the same kind are sampled evenly.


func _boot(is_rich: bool, with_a_run := false) -> BootScreen:
	await _desktop(is_rich)
	if with_a_run:
		Game.new_run("redline", {"seed": 5, "region": "motherboard"})
		await _frames(2)
		Game.quit_to_desktop()
		await _frames(3)
	Game.goto("boot")
	await _frames(2)
	return Game.main.current as BootScreen


func _is_on_desktop() -> bool:
	return Game.screen_name == "desktop"


# --- Starting up ------------------------------------------------------------------------------------

func test_the_first_start_asks_and_does_not_take_no_for_an_answer() -> void:
	for answer: String in ["Y", "N"]:
		var boot := await _boot(false)
		ok(await _until(func() -> bool: return boot._is_asking), "the log ends in the question")
		ok("[Y/N]" in str(boot._shown), "which can be read")
		_has_no_leftovers("\n".join(boot._shown.map(func(line: Array) -> String: return line[0])), "the log")
		await _frames(2)
		eq(_tree().root.gui_get_focus_owner(), boot._yes, "Enter is enough")
		await _press(boot, answer)
		ok(await _until(_is_on_desktop), "%s leads to the desktop" % answer)


func test_a_key_skips_the_log_and_is_no_answer() -> void:
	var boot := await _boot(false)
	await _type(KEY_Y)
	ok(boot._is_asking, "the rest is there at once")
	eq(Game.screen_name, "boot", "but nothing has been answered")
	await _type(KEY_Y)
	ok(await _until(_is_on_desktop), "now it has")


func test_whoever_knows_the_desk_is_not_asked() -> void:
	var boot := await _boot(true)
	ok("Last failure" in str(boot._lines), "the log remembers the last run")
	ok(await _until(_is_on_desktop), "and leads straight to the desktop")


func test_a_session_on_file_can_be_restored_from_the_start() -> void:
	var boot := await _boot(true, true)
	await _type(KEY_SPACE)
	ok("REDLINE, act 1" in str(boot._shown), "it says what there is to restore")
	await _type(KEY_N)
	ok(await _until(_is_on_desktop), "no")
	ok(SaveManager.has_run(), "keeps it on file")
	Game.goto("boot")
	await _frames(2)
	await _type(KEY_SPACE)
	await _type(KEY_Y)
	ok(await _until(func() -> bool: return Game.screen_name == "map"), "yes goes on with it")
	Game.quit_to_desktop()


# --- Pressing everything ----------------------------------------------------------------------------

func test_every_icon_opens_its_program() -> void:
	for id: String in DesktopScreen.ICONS:
		var desk := await _desktop(true)
		(desk._icons[id] as Button).grab_focus()
		await _type(KEY_ENTER)
		ok(_has_opened(id), "%s opens" % id)


func test_the_start_menu_opens_everything_too() -> void:
	for id: String in Apps.LIST:
		var desk := await _desktop(true)
		desk._bar.toggle_menu()
		await _frames(3)
		ok(desk._bar.is_menu_open(), "the menu opens")
		if id == "continue":  # Only with a session on file.
			ok(not Apps.title_of(id) in _words(desk._bar._menu), "there is nothing to restore")
			continue
		await _press(desk._bar._menu, Apps.title_of(id))
		ok(Game.screen_name != "desktop" or not desk._bar.is_menu_open(), "and closes")
		ok(_has_opened(id), "%s opens from the menu" % id)


## A window, a question or another screen.
func _has_opened(id: String) -> bool:
	return Game.screen_name != "desktop" or (Game.main.current as DesktopScreen).windows.has(id) or not _modals().is_empty()


func test_every_button_can_be_pressed() -> void:
	for is_rich: bool in [false, true]:
		for id: String in PROGRAMS:
			var desk := await _desktop(is_rich)
			await _press_all(func() -> Node: return _window(id), "%s with %s profile" % [id, "a rich" if is_rich else "an empty"])
		await _desktop(is_rich)
		await _press_all(func() -> Node: return Game.main.current, "the desktop")


## Opens it again if one of its own buttons has closed or hidden it.
func _window(id: String) -> OsWindow:
	var windows := (Game.main.current as DesktopScreen).windows
	if not windows.has(id):
		Apps.launch(id)
	elif not windows.window_of(id).is_visible_in_tree():
		windows.toggle(id)
	return windows.window_of(id)


## Buttons come and go while others are pressed, so they are counted anew every time.
func _press_all(find_root: Callable, what: String) -> void:
	await _frames(3)
	var total := _buttons(find_root.call()).size()
	var step := maxi(1, ceili(total / float(MOST_BUTTONS)))
	var pressed := 0
	for i in range(0, total, step):
		var buttons := _buttons(find_root.call())
		await _frames(1)
		if buttons.is_empty() or not is_instance_valid(buttons[i % buttons.size()]):
			continue
		var button: Button = buttons[i % buttons.size()]  # A filter may have shortened the list.
		if button.disabled or LEAVES_THE_GAME.any(func(words: String) -> bool: return words in _said_by(button)):
			continue
		if button.toggle_mode:
			button.button_pressed = not button.button_pressed
		button.pressed.emit()
		pressed += 1
		await _frames(2)
		await _close_what_opened(what)
	ok(pressed > 0 and pressed * step > total * 0.6, "%d buttons of %d pressed in %s" % [pressed, total, what])
	ok(Game.screen_name == "desktop" and _modals().is_empty(), "%s leaves the desktop in order" % what)


func _buttons(root: Node) -> Array:
	return root.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.is_visible_in_tree() and not b.is_queued_for_deletion())


func _said_by(button: Button) -> String:
	return button.text + _words(button)


func _close_what_opened(what: String) -> void:
	if Game.screen_name != "desktop":  # Something was started.
		Game.quit_to_desktop()
		SaveManager.delete_run()
		Game.goto("desktop")
		await _frames(3)
	for i in 4:
		if _modals().is_empty():
			return
		_has_no_leftovers(_words(_modals().back()), "a window of " + what)
		await _escape()


# --- Small things on the desk -----------------------------------------------------------------------

func test_the_screen_saver_leaves_at_any_key_and_answers() -> void:
	var desk := await _desktop(true)
	desk.saver.start()
	var at: Vector2 = desk.saver._dialog.position
	await _until(func() -> bool: return desk.saver._whisper.text != "")
	ok(desk.saver._whisper.text != "", "it whispers after a while")
	ok(desk.saver._dialog.position != at, "and floats about")
	await _type(KEY_Y)
	ok(not desk.saver.visible, "Y is an answer")
	ok("Only checking" in _words(Game.main.overlay), "which is accepted")


func test_minimised_windows_come_back_from_the_taskbar() -> void:
	var desk := await _desktop(true)
	Apps.launch("mail")
	await _frames(3)
	desk.windows.minimise("mail")
	await _frames(2)
	ok(desk.windows.has("mail") and not desk.windows.window_of("mail").is_visible_in_tree(), "it is out of the way")
	await _press(desk._bar, Apps.title_of("mail"))
	ok(desk.windows.window_of("mail").is_visible_in_tree(), "and back")
