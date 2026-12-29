## A picture of every hero, and what the chosen one is good at.
class_name HeroMenu
extends MenuPage

signal highlighted(hero: StringName)

const WIDTH := 640.0
const TITLE := 38
const CARD_SIZE := 138.0
const COLUMNS := 3
const BAR_SIZE := Vector2(140, 16)

var _heroes: Array[CharacterDefinition] = []
var _magic: Dictionary[StringName, Array] = {}
var _name := MenuStyle.title("", 34)
var _about := _centred("", 19)
var _powers := _centred("", 18, MenuStyle.FAINT)
var _bars: Dictionary[String, ProgressBar] = {}


func _init(
	level_name: String, heroes: Array[CharacterDefinition], magic: Dictionary[StringName, Array],
	focus: StringName
) -> void:
	super("Choose your warrior", WIDTH, TITLE)
	body.add_theme_constant_override("separation", 4)
	_heroes = heroes
	_magic = magic
	body.add_child(_centred(level_name, 21, MenuStyle.FAINT))
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for hero in heroes:
		grid.add_child(_card(hero, hero.id == focus))
	body.add_child(grid)
	body.add_child(_name)
	body.add_child(_about)
	body.add_child(_strengths())
	body.add_child(_powers)


func _card(hero: CharacterDefinition, is_first: bool) -> Button:
	var card := MenuStyle.card(load(hero.portrait) as Texture2D, CARD_SIZE)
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
	for title: String in ["Health", "Strength", "Speed", "Leap"]:
		grid.add_child(MenuStyle.line(title, 18, MenuStyle.GOLD))
		(grid.get_child(-1) as Label).autowrap_mode = TextServer.AUTOWRAP_OFF
		var bar := ProgressBar.new()
		bar.custom_minimum_size = BAR_SIZE
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.show_percentage = false
		bar.step = 0.0
		bar.max_value = 1.0
		bar.add_theme_stylebox_override("background", MenuStyle.bar_box(MenuStyle.TROUGH))
		bar.add_theme_stylebox_override("fill", MenuStyle.bar_box(MenuStyle.GOLD))
		_bars[title] = bar
		grid.add_child(bar)
	return grid


func _describe(hero: CharacterDefinition) -> void:
	_name.text = hero.display_name
	_about.text = hero.about
	_show("Health", func(of: CharacterDefinition) -> float: return of.max_health, hero)
	_show("Strength", func(of: CharacterDefinition) -> float: return of.power, hero)
	_show("Speed", func(of: CharacterDefinition) -> float: return of.walk_speed, hero)
	_show("Leap", func(of: CharacterDefinition) -> float: return of.jump_height, hero)
	var lines := PackedStringArray()
	for power: MagicDefinition in _magic[hero.id]:
		lines.append("%s: %s" % [power.display_name, power.meaning])
	_powers.text = "\n".join(lines)


## The best of all the heroes fills the whole bar.
func _show(title: String, number_of: Callable, hero: CharacterDefinition) -> void:
	var best := 0.0
	for other in _heroes:
		best = maxf(best, number_of.call(other))
	_bars[title].value = number_of.call(hero) / best
