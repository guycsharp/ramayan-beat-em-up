## Bars for the hero's health and magic, and for the health of the boss or the enemy hit last.
class_name FightDisplay
extends CanvasLayer

var _hero_bar: HealthBar
var _magic_bar := MagicBar.new()
var _enemy_bar := HealthBar.new(Color("#ee4b3a"), HORIZONTAL_ALIGNMENT_RIGHT)
var _arrows := EdgeArrows.new()


## low_health_share is how much health is left when the hero's bar begins to warn.
func _init(low_health_share: float) -> void:
	_hero_bar = HealthBar.new(Color("#45c94f"), HORIZONTAL_ALIGNMENT_LEFT, low_health_share)
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE, Control.PRESET_MODE_MINSIZE, 24)
	var hero_side := VBoxContainer.new()
	# Not wider when the word beside the magic bar is long.
	_hero_bar.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	hero_side.add_child(_hero_bar)
	hero_side.add_child(_magic_bar)
	row.add_child(hero_side)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(gap)
	row.add_child(_enemy_bar)
	var area := SafeArea.new()
	area.add_child(_arrows)
	area.add_child(row)
	add_child(area)


func watch(actor: Actor) -> void:
	if actor.definition.team == CharacterDefinition.HEROES:
		_hero_bar.watch(actor)
		_magic_bar.watch(actor)
	else:
		_arrows.watch(actor)
		actor.damaged.connect(func(_amount: int) -> void: _enemy_bar.watch(actor))


## A boss shows its health before the first hit.
func watch_boss(boss: Actor) -> void:
	_enemy_bar.watch(boss)
