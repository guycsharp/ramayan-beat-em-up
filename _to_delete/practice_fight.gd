## One hero against the enemies named in config/game.json, again and again.
class_name PracticeFight
extends Node3D

signal hero_spawned(hero: Actor)

const HERO_START := Vector3(-3.0, 0.0, 0.0)
const ENEMY_START := Vector3(4.0, 0.0, 0.0)
const ENEMY_SPACING := 1.2

var _factory: ActorFactory
var _game: GameDefinition
var _enemies_left := 0


func _init(factory: ActorFactory, game: GameDefinition) -> void:
	_factory = factory
	_game = game


func start() -> void:
	_spawn_hero()
	_spawn_enemies()


func _spawn_hero() -> void:
	var hero := _factory.spawn(_game.hero, self, HERO_START)
	hero.finished_dying.connect(_restart)
	hero_spawned.emit(hero)


func _spawn_enemies() -> void:
	for index in _game.practice_enemies.size():
		var at := ENEMY_START + Vector3(index * ENEMY_SPACING, 0.0, 0.0)
		var enemy := _factory.spawn(_game.practice_enemies[index], self, at)
		enemy.finished_dying.connect(_on_enemy_gone.bind(enemy))
		_enemies_left += 1


func _on_enemy_gone(enemy: Actor) -> void:
	enemy.queue_free()
	_enemies_left -= 1
	if _enemies_left == 0:
		_spawn_enemies()


func _restart() -> void:
	for actor in get_children():
		actor.queue_free()
	_enemies_left = 0
	start.call_deferred()
