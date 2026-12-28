## The only place that reads the JSON files in the config folder.
class_name ConfigRepository
extends RefCounted

const ACTIONS: Array[StringName] = [
	&"move_left", &"move_right", &"move_away", &"move_closer", &"jump", &"attack",
	&"magic", &"confirm", &"menu",
]

var _root: String
## Controller type to the names of the settings it needs.
var _controller_settings: Dictionary[StringName, Array]


func _init(root: String, controller_settings: Dictionary[StringName, Array]) -> void:
	_root = root
	_controller_settings = controller_settings


func load_all() -> ConfigResult:
	var result := ConfigResult.new()
	_load_game(result)
	_load_balance(result)
	_load_controls(result)
	for file in _files_in("attacks"):
		_load_attacks(file, result)
	for file in _files_in("magic"):
		_load_magic(file, result)
	for file in _files_in("models"):
		_load_model(file, result)
	for file in _files_in("characters"):
		_load_character(file, result)
	_load_lighting(result)
	for file in _files_in("levels"):
		_load_level(file, result)
	_load_campaign(result)
	# Names can only be compared once every file has been read without mistakes.
	if result.is_ok():
		CatalogChecker.check(result)
	return result


func _load_game(result: ConfigResult) -> void:
	var reader := _read("game.json", result.errors)
	if reader == null:
		return
	var game := result.catalog.game
	for hero in reader.text_list("heroes"):
		game.heroes.append(StringName(hero))
	if game.heroes.is_empty():
		reader.report("heroes", "must name at least one hero")
	game.difficulty = StringName(reader.text("difficulty"))
	reader.report_unknown_fields()


func _load_balance(result: ConfigResult) -> void:
	var reader := _read("balance.json", result.errors)
	if reader == null:
		return
	var balance := result.catalog.balance
	var combat := reader.section("combat")
	balance.minimum_damage = combat.number("minimum_damage")
	balance.combo_window_seconds = combat.number("combo_window_seconds")
	balance.hit_pause_seconds = combat.number("hit_pause_seconds")
	combat.report_unknown_fields()
	var magic := reader.section("magic")
	balance.magic.full_charge = magic.number("full_charge", 1.0)
	balance.magic.charge_at_start = magic.number(
		"charge_at_start", 0.0, balance.magic.full_charge)
	balance.magic.charge_per_hit = magic.number("charge_per_hit")
	balance.magic.charge_per_defeat = magic.number("charge_per_defeat")
	magic.report_unknown_fields()
	var reactions := reader.section("reactions")
	balance.hurt_seconds = reactions.number("hurt_seconds", 0.05)
	balance.hero_safe_seconds = reactions.number("hero_safe_seconds")
	balance.knocked_down_seconds = reactions.number("knocked_down_seconds", 0.05)
	balance.get_up_seconds = reactions.number("get_up_seconds", 0.05)
	balance.dead_seconds = reactions.number("dead_seconds", 0.05)
	reactions.report_unknown_fields()
	var movement := reader.section("movement")
	balance.gravity = movement.number("gravity", 0.1)
	balance.depth_speed_factor = movement.number("depth_speed_factor", 0.0, 1.0)
	movement.report_unknown_fields()
	var levels := reader.section("difficulty")
	for key: String in levels.keys():
		var level := levels.section(key)
		var difficulty := DifficultyDefinition.new()
		difficulty.enemy_damage = level.number("enemy_damage")
		difficulty.enemy_health = level.number("enemy_health", 0.01)
		level.report_unknown_fields()
		balance.difficulty[StringName(key)] = difficulty
	reader.report_unknown_fields()


func _load_controls(result: ConfigResult) -> void:
	var reader := _read("controls.json", result.errors)
	if reader == null:
		return
	for action in ACTIONS:
		var key_names := reader.text_list(action)
		for key_name in key_names:
			if OS.find_keycode_from_string(key_name) == KEY_NONE:
				reader.report(action, "names \"%s\", which is not a key" % key_name)
		result.catalog.controls[action] = key_names
	reader.report_unknown_fields()


func _load_attacks(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	for key: String in reader.keys():
		var fields := reader.section(key)
		var attack := AttackDefinition.new()
		attack.id = StringName(key)
		attack.animation = StringName(fields.text("animation"))
		attack.delivery = fields.choice("delivery", [
			AttackDefinition.MELEE, AttackDefinition.PROJECTILE, AttackDefinition.RALLY,
			AttackDefinition.GRAB])
		attack.duration_seconds = fields.number("duration_seconds", 0.05)
		attack.hit_from_seconds = fields.number("hit_from_seconds")
		attack.hit_to_seconds = fields.number("hit_to_seconds")
		attack.reach_metres = fields.number("reach_metres")
		if attack.delivery == AttackDefinition.RALLY:
			attack.speed_factor = fields.number("speed_factor", 1.0)
			attack.lasts_seconds = fields.number("lasts_seconds")
		else:
			_read_hit(fields, attack)
		fields.report_unknown_fields()
		if attack.hit_from_seconds > attack.hit_to_seconds:
			fields.report("hit_from_seconds", "is later than hit_to_seconds")
		if attack.hit_to_seconds > attack.duration_seconds:
			fields.report("hit_to_seconds", "is later than duration_seconds")
		if result.catalog.attacks.has(attack.id):
			reader.report(key, "is already used by another attack")
		result.catalog.attacks[attack.id] = attack


func _read_hit(fields: FieldReader, attack: AttackDefinition) -> void:
	attack.damage = fields.number("damage")
	attack.damage_type = StringName(fields.text("damage_type"))
	attack.depth_metres = fields.number("depth_metres")
	attack.knockback_metres = fields.number("knockback_metres")
	attack.reaction = fields.choice(
		"reaction", [AttackDefinition.STAGGER, AttackDefinition.KNOCK_DOWN])
	if attack.delivery == AttackDefinition.PROJECTILE:
		attack.projectile_speed = fields.number("projectile_speed", 0.1)
		attack.projectile_scene = fields.text("projectile_scene")
	if attack.delivery == AttackDefinition.GRAB:
		attack.throw_animation = StringName(fields.text("throw_animation"))
		attack.throw_seconds = fields.number("throw_seconds", 0.05)
		attack.release_at_seconds = fields.number("release_at_seconds", 0.05, attack.throw_seconds)
		attack.lifted_at_seconds = fields.number("lifted_at_seconds", 0.05, attack.release_at_seconds)


func _load_magic(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	var magic := MagicDefinition.new()
	magic.id = _id_from(file)
	magic.display_name = reader.text("display_name")
	magic.meaning = reader.text("meaning")
	magic.effect = reader.text("effect")
	magic.animation = StringName(reader.text("animation"))
	magic.release_seconds = reader.number("release_seconds")
	magic.strike_seconds = reader.number("strike_seconds", 0.05)
	magic.duration_seconds = reader.number("duration_seconds", 0.05)
	magic.boss_damage = reader.number("boss_damage")
	reader.report_unknown_fields()
	if magic.release_seconds >= magic.strike_seconds:
		reader.report("release_seconds", "is not before strike_seconds")
	if magic.strike_seconds > magic.duration_seconds:
		reader.report("strike_seconds", "is later than duration_seconds")
	result.catalog.magic[magic.id] = magic


func _load_model(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	var model := ModelDefinition.new()
	model.id = _id_from(file)
	model.file = reader.text("file")
	model.scale = reader.number("scale", 0.01)
	if reader.has("hue_shift_degrees"):
		model.hue_shift_degrees = reader.number("hue_shift_degrees", -180.0, 180.0)
	var animations := reader.section("animations")
	for key: String in animations.keys():
		model.animations[StringName(key)] = StringName(animations.text(key))
	var figure := reader.section("stand_in")
	model.stand_in = StandInDefinition.new()
	model.stand_in.height = figure.number("height", 0.1)
	model.stand_in.skin = figure.color("skin")
	model.stand_in.cloth = figure.color("cloth")
	model.stand_in.accent = figure.color("accent")
	figure.report_unknown_fields()
	reader.report_unknown_fields()
	result.catalog.models[model.id] = model


func _load_character(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	var character := CharacterDefinition.new()
	character.id = _id_from(file)
	character.display_name = reader.text("display_name")
	character.team = reader.choice(
		"team", [CharacterDefinition.HEROES, CharacterDefinition.ENEMIES])
	character.model = StringName(reader.text("model"))
	var stats := reader.section("stats")
	character.max_health = stats.number("max_health", 1.0)
	character.walk_speed = stats.number("walk_speed")
	character.jump_height = stats.number("jump_height")
	character.power = stats.number("power")
	character.hits_to_stagger = int(stats.number("hits_to_stagger", 1.0))
	var resistances := stats.section("resistances")
	for key: String in resistances.keys():
		character.resistances[StringName(key)] = resistances.number(key, 0.0, 1.0)
	stats.report_unknown_fields()
	for attack_id in reader.text_list("combo"):
		character.combo.append(StringName(attack_id))
	for magic_id in reader.text_list("magic"):
		character.magic.append(StringName(magic_id))
	var controller := reader.section("controller")
	character.controller_type = controller.choice("type", _controller_settings.keys())
	for setting: StringName in _controller_settings.get(character.controller_type, []):
		character.controller_settings[setting] = controller.number(setting)
	controller.report_unknown_fields()
	reader.report_unknown_fields()
	result.catalog.characters[character.id] = character


func _load_lighting(result: ConfigResult) -> void:
	var reader := _read("lighting.json", result.errors)
	if reader == null:
		return
	for key: String in reader.keys():
		var fields := reader.section(key)
		var lighting := LightingDefinition.new()
		lighting.tint = fields.color("tint")
		lighting.sky_tint = fields.color("sky_tint")
		lighting.character_light = fields.color("character_light")
		lighting.haze = fields.color("haze")
		lighting.haze_per_metre = fields.number("haze_per_metre", 0.0, 1.0)
		fields.report_unknown_fields()
		result.catalog.lighting[StringName(key)] = lighting


func _load_level(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	var level := LevelDefinition.new()
	level.id = _id_from(file)
	level.display_name = reader.text("display_name")
	level.scenery = reader.text("scenery")
	level.lighting = StringName(reader.text("lighting"))
	level.story_hero = StringName(reader.text("story_hero"))
	level.length_metres = reader.number("length_metres", 20.0)
	for wave in reader.sections("waves"):
		var encounter := _read_encounter(wave, level)
		var spawn := wave.section("spawn")
		for key: String in spawn.keys():
			for count in int(spawn.number(key, 1.0)):
				encounter.characters.append(StringName(key))
		if wave.has("at_once"):
			encounter.at_once = int(wave.number("at_once", 1.0))
		if wave.has("title"):
			encounter.title = wave.text("title")
		wave.report_unknown_fields()
	for boss in reader.sections("bosses"):
		var encounter := _read_encounter(boss, level)
		encounter.characters.append(StringName(boss.text("character")))
		encounter.is_boss = true
		boss.report_unknown_fields()
	reader.report_unknown_fields()
	level.encounters.sort_custom(func(a: EncounterDefinition, b: EncounterDefinition) -> bool:
		return a.at_metres < b.at_metres)
	result.catalog.levels[level.id] = level


func _read_encounter(reader: FieldReader, level: LevelDefinition) -> EncounterDefinition:
	var encounter := EncounterDefinition.new()
	encounter.at_metres = reader.number("at_metres", 0.0, level.length_metres)
	level.encounters.append(encounter)
	return encounter


func _load_campaign(result: ConfigResult) -> void:
	var reader := _read("campaign.json", result.errors)
	if reader == null:
		return
	for level_id in reader.text_list("levels"):
		result.catalog.campaign.append(StringName(level_id))
	if result.catalog.campaign.is_empty():
		reader.report("levels", "must name at least one level")
	reader.report_unknown_fields()


func _files_in(folder: String) -> PackedStringArray:
	var result := PackedStringArray()
	for file in DirAccess.get_files_at(_root.path_join(folder)):
		if file.get_extension() == "json":
			result.append(folder.path_join(file))
	return result


## Returns null, after recording why, when the file is not a readable JSON object.
func _read(file: String, errors: Array[String]) -> FieldReader:
	var path := _root.path_join(file)
	if not FileAccess.file_exists(path):
		errors.append("%s: file is missing" % file)
		return null
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK:
		errors.append("%s: line %d: %s" % [file, json.get_error_line() + 1, json.get_error_message()])
		return null
	if json.data is not Dictionary:
		errors.append("%s: must start with { and end with }" % file)
		return null
	return FieldReader.new(json.data, file, errors)


func _id_from(file: String) -> StringName:
	return StringName(file.get_file().get_basename())
