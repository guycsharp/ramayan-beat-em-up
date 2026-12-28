## The mood of a level's scenery, as described in config/lighting.json.
class_name LightingDefinition
extends RefCounted

## Colours the paintings. White leaves them as they were painted.
var tint: Color
var sky_tint: Color
## The light on the characters.
var character_light: Color
## Far things fade towards this colour.
var haze: Color
## How much of the haze is seen for each metre behind the path, from 0 to 1.
var haze_per_metre: float
