## The only place that reads the JSON files in the config folder.
class_name ConfigRepository
extends RefCounted

const ACTIONS: Array[StringName] = [
	&"move_left", &"move_right", &"move_away", &"move_closer", &"jump", &"attack",
	&"dodge", &"magic", &"confirm", &"menu",
]

## The actions a button on a phone's screen can be made for.
const TOUCH_ACTIONS: Array[StringName] = [&"attack", &"jump", &"magic", &"dodge"]
const DEVICES: Array[StringName] = [DefinitionCatalog.COMPUTER, DefinitionCatalog.PHONE]
const SMOOTH_EDGES: Array[int] = [0, 2, 4, 8]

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
	_load_controls("controls.json", "key", _is_key, result.catalog.controls, result)
	_load_controls("gamepad.json", "button", _is_button, result.catalog.gamepad, result)
	_load_touch_layout(result)
	_load_graphics(result)
	_load_screen_sizes(result)
	_load_sounds(result)
	for file in _files_in("attacks"):
		_load_attacks(file, result)
	for file in _files_in("magic"):
		_load_magic(file, result)
	for file in _files_in("models"):
		_load_model(file, result)
	for file in _files_in("characters"):
		_load_character(file, result)
	_load_lighting(result)
	for file in _files_in("languages"):
		var language := _read(file, result.errors)
		if language != null:
			result.catalog.languages[_id_from(file)] = LanguageReader.read(_id_from(file), language)
	for file in _files_in("cutscenes"):
		var scene := _read(file, result.errors)
		if scene != null:
			result.catalog.cutscenes[_id_from(file)] = CutsceneReader.read(_id_from(file), scene)
	for file in _files_in("levels"):
		_load_level(file, result)
	_load_campaign(result)
	# Names can only be compared once every file has been read without mistakes.
	if result.is_ok():
		CatalogChecker.check(result)
		LanguageChecker.check(result)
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
	game.menu_level = StringName(reader.text("menu_level"))
	var ending := reader.section("ending")
	game.ending.level = StringName(ending.text("level"))
	for hero in ending.text_list("heroes"):
		game.ending.heroes.append(StringName(hero))
	ending.report_unknown_fields()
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
	balance.fruit_health = combat.number("fruit_health")
	balance.fruit_below_health_share = combat.number("fruit_below_health_share", 0.0, 1.0)
	balance.star_health_share = combat.number("star_health_share", 0.0, 1.0)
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
	var dodge := reader.section("dodge")
	balance.dodge.distance_metres = dodge.number("distance_metres", 0.1)
	balance.dodge.seconds = dodge.number("seconds", 0.05)
	balance.dodge.rest_seconds = dodge.number("rest_seconds")
	dodge.report_unknown_fields()
	var reading := reader.section("reading")
	balance.letters_per_second = reading.number("letters_per_second", 1.0)
	reading.report_unknown_fields()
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
		difficulty.enemy_attack_rate = level.number("enemy_attack_rate", 0.01)
		level.report_unknown_fields()
		balance.difficulty[StringName(key)] = difficulty
	reader.report_unknown_fields()


func _is_key(key_name: String) -> bool:
	return OS.find_keycode_from_string(key_name) != KEY_NONE


func _is_button(button_name: String) -> bool:
	return InputBindings.BUTTONS.has(button_name)


## kind is what the names in the file stand for.
func _load_controls(
	file: String, kind: String, is_known: Callable,
	controls: Dictionary[StringName, PackedStringArray], result: ConfigResult
) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	for action in ACTIONS:
		var names := reader.text_list(action)
		for name in names:
			if not is_known.call(name):
				reader.report(action, "names \"%s\", which is not a %s" % [name, kind])
		controls[action] = names
	reader.report_unknown_fields()


func _load_touch_layout(result: ConfigResult) -> void:
	var reader := _read("touch_controls.json", result.errors)
	if reader != null:
		result.catalog.touch_layout = TouchLayoutReader.read(reader, TOUCH_ACTIONS)


func _load_graphics(result: ConfigResult) -> void:
	var reader := _read("graphics.json", result.errors)
	if reader == null:
		return
	for device in DEVICES:
		var fields := reader.section(device)
		var graphics := GraphicsDefinition.new()
		graphics.sharpness = fields.number("sharpness", 0.25, 1.0)
		graphics.smooth_edges = int(fields.number("smooth_edges"))
		if graphics.smooth_edges not in SMOOTH_EDGES:
			fields.report("smooth_edges", "must be 0, 2, 4 or 8")
		graphics.pictures_per_second = int(fields.number("pictures_per_second"))
		fields.report_unknown_fields()
		result.catalog.graphics[device] = graphics
	reader.report_unknown_fields()


func _load_screen_sizes(result: ConfigResult) -> void:
	var reader := _read("screen_sizes.json", result.errors)
	if reader == null:
		return
	for device in DEVICES:
		var fields := reader.section(device)
		var sizes := ScreenSizesDefinition.new()
		sizes.button_height = fields.number("button_height", 20.0)
		sizes.low_button_height = fields.number("low_button_height", 20.0)
		sizes.list_button_height = fields.number("list_button_height", 20.0)
		sizes.list_button_width = fields.number("list_button_width", 100.0)
		sizes.list_text = int(fields.number("list_text", 8.0))
		sizes.list_columns = int(fields.number("list_columns", 1.0, 6.0))
		sizes.small_text = int(fields.number("small_text", 8.0))
		sizes.slider_height = fields.number("slider_height", 20.0)
		sizes.cutscene_text = int(fields.number("cutscene_text", 8.0))
		sizes.cutscene_bar_share = fields.number("cutscene_bar_share", 0.1, 0.5)
		sizes.made_for_touch = fields.flag("made_for_touch")
		fields.report_unknown_fields()
		result.catalog.screen_sizes[device] = sizes
	reader.report_unknown_fields()


func _load_sounds(result: ConfigResult) -> void:
	var reader := _read("sounds.json", result.errors)
	if reader == null:
		return
	var sounds := result.catalog.sounds
	sounds.effects_volume = reader.number("effects_volume", 0.0, 1.0)
	sounds.music_volume = reader.number("music_volume", 0.0, 1.0)
	sounds.voice_volume = reader.number("voice_volume", 0.0, 1.0)
	sounds.voices = reader.text("voices")
	sounds.menu_music = StringName(reader.text("menu_music"))
	sounds.boss_music = StringName(reader.text("boss_music"))
	var music := reader.section("music")
	for key: String in music.keys():
		sounds.music[StringName(key)] = music.text(key)
	var effects := reader.section("effects")
	for key: String in effects.keys():
		sounds.effects[StringName(key)] = effects.text_list(key)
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
			AttackDefinition.GRAB, AttackDefinition.SHOCKWAVE])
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
	if fields.has("lunge_metres"):
		attack.lunge_metres = fields.number("lunge_metres")
	if attack.delivery == AttackDefinition.PROJECTILE:
		attack.projectile_speed = fields.number("projectile_speed", 0.1)
		attack.projectile_scene = fields.text("projectile_scene")
		if fields.has("projectile_count"):
			attack.projectile_count = int(fields.number("projectile_count", 1.0, 5.0))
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
	magic.effect = reader.text("effect")
	magic.sound = StringName(reader.text("sound"))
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
	if reader.has("mount"):
		model.mount = _read_mount(reader.section("mount"))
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


func _read_mount(fields: FieldReader) -> MountDefinition:
	var mount := MountDefinition.new()
	mount.file = fields.text("file")
	mount.scale = fields.number("scale", 0.01)
	mount.deck_metres = fields.number("deck_metres")
	if fields.has("passenger"):
		var passenger := fields.section("passenger")
		mount.passenger_file = passenger.text("file")
		mount.passenger_scale = passenger.number("scale", 0.01)
		mount.passenger_behind_metres = passenger.number("behind_metres")
		passenger.report_unknown_fields()
	fields.report_unknown_fields()
	return mount


func _load_character(file: String, result: ConfigResult) -> void:
	var reader := _read(file, result.errors)
	if reader == null:
		return
	var character := CharacterDefinition.new()
	character.id = _id_from(file)
	if reader.has("portrait"):
		character.portrait = reader.text("portrait")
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
	if reader.has("heavy_attack"):
		character.heavy_attack = StringName(reader.text("heavy_attack"))
	if reader.has("jump_attack"):
		character.jump_attack = StringName(reader.text("jump_attack"))
	for magic_id in reader.text_list("magic"):
		character.magic.append(StringName(magic_id))
	if reader.has("fury"):
		character.fury = _read_fury(reader.section("fury"))
	if reader.has("body_metres"):
		character.body_metres = reader.number("body_metres")
	if reader.has("unseen_beyond_metres"):
		character.unseen_beyond_metres = reader.number("unseen_beyond_metres")
	if reader.has("on_defeat"):
		character.on_defeat = reader.choice("on_defeat",
			[CharacterDefinition.DIE, CharacterDefinition.YIELD, CharacterDefinition.FLEE,
				CharacterDefinition.SURRENDER])
	var controller := reader.section("controller")
	character.controller_type = controller.choice("type", _controller_settings.keys())
	for setting: StringName in _controller_settings.get(character.controller_type, []):
		character.controller_settings[setting] = controller.number(setting)
	controller.report_unknown_fields()
	reader.report_unknown_fields()
	result.catalog.characters[character.id] = character


func _read_fury(fields: FieldReader) -> FuryDefinition:
	var fury := FuryDefinition.new()
	fury.below_health_share = fields.number("below_health_share", 0.0, 1.0)
	fury.speed_factor = fields.number("speed_factor", 0.1)
	for attack_id in fields.text_list("combo"):
		fury.combo.append(StringName(attack_id))
	if fury.combo.is_empty():
		fields.report("combo", "must name at least one attack")
	fields.report_unknown_fields()
	return fury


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
	if reader.has("opening_scene"):
		level.opening_scene = StringName(reader.text("opening_scene"))
	if reader.has("closing_scene"):
		level.closing_scene = StringName(reader.text("closing_scene"))
	if reader.has("hero_flies"):
		level.hero_flies = reader.number("hero_flies") > 0.0
	if reader.has("hero_wears"):
		level.hero_wears = reader.text("hero_wears")
	level.scenery = reader.text("scenery")
	level.lighting = StringName(reader.text("lighting"))
	level.music = StringName(reader.text("music"))
	level.story_hero = StringName(reader.text("story_hero"))
	level.length_metres = reader.number("length_metres", 20.0)
	for place in reader.number_list("fruit"):
		level.fruit.append(place)
	for wave in reader.sections("waves"):
		var encounter := _read_encounter(wave, level)
		_read_spawn(wave, encounter)
		if wave.has("at_once"):
			encounter.at_once = int(wave.number("at_once", 1.0))
		if wave.has("title"):
			encounter.title_key = level.key("waves.%s" % wave.text("title"))
		wave.report_unknown_fields()
	for boss in reader.sections("bosses"):
		var encounter := _read_encounter(boss, level)
		encounter.characters.append(StringName(boss.text("character")))
		encounter.is_boss = true
		if boss.has("spawn"):
			_read_spawn(boss, encounter)
		if boss.has("changes_into"):
			encounter.changes_into = StringName(boss.text("changes_into"))
			if boss.has("change_scene"):
				encounter.change_scene = StringName(boss.text("change_scene"))
		if boss.has("defeat_scene"):
			encounter.defeat_scene = StringName(boss.text("defeat_scene"))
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


func _read_spawn(reader: FieldReader, encounter: EncounterDefinition) -> void:
	var spawn := reader.section("spawn")
	for key: String in spawn.keys():
		for count in int(spawn.number(key, 1.0)):
			encounter.characters.append(StringName(key))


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
