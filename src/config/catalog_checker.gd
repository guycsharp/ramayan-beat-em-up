## Checks that the config files agree with each other.
class_name CatalogChecker
extends RefCounted

const SHARED_ANIMATIONS: Array[StringName] = [
	&"idle", &"walk", &"hurt", &"knocked_down", &"get_up", &"dead",
]


static func check(result: ConfigResult) -> void:
	_check_game(result)
	_check_sounds(result)
	for character: CharacterDefinition in result.catalog.characters.values():
		_check_character(character, result)
	for attack: AttackDefinition in result.catalog.attacks.values():
		if attack.projectile_scene != "" and not ResourceLoader.exists(attack.projectile_scene):
			result.errors.append("config/attacks: %s.projectile_scene names \"%s\", which does not exist"
				% [attack.id, attack.projectile_scene])
	for magic: MagicDefinition in result.catalog.magic.values():
		if not ResourceLoader.exists(magic.effect):
			result.errors.append("magic/%s.json: effect names \"%s\", which does not exist"
				% [magic.id, magic.effect])
		if not result.catalog.sounds.effects.has(magic.sound):
			result.errors.append("magic/%s.json: sound names \"%s\", which is not in sounds.json"
				% [magic.id, magic.sound])
	for level: LevelDefinition in result.catalog.levels.values():
		_check_level(level, result)


static func _check_game(result: ConfigResult) -> void:
	var catalog := result.catalog
	if not catalog.balance.difficulty.has(catalog.game.difficulty):
		result.errors.append("game.json: difficulty names \"%s\", which is not in balance.json"
			% catalog.game.difficulty)
	for hero in catalog.game.heroes:
		if not catalog.characters.has(hero):
			result.errors.append("game.json: heroes names \"%s\", which is not in config/characters"
				% hero)
	for hero in catalog.game.ending.heroes:
		if not catalog.game.heroes.has(hero):
			result.errors.append("game.json: ending.heroes names \"%s\", which is not in heroes" % hero)
	if not catalog.levels.has(catalog.game.ending.level):
		result.errors.append("game.json: ending.level names \"%s\", which is not in config/levels"
			% catalog.game.ending.level)
	for level_id in catalog.campaign:
		if not catalog.levels.has(level_id):
			result.errors.append("campaign.json: levels names \"%s\", which is not in config/levels"
				% level_id)


static func _check_sounds(result: ConfigResult) -> void:
	var sounds := result.catalog.sounds
	var needed: Dictionary[StringName, bool] = {}
	for effect in SoundDefinition.NEEDED:
		needed[effect] = true
	for attack: AttackDefinition in result.catalog.attacks.values():
		if attack.damage_type != &"":
			needed[SoundDefinition.hit_with(attack.damage_type)] = true
	for effect: StringName in needed:
		if sounds.effects.get(effect, PackedStringArray()).is_empty():
			result.errors.append("sounds.json: effects needs at least one file for \"%s\"" % effect)
	for piece: StringName in [sounds.menu_music, sounds.boss_music]:
		if not sounds.music.has(piece):
			result.errors.append("sounds.json: music has no \"%s\"" % piece)
	var files := sounds.music.values()
	for effect: PackedStringArray in sounds.effects.values():
		files.append_array(effect)
	for file: String in files:
		if not ResourceLoader.exists(file):
			result.errors.append("sounds.json: names \"%s\", which does not exist" % file)


static func _check_level(level: LevelDefinition, result: ConfigResult) -> void:
	var file := "levels/%s.json" % level.id
	if not ResourceLoader.exists(level.scenery):
		result.errors.append("%s: scenery names \"%s\", which does not exist"
			% [file, level.scenery])
	if level.hero_wears != "" and not ResourceLoader.exists(level.hero_wears):
		result.errors.append("%s: hero_wears names \"%s\", which does not exist"
			% [file, level.hero_wears])
	if not result.catalog.sounds.music.has(level.music):
		result.errors.append("%s: music names \"%s\", which is not in sounds.json"
			% [file, level.music])
	if not result.catalog.lighting.has(level.lighting):
		result.errors.append("%s: lighting names \"%s\", which is not in lighting.json"
			% [file, level.lighting])
	if not result.catalog.game.heroes.has(level.story_hero):
		result.errors.append("%s: story_hero names \"%s\", which is not in the heroes of game.json"
			% [file, level.story_hero])
	for encounter in level.encounters:
		for character in encounter.characters:
			if not result.catalog.characters.has(character):
				result.errors.append("%s: \"%s\" is not in config/characters" % [file, character])


static func _check_character(character: CharacterDefinition, result: ConfigResult) -> void:
	var file := "characters/%s.json" % character.id
	var catalog := result.catalog
	var needed := SHARED_ANIMATIONS.duplicate()
	if character.jump_height > 0.0:
		needed.append(&"jump")
	if character.on_defeat == CharacterDefinition.YIELD:
		needed.append(&"yield")
	var attacks := character.combo.duplicate()
	if character.fury != null:
		attacks.append_array(character.fury.combo)
	for attack_id in attacks:
		if catalog.attacks.has(attack_id):
			needed.append(catalog.attacks[attack_id].animation)
			if catalog.attacks[attack_id].delivery == AttackDefinition.GRAB:
				needed.append(catalog.attacks[attack_id].throw_animation)
		else:
			result.errors.append("%s: combo names \"%s\", which is not in config/attacks"
				% [file, attack_id])
	for magic_id in character.magic:
		if catalog.magic.has(magic_id):
			needed.append(catalog.magic[magic_id].animation)
		else:
			result.errors.append("%s: magic names \"%s\", which is not in config/magic"
				% [file, magic_id])
	if not catalog.models.has(character.model):
		result.errors.append("%s: model names \"%s\", which is not in config/models"
			% [file, character.model])
		return
	for animation in needed:
		if not catalog.models[character.model].animations.has(animation):
			result.errors.append("models/%s.json: animations has no \"%s\", which %s needs"
				% [character.model, animation, character.id])
