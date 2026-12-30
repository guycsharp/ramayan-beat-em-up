## Somebody on the stage of a cutscene: a fighter of the level, a model or a painting.
class_name StageFigure
extends RefCounted

## Whoever lies like this at the end of a level stays down.
const LYING: Array[StringName] = [&"knocked_down", &"dead"]

var node: Node3D
var facing := 1

## Null for a fighter, who passes everything on to their own view, and for a painting.
var _view: ModelView
var _size := 1.0
## Whether they were only brought in for the scene.
var _leaves := false
var _last_animation := &""


static func of_actor(actor: Actor) -> StageFigure:
	var figure := StageFigure.new()
	figure.node = actor
	figure.facing = actor.facing
	return figure


## Something that belongs to the place.
static func of_prop(prop: Node3D) -> StageFigure:
	var figure := StageFigure.new()
	figure.node = prop
	return figure


static func of_member(member: CastMember, catalog: DefinitionCatalog) -> StageFigure:
	var figure := StageFigure.new()
	figure.node = Node3D.new()
	figure.node.visible = member.is_shown
	figure._leaves = true
	if member.model != &"":
		figure._view = ModelView.new(catalog.models[member.model])
		figure._view.stand_on(figure.node, member.place.y == 0.0)
		figure._view.play(&"idle")
	else:
		figure.node.add_child(_painting(member))
	figure.turn(member.facing)
	return figure


## Call before the scene moves them, and give_back when it is over.
func take_over() -> void:
	# Moved on every drawn frame, not in physics steps.
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


## A fighter goes back to fighting. Those who were only here for the scene leave.
func give_back(ends_level := false) -> void:
	if _leaves:
		node.queue_free()
	if node is not Actor:
		return
	resize(1.0)
	var stays_down := ends_level and _last_animation in LYING
	if (node as Actor).health.is_alive() and not stays_down:
		play(&"idle")
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	node.reset_physics_interpolation()


func play(animation: StringName, seconds := 0.0) -> void:
	_last_animation = animation
	if node is Actor:
		(node as Actor).show_animation(animation, seconds)
	elif _view != null:
		_view.play(animation, seconds)


func turn(direction: int) -> void:
	facing = direction
	if node is Actor:
		(node as Actor).face(direction)
	elif _view != null:
		_view.turn(direction)


func size() -> float:
	return _size


func resize(factor: float) -> void:
	_size = factor
	if node is Actor:
		(node as Actor).show_size(factor)
	else:
		node.scale = Vector3.ONE * factor


## A fighter goes no further than the fight lets them.
func reachable(place: Vector3) -> Vector3:
	if node is Actor and place.y <= 0.0:
		var bounds := (node as Actor).movement.bounds
		place.x = clampf(place.x, bounds.position.x, bounds.end.x)
	return place


static func _painting(member: CastMember) -> Sprite3D:
	var painting := Sprite3D.new()
	painting.texture = load(member.picture) as Texture2D
	painting.pixel_size = member.picture_metres / painting.texture.get_height()
	painting.offset.y = painting.texture.get_height() / 2.0
	painting.shaded = false
	return painting
