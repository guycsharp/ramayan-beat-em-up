## What a character rides on, as described by "mount" in config/models.
class_name MountDefinition
extends RefCounted

var file: String
var scale := 1.0
## How high the rider stands above the place where a walker's feet would be.
var deck_metres: float
## Who is carried along behind the rider, if anyone, and how far behind.
var passenger_file := ""
var passenger_scale := 1.0
var passenger_behind_metres := 0.0
