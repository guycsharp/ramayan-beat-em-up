## Every controller that a character file can name. Add new enemy behaviour here.
class_name ControllerTypes
extends RefCounted


## Controller type to a function that creates one for a character.
static func creators() -> Dictionary[StringName, Callable]:
	return {
		&"player": func(_character: CharacterDefinition) -> Controller:
			return PlayerController.new(),
		&"surround_and_strike": func(character: CharacterDefinition) -> Controller:
			return SurroundAndStrikeController.new(character),
		&"keep_distance_and_shoot": func(character: CharacterDefinition) -> Controller:
			return KeepDistanceAndShootController.new(character),
		&"rally_allies": func(character: CharacterDefinition) -> Controller:
			return RallyAlliesController.new(character),
	}


## Controller type to the settings its section in the character file must have.
static func settings() -> Dictionary[StringName, Array]:
	return {
		&"player": [],
		&"surround_and_strike": [SurroundAndStrikeController.ATTACK_EVERY_SECONDS],
		&"keep_distance_and_shoot": [
			KeepDistanceAndShootController.ATTACK_EVERY_SECONDS,
			KeepDistanceAndShootController.DISTANCE_METRES,
		],
		&"rally_allies": [
			RallyAlliesController.ATTACK_EVERY_SECONDS,
			RallyAlliesController.DISTANCE_METRES,
		],
	}
