extends Node
# Автопрохождение для проверки: ведёт игрока по маршруту, стреляет и нажимает кнопки.
const ROUTE := [["go", 0, 0, -6.6], ["break"], ["go", 0, 0, -10], ["go", 0.2, 0, -16.6], ["clear"], ["go", 0, 0, -24.6], ["clear"], ["go", 6, 0, -27.6], ["go", 9.1, 0, -27.5], ["go", 12.4, 0, -27.6], ["go", 15.6, 0, -27.6], ["clear"], ["go", 18, 0, -30.4], ["go", 27.8, 0, -30.4], ["clear"], ["go", 32.0, 0, -29.6], ["use", "sw_lab"], ["clear"], ["go", 30, 0, -33.2], ["go", 30, 0, -36], ["go", 30, -4, -44.6], ["clear"], ["go", 30, -4, -54], ["go", 30, -4, -57.5], ["go", 34.8, -4, -57.4], ["clear"], ["go", 44.6, -9, -75], ["clear"], ["use", "pump3"], ["clear"], ["use", "pump2"], ["clear"], ["use", "pump1"], ["clear"], ["go", 16.5, -9, -74], ["go", 12.6, -9, -74], ["go", 10.6, -9, -74], ["clear"], ["go", -1, -9, -74], ["clear"], ["flag", "clear_soldier"], ["go", -4, -9, -83.5], ["go", -4, -9, -88], ["go", -4, -9, -93], ["clear"], ["go", -4, -9, -103], ["clear"], ["go", -6.6, -9, -108.2], ["go", -4, -9, -113], ["clear"], ["go", -4, -9, -125.6], ["go", -4, -9, -130.4], ["go", -4, -9, -134.4], ["go", -4, -9, -141], ["boss"], ["end"]]
var i := 0; var t := 0.0; var path := PackedVector3Array(); var pi := 0; var pt := 0.0; var stuck := 0.0; var lastp := Vector3.ZERO; var log_t := 0.0; var god := false
func _ready() -> void:
	G.player.god = G.args.get("god", "1") == "1"; var s: String = G.args.get("cp", "Z0"); var skip_to: Dictionary = {"Z0": 0, "Z1": 2, "Z2": 10, "Z3": 19, "Z4": 23, "Z5": 34, "Z6": 41, "Z7": 51, "Z8": 53}; i = skip_to.get(s, 0); G.player.auto = {"speed": float(G.args.get("speed", "9"))}
func near() -> Node3D:
	var b: Node3D = null; var bd := 45.0; var c: Vector3 = G.player.cam.global_position
	for e in get_tree().get_nodes_in_group("enemy"):
		if e.dead: continue
		var d: float = e.global_position.distance_to(c); if d < bd: b = e; bd = d
	return b
func sees(p: Vector3) -> bool: return G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(G.player.cam.global_position, p, 1)).is_empty()
func aim(p: Vector3) -> void: var v: Vector3 = p - G.player.cam.global_position; G.player.yaw = atan2(-v.x, -v.z); G.player.pitch = atan2(v.y, Vector2(v.x, v.z).length())
func walk(to: Vector3, dt: float) -> bool:
	var pl: Player = G.player; var v := to - pl.global_position; if Vector2(v.x, v.z).length() < 0.8 and absf(v.y) < 1.6: pl.auto.move = Vector3.ZERO; path = PackedVector3Array(); return true
	pt -= dt; if pt <= 0: pt = 0.5; path = NavigationServer3D.map_get_path(G.level.nav_map, pl.global_position, to, true); pi = 1
	while pi < path.size() and Vector2(path[pi].x - pl.global_position.x, path[pi].z - pl.global_position.z).length() < 0.4: pi += 1
	var g := path[pi] if pi < path.size() else to; var d := g - pl.global_position; d.y = 0; pl.auto.move = d.normalized(); if pl.global_position.distance_to(lastp) < dt * 0.8: stuck += dt
	else: stuck = maxf(0, stuck - dt * 2)
	lastp = pl.global_position; if stuck > 1.2: pl.auto.jump = true; pl.auto.move = d.normalized().rotated(Vector3.UP, randf_range(-1.4, 1.4)); 
	if stuck > 5.0: print("AUTO STUCK at ", pl.global_position, " to ", to, " path ", path.size()); G.state("stuck", [i, str(pl.global_position)]); stuck = 0; pl.global_position = NavigationServer3D.map_get_closest_point(G.level.nav_map, g) + Vector3.UP * 0.1
	return false
func fight(e: Node3D, dt: float) -> void:
	var pl: Player = G.player; var p: Vector3 = e.global_position + Vector3.UP * e.get_meta("h", 0.8); aim(p); var see := sees(p); var d := p.distance_to(pl.global_position); pl.auto.erase("f1")
	for w in (["shotgun", "pistol", "arcgun", "crowbar"] if d < 9 else ["arcgun" if d < 15 else "pistol", "pistol", "shotgun", "crowbar"]):
		if pl.have.has(w) and (w == "crowbar" or pl.ammo[w] + pl.mag.get(w, 0) > 0):
			if pl.cur != w and pl.want == "":
				pl.select(w)
			break
	if pl.ammo.pistol < 5: pl.ammo.pistol = 30
	if see and (pl.cur != "crowbar" or d < 2.2): pl.auto.f1 = true
	if not see or (pl.cur == "crowbar" and d > 1.8) or d > 22: walk(e.global_position, dt)
	else: pl.auto.move = Vector3.ZERO
func _process(dt: float) -> void:
	if G.main.mode != "play" or G.player.dead or G.paused: return
	t += dt; log_t -= dt; var pl: Player = G.player; if log_t <= 0: log_t = 2.0; G.state("step", i); print("AUTO step ", i, " ", ROUTE[mini(i, ROUTE.size() - 1)], " pos ", pl.global_position.snapped(Vector3.ONE * 0.1), " alive ", G.level.alive(), " hp ", int(pl.hp), " fps ", Engine.get_frames_per_second(), (" BOSS %d sh %.1f open %.1f st %s use %s cur %s" % [G.main.boss.hp, G.main.boss.shield, G.main.boss.open_t, G.main.boss.st, pl.use_t, pl.cur]) if G.main.boss else "")
	if i >= ROUTE.size(): return
	var r: Array = ROUTE[i]; var e := near(); var nx := false
	if r[0] != "boss" and e and e.alert and (r[0] == "clear" or e.global_position.distance_to(pl.global_position) < 9.0) and (e.kind != "drone" or t < 25):
		fight(e, dt)
		if t > 40:
			print("AUTO kill far ", e.kind, e.global_position)
			e.hurt(9999, e.global_position, Vector3.UP, "arc")
		return
	pl.auto.erase("f1")
	match r[0]:
		"go":
			if e == null or not e.alert: aim(pl.cam.global_position + (pl.auto.get("move", Vector3.FORWARD) as Vector3) + Vector3(0, -0.02, 0))
			nx = walk(Vector3(r[1], r[2], r[3]), dt)
		"clear": nx = t > 0.8
		"break":
			var b: Node3D = null; for n in get_tree().get_nodes_in_group("hurt"): if n is Ent.Barricade: b = n
			if b:
				aim(b.global_position + Vector3.UP * 1.2)
				walk(b.global_position + Vector3(0, 0, 1.2), dt)
				if not pl.have.has("crowbar"):
					pl.give("crowbar")
				pl.auto.f1 = true
			else: nx = true
		"use":
			for n in get_tree().get_nodes_in_group("use"):
				if n is Ent.Button3D and n.e.id == r[1]:
					if n.used: nx = true; continue
					var q: Vector3 = n.global_position + n.global_basis.z * 0.9; q.y = NavigationServer3D.map_get_closest_point(G.level.nav_map, q).y; aim(n.global_position); if walk(q, dt) or n.global_position.distance_to(pl.cam.global_position) < 2.2: if pl.use_t == n: n.use()
		"flag": nx = G.flags.has(r[1])
		"boss":
			var b: Boss = G.main.boss
			if b == null: walk(Vector3(-4, -9, -143), dt); return
			if b.dead: nx = true
			elif b.shield > 0.3 and b.open_t <= 0:
				var best: Node3D = null; for n in get_tree().get_nodes_in_group("use"): if n is Ent.Button3D and n.e.get("group", "") == "coils" and n.usable() and (best == null or n.global_position.distance_to(pl.global_position) < best.global_position.distance_to(pl.global_position)): best = n
				if best: var q: Vector3 = best.global_position + best.global_basis.z * 0.9; q.y = -9; if walk(q, dt) or best.global_position.distance_to(pl.cam.global_position) < 2.0: aim(best.global_position); if pl.use_t == best: best.use()
			else:
				pl.auto.move = Vector3.ZERO
				aim(b.core())
				if pl.cur != "shotgun":
					pl.select("shotgun")
				pl.ammo.shotgun = 20; pl.auto.f1 = true
		"end":
			G.state("done", true)
			print("AUTO DONE")
	if nx: i += 1; t = 0
