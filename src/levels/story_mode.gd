## Every level is played by the hero named in its config file, as in the old story.
class_name StoryMode
extends GameMode


func asks_for_hero() -> bool:
	return false


func hero_for(level: LevelDefinition) -> StringName:
	return level.story_hero


func is_story() -> bool:
	return true
