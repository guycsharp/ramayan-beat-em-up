## Fills up as the hero fights, and picks which arrow comes next.
class_name MagicCharge
extends RefCounted

var amount: float

var _arrows: Array[MagicDefinition]
var _rules: MagicRules
var _next_index := 0


func _init(arrows: Array[MagicDefinition], rules: MagicRules) -> void:
	_arrows = arrows
	_rules = rules
	amount = rules.charge_at_start


func has_magic() -> bool:
	return not _arrows.is_empty()


## From 0 to 1.
func share() -> float:
	return amount / _rules.full_charge


func is_ready() -> bool:
	return has_magic() and amount >= _rules.full_charge


func add_for_hit(has_defeated: bool) -> void:
	var gained := _rules.charge_per_defeat if has_defeated else _rules.charge_per_hit
	amount = minf(amount + gained, _rules.full_charge)


func fill() -> void:
	amount = _rules.full_charge


## Empties the charge. The arrows take turns.
func use() -> MagicDefinition:
	amount = 0.0
	var arrow := _arrows[_next_index]
	_next_index = (_next_index + 1) % _arrows.size()
	return arrow
