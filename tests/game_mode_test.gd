extends TestSuite

var _level := LevelDefinition.new()


func _init() -> void:
	_level.story_hero = &"hanuman"


func test_the_story_chooses_the_hero() -> void:
	var mode := StoryMode.new()
	check(not mode.asks_for_hero(), "story mode does not ask")
	check_equal(mode.hero_for(_level), &"hanuman")


func test_the_player_chooses_the_hero_in_free_play() -> void:
	var mode := FreePlayMode.new()
	check(mode.asks_for_hero(), "free play asks at first")
	mode.choose(&"sita")
	check(not mode.asks_for_hero(), "the next level keeps the hero")
	check_equal(mode.hero_for(_level), &"sita")
