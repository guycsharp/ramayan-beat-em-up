## Everything that exists while one level is being played, connected together.
class_name LevelSession
extends Node3D

signal won
signal lost

const NAME_SECONDS := 1.8
const MAGIC_NAME_SECONDS := 0.9

var _catalog: DefinitionCatalog
var _level: LevelDefinition
var _hero: StringName
var _camera := SideCamera.new()
var _display := FightDisplay.new()
var _banner := Banner.new()
var _hit_pause: HitPause


func _init(catalog: DefinitionCatalog, level: LevelDefinition, hero: StringName) -> void:
	_catalog = catalog
	_level = level
	_hero = hero
	_hit_pause = HitPause.new(catalog.balance.hit_pause_seconds)


func _ready() -> void:
	_add_scenery()
	for node: Node in [_camera, _display, _banner, _hit_pause]:
		add_child(node)
	var battle := Battle.new(_catalog, LevelRun.walkable_area(_level))
	battle.projectile_launched.connect(func(projectile: Projectile) -> void:
		var look := (load(projectile.look) as PackedScene).instantiate() as ProjectileView
		look.attach_to(projectile))
	battle.magic_started.connect(_show_magic.bind(battle))
	var factory := ActorFactory.new(battle, ControllerTypes.creators())
	factory.actor_spawned.connect(_show_actor)
	_add_run(factory)
	_banner.announce(_level.display_name, "", NAME_SECONDS)


func announce(title: String, subtitle: String) -> void:
	_banner.announce(title, subtitle)


func _add_scenery() -> void:
	var scenery := (load(_level.scenery) as PackedScene).instantiate() as Scenery
	scenery.build(_level.length_metres, _catalog.lighting[_level.lighting])
	add_child(scenery)


func _add_run(factory: ActorFactory) -> void:
	var run := LevelRun.new(_level, factory)
	add_child(run)
	run.view_changed.connect(_camera.limit)
	run.boss_appeared.connect(_introduce_boss)
	run.wave_announced.connect(func(title: String) -> void:
		_banner.announce(title, "", NAME_SECONDS))
	run.path_blocked.connect(_banner.hide_go)
	run.path_cleared.connect(_banner.show_go)
	run.won.connect(won.emit)
	run.lost.connect(lost.emit)
	run.hero_spawned.connect(_camera.follow)
	run.start(_hero)


func _show_actor(actor: Actor) -> void:
	ModelView.new(_catalog.models[actor.definition.model]).attach_to(actor)
	_display.watch(actor)
	actor.damaged.connect(func(amount: int) -> void:
		DamageNumber.show_over(actor, amount)
		_hit_pause.play())
	actor.sped_up.connect(func() -> void: RallySparks.show_over(actor))


func _show_magic(caster: Actor, magic: MagicDefinition, battle: Battle) -> void:
	var effect := (load(magic.effect) as PackedScene).instantiate() as MagicEffect
	effect.setup(caster, magic, battle.opponents_of(caster))
	effect.struck.connect(_camera.shake)
	add_child(effect)
	_banner.announce_in_fight(magic.display_name, magic.meaning, MAGIC_NAME_SECONDS)


func _introduce_boss(boss: Actor) -> void:
	_display.watch_boss(boss)
	_banner.announce(boss.definition.display_name, "", NAME_SECONDS)
