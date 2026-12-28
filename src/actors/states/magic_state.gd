## Draws the bow and lets a divine arrow go. Nobody can hurt the hero meanwhile.
class_name MagicState
extends ActorState

var _battle: Battle
var _magic: MagicDefinition
var _elapsed_seconds := 0.0
var _has_struck := false


func _init(owner: Actor, battle: Battle) -> void:
	super(owner)
	_battle = battle


func enter() -> void:
	_magic = actor.magic.use()
	_elapsed_seconds = 0.0
	_has_struck = false
	actor.show_animation(_magic.animation)
	_battle.magic_started.emit(actor, _magic)


func can_be_hit() -> bool:
	return false


func update(_intent: Intent, delta: float) -> StringName:
	_elapsed_seconds += delta
	if not _has_struck and _elapsed_seconds >= _magic.strike_seconds:
		_has_struck = true
		for target in _battle.opponents_of(actor):
			target.receive_magic(_magic, actor.position.x)
	return IDLE if _elapsed_seconds >= _magic.duration_seconds else &""
