## What the actors in one fight share: the rules, the place, and each other.
class_name Battle
extends RefCounted

signal projectile_launched(projectile: Projectile)
signal magic_started(caster: Actor, magic: MagicDefinition)

var catalog: DefinitionCatalog
var rules: DamageCalculator
## x is the walkable range along the level, y is the walkable range in depth.
var bounds: Rect2

var _actors: Array[Actor] = []


func _init(definitions: DefinitionCatalog, walkable_area: Rect2) -> void:
	catalog = definitions
	bounds = walkable_area
	rules = DamageCalculator.new(
		catalog.balance.minimum_damage, catalog.balance.difficulty[catalog.game.difficulty])


func add(actor: Actor) -> void:
	_actors.append(actor)


func remove(actor: Actor) -> void:
	_actors.erase(actor)


func opponents_of(actor: Actor) -> Array[Actor]:
	return opponents_of_team(actor.definition.team)


func allies_of(actor: Actor) -> Array[Actor]:
	return _actors.filter(func(other: Actor) -> bool:
		return (other != actor and other.definition.team == actor.definition.team
			and other.health.is_alive()))


func opponents_of_team(team: StringName) -> Array[Actor]:
	return _actors.filter(func(other: Actor) -> bool:
		return other.definition.team != team and other.health.is_alive())


func surroundings_of(actor: Actor) -> Surroundings:
	var result := Surroundings.new()
	result.position = actor.ground_position()
	result.reach = actor.combo.next_reach()
	result.bounds = actor.movement.bounds
	for ally in allies_of(actor):
		result.ally_positions.append(ally.ground_position())
	var nearest := INF
	for opponent in opponents_of(actor):
		var distance := result.position.distance_to(opponent.ground_position())
		if distance < nearest:
			nearest = distance
			result.has_target = true
			result.target_position = opponent.ground_position()
			result.reach = actor.combo.next_reach() + Vector2(opponent.definition.body_metres, 0.0)
			result.target_can_be_hit = opponent.can_be_hit()
	return result
