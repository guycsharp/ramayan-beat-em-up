## Keeps count of an actor's health.
class_name HealthComponent
extends RefCounted

var maximum: int
var current: int


func _init(starting_health: int) -> void:
	maximum = starting_health
	current = starting_health


func take(damage: int) -> void:
	current = maxi(current - damage, 0)


func is_alive() -> bool:
	return current > 0
