class_name ShopItem
extends Control
## One thing for sale: the goods standing on a shelf and the ticket in front of them. The origin of this control
## is the middle of the shelf edge the goods stand on.

signal wanted(item: ShopItem)
signal eyed(item: ShopItem, on: bool)

const CARD_SCALE := 0.72
const CARD_GROWS := 1.3       ## Cards come closer to be read.
const CARD_PIVOT := 100.0     ## Grows mostly downwards, so the top row stays clear of the run bar.
const CARD_TICKET_DROP := 34.0
const TICKET_GAP := 5.0

var shelf := ""               ## "cards", "hardware" or "disks", as in run.screen.stock.
var index := 0
var data := {}
var goods: Control            ## A CardView or ShelfGoods. Null once sold.
var ticket: PriceTicket
var _tween: Tween


## `wide` is for hardware, see PartBox.
static func make(run: RunState, shelf_name: String, number: int, wide := true) -> ShopItem:
	var out := ShopItem.new()
	out.shelf = shelf_name
	out.index = number
	out.data = ShopDeals.good(run, shelf_name, number)
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.ticket = PriceTicket.make(int(out.data.price), int(out.data.price) * 2 if out.data.get("sale", false) else 0)
	if ShopDeals.refusal(run, shelf_name, number) == ShopDeals.SOLD:
		out.ticket.stamp_sold()
	else:
		out._put_out(run, wide)
	out.add_child(out.ticket)
	out.ticket.position = Vector2(-out.ticket.size.x * 0.5, TICKET_GAP)
	return out


func _put_out(run: RunState, wide: bool) -> void:
	match shelf:
		"cards":
			var view := CardView.make_def(data.id, data.up, data.cor, CARD_SCALE)
			view.show_tips = false
			goods = view
		"hardware": goods = PartBox.make(data.id, wide)
		_: goods = DiskSleeve.make(data.id, run)
	goods.position = Vector2(-goods.size.x * 0.5, -goods.size.y)
	goods.pivot_offset = Vector2(goods.size.x * 0.5, CARD_PIVOT if is_card() else goods.size.y)
	add_child(goods)
	goods.connect("pressed", func(_g: Control) -> void: wanted.emit(self))
	goods.connect("hovered", func(_g: Control) -> void: _come_closer(true))
	goods.connect("unhovered", func(_g: Control) -> void: _come_closer(false))


func is_card() -> bool:
	return shelf == "cards"


func title() -> String:
	match shelf:
		"cards": return CardInst.create(Content.card(data.id), -1, data.up, data.cor).display_name()
		"hardware": return Content.hardware(data.id).name
	return Content.disk(data.id).name


## Shows the live price, in red when it is out of reach.
func refresh(run: RunState) -> void:
	if goods == null:
		return
	var poor := run.scrap < int(data.price)
	ticket.show_price(int(data.price), poor)
	if is_card():
		(goods as CardView).set_dim(0.24 if poor else 0.0)
	else:
		goods.modulate = Color(0.82, 0.8, 0.77) if poor else Color.WHITE


func _come_closer(on: bool) -> void:
	z_index = 10 if on else 0
	if goods == null:
		return
	var grown := (CARD_GROWS if is_card() else 1.03) if on else 1.0
	var drop := CARD_TICKET_DROP if on and is_card() else 0.0
	if _tween != null:
		_tween.kill()
	if Settings.val("reduce_motion"):
		goods.scale = Vector2(grown, grown)
		ticket.position.y = TICKET_GAP + drop
	else:
		_tween = create_tween().set_parallel().set_trans(Tween.TRANS_BACK if on else Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		_tween.tween_property(goods, "scale", Vector2(grown, grown), 0.12)
		_tween.tween_property(ticket, "position:y", TICKET_GAP + drop, 0.12)
	if on:
		Game.main.tips.open(goods, goods.call("tip_entries"), ShelfGoods.above(goods) if shelf == "disks" else _grown_rect(grown))
	else:
		Game.main.tips.close(goods)
	eyed.emit(self, on)


## Where the goods will be once they have come closer, so the tooltip opens beside them and not on top.
func _grown_rect(grown: float) -> Rect2:
	var home := get_global_transform() * (goods.position + goods.pivot_offset)
	return Rect2(home - goods.pivot_offset * grown * get_global_transform().get_scale(), goods.size * grown * get_global_transform().get_scale())


## Sold: the goods leave for the run bar and the ticket is stamped. `landed` is called on arrival.
func hand_over(landed := Callable()) -> void:
	if goods == null:
		return
	var leaving := goods
	goods = null
	z_index = 0
	if _tween != null:
		_tween.kill()
	Game.main.tips.close(leaving)
	leaving.focus_mode = Control.FOCUS_NONE
	leaving.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ticket.position = Vector2(-PriceTicket.SIZE.x * 0.5, TICKET_GAP)
	ticket.stamp_sold()
	RunScreen.bump(ticket, 0.18)
	if leaving is CardView:
		_send_picture(leaving, landed)
		return
	leaving.scale = Vector2.ONE
	RunScreen.fly_control(leaving, shelf, landed)


## A card's picture flies while the card itself stays, unseen, to keep that picture painted. It waits outside the
## screen, because the player may have left the stall before the picture lands.
static func _send_picture(card: CardView, landed: Callable) -> void:
	var grown := card.scale.x * CARD_SCALE
	var from := card.get_global_rect().grow(CardView.PAD.x * grown)
	card.reparent(Game.main.overlay)
	card.modulate.a = 0.0
	RunScreen.fly(card._viewport.get_texture(), from, "deck", func() -> void:
		if landed.is_valid():
			landed.call()
		card.queue_free())
