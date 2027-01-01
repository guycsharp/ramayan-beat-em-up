extends TestSuite

const TICK := 1.0 / 60.0

var _level: LevelDefinition
var _battle: Battle
var _run: LevelRun
var _hero: Actor
var _events: Array[String] = []


func _init() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_level = catalog.levels[&"dandaka_forest"]
	_battle = Battle.new(catalog, LevelRun.walkable_area(_level))
	_run = _new_run()
	_run.boss_appeared.connect(func(_boss: Actor) -> void: _events.append("boss"))
	_run.won.connect(func() -> void: _events.append("won"))
	_run.lost.connect(func() -> void: _events.append("lost"))
	_run.start(&"rama")


func _new_run() -> LevelRun:
	var run := LevelRun.new(_level, ActorFactory.new(_battle, ControllerTypes.creators()), 40.0, 0.33)
	run.hero_spawned.connect(func(hero: Actor) -> void: _hero = hero)
	return run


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


func test_another_try_begins_where_the_last_fight_was_won() -> void:
	check_equal(_run.fights_won(), 0)
	_go_to(_level.encounters[0].at_metres)
	check_equal(_run.fights_won(), 0)
	_beat_enemies()
	_go_to(_level.encounters[1].at_metres)
	check_equal(_run.fights_won(), 1)
	_run.free()
	var again := _new_run()
	var fruit: Array[Fruit] = []
	again.fruit_placed.connect(func(placed: Fruit) -> void: fruit.append(placed))
	again.start(&"rama", 1)
	check_near(_hero.position.x, _level.encounters[0].at_metres, 0.01)
	check_equal(_hero.health.current, _hero.health.maximum)
	check(fruit.all(func(placed: Fruit) -> bool: return placed.position.x >= _hero.position.x),
		"fruit lies behind the hero")
	again.advance(TICK)
	check_equal(again.fights_won(), 1)
	_run = again
	_go_to(_level.encounters[1].at_metres)
	check(not _enemies().is_empty(), "the second fight did not begin")
	_run.free()


func test_a_fallen_enemy_drops_fruit_only_for_a_hero_who_is_nearly_beaten() -> void:
	var dropped: Array[Fruit] = []
	_run.fruit_placed.connect(func(fruit: Fruit) -> void: dropped.append(fruit))
	_go_to(_level.encounters[0].at_metres)
	_hero.health.current = 34
	_kill(_enemies()[0])
	check_equal(dropped.size(), 0)
	_hero.health.current = 33
	var last := _enemies()[0]
	last.position = Vector3(_hero.position.x + 2.0, 0.0, 0.5)
	_kill(last)
	check_equal(dropped.size(), 1)
	if not dropped.is_empty():
		check_equal(dropped[0].position, last.position)
	_run.free()


func test_only_one_dropped_fruit_lies_there_at_a_time() -> void:
	var dropped: Array[Fruit] = []
	_run.fruit_placed.connect(func(fruit: Fruit) -> void: dropped.append(fruit))
	_go_to(_level.encounters[0].at_metres)
	_hero.health.current = 10
	_beat_enemies()
	check_equal(dropped.size(), 1)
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
