## Plays one level to its end with the real keys: -- 1 to 25. The enemies hit softly, because this
## is about whether the level can be finished and not about how hard it is. With "beginner" after the
## number, a clumsy player must win it in the very easy mode, with its real numbers.
extends "res://tests/playing/playing_test.gd"

const ENEMY_DAMAGE := 0.3
const LONGEST_PLAY_SECONDS := 300.0
const TICKS_PER_SECOND := 60.0
const VERY_EASY := &"very_easy"
## How long the players wait from one strike to the next.
const STRIKE_TICKS := 12
const BEGINNER_STRIKE_TICKS := 60

var _is_beginner := OS.get_cmdline_user_args().has("beginner")
var _lowest_health := 1.0


func play() -> void:
	main._level_index = int(OS.get_cmdline_user_args()[0]) - 1
	main._mode = StoryMode.new()
	main._progress.has_practised = true
	if _is_beginner:
		main._catalog.game.difficulty = VERY_EASY
	else:
		main._catalog.balance.difficulty[main._catalog.game.difficulty].enemy_damage = ENEMY_DAMAGE
	main._start_level()
	var ticks := 0
	while not main._next_step.is_valid():
		_steer(ticks)
		ticks += 1
		if ticks > LONGEST_PLAY_SECONDS * TICKS_PER_SECOND:
			check(false, "level %d was not finished" % (main._level_index + 1))
			return
		await physics_frame
		_lowest_health = minf(_lowest_health, float(_hero().health.current) / _hero().health.maximum)
	check(_hero().health.is_alive(), "the hero fell")
	print("finished in %d seconds of play, lowest health %d%%" % [
		roundi(ticks / TICKS_PER_SECOND), roundi(_lowest_health * 100.0)])


## Walks to the nearest enemy and strikes. Uses magic as soon as it is worth it, but not as a
## beginner. Never dodges.
func _steer(tick: int) -> void:
	var hero := _hero()
	var foes := _actors(CharacterDefinition.ENEMIES).filter(
		func(actor: Actor) -> bool: return actor.health.is_alive())
	var is_worth_magic := foes.size() >= 2 or foes.any(func(foe: Actor) -> bool: return foe.is_boss)
	_hold(KEY_K, not _is_beginner and hero.magic.is_ready() and is_worth_magic and tick % 20 < 10)
	var move := Vector2.RIGHT
	var strikes := false
	if not foes.is_empty():
		foes.sort_custom(func(a: Actor, b: Actor) -> bool:
			return a.position.distance_to(hero.position) < b.position.distance_to(hero.position))
		var gap: Vector3 = foes[0].position - hero.position
		var is_near: bool = absf(gap.x) <= 1.1 + foes[0].definition.body_metres
		var looks_away := absf(gap.x) > 0.2 and signf(gap.x) != hero.facing
		strikes = is_near and not looks_away and tick % (BEGINNER_STRIKE_TICKS if _is_beginner else STRIKE_TICKS) < 4
		move.x = 0.0 if is_near and not looks_away else signf(gap.x)
		move.y = signf(gap.z) if absf(gap.z) > 0.2 else 0.0
	_hold(KEY_A, move.x < 0.0)
	_hold(KEY_D, move.x > 0.0)
	_hold(KEY_W, move.y < 0.0)
	_hold(KEY_S, move.y > 0.0)
	_hold(KEY_J, strikes)


func _hold(code: Key, is_held: bool) -> void:
	if Input.is_physical_key_pressed(code) == is_held:
		return
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = is_held
	Input.parse_input_event(event)


func _hero() -> Actor:
	return main._screen._run._hero


func _actors(team: StringName) -> Array[Node]:
	return main._screen._run.get_children().filter(func(node: Node) -> bool:
		return node is Actor and (node as Actor).definition.team == team)
