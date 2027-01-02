## Any hero, enemy or boss. It sends signals and never knows who is listening.
class_name Actor
extends Node3D

## seconds is how long the animation must take, or 0 for its natural length.
signal animation_requested(animation: StringName, seconds: float)
## direction is 1 for right and -1 for left.
signal faced(direction: int)
signal damaged(amount: int)
## A boss begins an attack that knocks down, so that there is time to get out of its way.
signal big_attack_began(attack: AttackDefinition)
## The moment an attack may land, whether or not it hits anyone.
signal struck_out(attack: AttackDefinition)
## Hit by an attack rather than by magic.
signal was_hit(attack: AttackDefinition)
signal died
## factor is how large the actor looks, where 1 is its normal size.
signal resized(factor: float)
## A drummer or another ally has spurred this one on.
signal sped_up
## A boss has lost most of their health, and fights harder from now on.
signal enraged
## The attack has shaken the ground this far on both sides.
signal shook_ground(reach_metres: float)
signal finished_dying
## direction is along the level and towards the camera, and seconds how long it takes.
signal dodged(direction: Vector2, seconds: float)

const MAGIC_PUSH_METRES := 0.8
## How long someone beaten stays before running away, and before running with their hands up.
const STAGGER_SECONDS := 0.5
const SURRENDER_SECONDS := 1.5

var definition: CharacterDefinition
var movement: MovementComponent
var health: HealthComponent
var combat: CombatComponent
var combo: ComboTracker
## Null for someone without.
var heavy_attack: AttackDefinition
var jump_attack: AttackDefinition
var magic: MagicCharge
## Magic fells everyone but a boss.
var is_boss := false
var facing := 1
var state_name: StringName

var _battle: Battle
var _controller: Controller
var _states: Dictionary[StringName, ActorState] = {}
var _hits_since_stagger := 0
var _safe_seconds_left := 0.0
var _is_enraged := false
var _speed_factor := 1.0
var _fast_seconds_left := 0.0
var _dodge_rest_left := 0.0


func setup(character: CharacterDefinition, battle: Battle, controller: Controller) -> void:
	definition = character
	name = String(character.id).to_pascal_case()
	_battle = battle
	_controller = controller
	var balance := battle.catalog.balance
	movement = MovementComponent.new(self, character, balance, battle.bounds)
	health = HealthComponent.new(battle.rules.starting_health(character))
	combat = CombatComponent.new(self, battle)
	# A player has to keep up a combo. For everyone else it is the order of their attacks.
	var is_hero := character.team == CharacterDefinition.HEROES
	combo = ComboTracker.new(
		battle.catalog.attacks_named(character.combo), balance.combo_window_seconds if is_hero else INF)
	heavy_attack = battle.catalog.attacks.get(character.heavy_attack)
	jump_attack = battle.catalog.attacks.get(character.jump_attack)
	magic = MagicCharge.new(battle.catalog.magic_for(character), balance.magic)
	_states = {
		ActorState.IDLE: IdleState.new(self),
		ActorState.WALK: WalkState.new(self),
		ActorState.JUMP: JumpState.new(self),
		ActorState.ATTACK: AttackState.new(self),
		ActorState.MAGIC: MagicState.new(self, battle),
		ActorState.DODGE: DodgeState.new(self, balance.dodge),
		ActorState.HURT: ReactionState.new(
			self, &"hurt", balance.hurt_seconds, ActorState.IDLE, true),
		ActorState.KNOCKED_DOWN: ReactionState.new(
			self, &"knocked_down", balance.knocked_down_seconds, ActorState.GET_UP, false),
		ActorState.GET_UP: ReactionState.new(
			self, &"get_up", balance.get_up_seconds, ActorState.IDLE, false),
		ActorState.DEAD: _defeated_state(character.on_defeat, balance.dead_seconds),
		ActorState.THROW: ThrowState.new(self),
		ActorState.HELD: HeldState.new(self),
		ActorState.THROWN: ThrownState.new(self, battle),
	}


## Call once listeners are connected, so that they hear the first animation.
func start() -> void:
	_change_state(ActorState.IDLE)


func _physics_process(delta: float) -> void:
	_fast_seconds_left = maxf(_fast_seconds_left - delta, 0.0)
	movement.speed_factor = _speed_factor if _fast_seconds_left > 0.0 else 1.0
	if _is_enraged:
		movement.speed_factor = maxf(movement.speed_factor, definition.fury.speed_factor)
	advance(_next_intent(delta), delta)


func advance(intent: Intent, delta: float) -> void:
	_safe_seconds_left = maxf(_safe_seconds_left - delta, 0.0)
	_dodge_rest_left = maxf(_dodge_rest_left - delta, 0.0)
	var next := _states[state_name].update(intent, delta)
	if next != &"":
		_change_state(next)


func can_be_hit() -> bool:
	return _safe_seconds_left <= 0.0 and _states[state_name].can_be_hit()


func can_dodge() -> bool:
	return _dodge_rest_left <= 0.0


func rest_after_dodge(seconds: float) -> void:
	_dodge_rest_left = seconds


## from_x is where along the level the hit came from.
func receive_hit(attack: AttackDefinition, damage: int, from_x: float) -> void:
	health.take(damage)
	damaged.emit(damage)
	was_hit.emit(attack)
	_grow_furious()
	if definition.team == CharacterDefinition.HEROES:
		_safe_seconds_left = _battle.catalog.balance.hero_safe_seconds
	_hits_since_stagger += 1
	if health.is_alive() and _hits_since_stagger < definition.hits_to_stagger:
		return
	_hits_since_stagger = 0
	face(from_x - position.x)
	movement.start_push(-facing * attack.knockback_metres)
	_change_state(_reaction_to(attack))
	if not health.is_alive():
		died.emit()


## Reaches everyone, also someone lying down. A boss is knocked over but never defeated by it.
func receive_magic(arrow: MagicDefinition, from_x: float) -> void:
	var damage := health.current
	if is_boss:
		damage = mini(roundi(arrow.boss_damage), health.current - 1)
	if damage <= 0:
		return
	health.take(damage)
	damaged.emit(damage)
	_grow_furious()
	face(from_x - position.x)
	movement.start_push(-facing * MAGIC_PUSH_METRES)
	_change_state(ActorState.KNOCKED_DOWN if health.is_alive() else ActorState.DEAD)
	if not health.is_alive():
		died.emit()


## Walks faster and attacks more often for a while.
func speed_up(factor: float, seconds: float) -> void:
	_speed_factor = factor
	_fast_seconds_left = seconds
	sped_up.emit()


func throw_someone(target: Actor, attack: AttackDefinition) -> void:
	(_states[ActorState.THROW] as ThrowState).seize(target, attack)
	_change_state(ActorState.THROW)


func be_held() -> void:
	_change_state(ActorState.HELD)


func be_thrown(thrower: Actor, attack: AttackDefinition) -> void:
	(_states[ActorState.THROWN] as ThrownState).launch(thrower, attack)
	_change_state(ActorState.THROWN)


## Whether only the shadow gives this one away. Attacking or being hurt breaks the spell.
func is_unseen() -> bool:
	if definition.unseen_beyond_metres <= 0.0 or state_name not in [ActorState.IDLE, ActorState.WALK]:
		return false
	return _battle.opponents_of(self).all(func(opponent: Actor) -> bool:
		return (ground_position().distance_to(opponent.ground_position())
			> definition.unseen_beyond_metres))


func ground_position() -> Vector2:
	return Vector2(position.x, position.z)


func show_animation(animation: StringName, seconds := 0.0) -> void:
	animation_requested.emit(animation, seconds)


func show_size(factor: float) -> void:
	resized.emit(factor)


func face(horizontal: float) -> void:
	var direction := int(signf(horizontal))
	if direction != 0 and direction != facing:
		facing = direction
		faced.emit(facing)


## Enemies start out of sight, and walk into the fight before they do anything else.
func _next_intent(delta: float) -> Intent:
	var way_in := movement.way_in()
	if way_in == 0:
		return _controller.next_intent(
			_battle.surroundings_of(self),
			_battle.rules.seconds_towards_attack(delta * movement.speed_factor, definition))
	var intent := Intent.new()
	intent.move.x = way_in
	return intent


func _grow_furious() -> void:
	var fury := definition.fury
	if (fury == null or _is_enraged or not health.is_alive()
			or health.current > health.maximum * fury.below_health_share):
		return
	_is_enraged = true
	combo.change_attacks(_battle.catalog.attacks_named(fury.combo))
	enraged.emit()


func _defeated_state(on_defeat: StringName, seconds: float) -> ActorState:
	match on_defeat:
		CharacterDefinition.FLEE:
			return FleeState.new(self, &"hurt", STAGGER_SECONDS, &"walk")
		CharacterDefinition.SURRENDER:
			return FleeState.new(self, &"yield", SURRENDER_SECONDS, &"run_off")
		CharacterDefinition.YIELD:
			return DeadState.new(self, &"yield", seconds)
	return DeadState.new(self, &"dead", seconds)


func _reaction_to(attack: AttackDefinition) -> StringName:
	if not health.is_alive():
		return ActorState.DEAD
	# Someone hit in the air has nothing to stand on.
	if attack.reaction == AttackDefinition.KNOCK_DOWN or position.y > 0.0:
		return ActorState.KNOCKED_DOWN
	return ActorState.HURT


func _change_state(next: StringName) -> void:
	state_name = next
	_states[next].enter()
