class_name ShopScreen
extends StopScreen
## The Vendor's stall: cards, parts, disks and a shredder. What is sold is marked in run.screen.stock before
## anything changes hands (see ShopDeals), so a reload finds the same shelf and nothing can be bought twice.

const DESIGN := ShopStall.DESIGN
const SHELF := Vector2(632, 1880)       ## Where the boards start and end, in design pixels.
const BOARDS := [423.0, 843.0]          ## What the goods stand on.
const TOP_ROW := 5
const MOST_GAP := 60.0
const TRAY := Rect2(632, 899, 418, 175)
const DISK_BASE := 1023.0
const SHREDDER_AT := Vector2(1066, 904)
const COUNTER_RIGHT := Rect2(1448, 904, 452, 164)

var stall: ShopStall
var voice: VendorVoice
var items: Array[ShopItem] = []
var shredder: Shredder
var _rows: Array[Array] = [[], [], []]
var _frame: Control
var _display: CustomerDisplay
var _exit: Button


func _open() -> void:
	ShopDeals.open(run)
	Audio.music("shop")
	stall = ShopStall.create(run.region)
	set_stage(stall)
	voice = VendorVoice.make(run, stall)
	add_child(voice)
	_build()
	resized.connect(_fit)
	_fit()
	refresh()
	for item in items:
		Profile.see(item.shelf, str(item.data.id))
	voice.greet()
	arrive("shop")


# --- Building -----------------------------------------------------------------------------------------

func _build() -> void:
	_frame = Control.new()
	_frame.size = DESIGN
	_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_frame)
	var tray := Panel.new()
	tray.add_theme_stylebox_override("panel", BevelBox.make(BevelBox.Look.SUNKEN, UI.GRAPHITE.darkened(0.25), 4.0))
	tray.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tray.position = TRAY.position
	tray.size = TRAY.size
	_frame.add_child(tray)
	_stock()
	shredder = Shredder.make(run)
	shredder.position = SHREDDER_AT
	shredder.pressed.connect(func(_s: Control) -> void: ask_shred())
	shredder.hovered.connect(func(_s: Control) -> void: _eye(shredder, "eye_shred", Rewards.removal_price(run)))
	shredder.unhovered.connect(func(_s: Control) -> void: _look_away(shredder))
	_frame.add_child(shredder)
	var side := UI.column(12)
	side.position = COUNTER_RIGHT.position
	side.size = COUNTER_RIGHT.size
	side.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_display = CustomerDisplay.make(COUNTER_RIGHT.size.x)
	side.add_child(_display)
	_exit = UI.button("Leave the stall", go_on, "primary")
	_exit.custom_minimum_size = Vector2(300, 62)
	_exit.size_flags_horizontal = Control.SIZE_SHRINK_END
	_exit.size_flags_vertical = Control.SIZE_EXPAND | Control.SIZE_SHRINK_END
	side.add_child(_exit)
	_frame.add_child(side)


func _stock() -> void:
	var stock: Dictionary = run.screen.stock
	var card_width := CardFace.SIZE.x * ShopItem.CARD_SCALE
	var odd: int = maxi(0, stock.cards.size() - TOP_ROW)
	var wide: bool = odd * card_width + stock.hardware.size() * (PartBox.WIDE.x + PartBox.DEPTH) + 24.0 * (odd + stock.hardware.size() - 1) <= SHELF.y - SHELF.x
	var box_width := (PartBox.WIDE.x if wide else PartBox.NARROW.x) + PartBox.DEPTH
	var widths := [[], [], []]
	for i: int in stock.cards.size():
		var row := 0 if i < TOP_ROW else 1
		widths[row].append(card_width)
		_put("cards", i, row)
	for i: int in stock.hardware.size():
		widths[1].append(box_width)
		_put("hardware", i, 1, wide)
	for i: int in stock.disks.size():
		widths[2].append(DiskSleeve.SIZE.x)
		_put("disks", i, 2)
	_spread(_rows[0], widths[0], SHELF, BOARDS[0])
	_spread(_rows[1], widths[1], SHELF, BOARDS[1])
	_spread(_rows[2], widths[2], Vector2(TRAY.position.x + 12, TRAY.end.x - 12), DISK_BASE)


func _put(shelf: String, index: int, row: int, wide := true) -> void:
	var item := ShopItem.make(run, shelf, index, wide)
	item.wanted.connect(buy)
	item.eyed.connect(func(it: ShopItem, on: bool) -> void:
		if on:
			_eye(it, _topic(it), int(it.data.price))
		else:
			_look_away(it))
	_frame.add_child(item)
	items.append(item)
	_rows[row].append(item)


## Stands a row of things on a board with even gaps.
static func _spread(row: Array, widths: Array, between: Vector2, y: float) -> void:
	var total: float = widths.reduce(func(sum: float, w: float) -> float: return sum + w, 0.0)
	var gap := minf(MOST_GAP, (between.y - between.x - total) / maxf(1.0, row.size() - 1))
	var x := (between.x + between.y - total - gap * (row.size() - 1)) * 0.5
	for i in row.size():
		(row[i] as Control).position = Vector2(x + widths[i] * 0.5, y)
		x += widths[i] + gap


## Keeps the interface and the shelves of the stall on top of each other at every window size.
func _fit() -> void:
	var k := minf(size.x / DESIGN.x, size.y / DESIGN.y)
	_frame.scale = Vector2(k, k)
	_frame.position = (size - DESIGN * k) * 0.5
	stall.fit(size)


# --- Looking ------------------------------------------------------------------------------------------

func _topic(item: ShopItem) -> String:
	if run.scrap < int(item.data.price):
		return "eye_poor"
	match item.shelf:
		"hardware": return "eye_hardware"
		"disks": return "eye_disk"
	if item.data.get("sale", false):
		return "eye_sale"
	if item.data.cor:
		return "eye_corrupt"
	return "eye_anomaly" if Content.card(item.data.id).type == "anomaly" else ""


func _eye(thing: Control, topic: String, price: int) -> void:
	voice.attend(thing, topic)
	_display.show_sum(run.scrap, -1 if thing == shredder and shredder.is_closed() else price, _price_note())
	if thing == shredder:
		Game.main.tips.open(shredder, shredder.tip_entries(), ShelfGoods.above(shredder))


func _look_away(thing: Control) -> void:
	voice.attend(null)
	_display.show_sum(run.scrap, -1, _price_note())
	if thing == shredder:
		Game.main.tips.close(shredder)


func _price_note() -> String:
	var off := roundi(ShopDeals.discount(run) * 100.0)
	if off == 0:
		return ""
	return "ALL PRICES %d%% %s" % [absi(off), "OFF" if off > 0 else "UP"]


## Prices, colours and the way the arrow keys go, after anything changed.
func refresh() -> void:
	for item in items:
		item.refresh(run)
	shredder.refresh()
	_display.show_sum(run.scrap, -1, _price_note())
	var rows := _rows.map(func(row: Array) -> Array:
		return row.filter(func(i: ShopItem) -> bool: return i.goods != null).map(func(i: ShopItem) -> Control: return i.goods))
	rows[2].append_array([shredder, _exit])
	FocusRows.link(rows)


func first_focus() -> Control:
	for item in items:
		if item.goods != null and run.scrap >= int(item.data.price):
			return item.goods
	return _exit


func way_out() -> Control:
	return _exit


# --- Buying -------------------------------------------------------------------------------------------

func buy(item: ShopItem) -> void:
	match ShopDeals.refusal(run, item.shelf, item.index):
		ShopDeals.SOLD:
			return
		ShopDeals.POOR:
			voice.refuse("poor")
			refuse(item.ticket)
		ShopDeals.FULL:
			DiskSwap.open(run, item.data.id, func(is_in: bool) -> void:
				if is_in and ShopDeals.pay(run, "disks", item.index):
					_sold(item, "buy_disk"))
		_:
			_take(item)


func _take(item: ShopItem) -> void:
	match item.shelf:
		"cards":
			if ShopDeals.buy_card(run, item.index):
				_sold(item, "buy_card")
		"disks":
			if ShopDeals.pay(run, "disks", item.index):
				run.gain_disk(item.data.id)
				_sold(item, "buy_disk")
		"hardware":
			if ShopDeals.pay(run, "hardware", item.index):
				_sold(item, "buy_hardware")
				ops.gain_hardware(item.data.id, _fitted.bind(str(item.data.id)))


## Paid for: save first, then the goods leave the shelf and the scrap goes into the till.
func _sold(item: ShopItem, when: String) -> void:
	SaveManager.save_run(run)
	var near := item.goods.get_global_rect().get_center() if item.goods != null else Vector2.ZERO
	var had_focus := Controls.uses_keys and item.goods != null and item.goods.has_focus()
	Audio.play("shop_buy")
	_throw_scrap(int(item.data.price))
	voice.sell(when if run.scrap >= ShopDeals.SMALL_CHANGE else "broke", item.title(), int(item.data.price))
	item.hand_over(_landed.bind(str({"cards": "card_store", "hardware": "install", "disks": "boot_drive"}[item.shelf])))
	refresh()
	if had_focus:
		_focus_near(near)
	if ShopDeals.is_sold_out(run):
		voice.say("sold_out", item.title(), int(item.data.price))


## The goods have reached the run bar. Static, because by then the stall may be gone.
static func _landed(sound: String) -> void:
	Audio.play(sound, 1.0, -4.0)
	Game.run_changed.emit()


## What a new part did as it went in. The part itself needs no message, it just flew past.
func _fitted(notes: Array, id: String) -> void:
	toast_notes(notes.filter(func(n: Dictionary) -> bool: return not (n.kind == "hardware" and n.id == id)))
	if ShopDeals.reprice(run):
		voice.say("reprice")
	refresh()


func settled(notes: Array) -> void:
	super(notes)
	ShopDeals.reprice(run)
	refresh()


func _focus_near(at: Vector2) -> void:
	var best: Control = _exit
	var closest := INF
	for item in items:
		if item.goods != null and item.goods.get_global_rect().get_center().distance_to(at) < closest:
			closest = item.goods.get_global_rect().get_center().distance_to(at)
			best = item.goods
	best.grab_focus()


## The player's scrap flies from the run bar into the open drawer.
func _throw_scrap(amount: int) -> void:
	if Settings.val("reduce_motion"):
		return
	var from := bar_point("scrap")
	var to := stall.camera.unproject_position(stall.vendor.drawer.global_position)
	for i in clampi(amount / 20, 3, 8):
		var bit := UI.icon_rect("ui/scrap", 30)
		bit.size = Vector2(30, 30)
		Game.main.overlay.add_child(bit)
		bit.global_position = from
		var goal := to + Vector2(randf_range(-60, 60), randf_range(-8, 12))
		var bend := from.lerp(goal, 0.5) + Vector2(randf_range(60, 190), -40)
		var tween := bit.create_tween()
		tween.tween_interval(i * 0.025)
		tween.tween_method(func(t: float) -> void:
			bit.global_position = from.lerp(bend, t).lerp(bend.lerp(goal, t), t)
			bit.rotation = t * 7.0, 0.0, 1.0, Settings.time(0.3)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.tween_callback(func() -> void:
			if i == 0:
				Audio.play("scrap", 0.9)
			bit.queue_free())


# --- The shredder -------------------------------------------------------------------------------------

func ask_shred() -> void:
	var why := ShopDeals.shred_refusal(run)
	if why != "":
		voice.refuse(why)
		refuse(shredder.ticket if why == ShopDeals.POOR else shredder)
		return
	DeckView.open("SHRED A CARD", RunOps.candidates(run, "remove_card"), {"pick": 1, "cancel": true,
		"note": "It leaves your deck for the rest of the run. That will be %d scrap." % Rewards.removal_price(run),
		"on_done": func(uids: Array) -> void: shred(int(uids[0]))})


func shred(uid: int) -> void:
	var card := run.card_by_uid(uid)
	var price := Rewards.removal_price(run)
	if not ShopDeals.shred(run, uid):
		return
	SaveManager.save_run(run)
	Audio.play("shop_buy")
	_throw_scrap(price)
	voice.sell("shred", card.display_name(), price)
	Game.main.tips.close(shredder)
	shredder.eat(card, func() -> void:
		Game.run_changed.emit()
		refresh())
	refresh()
