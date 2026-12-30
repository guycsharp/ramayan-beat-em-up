## Tells a phone from a computer.
class_name Device
extends RefCounted

## Written after "--" on the command line, a computer shows what a phone would.
const AS_PHONE := "phone"


static func is_phone() -> bool:
	return OS.has_feature("mobile") or (OS.is_debug_build() and AS_PHONE in OS.get_cmdline_user_args())


## The name of its section in the config files.
static func kind() -> StringName:
	return DefinitionCatalog.PHONE if is_phone() else DefinitionCatalog.COMPUTER
