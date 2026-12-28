extends TestSuite

const TICK := 1.0 / 60.0
const BOUNDS := Rect2(-5.0, -1.0, 10.0, 2.0)

var _actor: Actor
var _animations: Array[StringName] = []


func test_walks_at_the_speed_in_the_config() -> void:
	_spawn()
	_run(_intent(Vector2.RIGHT), 1.0)
	# The first tick only changes from idle to walk.
	check_near(_actor.position.x, _actor.definition.walk_speed, 0.06)
	check_equal(_actor.state_name, ActorState.WALK)
	_actor.free()


func test_stays_inside_the_walkable_area() -> void:
	_spawn()
	_run(_intent(Vector2(1, 1)), 10.0)
	check_equal(Vector2(_actor.position.x, _actor.position.z), BOUNDS.end)
	_actor.free()


func test_turns_to_face_the_way_it_walks() -> void:
	_spawn()
	_run(_intent(Vector2.LEFT), 0.1)
	check_equal(_actor.facing, -1)
	_actor.free()


func test_jump_reaches_the_height_in_the_config_and_lands() -> void:
	_spawn()
	_actor.advance(_intent(Vector2.ZERO, true), TICK)
	var highest := 0.0
	for tick in 120:
		_actor.advance(_intent(), TICK)
		highest = maxf(highest, _actor.position.y)
	check_near(highest, _actor.definition.jump_height, 0.02)
	check_equal(_actor.position.y, 0.0)
	check_equal(_actor.state_name, ActorState.IDLE)
	_actor.free()


func test_attack_takes_its_configured_time_and_stops_walking() -> void:
	_spawn()
	_actor.advance(_intent(Vector2.ZERO, false, true), TICK)
	_run(_intent(Vector2.RIGHT), 0.35)
	check_equal(_actor.state_name, ActorState.ATTACK)
	check_equal(_actor.position.x, 0.0)
	_run(_intent(), 0.1)
	check_equal(_actor.state_name, ActorState.IDLE)
	_actor.free()


func test_pressing_attack_again_continues_the_combo() -> void:
	_spawn()
	_actor.advance(_intent(Vector2.ZERO, false, true), TICK)
	_run(_intent(), 0.2)
	_actor.advance(_intent(Vector2.ZERO, false, true), TICK)
	_run(_intent(), 0.25)
	check_equal(_animations, [&"idle", &"attack_1", &"attack_2"] as Array[StringName])
	_actor.free()


func _spawn() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_actor = Actor.new()
	_actor.setup(catalog.characters[&"rama"], Battle.new(catalog, BOUNDS), Controller.new())
	_actor.animation_requested.connect(
		func(animation: StringName, _seconds: float) -> void: _animations.append(animation))
	_actor.start()


func _run(intent: Intent, seconds: float) -> void:
	for tick in roundi(seconds / TICK):
		_actor.advance(intent, TICK)


func _intent(move := Vector2.ZERO, jump := false, attack := false) -> Intent:
	var intent := Intent.new()
	intent.move = move
	intent.jump = jump
	intent.attack = attack
	return intent
