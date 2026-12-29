## The Himalaya at night, where the healing herbs shine. Their mountain stands where the level ends.
class_name HimalayaScenery
extends Scenery

const PEAKS: Array[String] = ["himalaya/peaks_1", "himalaya/peaks_2"]
const HERB_MOUNTAIN := "himalaya/herb_mountain"
const TREES: Array[String] = ["himalaya/tree_1", "himalaya/tree_2"]
const HUTS: Array[String] = ["himalaya/hut_1", "himalaya/hut_2"]
const ROCKS: Array[String] = ["himalaya/rock"]
const HERBS: Array[String] = ["himalaya/herb"]
const THINGS: Array[String] = [
	"himalaya/berries", "himalaya/crystal", "himalaya/rock", "himalaya/crystal",
]
## From here on, as a share of the level, the herbs grow everywhere.
const HERBS_FROM := 0.55


func _init() -> void:
	_lamplit = HERBS + HUTS
	_lamplit.append(HERB_MOUNTAIN)


func _add_details(length: float) -> void:
	var from := -MARGIN
	var to := length + MARGIN
	_add_sky("himalaya/sky", length)
	_add_ground("himalaya/path", "himalaya/path", length)
	_add_row(PEAKS, from - 14.0, to + 14.0, Vector2(-36, -32), Vector2(9.0, 11.0), Vector2(15, 20), -1.0)
	_add_row(TREES, from - 4.0, to + 4.0, Vector2(-18, -13), Vector2(4.0, 5.6), Vector2(2.6, 4.6))
	_add_row(HUTS, from + 6.0, length * HERBS_FROM, Vector2(-8.5, -8.0), Vector2(3.6, 4.2), Vector2(22, 28))
	_add_row(TREES, from, length * HERBS_FROM, Vector2(-7.5, -5.8), Vector2(3.8, 5.0), Vector2(7.0, 11.0))
	_add_row(ROCKS, from + 3.0, to, Vector2(-7.0, -5.6), Vector2(1.4, 2.2), Vector2(6.0, 9.0))
	_add_row(THINGS, from, to, Vector2(-4.6, -3.6), Vector2(0.6, 1.0), Vector2(3.0, 5.0))
	props[&"herb_mountain"] = _add_sprite(
		HERB_MOUNTAIN, Vector3(length - 9.0, -0.5, -12.0), 11.0)
	_add_row(HERBS, length * HERBS_FROM, to, Vector2(-5.4, -3.4), Vector2(0.7, 1.1), Vector2(1.6, 2.8))
