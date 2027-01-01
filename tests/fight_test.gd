extends TestSuite

const TICK := 1.0 / 60.0

var _battle: Battle
var _hero: Actor
var _enemy: Actor
var _ai: Controller


func _init() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_battle = Battle.new(catalog, Rect2(-10, -2, 20, 4))
	_hero = _spawn(&"rama", 0.0)
	_enemy = _spawn(&"rakshasa_grunt", 1.0)
	_ai = SurroundAndStrikeController.new(_enemy.definition)


func test_a_swing_hits_once() -> void:
	_press_attack()
	_run_hero(0.4)
	check_equal(_enemy.health.current, 24)
	check_equal(_enemy.state_name, ActorState.HURT)
	_free_actors()


func test_a_swing_misses_beyond_its_reach() -> void:
	_enemy.position.x = 1.6
	_press_attack()
	_run_hero(0.4)
	check_equal(_enemy.health.current, 30)
	_free_actors()


func test_a_swing_misses_in_another_lane() -> void:
	_enemy.position.z = 0.7
	_press_attack()
	_run_hero(0.4)
	check_equal(_enemy.health.current, 30)
	_free_actors()


func test_a_swing_misses_behind_the_attacker() -> void:
	_enemy.position.x = -1.0
	_press_attack()
	_run_hero(0.4)
	check_equal(_enemy.health.current, 30)
	_free_actors()


func test_a_hit_pushes_the_target_back_by_the_configured_distance() -> void:
	_hit_enemy(&"rama_slash_1", 1)
	_run_enemy(1.0)
	check_near(_enemy.position.x, 1.3, 0.001)
	_free_actors()


func test_knocked_down_cannot_be_hit_until_standing() -> void:
	_hit_enemy(&"rama_slash_3", 1)
	check_equal(_enemy.state_name, ActorState.KNOCKED_DOWN)
	check(not _enemy.can_be_hit(), "can be hit while lying down")
	_run_enemy(1.1)
	check_equal(_enemy.state_name, ActorState.GET_UP)
	_run_enemy(0.5)
	check_equal(_enemy.state_name, ActorState.IDLE)
	check(_enemy.can_be_hit(), "cannot be hit after getting up")
	_free_actors()


func test_a_hit_in_the_air_knocks_down_and_lands() -> void:
	_enemy.position.y = 1.0
	_hit_enemy(&"rama_slash_1", 1)
	check_equal(_enemy.state_name, ActorState.KNOCKED_DOWN)
	_run_enemy(0.5)
	check_equal(_enemy.position.y, 0.0)
	_free_actors()


func test_dies_once_at_zero_health() -> void:
	var events: Array[String] = []
	_enemy.died.connect(func() -> void: events.append("died"))
	_enemy.finished_dying.connect(func() -> void: events.append("finished"))
	_hit_enemy(&"rama_slash_1", 999)
	_run_enemy(5.0)
	check_equal(events, ["died", "finished"] as Array[String])
	check_equal(_battle.opponents_of(_hero).size(), 0)
	_free_actors()


func test_enemy_walks_up_and_hurts_the_hero() -> void:
	_enemy.position = Vector3(6, 0, 1.5)
	for tick in 60 * 6:
		_enemy.advance(_ai.next_intent(_battle.surroundings_of(_enemy), TICK), TICK)
		_run_hero(TICK)
	check(_hero.health.current < 100, "the hero was never hit")
	check(_enemy.position.x > _hero.position.x, "the enemy walked through the hero")
	_free_actors()


func test_enemy_goes_round_when_an_ally_has_the_near_side() -> void:
	var ally := _spawn(&"rakshasa_grunt", 1.2)
	_enemy.position.x = 4.0
	for tick in 60 * 6:
		_enemy.advance(_ai.next_intent(_battle.surroundings_of(_enemy), TICK), TICK)
	check(_enemy.position.x < _hero.position.x, "both enemies are on the same side")
	ally.free()
	_free_actors()


func test_enemies_do_not_stand_inside_a_hero_at_the_edge() -> void:
	_hero.position.x = 10.0
	_enemy.position.x = 9.9
	for tick in 60 * 4:
		_enemy.advance(_ai.next_intent(_battle.surroundings_of(_enemy), TICK), TICK)
	check(_enemy.position.x < 9.0, "the enemy stands inside the hero")
	_free_actors()


func test_a_boss_only_flinches_on_every_fourth_hit() -> void:
	var boss := _spawn(&"viradha", 1.0)
	var states: Array[StringName] = []
	for hit in 4:
		boss.receive_hit(_battle.catalog.attacks[&"rama_slash_1"], 1, 0.0)
		states.append(boss.state_name)
	check_equal(states, [&"idle", &"idle", &"idle", &"hurt"] as Array[StringName])
	boss.free()
	_free_actors()


func test_a_boss_uses_all_its_attacks_in_turn() -> void:
	var boss := _spawn(&"viradha", 1.0)
	var intent := Intent.new()
	intent.attack = true
	var used: Array[StringName] = []
	boss.animation_requested.connect(func(animation: StringName, _seconds: float) -> void:
		if animation.begins_with("attack"):
			used.append(animation))
	for attack in 2:
		boss.advance(intent, TICK)
		_run(boss, 3.0)
	check_equal(used, [&"attack_1", &"attack_2"] as Array[StringName])
	boss.free()
	_free_actors()


func test_a_drummer_makes_allies_faster_but_not_the_hero() -> void:
	var drummer := _spawn(&"rakshasa_drummer", 3.0)
	var intent := Intent.new()
	intent.attack = true
	var fast: Array[Actor] = []
	for actor: Actor in [_hero, _enemy]:
		actor.sped_up.connect(func() -> void: fast.append(actor))
	drummer.advance(intent, TICK)
	_run(drummer, 1.0)
	check_equal(fast, [_enemy] as Array[Actor])
	drummer.free()
	_free_actors()


func test_a_hero_is_safe_for_a_moment_after_a_hit() -> void:
	var club := _battle.catalog.attacks[&"rakshasa_club_swing"]
	_hero.receive_hit(club, 5, 1.0)
	_run_hero(_battle.catalog.balance.hurt_seconds + 0.1)
	check_equal(_hero.state_name, ActorState.IDLE)
	check(not _hero.can_be_hit(), "the hero can already be hit again")
	_run_hero(_battle.catalog.balance.hero_safe_seconds)
	check(_hero.can_be_hit(), "the hero stays safe for ever")
	_free_actors()


func test_a_thrown_enemy_lands_far_off_and_knocks_over_another() -> void:
	var thrower := _spawn(&"jambavan", -1.0)
	var other := _spawn(&"rakshasa_grunt", 3.0)
	_enemy.position.x = 0.0
	thrower.combat.start_attack(_battle.catalog.attacks[&"jambavan_throw"])
	thrower.combat.strike()
	check_equal(_enemy.state_name, ActorState.HELD)
	for tick in 60 * 2:
		for actor: Actor in [thrower, _enemy, other]:
			actor.advance(Intent.new(), TICK)
	check_equal(_enemy.position.y, 0.0)
	check(_enemy.position.x > 2.0, "the enemy was not thrown far")
	check(_enemy.health.current < _enemy.health.maximum, "the thrown enemy is not hurt")
	check(other.health.current < other.health.maximum, "the other enemy is not hurt")
	check_equal(thrower.state_name, ActorState.IDLE)
	thrower.free()
	other.free()
	_free_actors()


func test_an_arrow_hits_the_hero() -> void:
	check_equal(_fly_arrow_at_hero(0.0), 94)


func test_an_arrow_can_be_jumped_over() -> void:
	check_equal(_fly_arrow_at_hero(1.0), 100)


func test_every_hero_hits_the_enemy_in_front_from_a_jump() -> void:
	for id in _battle.catalog.game.heroes:
		for seconds_before: float in [0.05, 0.2, 0.3]:
			var hero := _spawn(id, 0.0)
			_enemy.position = Vector3(1.3, 0.0, 0.0)
			_enemy.health.current = _enemy.health.maximum
			_enemy.state_name = ActorState.IDLE
			_enemy._change_state(ActorState.IDLE)
			var flying: Array[Projectile] = []
			var keep := func(projectile: Projectile) -> void: flying.append(projectile)
			_battle.projectile_launched.connect(keep)
			var holder := Node3D.new()
			holder.add_child(hero)
			var jump := Intent.new()
			jump.jump = true
			hero.advance(jump, TICK)
			_run(hero, seconds_before)
			var attack := Intent.new()
			attack.attack = true
			hero.advance(attack, TICK)
			for tick in 60:
				hero.advance(Intent.new(), TICK)
				for projectile in flying:
					projectile.advance(TICK)
			check(_enemy.health.is_hurt(), "%s misses after %s seconds" % [id, seconds_before])
			_battle.projectile_launched.disconnect(keep)
			_battle.remove(hero)
			holder.free()
	_free_actors()


func test_what_is_thrown_from_a_jump_comes_down_to_the_enemy() -> void:
	var sita := _spawn(&"sita", -3.0)
	sita.position.y = 1.2
	var thrown: Array[Projectile] = []
	_battle.projectile_launched.connect(func(projectile: Projectile) -> void: thrown.append(projectile))
	var holder := Node3D.new()
	holder.add_child(sita)
	sita.combat.start_attack(_battle.catalog.attacks[&"sita_leap"])
	sita.combat.strike()
	check_equal(thrown.size(), 1)
	check(thrown[0].position.y > 2.0, "it does not start in the thrower's hand")
	for tick in 8:
		thrown[0].advance(TICK)
	check_near(thrown[0].position.y, Projectile.FLIGHT_HEIGHT, 0.01)
	_battle.remove(sita)
	holder.free()
	_free_actors()


## Returns the hero's health after an arrow has flown through, or into, the hero.
func _fly_arrow_at_hero(height: float) -> int:
	_hero.position.y = height
	var attack := _battle.catalog.attacks[&"rakshasa_arrow"]
	var arrow := Projectile.new(attack, _enemy.definition, -1, _battle)
	arrow.position = Vector3(4, 1.2, 0)
	for tick in 90:
		arrow.advance(TICK)
	var health := _hero.health.current
	arrow.free()
	_free_actors()
	return health


func _spawn(id: StringName, x: float) -> Actor:
	var actor := Actor.new()
	actor.setup(_battle.catalog.characters[id], _battle, Controller.new())
	actor.position.x = x
	_battle.add(actor)
	actor.start()
	return actor


func _hit_enemy(attack_id: StringName, damage: int) -> void:
	_enemy.receive_hit(_battle.catalog.attacks[attack_id], damage, _hero.position.x)


func _press_attack() -> void:
	var intent := Intent.new()
	intent.attack = true
	_hero.advance(intent, TICK)


func _run_hero(seconds: float) -> void:
	_run(_hero, seconds)


func _run_enemy(seconds: float) -> void:
	_run(_enemy, seconds)


func _run(actor: Actor, seconds: float) -> void:
	for tick in roundi(seconds / TICK):
		actor.advance(Intent.new(), TICK)


func _free_actors() -> void:
	_hero.free()
	_enemy.free()


func test_no_ordinary_enemy_dies() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	for level: LevelDefinition in catalog.levels.values():
		for encounter in level.encounters:
			var helpers := encounter.characters.slice(1 if encounter.is_boss else 0)
			for character in helpers:
				check(catalog.characters[character].on_defeat != CharacterDefinition.DIE,
					"%s dies in %s" % [character, level.id])
