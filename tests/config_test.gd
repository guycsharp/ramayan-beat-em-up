extends TestSuite

const PROJECT_CONFIG := "res://config"
const TEST_CONFIG := "user://test_config"


func test_project_config_is_valid() -> void:
	var result := _repository(PROJECT_CONFIG).load_all()
	check_equal(result.errors, [] as Array[String])
	check_equal(result.catalog.languages[&"en"].texts[&"characters.rama.name"], "Rama")


func test_the_share_of_health_for_dropped_fruit_is_loaded() -> void:
	check_near(_repository("res://config").load_all().catalog.balance.fruit_below_health_share, 0.33, 0.001)


func test_changed_damage_is_loaded() -> void:
	_copy_with("attacks/rama.json", "\"damage\": 8", "\"damage\": 21")
	check_equal(_load_copy().catalog.attacks[&"rama_slash_1"].damage, 21.0)


func test_misspelled_field_is_reported() -> void:
	_copy_with("characters/rama.json", "walk_speed", "wlak_speed")
	_check_errors([
		"characters/rama.json: stats.walk_speed is missing",
		"characters/rama.json: stats.wlak_speed is not a known field",
	])


func test_text_in_place_of_number_is_reported() -> void:
	_copy_with("attacks/rama.json", "\"damage\": 8", "\"damage\": \"lots\"")
	_check_errors(["attacks/rama.json: rama_slash_1.damage must be a number"])


func test_unknown_attack_is_reported() -> void:
	_copy_with("characters/rama.json", "rama_slash_2", "rama_slsh_2")
	_check_errors([
		"characters/rama.json: combo names \"rama_slsh_2\", which is not in config/attacks",
	])


func test_every_hero_has_a_heavy_blow_and_an_attack_in_the_air() -> void:
	var catalog := _repository("res://config").load_all().catalog
	for id in catalog.game.heroes:
		var hero := catalog.characters[id]
		check(catalog.attacks.has(hero.heavy_attack), "%s has no heavy blow" % id)
		check(catalog.attacks.has(hero.jump_attack), "%s has no attack in the air" % id)


func test_unknown_heavy_attack_is_reported() -> void:
	_copy_with("characters/rama.json", "\"heavy_attack\": \"rama_heavy\"", "\"heavy_attack\": \"rama_hevy\"")
	_check_errors([
		"characters/rama.json: combo names \"rama_hevy\", which is not in config/attacks"])


func test_unknown_music_is_reported() -> void:
	_copy_with("levels/lake_pampa.json", "\"music\": \"river\"", "\"music\": \"rivr\"")
	_check_errors(["levels/lake_pampa.json: music names \"rivr\", which is not in sounds.json"])


func test_missing_effect_is_reported() -> void:
	_copy_with("sounds.json", "\"hit_pierce\"", "\"hit_pirce\"")
	_check_errors(["sounds.json: effects needs at least one file for \"hit_pierce\""])


func test_unknown_magic_is_reported() -> void:
	_copy_with("characters/lakshmana.json", "\"varunastra\"", "\"varunstra\"")
	_check_errors([
		"characters/lakshmana.json: magic names \"varunstra\", which is not in config/magic",
	])


func test_unknown_model_is_reported() -> void:
	_copy_with("characters/rama.json", "\"model\": \"rama\"", "\"model\": \"ram\"")
	_check_errors(["characters/rama.json: model names \"ram\", which is not in config/models"])


func test_unknown_controller_is_reported() -> void:
	_copy_with("characters/rama.json", "\"player\"", "\"plyer\"")
	_check_errors([
		"characters/rama.json: controller.type is \"plyer\", but the choices are: player, surround_and_strike, keep_distance_and_shoot, "
		+ "rally_allies",
	])


func test_unknown_reaction_is_reported() -> void:
	_copy_with("attacks/rama.json", "knock_down", "explode")
	_check_errors([
		"attacks/rama.json: rama_slash_3.reaction is \"explode\", but the choices are: stagger, knock_down",
	])


func test_missing_enemy_setting_is_reported() -> void:
	_copy_with("characters/rakshasa_grunt.json", ",\n    \"attack_every_seconds\": 1.8", "")
	_check_errors(["characters/rakshasa_grunt.json: controller.attack_every_seconds is missing"])


## A player who moves up to the next difficulty must not suddenly lose everything.
func test_no_step_between_two_difficulties_is_a_big_jump() -> void:
	var levels := _repository(PROJECT_CONFIG).load_all().catalog.balance.difficulty
	var names: Array[StringName] = [&"very_easy", &"easy", &"normal", &"hard"]
	for step in names.size() - 1:
		var growth := _danger(levels[names[step + 1]]) / _danger(levels[names[step]])
		check(growth > 1.0, "%s is not harder than %s" % [names[step + 1], names[step]])
		check(growth < 4.0, "%s is %.1f times as dangerous as %s" % [
			names[step + 1], growth, names[step]])


func test_unknown_difficulty_is_reported() -> void:
	_copy_with("game.json", "normal", "nightmare")
	_check_errors(["game.json: difficulty names \"nightmare\", which is not in balance.json"])


func test_unknown_story_hero_is_reported() -> void:
	_copy_with("levels/dandaka_forest.json", "\"story_hero\": \"rama\"", "\"story_hero\": \"ram\"")
	_check_errors(["levels/dandaka_forest.json: story_hero names \"ram\", "
		+ "which is not in the heroes of game.json"])


func test_unknown_enemy_in_a_level_is_reported() -> void:
	_copy_with("levels/dandaka_forest.json", "\"viradha\"", "\"virada\"")
	_check_errors(["levels/dandaka_forest.json: \"virada\" is not in config/characters"])


func test_mistake_in_a_wave_names_the_wave() -> void:
	_copy_with("levels/dandaka_forest.json", "\"at_metres\": 24", "\"at_metres\": 240")
	_check_errors([
		"levels/dandaka_forest.json: waves[2].at_metres is 240.0, but must be from 0.0 to 74.0",
	])


func test_unknown_level_in_the_campaign_is_reported() -> void:
	_copy_with("campaign.json", "dandaka_forest", "dandaka")
	_check_errors(["campaign.json: levels names \"dandaka\", which is not in config/levels"])


func test_missing_animation_is_reported() -> void:
	_copy_with("models/rama.json", "\"attack_3\": \"attack_3\"", "\"other\": \"other\"")
	_check_errors(["models/rama.json: animations has no \"attack_3\", which rama needs"])


func test_hit_after_the_attack_ends_is_reported() -> void:
	_copy_with("attacks/rama.json", "\"hit_to_seconds\": 0.34", "\"hit_to_seconds\": 3.4")
	_check_errors([
		"attacks/rama.json: rama_slash_3.hit_to_seconds is later than duration_seconds",
	])


func test_unknown_key_is_reported() -> void:
	_copy_with("controls.json", "\"Space\"", "\"Spce\"")
	_check_errors(["controls.json: jump names \"Spce\", which is not a key"])


func test_touch_button_without_an_action_is_reported() -> void:
	_copy_with("touch_controls.json", "\"jump\"", "\"jmp\"")
	_check_errors(["touch_controls.json: buttons.jmp is not an action; "
		+ "the choices are: attack, jump, magic, dodge"])


func test_the_lengths_of_the_vibration_are_loaded() -> void:
	var layout := _repository("res://config").load_all().catalog.touch_layout
	check(layout.hit_milliseconds > 0, "no vibration for a hit")
	check(layout.shake_milliseconds > layout.hit_milliseconds, "a shake is no stronger than a hit")


func test_missing_touch_icon_is_reported() -> void:
	_copy_with("touch_controls.json", "touch/jump.svg", "touch/leap.svg")
	_check_errors(["touch_controls.json: the picture res://assets/ui/touch/leap.svg is missing"])


func test_text_in_place_of_true_or_false_is_reported() -> void:
	_copy_with("screen_sizes.json", "\"made_for_touch\": true", "\"made_for_touch\": \"yes\"")
	_check_errors(["screen_sizes.json: phone.made_for_touch must be true or false"])


func test_impossible_smoothing_is_reported() -> void:
	_copy_with("graphics.json", "\"smooth_edges\": 2, \"pictures_per_second\": 60",
		"\"smooth_edges\": 3, \"pictures_per_second\": 60")
	_check_errors(["graphics.json: phone.smooth_edges must be 0, 2, 4 or 8"])


func test_unknown_gamepad_button_is_reported() -> void:
	_copy_with("gamepad.json", "\"X\"", "\"Q\"")
	_check_errors(["gamepad.json: attack names \"Q\", which is not a button"])


func test_broken_json_names_the_file_and_line() -> void:
	_copy_with("balance.json", "\"minimum_damage\": 1,", "\"minimum_damage\": 1")
	var errors := _load_copy().errors
	check(errors.size() == 1 and errors[0].begins_with("balance.json: line 4:"), str(errors))


## How much an enemy takes from the player in the same time.
func _danger(difficulty: DifficultyDefinition) -> float:
	return difficulty.enemy_damage * difficulty.enemy_attack_rate


func _check_errors(expected: Array[String]) -> void:
	check_equal(_load_copy().errors, expected)


func _load_copy() -> ConfigResult:
	return _repository(TEST_CONFIG).load_all()


func _repository(folder: String) -> ConfigRepository:
	return ConfigRepository.new(folder, ControllerTypes.settings())


## Copies the project's config and changes one piece of text in one file.
func _copy_with(changed_file: String, before: String, after: String) -> void:
	for folder: String in ["", "characters", "attacks", "magic", "models", "cutscenes", "levels", "languages"]:
		var target := TEST_CONFIG.path_join(folder)
		DirAccess.make_dir_recursive_absolute(target)
		for old_file in DirAccess.get_files_at(target):
			DirAccess.remove_absolute(target.path_join(old_file))
		for file in DirAccess.get_files_at(PROJECT_CONFIG.path_join(folder)):
			var path := folder.path_join(file)
			var content := FileAccess.get_file_as_string(PROJECT_CONFIG.path_join(path))
			if path == changed_file:
				check(content.contains(before), "%s does not contain %s" % [path, before])
				content = content.replace(before, after)
			FileAccess.open(TEST_CONFIG.path_join(path), FileAccess.WRITE).store_string(content)


func test_unknown_name_in_a_cutscene_is_reported() -> void:
	_copy_with("cutscenes/deer_becomes_maricha.json", "\"look_at\": [\"hero\", \"beaten\"],\n      \"zoom\": 1.55", "\"look_at\": [\"rma\"],\n      \"zoom\": 1.55")
	_check_errors([
		"cutscenes/deer_becomes_maricha.json: \"rma\" is neither in cast, nor in props, nor in the level golden_deer_trail",
	])
