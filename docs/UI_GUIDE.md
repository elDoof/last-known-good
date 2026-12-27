# UI Guide

How screens are built in LAST KNOWN GOOD. Read ART_BIBLE.md sections 1, 2 and 6 for the look. The interface is a
fictional operating system, LKG/OS 4.11: moulded putty plastic, ink outlines, paper labels, phosphor glass.

## Rules
- Build in code with the kit below. No `.tscn` per screen, no new colours, no new fonts, no gradients, no rounded web cards.
- One screen is one file `src/ui/screens/<name>_screen.gd`, `class_name <Name>Screen`, `extends Screen`. Files under
  400 lines, functions under 50. Split helpers into their own file.
- Exactly one orange (`"primary"`) button per screen: the thing most people want next.
- Text is short, dry and concrete. Buttons say what happens. No exclamation marks. Never claim a real brand.
- Everything must work with mouse, keyboard and controller: every action is a focusable control, `first_focus()` returns
  the sensible start, Escape/B goes back. Tooltips must also appear on focus (`Tips.attach` does both).
- Base size is 1920x1080 with `expand`: use anchors and containers, never absolute positions that assume 1920 wide.
  Check 1280x720, 1280x800, 2560x1080 and 3840x2160.
- The run bar covers the top 64 px on run screens (`shows_run_bar()` true). Keep content below y = 80.
- Text sizes: body 22-24, small 19 minimum, headings 34-46, titles 60+ in `UI.font("display")`. Always through `UI.label`,
  `UI.rich` or `UI.fs()` so the text-size setting works. Use `"mono"` (Departure Mono) in multiples of 11 for system text.
- Motion: snap and settle, 0.05-0.35 s, `Settings.time()` for durations, nothing that loops for attention. Skip decorative
  motion when `Settings.val("reduce_motion")`; skip flashes when `Settings.val("reduce_flashing")`.
- Sounds: names are the keys of `assets/audio/audio.json` -> `sfx`; `Audio.play("map_travel")`, `Audio.music("shop")`.
- Rules live in `src/sim/`. A screen never edits `run` directly if `RunFlow`, `RunOps`, `Rewards` or `RunState` has a
  method for it.

## Flow
`Game.goto(name, data)` shows a screen. During a run `Game.run.screen` is a dictionary with `type`, and it is saved, so a
screen must be able to rebuild itself from `run.screen` alone after a reload.
- `Game.enter_node(id)`: travel on the map, save, show the node's screen.
- `Game.commit()`: save the run and show `run.screen.type`. `Game.save()`: save without changing screen.
- `Game.leave_node()`: leave the current node (map, route choice after a boss), save, show.
- `Game.new_run(character, {level, region, seed, daily, ...})`, `continue_run()`, `finish_run(won, ending)`, `quit_to_desktop()`, `quit()`.
Screens: see `Game.SCREENS`. `src/sim/run_bot.gd` plays every screen headlessly. It is the reference for what each one
must do and in what order, so read it first.

`run.screen` shapes: `map {}` · `fight {tier, enemies, seed}` · `reward {loot, resume?}` with loot `{scrap, cards:[{id,up,cor}], disk,
hardware:[ids], fragment, tier}` · `event {id, page}` · `shop {stock:{cards:[{id,up,cor,price}], hardware:[{id,price}], disks:[{id,price}]}}`
· `rest {used}` · `cache {hardware}` · `route {options:[region ids]}` · `ending {id}`. Extra keys may be added (for example
`sold: true` on a stock item), as long as the bot keeps working.

`RunOps.new(run)` runs event and hardware effects. After `begin(ops)` / `gain_hardware(id)` / `gain_card(...)` / `fire(trigger)`
check `is_done()`; if not, `pending.kind` says what to ask: `choose_card` (use `DeckView.open` with `pick`), `card_reward`, `fight`.

## Kit (`src/ui/kit/`)
- `UI`: colours (`UI.PUTTY`, `INK`, `ORANGE`...), `label(text, size, color, weight)`, `rich(bbcode, size, color, min_width)`,
  `button(text, callback, kind, icon)` kinds `normal primary quiet dark`, `panel(kind)` kinds `window raised sunken paper glass tip`,
  `row(gap)`, `column(gap)`, `margin(child, x, y)`, `spacer()`, `icon_rect("ui/scrap", 32)`, `icon(name)`, `snap_in(control)`, `clear(node)`.
- `OsWindow.make(title, size, icon, closable)` then add to `.body`; `.open_modal()`; `OsWindow.ask(title, text, options, icon)`.
  Every key handler of a screen starts with `if OsWindow.covers(self): return`, or keys reach the screen behind a window.
- `Apps.refill(container, fill)` rebuilds a list and puts the focus back. Use it whenever something focusable is replaced:
  keys and controllers cannot recover from a lost focus.
- `Controls.direction(event)`: which way a key, the D-pad or a stick points, once per push. Never ask for `ui_left` and the
  others yourself: a stick sends dozens of events for one push.
- `FocusRing.attach(control)`: lets keys and the controller select something that is only there to be read.
- `Controls.last_was_mouse`: a focus that comes back after a click must not open tooltips. `Tips` and `CardView` see to that.
- In a fight `BattleFocus` decides where directions lead. Anything new that can be selected goes into one of its rows.
  The top bar (`RunBar.stops()`) looks after itself.
- `Screen.notes_across()`: where toasts appear, for screens that need the top right corner.
- `DeckView.open(title, cards, {pick, min, on_done, cancel, note})`: browse or choose cards.
- `CardView.make(inst, scale)`, `CardView.make_def(id, upgraded, corrupted, scale)`: interactive card; signals `pressed`,
  `hovered`; `set_rim(color)`, `set_dim(0-1)`, `kick(vec)`, `play_dissolve()`. Card size is 320x448 times scale.
- `Tips.attach(control, entries_or_callable)`, `Tips.simple(title, body, icon)`, `Glossary.entry("Heat")`.
- `BevelBox.make(look, fill, bevel, padding, shadow)`: the only stylebox.
- `Game.main.toast(title, body, icon)`, `Game.main.glitch(strength, seconds)`.
- `ModelRig.create("characters"|"enemies", id, face_right)`: animated 3D model for use in a SubViewport or `Game.main.world`.
  A missing model shows a plain monitor.
- `src/shaders/crt.gdshader`: for things that are screens in the fiction.
- `CardText.describe_hardware(def)`, `describe_disk(def)`, `describe(inst)`, `run_ops_text(ops)`.
- `Profile`: `stat(key)`, `see(kind, id)`, `has_seen(kind, id)`, `rank(char)`, `is_unlocked(char)`, `unlock_track(char)`,
  `locked_ids()`, `max_level(char)`, `history`, `achievements`, `daily`, `mail_read`.
- `Content`: `cards`, `enemies`, `hardware_defs`, `disks`, `events`, `lore`, `characters`, `regions`, `achievements`, `levels`,
  `daily_mods`, `story`, `tips`; lookups `card(id)`, `region(id)`...

## Looking at your work
`tools/shot.sh screen .tools/shots/<you>/x name=shop region=junkyard char=redline seed=3` opens the real game, goes to that
screen and saves a PNG. `RES=1280x720 tools/shot.sh ...` changes the size. Extend `tests/shot.gd` with small options if you
need a state it cannot reach. Look at every screenshot and fix what is ugly, cramped, clipped or misaligned, more than once.
Run `tools/test.sh` before you finish. Screenshot runs use a scratch profile, never the player's saves.

## Choosing and counting
- `FocusRows.lead_on(choice, button)`: after a choice, keys and controllers move on to the button that confirms it.
- `PartIcon`: a part in the top bar, with a badge when it acts every Nth time. The colours swap when the next one counts.
