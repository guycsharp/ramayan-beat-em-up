## Plays one level: the hero moves right, each encounter closes the way until it is beaten.
class_name LevelRun
extends Node3D

signal hero_spawned(hero: Actor)
signal boss_appeared(boss: Actor)
## A beaten boss has turned into another one, who stands on the same spot.
signal boss_changed(beaten: Actor, arriving: Actor, scene: StringName)
## A boss is beaten for good, and there is a cutscene about it.
signal boss_beaten(beaten: Actor, scene: StringName)
signal wave_announced(title_key: StringName)
## The part of the level the camera may show has changed. The values are its centre's limits.
signal view_changed(left: float, right: float)
signal fruit_placed(fruit: Fruit)
signal path_blocked
signal path_cleared
signal won
signal lost

const HERO_START := Vector3(2.0, 0.0, 0.0)
const LANE_NEAR := 1.6
const LANE_FAR := -1.6
## Half of what a 16:9 screen shows, less a margin that keeps characters fully in view. It is the
## same on wider screens, so that a fight is equally hard on every phone.
const HALF_VIEW := 4.2
## Enemies start this far from the centre of the fight, out of sight even on a 20:9 phone.
const ENTRY_DISTANCE := 7.8
const ENTRY_SPACING := 1.1
const SECONDS_BEFORE_WINNING := 1.5

var _level: LevelDefinition
var _factory: ActorFactory
var _fruit_health: float
## A fallen enemy drops fruit for a hero with this share of their health or less.
var _fruit_below_share: float
## The fruit an enemy dropped last.
var _dropped: Fruit
var _hero: Actor
var _enemies: Array[Actor] = []
## Those who come in when others have fallen.
var _waiting: Array[StringName] = []
var _encounter: EncounterDefinition
var _spawned_count := 0
var _next_encounter := 0
var _view_left := HALF_VIEW
var _fight_center := 0.0
var _seconds_since_cleared := 0.0
var _finished := false
## While the hero practises, no fight begins.
var _is_held := false


static func walkable_area(level: LevelDefinition) -> Rect2:
	return Rect2(0.0, LANE_FAR, level.length_metres, LANE_NEAR - LANE_FAR)


func _init(
	level: LevelDefinition, factory: ActorFactory, fruit_health: float, fruit_below_share := 0.0
) -> void:
	_fruit_health = fruit_health
	_fruit_below_share = fruit_below_share
	_level = level
	_factory = factory


## fights_won is how many encounters already lie behind the hero, who then begins where the last of
## them was.
func start(hero_id: StringName, fights_won := 0) -> void:
	var place := HERO_START
	if fights_won > 0:
		place.x = _center_of(_level.encounters[fights_won - 1])
		_view_left = place.x
	_next_encounter = fights_won
	_hero = _factory.spawn(hero_id, self, place)
	_hero.finished_dying.connect(_finish.bind(lost))
	hero_spawned.emit(_hero)
	_place_fruit()
	_open_path()


## How many encounters have been beaten, for start().
func fights_won() -> int:
	return _next_encounter if _enemies.is_empty() else _next_encounter - 1


## Keeps the hero before the first fight until release() is called.
func hold() -> void:
	_is_held = true
	_limit(_hero, _view_left - HALF_VIEW, _level.encounters[_next_encounter].at_metres)


func release() -> void:
	_is_held = false
	_open_path()


func _physics_process(delta: float) -> void:
	advance(delta)


func advance(delta: float) -> void:
	if _finished or not _hero.health.is_alive():
		return
	if _is_held or not _enemies.is_empty():
		return
	if _next_encounter < _level.encounters.size():
		if _hero.position.x >= _level.encounters[_next_encounter].at_metres:
			_begin(_level.encounters[_next_encounter])
	else:
		_seconds_since_cleared += delta
		if _seconds_since_cleared >= SECONDS_BEFORE_WINNING:
			_finish(won)


func _place_fruit() -> void:
	for place in _level.fruit:
		if place < _hero.position.x:
			continue
		_add_fruit(Vector3(place, 0.0, 0.0))


func _add_fruit(place: Vector3) -> Fruit:
	var fruit := Fruit.new(_hero, _fruit_health)
	fruit.position = place
	add_child(fruit)
	fruit_placed.emit(fruit)
	return fruit


## One at a time, so that magic on a crowd does not leave a heap of them.
func _drop_fruit(enemy: Actor) -> void:
	var share := _hero.health.current / float(_hero.health.maximum)
	if not _hero.health.is_alive() or share > _fruit_below_share or is_instance_valid(_dropped):
		return
	var bounds := _hero.movement.bounds
	_dropped = _add_fruit(Vector3(
		clampf(enemy.position.x, bounds.position.x, bounds.end.x), 0.0, enemy.position.z))


func _begin(encounter: EncounterDefinition) -> void:
	_next_encounter += 1
	_fight_center = _center_of(encounter)
	_view_left = _fight_center
	_limit(_hero, _fight_center - HALF_VIEW, _fight_center + HALF_VIEW)
	view_changed.emit(_fight_center, _fight_center)
	path_blocked.emit()
	if encounter.title_key != &"":
		wave_announced.emit(encounter.title_key)
	_encounter = encounter
	_spawned_count = 0
	_waiting = encounter.characters.duplicate()
	var at_once := encounter.at_once if encounter.at_once > 0 else _waiting.size()
	for place in mini(at_once, _waiting.size()):
		_spawn_next(place)


func _center_of(encounter: EncounterDefinition) -> float:
	return clampf(encounter.at_metres, HALF_VIEW, _level.length_metres - HALF_VIEW)


## Enemies come from the right and, from the third on, every other one from the left.
## place is how far back in the row they start, so that those who come together do not overlap.
func _spawn_next(place: int) -> void:
	var index := _spawned_count
	_spawned_count += 1
	var side := -1.0 if index >= 2 and index % 2 == 0 else 1.0
	var x := _fight_center + side * (ENTRY_DISTANCE + place * ENTRY_SPACING)
	var lane := LANE_FAR / 2.0 if index % 2 == 0 else LANE_NEAR / 2.0
	var enemy := _factory.spawn(_waiting.pop_front(), self, Vector3(x, 0.0, lane))
	enemy.is_boss = _encounter.is_boss and index == 0
	if enemy.is_boss and _encounter.changes_into != &"":
		# Before the usual end of an enemy, so that the way stays closed for the new boss.
		enemy.died.connect(_change_boss.bind(enemy, _encounter))
	_let_fight(enemy)
	if enemy.is_boss:
		if _encounter.changes_into == &"":
			_tell_of_defeat(enemy, _encounter)
		boss_appeared.emit(enemy)


func _let_fight(enemy: Actor) -> void:
	_limit(enemy, _fight_center - HALF_VIEW, _fight_center + HALF_VIEW)
	enemy.died.connect(_on_enemy_died.bind(enemy))
	enemy.finished_dying.connect(enemy.queue_free)
	_enemies.append(enemy)


func _tell_of_defeat(boss: Actor, encounter: EncounterDefinition) -> void:
	if encounter.defeat_scene != &"":
		boss.died.connect(boss_beaten.emit.bind(boss, encounter.defeat_scene))


func _change_boss(beaten: Actor, encounter: EncounterDefinition) -> void:
	var arriving := _factory.spawn(encounter.changes_into, self, beaten.position * Vector3(1, 0, 1))
	arriving.is_boss = true
	arriving.face(_hero.position.x - arriving.position.x)
	_let_fight(arriving)
	_tell_of_defeat(arriving, encounter)
	boss_changed.emit(beaten, arriving, encounter.change_scene)


func _on_enemy_died(enemy: Actor) -> void:
	_drop_fruit(enemy)
	_enemies.erase(enemy)
	if not _waiting.is_empty():
		_spawn_next(0)
	if _enemies.is_empty():
		_open_path()
		if _next_encounter < _level.encounters.size():
			path_cleared.emit()


func _open_path() -> void:
	_limit(_hero, _view_left - HALF_VIEW, _level.length_metres)
	view_changed.emit(_view_left, _level.length_metres - HALF_VIEW)


func _limit(actor: Actor, left: float, right: float) -> void:
	actor.movement.bounds.position.x = left
	actor.movement.bounds.size.x = right - left


func _finish(outcome: Signal) -> void:
	if not _finished:
		_finished = true
		outcome.emit()
