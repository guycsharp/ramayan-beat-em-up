## How a hero jumps out of the way of a hit, as described in config/balance.json.
class_name DodgeRules
extends RefCounted

var distance_metres: float
## Nobody can hit the hero for this long.
var seconds: float
## How long it takes until the next one.
var rest_seconds: float
