## One picture of a cutscene: a line of text, where the camera looks, and what happens meanwhile.
class_name CutsceneStep
extends RefCounted

var seconds: float
## The character who says the text. Empty for the storyteller.
var speaker := &""
## The words that are shown. Empty for a step without any.
var text_key := &""
## Who the camera looks at, in the middle between them. Empty to leave it where it is.
var look_at: Array[StringName] = []
## 1 shows as much as in a fight, 2 half as much.
var zoom := 1.0
var look_height := 1.2
var cues: Array[CutsceneCue] = []
