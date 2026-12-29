## Rikshabila, the bear's cave. Behind the dark hall lies the golden garden that Maya made.
class_name BearsCaveScenery
extends CaveScenery

const GOLDEN_TREES: Array[String] = ["golden_cave/tree_1", "golden_cave/tree_2"]
const PAVILIONS: Array[String] = ["golden_cave/pavilion_1", "golden_cave/pavilion_2"]
const TREASURES: Array[String] = [
	"golden_cave/lotus_1", "golden_cave/bush_1", "golden_cave/pond_1", "golden_cave/crystals_1",
	"golden_cave/lotus_2", "golden_cave/bush_2", "golden_cave/pond_2", "golden_cave/crystals_2",
]
## Where the garden begins, as a share of the level.
const GARDEN_FROM := 0.45


func _init() -> void:
	super()
	_lamplit = _lamplit + GOLDEN_TREES + PAVILIONS + TREASURES


func _add_details(length: float) -> void:
	super(length)
	var from := length * GARDEN_FROM
	var to := length + MARGIN
	_add_row(PAVILIONS, from + 9.0, to, Vector2(-6.4, -6.2), Vector2(4.2, 4.6), Vector2(15.0, 18.0))
	_add_row(GOLDEN_TREES, from, to, Vector2(-6.2, -5.4), Vector2(3.4, 4.4), Vector2(4.5, 7.0))
	_add_row(TREASURES, from - 3.0, to, Vector2(-4.4, -3.4), Vector2(0.8, 1.2), Vector2(2.4, 4.0))
