## How finely the game is drawn on one kind of device, as described in config/graphics.json.
class_name GraphicsDefinition
extends RefCounted

const COMPUTER := &"computer"
const PHONE := &"phone"

## The share of the screen's own points at which the 3D picture is drawn. Text stays sharp.
var sharpness: float
## How many samples smooth the edges of the models: 0, 2, 4 or 8.
var smooth_edges: int
## 0 sets no limit.
var pictures_per_second: int
