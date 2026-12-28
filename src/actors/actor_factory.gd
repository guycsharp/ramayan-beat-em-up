## The only place that turns a character definition into a live actor.
class_name ActorFactory
extends RefCounted

signal actor_spawned(actor: Actor)

var _battle: Battle
## Controller type to a function that creates one for a character.
var _controllers: Dictionary[StringName, Callable]


func _init(battle: Battle, controllers: Dictionary[StringName, Callable]) -> void:
	_battle = battle
	_controllers = controllers


func spawn(character_id: StringName, parent: Node, at: Vector3) -> Actor:
	var character := _battle.catalog.characters[character_id]
	var controller: Controller = _controllers[character.controller_type].call(character)
	var actor := Actor.new()
	actor.setup(character, _battle, controller)
	actor.position = at
	actor.finished_dying.connect(_battle.remove.bind(actor))
	_battle.add(actor)
	parent.add_child(actor)
	actor_spawned.emit(actor)
	actor.start()
	return actor
