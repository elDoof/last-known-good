class_name VendorVoice
extends Control
## The Vendor's side of the conversation: when to speak, what to print and where to look.

const REMARK_AFTER := 1.4   ## Seconds something has to be looked at before it gets a remark.
const QUIET := 5.0          ## Seconds between remarks nobody asked for.
const IDLE := 26.0
const REACH := Vector2(1250, 520)

var run: RunState
var stall: ShopStall
var receipt := TillReceipt.new()
var last_line := ""
var _eyed: Control
var _topic := ""
var _eyed_for := 0.0
var _silent_for := 0.0
var _remarked := {}


static func make(for_run: RunState, at: ShopStall) -> VendorVoice:
	var out := VendorVoice.new()
	out.run = for_run
	out.stall = at
	out.mouse_filter = Control.MOUSE_FILTER_IGNORE
	out.set_anchors_preset(Control.PRESET_FULL_RECT)
	out.add_child(out.receipt)
	return out


func greet() -> void:
	stall.vendor.pose("wave", 1.3)
	_print(VendorTalk.greeting(run))


## Says something for a moment in data/vendor.json.
func say(when: String, item := "", price := 0) -> void:
	_print(VendorTalk.line(when, run.region), item, price)


## Money changes hands.
func sell(when: String, item: String, price: int) -> void:
	stall.vendor.cash()
	stall.ring_bell()
	say(when, item, price)


func refuse(when: String) -> void:
	stall.vendor.refuse()
	say(when)


## Turns to whatever the player is looking at. `topic` is a moment for a remark, or "".
func attend(to: Control, topic := "") -> void:
	_eyed = to
	_topic = topic
	_eyed_for = 0.0


func _print(text: String, item := "", price := 0) -> void:
	if text == "":
		return
	last_line = text
	_silent_for = 0.0
	stall.vendor.say(receipt.print_out(text, item, price) + 0.6)


func _process(delta: float) -> void:
	if not is_instance_valid(stall) or not stall.is_inside_tree():
		return
	var printer := stall.camera.unproject_position(stall.vendor.slot.global_position)
	receipt.position = printer - Vector2(receipt.size.x * 0.5, receipt.size.y)
	_silent_for += delta
	_look(printer)
	if StopScreen.is_covered():
		return
	_remark(delta)


func _look(from: Vector2) -> void:
	if not is_instance_valid(_eyed) or not _eyed.is_inside_tree():
		stall.vendor.look_at_x(0.0)
		return
	var offset := _eyed.get_global_rect().get_center() - from
	stall.vendor.look_at_x(offset.x / REACH.x + 0.15, offset.y / REACH.y - 0.3)


## A remark about what somebody is holding, or about nothing in particular after a long silence.
func _remark(delta: float) -> void:
	_eyed_for += delta
	if _topic != "" and _eyed_for > REMARK_AFTER and _silent_for > QUIET and not _remarked.has(_eyed):
		_remarked[_eyed] = true
		stall.vendor.pose("point", 1.4)
		say(_topic)
	elif _silent_for > IDLE:
		say("browse")
