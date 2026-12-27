class_name Glitch
extends RefCounted
## The glitch table. Corrupted cards roll here on every play.

const GOOD_CHANCE := 0.6

const GOOD := [
	{"id": "echo", "w": 3, "text": "Echo: the card runs again."},
	{"id": "leak", "w": 3, "text": "Buffer leak: draw 2.", "ops": [{"op": "draw", "n": 2}]},
	{"id": "surge", "w": 3, "text": "Surge: +1 CPU.", "ops": [{"op": "cpu", "n": 1}]},
	{"id": "arc", "w": 3, "text": "Arc: 8 damage to a random enemy.", "ops": [{"op": "hurt", "n": 8, "target": "random"}]},
	{"id": "shell", "w": 2, "text": "Stray shell: +7 Firewall.", "ops": [{"op": "firewall", "n": 7}]},
	{"id": "vent", "w": 2, "text": "Cold spot: -3 Heat.", "ops": [{"op": "heat", "n": -3}]},
]
const BAD := [
	{"id": "hotspot", "w": 3, "text": "Hot spot: +3 Heat.", "ops": [{"op": "heat", "n": 3}]},
	{"id": "bite", "w": 3, "text": "Parity error: lose 3 Integrity.", "ops": [{"op": "lose_hp", "n": 3}]},
	{"id": "sector", "w": 2, "text": "Bad sector added to your discard pile.", "ops": [{"op": "add_card", "card": "bad_sector", "to": "discard"}]},
	{"id": "drop", "w": 2, "text": "Dropped packet: discard a random card.", "ops": [{"op": "discard", "n": 1, "mode": "random"}]},
	{"id": "stall", "w": 1, "text": "Stall: 1 less CPU next turn.", "ops": [{"op": "cpu_next", "n": -1}]},
]


static func roll(c: Combat, op: Dictionary, ctx: Dictionary) -> void:
	for i in clampi(CombatOps.amount(c, op, ctx), 0, 20):
		var is_good := bool(op.get("good", false)) or c.rng.randf() < GOOD_CHANCE + c.mod("glitch_good")
		var entry := _pick(c, GOOD if is_good else BAD)
		c.count("glitch")
		c.stat("glitches")
		var card: CardInst = ctx.get("card")
		c.ev("glitch", {"uid": card.uid if card != null else -1, "id": entry.id, "good": is_good, "text": entry.text})
		var effect: Array = entry.get("ops", [])
		if entry.id == "echo":
			effect = _echo_ops(card)
		# A fresh context: glitch numbers are never scaled by the card that rolled them.
		var kind_ctx := ctx if entry.id == "echo" else c.make_ctx(c.player, ctx.get("target"), "glitch")
		c.push_front(effect, kind_ctx)
		c.triggers.player("glitch", null, 1, {"id": "good" if is_good else "bad"})


static func _echo_ops(card: CardInst) -> Array:
	if card == null or card.is_task():
		return [{"op": "draw", "n": 1}]
	return card.ops().filter(func(o: Dictionary) -> bool: return o.op != "glitch")


static func _pick(c: Combat, table: Array) -> Dictionary:
	var total := 0
	for entry: Dictionary in table:
		total += int(entry.w)
	var r := c.rng.randi_range(1, total)
	for entry: Dictionary in table:
		r -= int(entry.w)
		if r <= 0:
			return entry
	return table[0]
