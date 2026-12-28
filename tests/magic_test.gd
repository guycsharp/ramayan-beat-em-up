extends TestSuite

const TICK := 1.0 / 60.0

var _battle: Battle
var _hero: Actor
var _friend: Actor
var _enemies: Array[Actor] = []


func _init() -> void:
	var catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_battle = Battle.new(catalog, Rect2(-10, -2, 20, 4))
	_hero = _spawn(&"rama", 0.0)
	_friend = _spawn(&"rama", 0.8)
	_enemies = [_spawn(&"rakshasa_grunt", 3.0), _spawn(&"rakshasa_archer", -4.0)]


func test_magic_needs_a_full_charge() -> void:
	_press(func(intent: Intent) -> void: intent.magic = true)
	check_equal(_hero.state_name, ActorState.IDLE)
	_free_actors()


func test_magic_defeats_every_enemy() -> void:
	_enemies[0].receive_hit(_battle.catalog.attacks[&"rama_slash_3"], 1, 0.0)
	_use_magic()
	for enemy in _enemies:
		check(not enemy.health.is_alive(), "%s is still standing" % enemy.name)
	check_equal(_hero.magic.amount, 0.0)
	_free_actors()


func test_magic_hurts_a_boss_but_never_defeats_it() -> void:
	var boss := _enemies[0]
	boss.is_boss = true
	_use_magic()
	check_equal(boss.health.current, 10)
	_use_magic()
	check_equal(boss.health.current, 1)
	_use_magic()
	check_equal(boss.health.current, 1)
	_free_actors()


func test_arrows_take_turns() -> void:
	var used: Array[StringName] = []
	_battle.magic_started.connect(func(_caster: Actor, magic: MagicDefinition) -> void:
		used.append(magic.id))
	for time in _hero.definition.magic.size() + 1:
		_use_magic()
	check_equal(used, _hero.definition.magic + [_hero.definition.magic[0]] as Array[StringName])
	_free_actors()


func test_hits_and_defeats_charge_the_magic() -> void:
	var rules := _battle.catalog.balance.magic
	_hero.magic.amount = 0.0
	_enemies[0].position.x = 1.0
	_enemies[0].health.current = 7
	_strike_once()
	check_equal(_hero.magic.amount, rules.charge_per_hit)
	_free_actors()


func test_heroes_cannot_hurt_each_other_with_a_sword() -> void:
	_strike_once()
	check_equal(_friend.health.current, _friend.health.maximum)
	_free_actors()


func test_heroes_cannot_hurt_each_other_with_an_arrow() -> void:
	var arrow := Projectile.new(
		_battle.catalog.attacks[&"rakshasa_arrow"], _hero.definition, 1, _battle)
	arrow.position = Vector3(0.0, 1.2, 0.0)
	for tick in 60:
		arrow.advance(TICK)
	check_equal(_friend.health.current, _friend.health.maximum)
	check(_enemies[0].health.current < _enemies[0].health.maximum, "the arrow missed the enemy")
	arrow.free()
	_free_actors()


func test_heroes_cannot_hurt_each_other_with_magic() -> void:
	_use_magic()
	check_equal(_friend.health.current, _friend.health.maximum)
	check_equal(_friend.state_name, ActorState.IDLE)
	_free_actors()


func _use_magic() -> void:
	_hero.magic.amount = _battle.catalog.balance.magic.full_charge
	_press(func(intent: Intent) -> void: intent.magic = true)
	check_equal(_hero.state_name, ActorState.MAGIC)
	check(not _hero.can_be_hit(), "the hero can be hit while using magic")
	for tick in 60 * 3:
		_hero.advance(Intent.new(), TICK)
	check_equal(_hero.state_name, ActorState.IDLE)


func _strike_once() -> void:
	_press(func(intent: Intent) -> void: intent.attack = true)
	for tick in 24:
		_hero.advance(Intent.new(), TICK)


func _press(choose: Callable) -> void:
	var intent := Intent.new()
	choose.call(intent)
	_hero.advance(intent, TICK)


func _spawn(id: StringName, x: float) -> Actor:
	var actor := Actor.new()
	actor.setup(_battle.catalog.characters[id], _battle, Controller.new())
	actor.position.x = x
	_battle.add(actor)
	actor.start()
	return actor


func _free_actors() -> void:
	for actor: Actor in [_hero, _friend] + _enemies:
		actor.free()
