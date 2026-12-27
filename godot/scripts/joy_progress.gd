extends RefCounted

## A single visit. Count a kind of interaction once, regardless of the machine,
## room, or venue in which the player tries it again.
signal changed(points: int, threshold: int)

const VENUE_LIMIT := 3
var threshold: int
var points := 0
var _seen := {}
var _visits := {}


func _init(required := 5) -> void:
	threshold = maxi(1, required)


func record(venue: StringName, activity: StringName) -> void:
	if venue == &"" or activity == &"" or _seen.has(activity): return
	var count := int(_visits.get(venue, 0))
	if qualified() or count >= VENUE_LIMIT: return
	_seen[activity] = true
	_visits[venue] = count + 1
	points += 1
	changed.emit(points, threshold)


func take_packet() -> void:
	if not qualified():
		points = threshold
		changed.emit(points, threshold)


func qualified() -> bool:
	return points >= threshold


func reset() -> void:
	points = 0
	_seen.clear()
	_visits.clear()
	changed.emit(0, threshold)
