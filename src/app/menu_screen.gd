## A menu in front of a level, with a hero standing in it.
class_name MenuScreen
extends Node3D

const HERO_AT := Vector3(3.0, 0.0, 0.0)
const HERO_SPACING := 1.35
const CAMERA_AT := Vector3(4.35, 1.45, 5.6)
const CAMERA_TILT_DEGREES := -3.0
const VIEW_DEGREES := 34.0

var _catalog: DefinitionCatalog
var _level: LevelDefinition
var _hero: Actor
var _gathered: Array[StringName] = []


func _init(catalog: DefinitionCatalog, level: LevelDefinition, menu: ChoiceMenu) -> void:
	_catalog = catalog
	_level = level
	var scenery := (load(level.scenery) as PackedScene).instantiate() as Scenery
	scenery.build(level.length_metres, catalog.lighting[level.lighting])
	add_child(scenery)
	add_child(_camera())
	add_child(menu)


## For the end of the story, where several stand together. Call it before showing the screen.
func gather(heroes: Array[StringName]) -> void:
	_gathered = heroes


func _ready() -> void:
	for index in _gathered.size():
		var place := (index - (_gathered.size() - 1) / 2.0) * HERO_SPACING
		_hero = _factory().spawn(_gathered[index], self, HERO_AT + Vector3(place, 0.0, 0.0))
	if _hero == null:
		show_hero(_catalog.game.heroes[0])


func show_hero(hero: StringName) -> void:
	if _hero != null:
		if _hero.definition.id == hero:
			return
		_hero.queue_free()
	_hero = _factory().spawn(hero, self, HERO_AT)


## Each hero stands alone, in a battle of their own where nobody controls them.
func _factory() -> ActorFactory:
	var factory := ActorFactory.new(
		Battle.new(_catalog, LevelRun.walkable_area(_level)),
		{&"player": func(_character: CharacterDefinition) -> Controller: return Controller.new()})
	factory.actor_spawned.connect(func(actor: Actor) -> void:
		ModelView.new(_catalog.models[actor.definition.model]).attach_to(actor))
	return factory


func _camera() -> Camera3D:
	var camera := Camera3D.new()
	camera.position = CAMERA_AT
	camera.rotation_degrees.x = CAMERA_TILT_DEGREES
	camera.fov = VIEW_DEGREES
	return camera
