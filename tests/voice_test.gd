## The spoken lines of the scenes.
extends TestSuite

const LINE := &"cutscenes.ring_for_sita.line_1"

var _catalog := ConfigRepository.new("res://config", ControllerTypes.settings()).load_all().catalog
var _languages := Languages.new()
var _sounds := SoundPlayer.new()


func _init() -> void:
	_languages.use(_catalog.languages)
	_languages.speak(&"en")
	_sounds.use(_catalog.sounds)


func test_every_line_is_spoken_in_every_language() -> void:
	for language: StringName in _catalog.languages:
		for scene: CutsceneDefinition in _catalog.cutscenes.values():
			for step in scene.steps:
				if step.text_key != &"":
					var file := _catalog.sounds.voice_file(language, step.text_key)
					check(ResourceLoader.exists(file), "nobody speaks %s" % file)
	_sounds.free()


func test_a_line_takes_as_long_as_its_voice() -> void:
	check(_sounds.speak(LINE) > 2.0, "the line is not spoken")
	check_equal(_sounds.speak(&"cutscenes.nowhere.line_1"), 0.0)
	_sounds.set_voice_volume(0.0)
	check_equal(_sounds.speak(LINE), 0.0)
	_sounds.free()


func test_a_scene_waits_for_the_voice() -> void:
	var step := CutsceneStep.new()
	step.seconds = 1.0
	step.text_key = LINE
	var scene := CutsceneDefinition.new()
	scene.steps.assign([step])
	var camera := SideCamera.new()
	var player := CutscenePlayer.new(
		scene, {}, camera, _sounds, "Skip", _catalog.screen_sizes[DefinitionCatalog.PHONE], 1000.0)
	var endings: Array[bool] = []
	player.finished.connect(func() -> void: endings.append(true))
	player._begin_next_step()
	player.advance(_sounds.speak(LINE) - 0.1)
	check(endings.is_empty(), "the scene goes on before the voice has finished")
	player.advance(CutscenePlayer.BREATH_SECONDS + 0.2)
	check_equal(endings.size(), 1)
	player.free()
	camera.free()
	_sounds.free()


func test_the_volume_is_remembered() -> void:
	var file := "user://voice_test.json"
	var progress := SavedProgress.new(file)
	progress.voice_volume = 0.4
	progress.save()
	var again := SavedProgress.new(file)
	again.load_from_disk()
	check_near(again.voice_volume, 0.4, 0.001)
	DirAccess.remove_absolute(file)
	_sounds.free()
