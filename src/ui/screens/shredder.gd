class_name Shredder
extends ShelfGoods
## The machine that takes a card out of the deck for good. Its window shows what it has eaten so far.

const SIZE := Vector2(366, 164)
const SLOT := Rect2(34, 10, 298, 15)
const BIN := Rect2(16, 38, 104, 112)
const HINT := Rect2(136, 69, 218, 30)
const EATING := 0.55
const STRIPS_PER_CARD := 9
const MOST_STRIPS := 70

var run: RunState
var ticket: PriceTicket
var _hint: Label
var _eaten := 0.0     ## How many cards lie in the bin, for the drawing.
var _is_eating := false
var _is_closed := false  ## Kept, because it is still drawn for a moment after the run has moved on.


static func make(for_run: RunState) -> Shredder:
	var out := Shredder.new()
	out.run = for_run
	out.custom_minimum_size = SIZE
	out.size = SIZE
	out._eaten = float(for_run.removals)
	var title := UI.label("Shredder", 29, UI.PUTTY_LIGHT, "heavy")
	title.position = Vector2(136, 33)
	out.add_child(title)
	out._hint = UI.label("", 20, UI.PUTTY, "regular")
	out._hint.position = HINT.position
	out.add_child(out._hint)
	out.ticket = PriceTicket.make(Rewards.removal_price(for_run))
	out.ticket.position = Vector2(136, 111)
	out.add_child(out.ticket)
	out.refresh()
	return out


func is_closed() -> bool:
	return ShopDeals.shred_refusal(run) == ShopDeals.CLOSED


func refresh() -> void:
	var closed := is_closed()
	_is_closed = closed
	_hint.text = "Too hot. Once a visit." if closed else "Removes a card for good."
	UI._style_text(_hint, [PartBox.fit(_hint.text, HINT.size, 20, 15, "regular"), UI.PUTTY])
	ticket.visible = not closed
	ticket.show_price(Rewards.removal_price(run), run.scrap < Rewards.removal_price(run))
	queue_redraw()


func tip_entries() -> Array:
	if is_closed():
		return Tips.simple("Shredder", "One card a visit. The next one costs %d." % Rewards.removal_price(run), "ui/deleted_pile")
	return Tips.simple("Shredder", "Choose a card and it leaves your deck for the rest of the run. One card a visit. The price goes up by %d each time." % Rewards.REMOVE_STEP, "ui/deleted_pile")


## Pulls a card in from above and leaves it in the bin as strips.
func eat(card: CardInst, then := Callable()) -> void:
	if Settings.val("reduce_motion"):
		_eaten = float(run.removals)
		_finish(then)
		return
	_is_eating = true
	var view := CardView.make(card, 0.62)
	view.show_tips = false
	view.tilt_enabled = false
	view.focus_mode = Control.FOCUS_NONE
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var throat := Control.new()
	throat.clip_contents = true
	throat.mouse_filter = Control.MOUSE_FILTER_IGNORE
	throat.size = Vector2(view.size.x + 60, view.size.y + 40)
	throat.position = Vector2((SIZE.x - throat.size.x) * 0.5, SLOT.get_center().y - throat.size.y)
	throat.z_index = 20
	add_child(throat)
	throat.add_child(view)
	view.position = Vector2(30, 12)
	Audio.play("card_pick")
	var from := _eaten
	var tween := create_tween()
	tween.tween_interval(Settings.time(0.18))
	tween.tween_callback(Audio.play.bind("card_delete", 0.85))
	tween.tween_method(_pull.bind(view, from), 0.0, 1.0, Settings.time(EATING))
	tween.tween_callback(func() -> void:
		throat.queue_free()
		_eaten = float(run.removals)
		_finish(then))


func _pull(t: float, view: CardView, from: float) -> void:
	view.position = Vector2(30.0 + randf_range(-2.5, 2.5), 12.0 + t * (view.size.y + 40.0))
	_eaten = from + t
	queue_redraw()


func _finish(then: Callable) -> void:
	_is_eating = false
	Audio.play("task_end", 0.8)
	refresh()
	RunScreen.bump(self, 0.03)
	if then.is_valid():
		then.call()


func _draw() -> void:
	var closed := _is_closed and not _is_eating
	draw_rect(Rect2(8, 9, SIZE.x, SIZE.y), Color(0, 0, 0, 0.35))
	draw_style_box(BevelBox.make(BevelBox.Look.RAISED, UI.GRAPHITE.lightened(0.06), 4.0), Rect2(Vector2.ZERO, SIZE))
	draw_rect(SLOT.grow(4), UI.tone(UI.PUTTY_DARK.darkened(0.2)))
	draw_rect(SLOT, UI.INK)
	for i in 24:
		draw_rect(Rect2(SLOT.position.x + 5 + i * 12.2, SLOT.position.y + 4, 6, 7), Color(UI.FROST, 0.4))
	draw_style_box(BevelBox.make(BevelBox.Look.SUNKEN, UI.GLASS, 3.0), BIN)
	_draw_strips()
	var lamp := UI.OXBLOOD.lightened(0.25) if closed else UI.GREEN
	draw_circle(Vector2(SIZE.x - 24, 50), 8, UI.INK)
	draw_circle(Vector2(SIZE.x - 24, 50), 5.5, UI.tone(lamp))
	draw_ring(Rect2(Vector2.ZERO, SIZE))


func _draw_strips() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1900
	var colors := [UI.PAPER, UI.PUTTY, UI.TYPE_COLORS.exploit.lightened(0.2), UI.PAPER, UI.TYPE_COLORS.utility.lightened(0.2), UI.PUTTY_LIGHT, UI.YELLOWED]
	var count := mini(MOST_STRIPS, int(_eaten * STRIPS_PER_CARD))
	for i in count:
		var height := 5.0 + float(i) / MOST_STRIPS * 78.0
		var at := Vector2(rng.randf_range(BIN.position.x + 14, BIN.end.x - 14), BIN.end.y - 7 - rng.randf_range(0.0, height))
		var along := Vector2.from_angle(rng.randf_range(-0.7, 0.7)) * rng.randf_range(9, 13)
		draw_line(at - along, at + along, UI.tone(colors[i % colors.size()]).darkened(rng.randf_range(0.0, 0.25)), 4.0)
