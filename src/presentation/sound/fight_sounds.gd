## Lets everything that happens to a fighter be heard.
class_name FightSounds
extends RefCounted

const OF_DELIVERY: Dictionary[StringName, StringName] = {
	AttackDefinition.MELEE: SoundDefinition.SWING,
	AttackDefinition.PROJECTILE: SoundDefinition.LAUNCH,
	AttackDefinition.GRAB: SoundDefinition.GRAB,
	AttackDefinition.RALLY: SoundDefinition.RALLY,
	AttackDefinition.SHOCKWAVE: SoundDefinition.SHOCKWAVE,
}


static func listen_to(actor: Actor, player: SoundPlayer) -> void:
	actor.struck_out.connect(func(attack: AttackDefinition) -> void:
		player.play(OF_DELIVERY[attack.delivery]))
	actor.was_hit.connect(func(attack: AttackDefinition) -> void:
		player.play(SoundDefinition.hit_with(attack.damage_type)))
	actor.animation_requested.connect(func(animation: StringName, _seconds: float) -> void:
		if animation == &"jump":
			player.play(SoundDefinition.JUMP))
	actor.dodged.connect(func(_direction: Vector2, _seconds: float) -> void:
		player.play(SoundDefinition.JUMP))
	actor.enraged.connect(player.play.bind(SoundDefinition.FURY))
	actor.died.connect(func() -> void:
		var gives_up := actor.is_boss and actor.definition.on_defeat != CharacterDefinition.DIE
		player.play(SoundDefinition.YIELD if gives_up else SoundDefinition.DEFEAT))
