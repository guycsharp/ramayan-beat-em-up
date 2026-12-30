## How large buttons and text are on one kind of device, as described in config/screen_sizes.json.
## The screen is 720 high. On a phone 84 is about 8 mm, the least a thumb hits safely.
class_name ScreenSizesDefinition
extends RefCounted

var button_height: float
## For pages with much on them.
var low_button_height: float
## The same for a long list, such as that of the levels.
var list_button_height: float
var list_button_width: float
var list_text: int
var list_columns: int
## For explanations.
var small_text: int
var slider_height: float
var cutscene_text: int
## How much of the screen the dark bar behind that text takes.
var cutscene_bar_share: float
## Whether pages have a button to go back, and a warrior is looked at before the fight begins.
var made_for_touch: bool
