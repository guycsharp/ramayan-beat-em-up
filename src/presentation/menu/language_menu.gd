## Every language in one list that opens, so that the page stays as small with many of them.
class_name LanguageMenu
extends MenuPage

const WIDTH := 540.0
const BUTTON_SIZE := Vector2(400, 66)

var _languages: Array[LanguageDefinition] = []


func _init(languages: Array[LanguageDefinition], spoken: StringName) -> void:
	super(Texts.of(&"menu.choose_language"), WIDTH)
	_languages = languages.duplicate()
	_languages.sort_custom(func(a: LanguageDefinition, b: LanguageDefinition) -> bool:
		return a.english_name < b.english_name)
	var list := MenuStyle.drop_down(BUTTON_SIZE)
	for language in _languages:
		list.add_item(language.name if language.name == language.english_name
			else "%s (%s)" % [language.name, language.english_name])
		if language.id == spoken:
			list.select(list.item_count - 1)
	# Also when it is the one that is spoken already.
	list.allow_reselect = true
	list.item_selected.connect(_choose)
	_make_choosable(list)
	body.add_child(list)
	var go_on := MenuStyle.button(Texts.of(&"menu.continue"), BUTTON_SIZE)
	go_on.pressed.connect(func() -> void: _choose(list.selected))
	_make_choosable(go_on)
	body.add_child(go_on)


func _choose(index: int) -> void:
	chosen.emit(_languages[index].id)
