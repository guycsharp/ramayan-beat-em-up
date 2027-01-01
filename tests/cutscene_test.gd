extends TestSuite

const TICK := 1.0 / 60.0

var _catalog: DefinitionCatalog
var _run: LevelRun
var _hero: Actor
var _beaten: Actor
var _arriving: Actor
var _is_won := false


func _init() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	var level := _catalog.levels[&"golden_deer_trail"]
	level.encounters.assign(level.encounters.filter(
		func(encounter: EncounterDefinition) -> bool: return encounter.is_boss))
	var battle := Battle.new(_catalog, LevelRun.walkable_area(level))
	_run = LevelRun.new(level, ActorFactory.new(battle, ControllerTypes.creators()), 40.0)
	_run.hero_spawned.connect(func(hero: Actor) -> void: _hero = hero)
	_run.boss_appeared.connect(func(boss: Actor) -> void: _beaten = boss)
	_run.boss_changed.connect(func(_old: Actor, new: Actor, _scene: StringName) -> void:
		_arriving = new)
	_run.won.connect(func() -> void: _is_won = true)
	_run.start(&"rama")
	_hero.position.x = level.encounters[0].at_metres
	_run.advance(TICK)


func test_a_boss_turns_into_another_on_the_same_spot() -> void:
	_beaten.position.x = 62.0
	_kill(_beaten)
	check_equal(_arriving.definition.id, &"maricha")
	check(_arriving.is_boss, "magic could fell the new boss")
	check_near(_arriving.position.x, 62.0, 0.01)
	_run.free()


func test_the_level_is_won_only_after_the_second_shape() -> void:
	_kill(_beaten)
	_wait()
	check(not _is_won, "won with Maricha still standing")
	_kill(_arriving)
	_wait()
	check(_is_won, "not won after Maricha fell")
	_run.free()


func test_a_skipped_scene_leaves_everyone_where_it_would_have() -> void:
	_beaten.position.x = 64.0
	_kill(_beaten)
	_hero.position.x = _beaten.position.x - 1.0
	_arriving.hide()
	var camera := SideCamera.new()
	var player := _player(camera)
	var endings: Array[bool] = []
	player.finished.connect(func() -> void: endings.append(true))
	player._begin_next_step()
	player.advance(TICK)
	player.skip()
	check_equal(endings.size(), 1)
	check(not _beaten.visible and _arriving.visible, "the new shape is not the one that is seen")
	check_near(_beaten.position.x - _hero.position.x, 2.6, 0.01)
	player.free()
	camera.free()
	_run.free()


func test_whoever_is_struck_down_at_the_end_of_a_level_stays_down() -> void:
	var animations: Array[StringName] = []
	_hero.animation_requested.connect(
		func(animation: StringName, _seconds: float) -> void: animations.append(animation))
	var figure := StageFigure.of_actor(_hero)
	figure.play(&"knocked_down")
	figure.give_back(true)
	check_equal(animations, [&"knocked_down"] as Array[StringName])
	figure.give_back()
	check_equal(animations.back(), &"idle")
	_run.free()


func _player(camera: SideCamera) -> CutscenePlayer:
	var figures: Dictionary[StringName, StageFigure] = {
		CutsceneDefinition.HERO: StageFigure.of_actor(_hero),
		CutsceneDefinition.BEATEN: StageFigure.of_actor(_beaten),
		CutsceneDefinition.ARRIVING: StageFigure.of_actor(_arriving),
	}
	return CutscenePlayer.new(
		_catalog.cutscenes[&"deer_becomes_maricha"], figures, camera, _sounds(), "Skip",
		_catalog.screen_sizes[DefinitionCatalog.PHONE], 18.0)


func _sounds() -> SoundPlayer:
	var sounds := SoundPlayer.new()
	sounds.use(_catalog.sounds)
	return sounds


func _wait() -> void:
	for tick in 120:
		_run.advance(TICK)


func _kill(actor: Actor) -> void:
	var attack := AttackDefinition.new()
	attack.reaction = AttackDefinition.STAGGER
	actor.receive_hit(attack, 9999, 0.0)
