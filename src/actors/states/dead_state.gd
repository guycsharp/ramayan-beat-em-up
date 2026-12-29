## Lies still, or kneels, for a while, then tells listeners that the actor can be removed.
class_name DeadState
extends ReactionState

var _finished := false


func _init(owner: Actor, animation: StringName, seconds: float) -> void:
	super(owner, animation, seconds, &"", false)


func update(intent: Intent, delta: float) -> StringName:
	super(intent, delta)
	if _elapsed_seconds >= _seconds and not _finished:
		_finished = true
		actor.finished_dying.emit()
	return &""
