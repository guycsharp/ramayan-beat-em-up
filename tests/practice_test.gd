extends TestSuite

const TICK := 1.0 / 60.0

var _hero: Actor
var _run: LevelRun
var _practice: Practice
var _steps: Array[StringName] = []
var _finished := [0]


func _init() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	var level := catalog.levels[catalog.campaign[0]]
	var battle := Battle.new(catalog, LevelRun.walkable_area(level))
	_run = LevelRun.new(level, ActorFactory.new(battle, ControllerTypes.creators()), 40.0)
	_run.hero_spawned.connect(func(hero: Actor) -> void: _hero = hero)
	_run.start(level.story_hero)
	_practice = Practice.new(_hero, 1.0)
	_practice.step_began.connect(func(step: StringName) -> void: _steps.append(step))
	_practice.finished.connect(func() -> void: _finished[0] += 1)


func test_each_move_is_tried_once_in_turn() -> void:
	_wait(0.5)
	check_equal(_steps.size(), 0)
	_wait(1.0)
	for step in Practice.STEPS:
		check_equal(_steps[-1], step)
		_hero.state_name = ActorState.IDLE
		_wait(2.0)
		check_equal(_steps[-1], step)
		_hero.state_name = step
		_practice.advance(TICK)
		_wait(1.0)
	check_equal(_steps, Practice.STEPS)
	check_equal(_finished[0], 1)
	_free_all()


func test_the_hero_has_magic_to_try() -> void:
	check(not _hero.magic.is_ready(), "the magic was ready before the practice")
	_wait(1.1)
	for step in Practice.STEPS:
		if step == ActorState.MAGIC:
			check(_hero.magic.is_ready(), "there was no magic to try")
		_hero.state_name = step
		_practice.advance(TICK)
		_wait(1.0)
	_free_all()


func test_the_practice_can_be_skipped() -> void:
	_wait(1.1)
	_practice.skip()
	_practice.skip()
	_wait(1.0)
	check_equal(_finished[0], 1)
	check_equal(_steps.size(), 1)
	_free_all()


func test_no_enemy_comes_while_the_level_is_held() -> void:
	_run.hold()
	_hero.position.x = 10.0
	check_near(_hero.movement.bounds.end.x, 10.0, 0.001)
	_run.advance(TICK)
	check_equal(_run.fights_won(), 0)
	check_equal(_enemies(), 0)
	_run.release()
	_run.advance(TICK)
	check_equal(_enemies(), 2)
	_free_all()


func _wait(seconds: float) -> void:
	for tick in roundi(seconds / TICK):
		_practice.advance(TICK)


func _enemies() -> int:
	return _run.get_children().filter(func(node: Node) -> bool:
		return node is Actor and node != _hero).size()


func _free_all() -> void:
	_practice.free()
	_run.free()
