## One magic power, as described in config/magic. It fells every enemy, but never a boss.
class_name MagicDefinition
extends RefCounted

var id: StringName
var display_name: String:
	get: return Texts.of(name_key())
## A short line shown under the name.
var meaning: String:
	get: return Texts.of(meaning_key())
## The scene that shows it.
var effect: String
## Heard when it strikes.
var sound: StringName
var animation: StringName
## When it begins to show, such as an arrow leaving the bow, when it strikes, and when the hero can move again.
var release_seconds: float
var strike_seconds: float
var duration_seconds: float
## 0 leaves a boss unharmed. A boss always keeps at least 1 health.
var boss_damage: float


func name_key() -> StringName:
	return StringName("magic.%s.name" % id)


func meaning_key() -> StringName:
	return StringName("magic.%s.meaning" % id)
