extends TestSuite

const TICK := 1.0 / 60.0

var _catalog: DefinitionCatalog
var _battle: Battle
var _hero: Actor
var _boss: Actor


func _init() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_battle = Battle.new(_catalog, Rect2(-10, -2, 20, 4))
	_hero = _spawn(&"rama", 0.0)
	_boss = _spawn(&"kumbhakarna", 2.0)
	_boss.face(-1.0)


func test_a_shockwave_hits_on_both_sides() -> void:
	_boss.position.x = -2.0
	_shake_the_ground()
	check(_hero.health.is_hurt(), "someone behind was not hit")
	_free_actors()


func test_a_jump_avoids_a_shockwave() -> void:
	_hero.position.y = 0.8
	_shake_the_ground()
	check(not _hero.health.is_hurt(), "someone in the air was hit")
	_free_actors()


func test_a_charge_carries_the_attacker_forward() -> void:
	var buffalo := _spawn(&"buffalo", 5.0)
	buffalo.face(-1.0)
	var attack := Intent.new()
	attack.attack = true
	buffalo.advance(attack, TICK)
	for tick in 90:
		buffalo.advance(Intent.new(), TICK)
	var charge := _catalog.attacks[&"buffalo_charge"]
	check_near(buffalo.position.x, 5.0 - charge.lunge_metres, 0.3)
	buffalo.free()
	_free_actors()


func test_a_long_body_can_be_hit_at_its_head() -> void:
	var elephant := _spawn(&"war_elephant", 2.4)
	_boss.position.x = 8.0
	var attack := Intent.new()
	attack.attack = true
	_hero.advance(attack, TICK)
	for tick in 24:
		_hero.advance(Intent.new(), TICK)
	check(elephant.health.is_hurt(), "the elephant's head was out of reach")
	elephant.free()
	_free_actors()


func test_a_boss_warns_before_a_big_attack_only() -> void:
	var warned: Array[StringName] = []
	_boss.big_attack_began.connect(func(attack: AttackDefinition) -> void: warned.append(attack.id))
	_boss.is_boss = true
	var strike := Intent.new()
	strike.attack = true
	# A small swing, then the stamp, each broken off after its first moment.
	for attack in 2:
		_boss.advance(strike, 0.01)
		_boss.advance(Intent.new(), 5.0)
	check_equal(warned, [&"kumbhakarna_stamp"] as Array[StringName])
	_free_actors()


func test_the_warning_goes_when_the_attack_lands_or_is_broken_off() -> void:
	var stamp := _catalog.attacks[&"kumbhakarna_stamp"]
	var warning := AttackWarning.new(_boss, stamp, true)
	_boss.state_name = ActorState.ATTACK
	warning.advance(stamp.hit_from_seconds - 0.1)
	check(not warning.is_queued_for_deletion(), "the warning went too early")
	warning.advance(0.2)
	check(warning.is_queued_for_deletion(), "the warning stayed after the blow")
	warning.free()
	var broken_off := AttackWarning.new(_boss, stamp, true)
	_boss.state_name = ActorState.HURT
	broken_off.advance(0.1)
	check(broken_off.is_queued_for_deletion(), "the warning stayed without an attack")
	broken_off.free()
	_free_actors()


func test_a_boss_grows_furious_once() -> void:
	var count := [0]
	_boss.enraged.connect(func() -> void: count[0] += 1)
	var hit := _catalog.attacks[&"rama_slash_1"]
	_boss.receive_hit(hit, 10, 0.0)
	check_equal(count[0], 0)
	_boss.receive_hit(hit, roundi(_boss.health.maximum * 0.7), 0.0)
	_boss.receive_hit(hit, 1, 0.0)
	check_equal(count[0], 1)
	check_equal(_boss.combo.take_next_attack().id, _boss.definition.fury.combo[0])
	_free_actors()


func test_several_projectiles_fly_side_by_side() -> void:
	var flying: Array[Projectile] = []
	_battle.projectile_launched.connect(func(projectile: Projectile) -> void: flying.append(projectile))
	var parent := Node3D.new()
	var ravana := _spawn(&"ravana", 6.0)
	parent.add_child(ravana)
	ravana.combat.start_attack(_catalog.attacks[&"ravana_arrows"])
	ravana.combat.strike()
	ravana.combat.strike()
	check_equal(flying.size(), 5)
	check_near(flying[1].position.z - flying[0].position.z, ProjectileDelivery.SPACING, 0.001)
	parent.free()
	_free_actors()


func test_a_beaten_boss_who_flees_runs_out_of_the_fight() -> void:
	var sumali := _spawn(&"sumali", 2.0)
	var gone := [false]
	sumali.finished_dying.connect(func() -> void: gone[0] = true)
	sumali.receive_hit(_catalog.attacks[&"rama_slash_1"], sumali.health.current, 0.0)
	check(not sumali.can_be_hit(), "can still be hit")
	for tick in 240:
		sumali.advance(Intent.new(), TICK)
	check(gone[0], "never left")
	check(sumali.position.x > _battle.bounds.end.x, "ran the wrong way or not far enough")
	sumali.free()
	_free_actors()


func test_a_hero_can_be_seized_and_thrown() -> void:
	var ayomukhi := _spawn(&"ayomukhi", 1.4)
	ayomukhi.face(-1.0)
	ayomukhi.combat.start_attack(_catalog.attacks[&"ayomukhi_seize"])
	ayomukhi.combat.strike()
	check_equal(_hero.state_name, ActorState.HELD)
	for tick in 240:
		ayomukhi.advance(Intent.new(), TICK)
		_hero.advance(Intent.new(), TICK)
	check(_hero.health.is_hurt(), "landed unhurt")
	check_equal(_hero.position.y, 0.0)
	check_equal(_hero.state_name, ActorState.IDLE)
	ayomukhi.free()
	_free_actors()


func test_a_hidden_fighter_shows_when_near() -> void:
	var hidden := _spawn(&"invisible_fighter", 5.0)
	check(hidden.is_unseen(), "can be seen from afar")
	hidden.position.x = 1.5
	check(not hidden.is_unseen(), "cannot be seen from nearby")
	hidden.free()
	_free_actors()


func test_fruit_heals_a_hurt_hero_only() -> void:
	var fruit := Fruit.new(_hero, 40.0)
	fruit.advance()
	check(not fruit.is_queued_for_deletion(), "eaten without need")
	_hero.health.take(50)
	fruit.advance()
	check_equal(_hero.health.current, 90)
	fruit.advance()
	check_equal(_hero.health.current, 90)
	fruit.free()
	_free_actors()


func _shake_the_ground() -> void:
	_boss.combat.start_attack(_catalog.attacks[&"kumbhakarna_stamp"])
	_boss.combat.strike()


func _spawn(id: StringName, x: float) -> Actor:
	var actor := Actor.new()
	actor.setup(_catalog.characters[id], _battle, Controller.new())
	actor.position.x = x
	_battle.add(actor)
	actor.start()
	return actor


func _free_actors() -> void:
	_hero.free()
	_boss.free()
