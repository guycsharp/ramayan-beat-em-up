## How many stars a won level is worth.
class_name LevelStars
extends RefCounted

const MOST := 3


## One for winning, one for never having fallen, and one for having this much health left.
static func earned(has_fallen: bool, health_share: float, healthy_share: float) -> int:
	return 1 + int(not has_fallen) + int(health_share >= healthy_share)
