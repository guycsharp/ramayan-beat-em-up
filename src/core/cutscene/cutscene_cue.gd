## One thing somebody does in a cutscene.
class_name CutsceneCue
extends RefCounted

const LEFT := &"left"
const RIGHT := &"right"
const SHOWN := &"shown"
const HIDDEN := &"hidden"

var who: StringName
## Counted from the beginning of the step.
var after_seconds := 0.0
## How long moving and growing take. 0 means at once.
var over_seconds := 0.0
var animation := &""
## How long the animation takes, or 0 for its natural length.
var animation_seconds := 0.0
## Left, right, or the name of someone to turn to. Empty to stay as they are.
var face := &""
## Whose place they take. Empty for none.
var stand_at := &""
## Forward in the direction they face, up, and towards the camera.
var move := Vector3.ZERO
## Moves to this far from the one they face instead. 0 for no such move.
var distance_metres := 0.0
## 0 leaves the size as it is.
var size := 0.0
var visibility := &""
## A glowing painting that opens around them. Empty for none.
var burst := ""
var burst_metres := 0.0
var has_sparks := false
var sparks := Color.WHITE
var shakes := false
## A name in the effects of sounds.json. Empty for none.
var sound := &""
