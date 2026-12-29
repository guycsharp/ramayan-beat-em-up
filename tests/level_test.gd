extends TestSuite

const TICK := 1.0 / 60.0

var _level: LevelDefinition
var _run: LevelRun
var _hero: Actor
var _events: Array[String] = []


func _init() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_level = catalog.levels[&"dandaka_forest"]
	var battle := Battle.new(catalog, LevelRun.walkable_area(_level))
	_run = LevelRun.new(_level, ActorFactory.new(battle, ControllerTypes.creators()), 40.0)
	_run.hero_spawned.connect(func(hero: Actor) -> void: _hero = hero)
	_run.boss_appeared.connect(func(_boss: Actor) -> void: _events.append("boss"))
	_run.won.connect(func() -> void: _events.append("won"))
	_run.lost.connect(func() -> void: _events.append("lost"))
	_run.start(&"rama")


func test_a_wave_starts_when_the_hero_gets_there() -> void:
	_go_to(9.9)
	check_equal(_enemies().size(), 0)
	_go_to(10.0)
	check_equal(_enemies().size(), 2)
	_run.free()


func test_the_hero_cannot_leave_until_the_wave_is_beaten() -> void:
	_go_to(10.0)
	check_near(_hero.movement.bounds.end.x, 10.0 + LevelRun.HALF_VIEW, 0.001)
	_beat_enemies()
	check_equal(_hero.movement.bounds.end.x, _level.length_metres)
	_run.free()


func test_enemies_walk_into_view_before_they_fight() -> void:
	_go_to(24.0)
	for enemy in _enemies():
		for tick in 300:
			enemy._physics_process(TICK)
		check_equal(enemy.movement.way_in(), 0)
	_run.free()


func test_beating_every_wave_and_the_boss_wins() -> void:
	for encounter in _level.encounters:
		_go_to(encounter.at_metres)
		_beat_enemies()
	for tick in 120:
		_run.advance(TICK)
	check_equal(_events, ["boss", "won"] as Array[String])
	_run.free()


func test_only_some_of_a_big_wave_fight_at_once() -> void:
	var wave := _level.encounters[2]
	wave.at_once = 2
	for encounter in 2:
		_go_to(_level.encounters[encounter].at_metres)
		_beat_enemies()
	_go_to(wave.at_metres)
	check_equal(_enemies().size(), 2)
	_kill(_enemies()[0])
	check_equal(_enemies().size(), 2)
	_beat_enemies()
	check_equal(_enemies().size(), 0)
	_run.free()


func test_the_hero_dying_loses() -> void:
	_kill(_hero)
	for tick in 180:
		_hero.advance(Intent.new(), TICK)
		_run.advance(TICK)
	check_equal(_events, ["lost"] as Array[String])
	_run.free()


func _go_to(metres: float) -> void:
	_hero.position.x = metres
	_run.advance(TICK)


func _enemies() -> Array[Actor]:
	var result: Array[Actor] = []
	for child in _run.get_children():
		if child is Actor and child != _hero and child.health.is_alive():
			result.append(child)
	return result


func _beat_enemies() -> void:
	for enemy in _enemies():
		_kill(enemy)


func _kill(actor: Actor) -> void:
	var attack := AttackDefinition.new()
	attack.reaction = AttackDefinition.STAGGER
	actor.receive_hit(attack, 9999, 0.0)
