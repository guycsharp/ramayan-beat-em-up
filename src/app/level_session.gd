## Everything that exists while one level is being played, connected together.
class_name LevelSession
extends Node3D

signal won
signal lost
signal pause_wanted

const NAME_SECONDS := 1.8
const INTRO_SECONDS := 3.2
const MAGIC_NAME_SECONDS := 0.9
const DEFEAT_LINES: Dictionary[StringName, String] = {
	CharacterDefinition.YIELD: "%s yields",
	CharacterDefinition.FLEE: "%s flees",
}

var _catalog: DefinitionCatalog
var _level: LevelDefinition
var _hero: StringName
var _sounds: SoundPlayer
var _scenery: Scenery
var _followed: Actor
var _camera := SideCamera.new()
var _display := FightDisplay.new()
var _banner := Banner.new()
var _hit_pause: HitPause


func _init(
	catalog: DefinitionCatalog, level: LevelDefinition, hero: StringName, sounds: SoundPlayer
) -> void:
	_catalog = catalog
	_level = level
	_hero = hero
	_sounds = sounds
	_hit_pause = HitPause.new(catalog.balance.hit_pause_seconds)


func _ready() -> void:
	_sounds.play_music(_level.music)
	_add_scenery()
	for node: Node in [_camera, _display, _banner, _hit_pause]:
		add_child(node)
	if TouchControls.are_needed():
		var touch := TouchControls.new()
		touch.pause_pressed.connect(pause_wanted.emit)
		add_child(touch)
	var battle := Battle.new(_catalog, LevelRun.walkable_area(_level))
	battle.projectile_launched.connect(func(projectile: Projectile) -> void:
		var look := (load(projectile.look) as PackedScene).instantiate() as ProjectileView
		look.attach_to(projectile))
	battle.magic_started.connect(_show_magic.bind(battle))
	var factory := ActorFactory.new(battle, ControllerTypes.creators())
	factory.actor_spawned.connect(_show_actor)
	_add_run(factory)
	_banner.announce(_level.display_name, _level.intro, INTRO_SECONDS)


func _process(_delta: float) -> void:
	if is_instance_valid(_followed):
		_scenery.hero_is_at(_followed.position.x)


## The pause menu needs the screen for itself.
func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED or what == NOTIFICATION_UNPAUSED:
		for layer: CanvasLayer in find_children("*", "CanvasLayer", false, false):
			layer.visible = what == NOTIFICATION_UNPAUSED


func announce(title: String, subtitle: String) -> void:
	_banner.announce(title, subtitle)


func _add_scenery() -> void:
	_scenery = (load(_level.scenery) as PackedScene).instantiate() as Scenery
	_scenery.build(_level.length_metres, _catalog.lighting[_level.lighting])
	add_child(_scenery)


func _add_run(factory: ActorFactory) -> void:
	var run := LevelRun.new(_level, factory, _catalog.balance.fruit_health)
	add_child(run)
	run.view_changed.connect(_camera.limit)
	run.boss_appeared.connect(_introduce_boss)
	run.wave_announced.connect(func(title: String) -> void:
		_banner.announce(title, "", NAME_SECONDS))
	run.fruit_placed.connect(_show_fruit)
	run.path_blocked.connect(_banner.hide_go)
	run.path_cleared.connect(func() -> void:
		_banner.show_go()
		_sounds.play(SoundDefinition.GO))
	run.won.connect(won.emit)
	run.lost.connect(lost.emit)
	run.hero_spawned.connect(_camera.follow)
	run.hero_spawned.connect(func(hero: Actor) -> void: _followed = hero)
	run.start(_hero)


func _show_actor(actor: Actor) -> void:
	var view := ModelView.new(_catalog.models[actor.definition.model])
	view.attach_to(actor, _scenery.has_ground)
	if _level.hero_wears != "" and actor.definition.team == CharacterDefinition.HEROES:
		view.wear((load(_level.hero_wears) as PackedScene).instantiate() as WornEffect)
	_display.watch(actor)
	FightSounds.listen_to(actor, _sounds)
	actor.damaged.connect(func(amount: int) -> void:
		DamageNumber.show_over(actor, amount)
		_hit_pause.play())
	actor.sped_up.connect(func() -> void: RallySparks.show_over(actor))
	actor.enraged.connect(func() -> void:
		RallySparks.show_over(actor)
		_camera.shake())
	actor.shook_ground.connect(func(reach_metres: float) -> void:
		GroundBurst.show_around(actor, reach_metres)
		_camera.shake())
	if DEFEAT_LINES.has(actor.definition.on_defeat):
		actor.died.connect(func() -> void:
			_banner.announce_in_fight(
				DEFEAT_LINES[actor.definition.on_defeat] % actor.definition.display_name, "",
				NAME_SECONDS))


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


func _introduce_boss(boss: Actor) -> void:
	_display.watch_boss(boss)
	_sounds.play_music(_catalog.sounds.boss_music)
	_sounds.play(SoundDefinition.BOSS)
	_banner.announce(boss.definition.display_name, "", NAME_SECONDS)
