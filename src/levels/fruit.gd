## A mango on the path. A hurt hero who walks over it gets some health back.
class_name Fruit
extends Node3D

signal eaten(by: Actor, health: int)

const REACH := Vector2(0.6, 1.0)

var _hero: Actor
var _health: float


func _init(hero: Actor, health: float) -> void:
	_hero = hero
	_health = health


func _physics_process(_delta: float) -> void:
	advance()


func advance() -> void:
	if is_queued_for_deletion() or not _hero.health.is_alive() or not _hero.health.is_hurt():
		return
	var offset := _hero.position - position
	if absf(offset.x) <= REACH.x and absf(offset.z) <= REACH.y:
		var before := _hero.health.current
		_hero.health.heal(roundi(_health))
		eaten.emit(_hero, _hero.health.current - before)
		queue_free()
