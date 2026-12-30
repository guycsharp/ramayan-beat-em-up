## Checks that English has every word the other config files need, and that the other languages
## only have words that English has too.
class_name LanguageChecker
extends RefCounted


static func check(result: ConfigResult) -> void:
	var languages := result.catalog.languages
	if not languages.has(LanguageDefinition.FALLBACK):
		result.errors.append("languages/%s.json: file is missing" % LanguageDefinition.FALLBACK)
		return
	var english := languages[LanguageDefinition.FALLBACK]
	for key in needed_keys(result.catalog):
		if not english.texts.has(key):
			result.errors.append("languages/%s.json: texts.%s is missing" % [english.id, key])
	for language: LanguageDefinition in languages.values():
		if language.font != "" and not ResourceLoader.exists(language.font):
			result.errors.append("languages/%s.json: font names \"%s\", which does not exist"
				% [language.id, language.font])
		for key in language.texts:
			if not english.texts.has(key):
				result.errors.append("languages/%s.json: texts.%s is not in %s.json"
					% [language.id, key, english.id])
			elif language.places_in(key) != english.places_in(key):
				result.errors.append("languages/%s.json: texts.%s must have the same words in braces as in %s.json"
					% [language.id, key, english.id])


## The words that belong to characters, levels and so on. Those of the menus are named in the code.
static func needed_keys(catalog: DefinitionCatalog) -> Array[StringName]:
	var keys: Array[StringName] = []
	for difficulty: StringName in catalog.balance.difficulty:
		keys.append(StringName("settings.%s" % difficulty))
	for character: CharacterDefinition in catalog.characters.values():
		keys.append(character.name_key())
	for hero in catalog.game.heroes:
		if catalog.characters.has(hero):
			keys.append(catalog.characters[hero].about_key())
	for magic: MagicDefinition in catalog.magic.values():
		keys.append_array([magic.name_key(), magic.meaning_key()])
	for level: LevelDefinition in catalog.levels.values():
		keys.append_array([level.key(&"name"), level.key(&"intro")])
		for encounter in level.encounters:
			if encounter.title_key != &"":
				keys.append(encounter.title_key)
	for scene: CutsceneDefinition in catalog.cutscenes.values():
		for step in scene.steps:
			if step.text_key != &"":
				keys.append(step.text_key)
			if step.speaker != &"":
				keys.append(CharacterDefinition.name_key_of(step.speaker))
	return keys
