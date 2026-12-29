## Takes the pictures of the heroes for the menu, from their models:
##   godot --path . --fixed-fps 60 --script res://tools/menu_art/make_portraits.gd
extends SceneTree

const FOLDER := "res://assets/ui/portraits"
const PIXELS := 512
const SAVED_PIXELS := 256
const SECONDS_IN_IDLE := 0.4
## How much of the model's height the picture shows, from the top.
const SHARE := 0.62
const HEAD_ABOVE_MIDDLE := 0.02

var _heroes: Array[StringName] = []
var _catalog: DefinitionCatalog
var _view: SubViewport
var _frame := 0


func _initialize() -> void:
	_catalog = ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
	_heroes.assign(_catalog.game.heroes)
	DirAccess.make_dir_recursive_absolute(FOLDER)
	RenderingServer.global_shader_parameter_set(&"character_light", Color.WHITE)


func _process(_delta: float) -> bool:
	if _frame % 40 == 0:
		if _heroes.is_empty():
			return true
		_pose(_heroes[0])
	elif _frame % 40 == 39:
		var picture := _view.get_texture().get_image()
		picture.resize(SAVED_PIXELS, SAVED_PIXELS, Image.INTERPOLATE_LANCZOS)
		picture.save_png(FOLDER.path_join("%s.png" % _heroes.pop_front()))
		_view.queue_free()
	_frame += 1
	return false


func _pose(hero: StringName) -> void:
	var model := _catalog.models[_catalog.characters[hero].model]
	_view = SubViewport.new()
	_view.size = Vector2i(PIXELS, PIXELS)
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	var place := Node3D.new()
	_view.add_child(place)
	var body := ModelView.new(model)
	body.stand_on(place, false)
	body.play(&"idle")
	body.rotation.y = deg_to_rad(28.0)
	body.set_process(false)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var height := model.stand_in.height
	camera.size = height * SHARE
	_view.add_child(camera)
	camera.current = true
	# Someone who hovers is higher up than their height says, so the head decides.
	await process_frame
	await process_frame
	var skeleton := body.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var head := skeleton.global_transform * skeleton.get_bone_global_pose(
		skeleton.find_bone("Head")).origin
	camera.position = Vector3(head.x, head.y + height * HEAD_ABOVE_MIDDLE, 6.0)
