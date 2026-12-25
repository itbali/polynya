extends Camera3D
# Камера-шпион для проверки: spy=<вид> — следует за врагом в бою, пишет смены клипов
var e: Enemy; var log_t := 0.0; var sw := 0; var last := ""; var t := 0.0; var off := Vector3.ZERO
func _ready() -> void: fov = 42.0; near = 0.1; far = 400.0; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; process_priority = 100
func _process(dt: float) -> void:
	if G.main.mode != "play" or G.in_cut: return
	if e == null or not is_instance_valid(e) or e.dead:
		e = null; var bd := 1e9
		for x in get_tree().get_nodes_in_group("enemy"): if x.kind == G.args.spy and not x.dead and x.alert: var d: float = x.global_position.distance_to(G.player.global_position); if d < bd: bd = d; e = x
		if e == null: return
		print("SPY ", e.kind, " ", e.global_position); off = Vector3.ZERO
	current = true; G.hud.visible = false; t += dt; var c := e.get_global_transform_interpolated().origin + Vector3.UP * (0.95 if e.d.h > 1.2 else 0.5)
	var R: float = {"mite": 1.8, "spitter": 5.2, "hound": 4.4}.get(e.kind, 4.0); var to := G.player.global_position - c; to.y = 0; var w := to.normalized().rotated(Vector3.UP, 1.1) * R + Vector3.UP * R * 0.22; off = w if off == Vector3.ZERO else off.slerp(w, minf(1.0, dt * 1.5)); global_position = c + off
	var q := PhysicsRayQueryParameters3D.create(c, global_position, 1); var r := get_world_3d().direct_space_state.intersect_ray(q); if r: global_position = r.position + (c - r.position).normalized() * 0.2
	look_at(c)
	if e.rig.cur != last: last = e.rig.cur; sw += 1
	log_t -= dt; if log_t < 0: log_t = 0.25; print("SPY %.2f %s темп %.2f v %.2f ry %.2f gy %.2f hy %.2f rev %s st %s смен %d" % [t, e.rig.cur, e.rig.ap.speed_scale, e.rig.sm, e.rig.ry, e.rig.gy, e.rig.hy, e.rig.rev, e.st, sw])
