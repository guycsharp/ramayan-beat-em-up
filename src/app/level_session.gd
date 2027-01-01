## Everything that exists while one level is being played, connected together.
class_name LevelSession
extends Node3D

signal won
signal lost
signal pause_wanted
## The player has tried every move, or has skipped that.
signal practised
## Something that is felt in the hand.
signal felt(milliseconds: int)

const NAME_SECONDS := 1.8
const INTRO_SECONDS := 3.2
const PRAISE_SECONDS := 1.5
const MAGIC_NAME_SECONDS := 0.9
const DUST := Color("#b59c6c")
const MOVE_NAMES: Dictionary[StringName, StringName] = {
	ActorState.WALK: &"controls.move",
	ActorState.JUMP: &"controls.jump",
	ActorState.ATTACK: &"controls.attack",
	ActorState.DODGE: &"controls.dodge",
	ActorState.MAGIC: &"controls.magic",
}
const DEFEAT_LINES: Dictionary[StringName, String] = {
	CharacterDefinition.YIELD: "fight.yields",
	CharacterDefinition.FLEE: "fight.flees",
}

var _catalog: DefinitionCatalog
var _level: LevelDefinition
var _hero: StringName
var _sounds: SoundPlayer
## How many fights of the level were won in an earlier try.
var _fights_won: int
## Whether the level begins with a practice of the moves.
var _has_practice: bool
var _scenery: Scenery
var _followed: Actor
var _camera := SideCamera.new()
var _display: FightDisplay
var _banner := Banner.new()
var _hit_pause: HitPause
var _run: LevelRun
## Null while nobody is playing one.
var _cutscene: CutscenePlayer
## Null on a device without touch.
var _touch: TouchControls


func _init(
	catalog: DefinitionCatalog, level: LevelDefinition, hero: StringName, sounds: SoundPlayer,
	fights_won := 0, has_practice := false
) -> void:
	_catalog = catalog
	_level = level
	_hero = hero
	_sounds = sounds
	_fights_won = fights_won
	_has_practice = has_practice
	_display = FightDisplay.new(catalog.balance.fruit_below_health_share)
	_hit_pause = HitPause.new(catalog.balance.hit_pause_seconds)


func _ready() -> void:
	_sounds.play_music(_level.music)
	_add_scenery()
	for node: Node in [_camera, _display, _banner, _hit_pause]:
		add_child(node)
	if TouchControls.are_needed():
		_touch = TouchControls.new(_catalog.touch_layout)
		_touch.pause_pressed.connect(pause_wanted.emit)
		add_child(_touch)
		_camera.keep_clear_of_thumbs()
		_banner.keep_clear_of_thumbs()
	var battle := Battle.new(_catalog, LevelRun.walkable_area(_level))
	battle.projectile_launched.connect(func(projectile: Projectile) -> void:
		var look := (load(projectile.look) as PackedScene).instantiate() as ProjectileView
		look.attach_to(projectile))
	battle.magic_started.connect(_show_magic.bind(battle))
	var factory := ActorFactory.new(battle, ControllerTypes.creators())
	factory.actor_spawned.connect(_show_actor)
	_add_run(factory)
	if _fights_won > 0:
		return  # The hero has seen the beginning.
	_play_cutscene(_level.opening_scene, {}, func() -> void:
		var seconds := maxf(INTRO_SECONDS,
			Texts.reading_seconds(_level.intro, _catalog.balance.letters_per_second))
		_banner.announce(_level.display_name, _level.intro, seconds)
		if _has_practice:
			_begin_practice(seconds))


func _begin_practice(seconds_before: float) -> void:
	var practice := Practice.new(_followed, seconds_before)
	practice.step_began.connect(func(move: StringName) -> void:
		_banner.announce(practice_title(move), _how_to_move(move)))
	practice.finished.connect(func() -> void:
		practice.queue_free()
		_run.release()
		_banner.announce(Texts.of(&"fight.practised"), "", PRAISE_SECONDS)
		practised.emit())
	_run.hold()
	add_child(practice)


static func practice_title(move: StringName) -> String:
	return Texts.of(MOVE_NAMES[move])


func _how_to_move(move: StringName) -> String:
	if TouchControls.are_needed():
		return Texts.of(&"fight.practice", {"how": Texts.of(
			_catalog.touch_layout.changes.text_for_hand(&"controls.touch_move" \
				if move == ActorState.WALK else &"controls.touch_fight_how"))})
	var keys := ControlNames.of_moving(_catalog) if move == ActorState.WALK \
		else ControlNames.of_action(_catalog, move)
	return "%s\n%s" % [Texts.of(&"fight.practice", {"how": keys}), _skip_hint()]


func _process(_delta: float) -> void:
	if is_instance_valid(_followed):
		_scenery.hero_is_at(_followed.position.x)


## The pause menu needs the screen for itself.
func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED:
		_show_layers(func(_layer: CanvasLayer) -> bool: return false)
	elif what == NOTIFICATION_UNPAUSED:
		_show_layers_of_play()


## A cutscene has the screen for itself too.
func _show_layers_of_play() -> void:
	_show_layers(func(layer: CanvasLayer) -> bool: return _cutscene == null or layer == _cutscene)


func _show_layers(is_visible: Callable) -> void:
	for layer: CanvasLayer in find_children("*", "CanvasLayer", false, false):
		layer.visible = is_visible.call(layer)


func let_camera_shake(shakes: bool) -> void:
	_camera.shakes = shakes


## How many fights lie behind the hero, for another try from there.
func fights_won() -> int:
	return _run.fights_won()


## The last words of a level. Nothing is left to do for the buttons.
func announce(title: String, subtitle: String) -> void:
	if _touch != null:
		_touch.queue_free()
		_touch = null
	_banner.announce(title, subtitle)


func show_stars(earned: int) -> void:
	_banner.show_stars(earned)


## From 0 to 1.
func health_share() -> float:
	return _followed.health.current / float(_followed.health.maximum)


func _add_scenery() -> void:
	_scenery = (load(_level.scenery) as PackedScene).instantiate() as Scenery
	_scenery.build(_level.length_metres, _catalog.lighting[_level.lighting])
	add_child(_scenery)


func _add_run(factory: ActorFactory) -> void:
	_run = LevelRun.new(_level, factory, _catalog.balance.fruit_health,
		_catalog.balance.fruit_below_health_share)
	add_child(_run)
	_run.view_changed.connect(_camera.limit)
	_run.boss_appeared.connect(_introduce_boss)
	_run.wave_announced.connect(func(title_key: StringName) -> void:
		_banner.announce(Texts.of(title_key), "", NAME_SECONDS))
	_run.fruit_placed.connect(_show_fruit)
	_run.path_blocked.connect(_banner.hide_go)
	_run.path_cleared.connect(func() -> void:
		_banner.show_go()
		_sounds.play(SoundDefinition.GO))
	_run.boss_changed.connect(_on_boss_changed)
	_run.boss_beaten.connect(func(beaten: Actor, scene: StringName) -> void:
		_play_cutscene(scene, {CutsceneDefinition.BEATEN: beaten}, func() -> void: pass))
	_run.won.connect(func() -> void: _play_cutscene(_level.closing_scene, {}, won.emit, true))
	_run.lost.connect(lost.emit)
	_run.hero_spawned.connect(_camera.follow)
	_run.hero_spawned.connect(func(hero: Actor) -> void:
		hero.damaged.connect(func(_amount: int) -> void:
			felt.emit(_catalog.touch_layout.hit_milliseconds)))
	_camera.shaken.connect(func() -> void: felt.emit(_catalog.touch_layout.shake_milliseconds))
	_run.hero_spawned.connect(func(hero: Actor) -> void: _followed = hero)
	if _touch != null:
		_run.hero_spawned.connect(_touch.watch)
	_run.start(_hero, _fights_won)


func _show_actor(actor: Actor) -> void:
	var view := ModelView.new(_catalog.models[actor.definition.model])
	view.attach_to(actor, _scenery.has_ground)
	if _level.hero_flies and actor.definition.team == CharacterDefinition.HEROES:
		view.fly()
	if _level.hero_wears != "" and actor.definition.team == CharacterDefinition.HEROES:
		view.wear((load(_level.hero_wears) as PackedScene).instantiate() as WornEffect)
	_display.watch(actor)
	FightSounds.listen_to(actor, _sounds)
	actor.damaged.connect(func(amount: int) -> void:
		DamageNumber.show_over(actor, amount)
		_hit_pause.play())
	actor.big_attack_began.connect(func(attack: AttackDefinition) -> void:
		AttackWarning.show_for(actor, attack, _scenery.has_ground,
			_catalog.models[actor.definition.model].stand_in.height))
	actor.dodged.connect(func(direction: Vector2, _seconds: float) -> void:
		DodgeDust.show_behind(actor, direction))
	actor.sped_up.connect(func() -> void: RallySparks.show_over(actor))
	actor.enraged.connect(func() -> void:
		RallySparks.show_over(actor)
		_camera.shake())
	actor.shook_ground.connect(func(reach_metres: float) -> void:
		GroundBurst.show_around(actor, reach_metres)
		_camera.shake())
	actor.animation_requested.connect(func(animation: StringName, _seconds: float) -> void:
		if animation == &"run_off":
			_hide_dropped_weapon(actor))
	if DEFEAT_LINES.has(actor.definition.on_defeat):
		actor.died.connect(func() -> void:
			if not actor.is_boss:
				return
			_banner.announce_in_fight(
				Texts.of(DEFEAT_LINES[actor.definition.on_defeat],
					{"name": actor.definition.display_name}), "", NAME_SECONDS))


## The model lets go of it from one picture to the next.
func _hide_dropped_weapon(actor: Actor) -> void:
	var dust := MagicSparks.new(DUST, 0.5, 14)
	dust.position = actor.position + Vector3(0.0, 0.15, 0.4)
	add_child(dust)


func _show_fruit(fruit: Fruit) -> void:
	FruitView.new().attach_to(fruit)
	fruit.eaten.connect(DamageNumber.show_healed)
	fruit.eaten.connect(func(_by: Actor, _amount: int) -> void: _sounds.play(SoundDefinition.FRUIT))


func _show_magic(caster: Actor, magic: MagicDefinition, battle: Battle) -> void:
	var effect := (load(magic.effect) as PackedScene).instantiate() as MagicEffect
	effect.setup(caster, magic, battle.opponents_of(caster))
	effect.struck.connect(_camera.shake)
	effect.struck.connect(_sounds.play.bind(magic.sound))
	_sounds.play(SoundDefinition.MAGIC_BEGIN)
	add_child(effect)
	_banner.announce_in_fight(magic.display_name, magic.meaning, MAGIC_NAME_SECONDS)


func _on_boss_changed(beaten: Actor, arriving: Actor, scene: StringName) -> void:
	arriving.hide()
	_play_cutscene(
		scene, {CutsceneDefinition.BEATEN: beaten, CutsceneDefinition.ARRIVING: arriving},
		func() -> void:
			arriving.show()
			_introduce_boss(arriving))


## Lets the fight stand still, plays the scene, and calls what comes next. Goes straight on when
## there is no such scene or when it is about another hero.
func _play_cutscene(
	id: StringName, actors: Dictionary, next: Callable, ends_level := false
) -> void:
	var scene: CutsceneDefinition = _catalog.cutscenes.get(id)
	if scene == null or scene.needs_hero not in [&"", _hero]:
		next.call()
		return
	_run.process_mode = Node.PROCESS_MODE_DISABLED
	_cutscene = CutscenePlayer.new(
		scene, _figures_for(scene, actors), _camera, _sounds, _skip_hint(),
		_catalog.screen_sizes[Device.kind()], _catalog.balance.letters_per_second, ends_level)
	_cutscene.finished.connect(func() -> void:
		_cutscene.queue_free()
		_cutscene = null
		_show_layers_of_play()
		if not ends_level:
			_run.process_mode = Node.PROCESS_MODE_INHERIT
		next.call())
	add_child(_cutscene)
	_show_layers_of_play()


## The fighters it is about, and the cast, who stand around the first of them or the hero.
func _figures_for(scene: CutsceneDefinition, actors: Dictionary) -> Dictionary[StringName, StageFigure]:
	var figures: Dictionary[StringName, StageFigure] = {}
	figures[CutsceneDefinition.HERO] = StageFigure.of_actor(_followed)
	for role: StringName in actors:
		figures[role] = StageFigure.of_actor(actors[role])
	var middle: Node3D = _followed if actors.is_empty() else actors.values()[0]
	for role in scene.cast:
		figures[role] = StageFigure.of_member(scene.cast[role], _catalog)
		figures[role].node.position = scene.cast[role].place + Vector3(middle.position.x, 0.0, 0.0)
		add_child(figures[role].node)
	for prop in scene.props:
		figures[prop] = StageFigure.of_prop(_scenery.props[prop])
	return figures


func _skip_hint() -> String:
	if TouchControls.are_needed():
		return Texts.of(&"fight.skip")
	return Texts.of(&"fight.skip_key", {"keys": ControlNames.of_action(_catalog, &"confirm")})


func _introduce_boss(boss: Actor) -> void:
	_display.watch_boss(boss)
	_sounds.play_music(_catalog.sounds.boss_music)
	_sounds.play(SoundDefinition.BOSS)
	_banner.announce(boss.definition.display_name, "", NAME_SECONDS)
