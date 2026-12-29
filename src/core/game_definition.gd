## What to start with, as described in config/game.json.
class_name GameDefinition
extends RefCounted

## The heroes that can be played, in the order the menu shows them.
var heroes: Array[StringName] = []
## Used until the player picks another one in the menu.
var difficulty: StringName
## The level whose scenery stands behind the menus.
var menu_level: StringName
var ending := EndingDefinition.new()
