## How the player has changed the touch buttons of config/touch_controls.json.
class_name TouchChanges
extends RefCounted

const SIZES: Array[float] = [0.85, 1.0, 1.2]

var size_share := 1.0
## The buttons are on the left then, and the stick is on the right.
var is_left_handed := false
## Where the player has put a button: its distance from the corner, before its size is changed.
var moved: Dictionary[StringName, Vector2] = {}


func reset() -> void:
	size_share = 1.0
	is_left_handed = false
	moved.clear()


func next_size() -> void:
	size_share = SIZES[(SIZES.find(size_share) + 1) % SIZES.size()]


## The text that explains something, for the hand that the player uses.
func text_for_hand(key: StringName) -> StringName:
	return StringName("%s_left_handed" % key) if is_left_handed else key


func to_data() -> Dictionary:
	var places := {}
	for action in moved:
		places[action] = [moved[action].x, moved[action].y]
	return {"size_share": size_share, "is_left_handed": is_left_handed, "moved": places}


## Leaves out what is damaged.
func read(data: Variant) -> void:
	if data is not Dictionary:
		return
	var share: Variant = data.get("size_share")
	if share is float and share in SIZES:
		size_share = share
	is_left_handed = data.get("is_left_handed") is bool and data["is_left_handed"]
	var places: Variant = data.get("moved")
	if places is Dictionary:
		for action: String in places:
			var place: Variant = places[action]
			if place is Array and place.size() == 2 and place[0] is float and place[1] is float:
				moved[StringName(action)] = Vector2(place[0], place[1])
