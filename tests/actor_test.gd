extends TestSuite

const TICK := 1.0 / 60.0
const BOUNDS := Rect2(-5.0, -1.0, 10.0, 2.0)

var _catalog: DefinitionCatalog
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


func test_a_dodge_goes_where_the_player_points_and_cannot_be_hit() -> void:
	_spawn()
	var rules := _rules()
	_actor.advance(_dodge(Vector2.LEFT), TICK)
	check_equal(_actor.state_name, ActorState.DODGE)
	_run(_intent(Vector2.LEFT), rules.seconds / 2.0)
	check(not _actor.can_be_hit(), "was hit in the middle of a dodge")
	_run(_intent(), rules.seconds / 2.0 + TICK)
	check_near(_actor.position.x, -rules.distance_metres, 0.05)
	check_equal(_actor.state_name, ActorState.IDLE)
	check(_actor.can_be_hit(), "stays safe after the dodge")
	_actor.free()


func test_a_dodge_without_a_direction_goes_backwards() -> void:
	_spawn()
	_actor.advance(_dodge(), TICK)
	_run(_intent(), _rules().seconds + TICK)
	check_near(_actor.position.x, -_rules().distance_metres, 0.05)
	check_equal(_actor.facing, 1)
	_actor.free()


func test_a_dodge_breaks_off_an_attack_and_then_needs_a_rest() -> void:
	_spawn()
	_actor.advance(_intent(Vector2.ZERO, false, true), TICK)
	_actor.advance(_dodge(), TICK)
	check_equal(_actor.state_name, ActorState.DODGE)
	_run(_intent(), _rules().seconds + TICK)
	_actor.advance(_dodge(), TICK)
	check_equal(_actor.state_name, ActorState.IDLE)
	_run(_intent(), _rules().rest_seconds)
	_actor.advance(_dodge(), TICK)
	check_equal(_actor.state_name, ActorState.DODGE)
	_actor.free()


func test_holding_attack_ends_in_a_heavy_blow() -> void:
	_spawn()
	_run(_attack(true), 0.01)
	_run(_held(), _catalog.attacks[&"rama_slash_1"].duration_seconds + 0.05)
	check_equal(_animations[-1], _catalog.attacks[&"rama_heavy"].animation)
	check_equal(_animations.size(), 3)
	_run(_held(), _catalog.attacks[&"rama_heavy"].duration_seconds + 0.05)
	check(_actor.state_name != ActorState.ATTACK, "the heavy blow was repeated")
	_actor.free()


func test_a_short_press_is_no_heavy_blow() -> void:
	_spawn()
	_run(_attack(true), 0.01)
	_run(_held(), 0.1)
	_run(Intent.new(), 0.1)
	_run(_held(), 0.3)
	check(_catalog.attacks[&"rama_heavy"].animation not in _animations, "a heavy blow after a tap")
	_actor.free()


func test_an_attack_in_the_air_strikes_once_in_a_jump() -> void:
	_spawn()
	var blows: Array[StringName] = []
	_actor.struck_out.connect(func(attack: AttackDefinition) -> void: blows.append(attack.id))
	_run(_intent(Vector2.ZERO, true), 0.01)
	for press in 18:
		_run(_attack(), TICK)
		_run(Intent.new(), TICK)
	_run(Intent.new(), 0.3)
	check_equal(blows, [&"rama_leap"] as Array[StringName])
	check_equal(_actor.position.y, 0.0)
	_actor.free()


func _attack(is_held := false) -> Intent:
	var intent := _intent(Vector2.ZERO, false, true)
	intent.attack_held = is_held
	return intent


func _held() -> Intent:
	var intent := Intent.new()
	intent.attack_held = true
	return intent


func _rules() -> DodgeRules:
	return _catalog.balance.dodge


func _dodge(move := Vector2.ZERO) -> Intent:
	var intent := _intent(move)
	intent.dodge = true
	return intent


func _spawn() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_actor = Actor.new()
	_actor.setup(_catalog.characters[&"rama"], Battle.new(_catalog, BOUNDS), Controller.new())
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
