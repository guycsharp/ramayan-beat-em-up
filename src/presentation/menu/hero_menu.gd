## A picture of every hero, and what the chosen one is good at.
class_name HeroMenu
extends MenuPage

signal highlighted(hero: StringName)

const WIDTH := 640.0
const TITLE := 38
const CARD_SIZE := 108.0
const COLUMNS := 3
const BAR_SIZE := Vector2(140, 16)
## With the pictures on the left and the words on the right, for a phone.
const WIDE := 930.0
const SMALL_CARD_SIZE := 112.0
const SHORT_BAR_SIZE := Vector2(96, 16)
const WORDS_WIDTH := 480.0
const POWERS_TEXT := 20
## What the bars show, by the keys of their names.
const HEALTH := &"hero.health"
const STRENGTH := &"hero.strength"
const SPEED := &"hero.speed"
const LEAP := &"hero.leap"

var _heroes: Array[CharacterDefinition] = []
var _magic: Dictionary[StringName, Array] = {}
var _name := MenuStyle.title("", 34)
var _about := _centred("", 19)
var _powers := _centred("", 18, MenuStyle.FAINT)
var _bars: Dictionary[StringName, ProgressBar] = {}
var _is_wide: bool
var _small_text: int
var _shown: StringName


func _init(
	sizes: ScreenSizesDefinition, level_name: String, heroes: Array[CharacterDefinition],
	magic: Dictionary[StringName, Array], focus: StringName
) -> void:
	_is_wide = sizes.made_for_touch
	_small_text = sizes.small_text
	super(Texts.of(&"menu.choose_warrior"), WIDE if _is_wide else WIDTH, TITLE)
	body.add_theme_constant_override("separation", 4)
	_heroes = heroes
	_magic = magic
	body.add_child(_centred(level_name, maxi(sizes.small_text, 21), MenuStyle.FAINT))
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for hero in heroes:
		grid.add_child(_card(hero, hero.id == focus))
	var words := _beside(grid) if _is_wide else body
	if not _is_wide:
		body.add_child(grid)
	for part: Control in [_name, _about, _strengths(), _powers]:
		words.add_child(part)
	if _is_wide:
		_about.add_theme_font_size_override("font_size", sizes.small_text)
		_powers.add_theme_font_size_override("font_size", POWERS_TEXT)
		words.add_child(_fight_button(sizes))


## Puts the pictures on the left, and returns the place on their right.
func _beside(grid: GridContainer) -> VBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 24)
	grid.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(grid)
	var words := VBoxContainer.new()
	words.custom_minimum_size.x = WORDS_WIDTH
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", 0)
	row.add_child(words)
	body.add_child(row)
	return words


## A finger cannot point without touching, so a touch only shows the hero and this begins.
func _fight_button(sizes: ScreenSizesDefinition) -> Button:
	var button := MenuStyle.main_button(
		Texts.of(&"menu.fight"), Vector2(WORDS_WIDTH - 160.0, sizes.button_height), 34)
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(func() -> void: chosen.emit(_shown))
	return button


func _card(hero: CharacterDefinition, is_first: bool) -> Button:
	var card := MenuStyle.card(load(hero.portrait) as Texture2D, SMALL_CARD_SIZE if _is_wide else CARD_SIZE)
	if not _is_wide:
		card.pressed.connect(chosen.emit.bind(hero.id))
	card.focus_entered.connect(func() -> void:
		_describe(hero)
		highlighted.emit(hero.id))
	_make_choosable(card, is_first)
	return card


func _strengths() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 4
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 0)
	for quality: StringName in [HEALTH, STRENGTH, SPEED, LEAP]:
		grid.add_child(MenuStyle.line(Texts.of(quality), _small_text, MenuStyle.GOLD))
		(grid.get_child(-1) as Label).autowrap_mode = TextServer.AUTOWRAP_OFF
		var bar := ProgressBar.new()
		bar.custom_minimum_size = SHORT_BAR_SIZE if _is_wide else BAR_SIZE
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.show_percentage = false
		bar.step = 0.0
		bar.max_value = 1.0
		bar.add_theme_stylebox_override("background", MenuStyle.bar_box(MenuStyle.TROUGH))
		bar.add_theme_stylebox_override("fill", MenuStyle.bar_box(MenuStyle.GOLD))
		_bars[quality] = bar
		grid.add_child(bar)
	return grid


func _describe(hero: CharacterDefinition) -> void:
	_shown = hero.id
	_name.text = hero.display_name
	_about.text = hero.about
	_show(HEALTH, func(of: CharacterDefinition) -> float: return of.max_health, hero)
	_show(STRENGTH, func(of: CharacterDefinition) -> float: return of.power, hero)
	_show(SPEED, func(of: CharacterDefinition) -> float: return of.walk_speed, hero)
	_show(LEAP, func(of: CharacterDefinition) -> float: return of.jump_height, hero)
	var lines := PackedStringArray()
	for power: MagicDefinition in _magic[hero.id]:
		lines.append(Texts.of(
			&"hero.power", {"name": power.display_name, "meaning": power.meaning}))
	_powers.text = "\n".join(lines)


## The best of all the heroes fills the whole bar.
func _show(quality: StringName, number_of: Callable, hero: CharacterDefinition) -> void:
	var best := 0.0
	for other in _heroes:
		best = maxf(best, number_of.call(other))
	_bars[quality].value = number_of.call(hero) / best
