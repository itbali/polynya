extends Node
# Автопрохождение для проверки: ведёт игрока по маршруту, стреляет и нажимает кнопки.
const ROUTE := [["go", 3.0, 0, -3.8], ["suit"], ["go", 0, 0, -6.6], ["break"], ["go", 0, 0, -10], ["go", 0.2, 0, -16.6], ["clear"], ["go", 0, 0, -24.6], ["clear"], ["go", 6, 0, -27.6], ["go", 9.1, 0, -27.5], ["go", 12.4, 0, -27.6], ["go", 15.6, 0, -27.6], ["clear"], ["go", 18.4, 0, -29.2], ["tape", "log1"], ["go", 18, 0, -30.4], ["go", 27.8, 0, -30.4], ["clear"], ["go", 32.0, 0, -29.6], ["use", "sw_lab"], ["clear"], ["go", 30, 0, -33.2], ["go", 30, 0, -36], ["go", 30, -4, -44.6], ["clear"], ["go", 30, -4, -54], ["go", 30, -4, -57.5], ["tape", "log2"], ["go", 34.8, -4, -57.4], ["clear"], ["go", 44.6, -9, -75], ["clear"], ["use", "pump3"], ["clear"], ["use", "pump2"], ["clear"], ["use", "pump1"], ["clear"], ["go", 16.5, -9, -74], ["go", 12.6, -9, -74], ["go", 10.6, -9, -74], ["clear"], ["go", -1, -9, -74], ["clear"], ["flag", "clear_soldier"], ["go", -4, -9, -83.5], ["go", -4, -9, -88], ["go", -4, -9, -93], ["clear"], ["go", -4, -9, -103], ["clear"], ["go", -6.6, -9, -108.2], ["tape", "log3"], ["go", -4, -9, -113], ["clear"], ["go", -4, -9, -125.6], ["go", -4, -9, -130.4], ["tape", "log4"], ["go", -4, -9, -134.4], ["go", -4, -9, -141], ["boss"], ["end"]]
var i := 0; var t := 0.0; var path := PackedVector3Array(); var pi := 0; var pt := 0.0; var stuck := 0.0; var lastp := Vector3.ZERO; var log_t := 0.0; var god := false
# Режим human=1: промахи, задержка реакции, честные патроны, подбор предметов, смерть — для проверки баланса.
var human := false; var err := Vector2.ZERO; var errv := Vector2.ZERO; var react := 0.0; var foe: Node3D; var side := 1.0; var side_t := 0.0; var hp0 := 125.0; var log_z := {}; var cur_z := ""; var was_dead := false; var skill := 3.2; var grab: Node3D; var grab_t := 0.0; var skip := {}
func pickup() -> Node3D:
	var pl: Player = G.player; var b: Node3D = null; var bd := 15.0
	for n in G.level.find_children("*", "Area3D", true, false):
		if not n is Ent.Pickup or n.gone or skip.has(n): continue
		var k: String = n.kind
		if k == "medkit" and pl.hp > 78 or k == "battery" and pl.armor > 80: continue
		if Ent.AMMO.has(k) and pl.ammo[Ent.AMMO[k][0]] >= Player.W[Ent.AMMO[k][0]].max: continue
		var d: float = n.global_position.distance_to(pl.global_position)
		if d < bd and absf(n.global_position.y - pl.global_position.y) < 2.5: bd = d; b = n
	return b
func hum(dt: float) -> void: # учёт и дрожание прицела
	var pl: Player = G.player; var z: String = G.level.cur if "cur" in G.level else "?"; var tot := maxf(pl.hp, 0) + pl.armor
	if z != cur_z: cur_z = z; print("ЗОНА ", z, " время ", snappedf(G.stats.time, 0.1), " hp ", int(pl.hp), " бр ", int(pl.armor), " патр ", pl.mag, pl.ammo, " смертей ", G.stats.deaths)
	if tot < hp0: log_z[z] = log_z.get(z, 0.0) + hp0 - tot
	hp0 = tot; errv += Vector2(randfn(0, 1), randfn(0, 1)) * dt * 22.0 * skill - errv * dt * 5.0 - err * dt * 26.0; err += errv * dt; side_t -= dt; if side_t <= 0: side_t = randf_range(0.5, 1.6); side = [-1.0, 1.0, 0.0][randi() % 3]
func _ready() -> void:
	human = G.args.has("human"); if human: skill = float(G.args.get("skill", "3.2")); G.args.god = "0"; G.args.speed = G.args.get("speed", "5.4"); G.diff = int(G.args.get("diff", "1"))
	G.player.god = G.args.get("god", "1") == "1"; var s: String = G.args.get("cp", "Z0"); var skip_to: Dictionary = {"Z0": 0, "Z1": 4, "Z2": 12, "Z3": 23, "Z4": 27, "Z5": 39, "Z6": 46, "Z7": 57, "Z8": 60}; i = skip_to.get(s, 0); G.player.auto = {"speed": float(G.args.get("speed", "9"))}
func near() -> Node3D:
	var b: Node3D = null; var bd := 45.0; var c: Vector3 = G.player.cam.global_position
	for e in get_tree().get_nodes_in_group("enemy"):
		if e.dead: continue
		var d: float = e.global_position.distance_to(c); if d < bd: b = e; bd = d
	return b
func sees(p: Vector3) -> bool: return G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(G.player.cam.global_position, p, 1)).is_empty()
func aim(p: Vector3, jit := false) -> void:
	var v: Vector3 = p - G.player.cam.global_position; var y := atan2(-v.x, -v.z); var x := atan2(v.y, Vector2(v.x, v.z).length())
	if human:
		if jit: y += deg_to_rad(err.x); x += deg_to_rad(err.y)
		var k := clampf(get_process_delta_time() * 11.0, 0, 1); G.player.yaw = lerp_angle(G.player.yaw, y, k); G.player.pitch = lerpf(G.player.pitch, x, k)
	else: G.player.yaw = y; G.player.pitch = x
func walk(to: Vector3, dt: float) -> bool:
	var pl: Player = G.player; var v := to - pl.global_position; if Vector2(v.x, v.z).length() < 0.8 and absf(v.y) < 1.6: pl.auto.move = Vector3.ZERO; path = PackedVector3Array(); return true
	pt -= dt; if pt <= 0: pt = 0.5; path = NavigationServer3D.map_get_path(G.level.nav_map, pl.global_position, to, true); pi = 1
	while pi < path.size() and Vector2(path[pi].x - pl.global_position.x, path[pi].z - pl.global_position.z).length() < 0.4: pi += 1
	if G.level.cur == "ZA" and pl.global_position.z > -4.9 and pl.global_position.x < 1192.4 and pl.global_position.y < 2.0: path = PackedVector3Array() # в камере сетки нет: прямо в дверь
	var g := path[pi] if pi < path.size() else to; var d := g - pl.global_position; d.y = 0; pl.auto.move = d.normalized(); if pl.global_position.distance_to(lastp) < dt * 0.8: stuck += dt
	else: stuck = maxf(0, stuck - dt * 2)
	lastp = pl.global_position; if stuck > 1.2: pl.auto.jump = true; pl.auto.move = d.normalized().rotated(Vector3.UP, randf_range(-1.4, 1.4)); 
	if stuck > 5.0: print("AUTO STUCK at ", pl.global_position, " to ", to, " path ", path.size()); G.state("stuck", [i, str(pl.global_position)]); stuck = 0; pl.global_position = NavigationServer3D.map_get_closest_point(G.level.nav_map, g) + Vector3.UP * 0.1
	return false
func fight(e: Node3D, dt: float) -> void:
	var pl: Player = G.player; var p: Vector3 = e.global_position + Vector3.UP * e.get_meta("h", 0.8); aim(p, true); var see := sees(p); var d := p.distance_to(pl.global_position); pl.auto.erase("f1")
	for w in (["shotgun", "rifle", "zev", "pistol", "arcgun", "crowbar", "wrench"] if d < 9 else ["rifle", "arcgun" if d < 15 else "pistol", "pistol", "zev", "shotgun", "crowbar", "wrench"]):
		if pl.have.has(w) and (w in Player.MELEE or pl.ammo[w] + pl.mag.get(w, 0) > 0):
			if pl.cur != w and pl.want == "":
				pl.select(w)
			break
	if human:
		if e != foe: foe = e; react = randf_range(0.35, 0.6)
		if see: react -= dt
		else: react = maxf(react, 0.25)
		if d < 4.5 and not pl.cur in Player.MELEE: pl.auto.move = (pl.global_position - e.global_position).normalized() + pl.global_basis.x * side * 0.6
		elif see and d < 22 and not pl.cur in Player.MELEE: pl.auto.move = pl.global_basis.x * side
	elif pl.ammo.pistol < 5: pl.ammo.pistol = 30
	if (see or d < 2.2) and (react <= 0 or not human) and (not pl.cur in Player.MELEE or d < 2.2): pl.auto.f1 = true
	if not see or (pl.cur in Player.MELEE and d > 1.8) or d > 22: walk(e.global_position, dt)
	elif not human: pl.auto.move = Vector3.ZERO
func _process(dt: float) -> void:
	if human and G.main.boss and G.main.boss.dead and not has_meta("fin"): set_meta("fin", 1); print("ИТОГ время ", int(G.stats.time), " смертей ", G.stats.deaths, " урон ", G.player.hits_by, " урон по зонам ", log_z, " выстр ", G.stats.shots, " попад ", G.stats.hits, " патр ", G.player.ammo); if G.args.get("quit", "") == "1": get_tree().quit()
	if G.main.mode == "end" and not has_meta("end"): set_meta("end", 1); print("ИТОГ время ", int(G.stats.time), " смертей ", G.stats.deaths, " урон ", G.player.hits_by, " урон по зонам ", log_z, " убито ", G.stats.kills, " выстр ", G.stats.shots, " попад ", G.stats.hits, " патр ", G.player.ammo); if G.args.has("quit"): get_tree().quit()
	if G.main.mode != "play" or G.paused: return
	if G.main.act: chapter(dt); return
	if human and G.player.dead != was_dead: was_dead = G.player.dead; if was_dead: print("СМЕРТЬ в ", cur_z, " шаг ", i, " ", G.player.global_position.snapped(Vector3.ONE * 0.1), " врагов ", G.level.alive(), " босс ", int(G.main.boss.hp) if G.main.boss else "-")
	if G.player.dead: t = 0; path = PackedVector3Array(); return
	if human:
		hum(dt); if G.main.boss and G.main.boss.live and ROUTE[mini(i, ROUTE.size() - 1)][0] == "go": i = ROUTE.size() - 2; t = 0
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
	if human and r[0] != "break" and (e == null or not e.alert or e.global_position.distance_to(pl.global_position) > 14) and (r[0] != "boss" or pl.hp < 60 or pl.ammo.shotgun + pl.mag.shotgun < 6):
		if grab == null or not is_instance_valid(grab) or grab.gone: grab = pickup(); grab_t = 0.0
		if grab:
			grab_t += dt; if grab_t > 9.0: skip[grab] = true; grab = null; return
			aim(grab.global_position + Vector3.UP * 0.3); walk(grab.global_position, dt); if pl.global_position.distance_to(grab.global_position) < 0.8: grab_t += dt * 8
			return
	match r[0]:
		"go":
			if e == null or not e.alert: aim(pl.cam.global_position + (pl.auto.get("move", Vector3.FORWARD) as Vector3) + Vector3(0, -0.02, 0))
			nx = walk(Vector3(r[1], r[2], r[3]), dt)
		"suit": # подойти к нише и надеть костюм
			nx = pl.suited
			if not nx and G.main.stand: aim(G.main.stand.global_position); pl.auto.move = Vector3.ZERO; if pl.use_t == G.main.stand and t > 0.4: pl.use_t.use()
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
		"tape":
			nx = true
			for n in get_tree().get_nodes_in_group("use"):
				if n is Ent.Tape and n.id == r[1] and n.usable():
					nx = t > 14.0; var q: Vector3 = n.global_position + n.global_basis.z * 0.8; q.y = NavigationServer3D.map_get_closest_point(G.level.nav_map, q).y; aim(n.global_position); if walk(q, dt) or n.global_position.distance_to(pl.cam.global_position) < 2.2: if pl.use_t == n: n.use(); print("TAPE ", r[1])
		"flag": nx = G.flags.has(r[1])
		"boss":
			var b: Boss = G.main.boss
			if b == null: walk(Vector3(-4, -9, -143), dt); return
			if human and not b.dead:
				var pd := Vector2(pl.global_position.x - b.global_position.x, pl.global_position.z - b.global_position.z).length()
				for wv in b.waves: if pd > wv and pd - wv < 2.4 and not has_meta("wj"): set_meta("wj", 1); get_tree().create_timer(0.6).timeout.connect(func(): remove_meta("wj")); if randf() < 0.7: pl.auto.jump = true
				if e and e.global_position.distance_to(pl.global_position) < 6.5 and b.open_t <= 0: fight(e, dt); return
				if b.open_t <= 0 and pd < 7.0: pl.auto.move = (pl.global_position - b.global_position).normalized()
			if b.dead: nx = true
			elif b.shield > 0.3 and b.open_t <= 0:
				var best: Node3D = null; for n in get_tree().get_nodes_in_group("use"): if n is Ent.Button3D and n.e.get("group", "") == "coils" and n.usable() and (best == null or n.global_position.distance_to(pl.global_position) < best.global_position.distance_to(pl.global_position)): best = n
				if best: var q: Vector3 = best.global_position + best.global_basis.z * 0.9; q.y = -9; if walk(q, dt) or best.global_position.distance_to(pl.cam.global_position) < 2.0: aim(best.global_position); if pl.use_t == best: best.use()
			else:
				pl.auto.move = pl.global_basis.x * side if human else Vector3.ZERO
				aim(b.core(), true)
				var w := "shotgun"
				if human: w = "shotgun" if pl.ammo.shotgun + pl.mag.shotgun > 0 else ("arcgun" if pl.ammo.arcgun > 0 and b.core().distance_to(pl.cam.global_position) < 15 else "pistol")
				if pl.cur != w and pl.want == "":
					pl.select(w)
				if not human: pl.ammo.shotgun = 20
				pl.auto.f1 = true
		"end":
			G.state("done", true)
			print("AUTO DONE"); if human and not has_meta("fin"): set_meta("fin", 1); print("ИТОГ время ", int(G.stats.time), " смертей ", G.stats.deaths, " урон ", G.player.hits_by, " урон по зонам ", log_z, " выстр ", G.stats.shots, " попад ", G.stats.hits, " патр ", G.player.ammo); if G.args.has("quit"): get_tree().quit()
	if nx: i += 1; t = 0

func goal() -> Vector3: # куда идти в новых главах
	var a: Node = G.main.act; var M: Dictionary = G.level.marks; var p: Vector3 = G.player.global_position
	if a is Abyss:
		if a.st == "run": return Vector3(Abyss.gate.global_position.x, p.y, Abyss.gate.global_position.z)
		if a.st == "charge": return a.lk.global_position + (p - a.lk.global_position).normalized() * 3.4
		var b: Node3D = null
		for l in get_tree().get_nodes_in_group("lock"): if not l.done and (l.k < 2 or a.done >= 2) and (b == null or l.global_position.distance_to(p) < b.global_position.distance_to(p)): b = l
		if b and Vector2(b.global_position.x - p.x, b.global_position.z - p.z).length() < 6.0 and absf(b.global_position.y - p.y) < 2.0: var o: Vector3 = p - b.global_position; o.y = 0; return b.global_position + o.normalized() * 1.9 + Vector3.DOWN * 0.2
		return b.stand() if b else p
	if a is Ship: return ship_goal(a, M, p)
	if a is Town: return town_goal(a, M, p)
	if a is Keeper: return p
	match a.st:
		"out", "road": return M.yard if p.distance_to(M.pad) < 8.0 or p.z < 24.0 else M.pad + Vector3(-1, 0, 0)
		"jam": return M.jam + Vector3(3, 0, 4)
		"beacon", "hold": return a.bea.global_position + Vector3(-1.2, 0, 1.2)
		"cat": return M.jam + Vector3(4.0 * sin(G.stats.time * 0.35), 0, 2.0)
		"fly": return M.pad if a.heli and a.heli.down else M.pad + Vector3(-9, 0, -4)
	return p
func find_pk(k: String, p: Vector3) -> Vector3:
	for n in G.level.find_children("*", "Area3D", true, false): if n is Ent.Pickup and not n.gone and n.kind == k: return Vector3(n.global_position.x, G.player.global_position.y, n.global_position.z)
	return p
const HUTC := [Vector3(1699.9, 15.75, 41.6), Vector3(1699.9, 16.7, 38.95), Vector3(1700.0, 17.37, 38.8), Vector3(1702.5, 18.3, 37.2)]
const HUTB := [Vector3(1737.6, 15.75, -11.9), Vector3(1734.95, 16.7, -11.9), Vector3(1734.75, 17.37, -12.05), Vector3(1733.4, 18.3, -14.5)]
var hk := 0; var hop_t := 0.0
func town_goal(a: Town, M: Dictionary, p: Vector3) -> Vector3:
	match a.st:
		"yard": return M.hall5
		"school": return M.vera5 + Vector3(1.6, 0, 0) if not G.args.has("gym") or a.once.has("gym") else M.gym
		"brief", "cut", "wait": return p
		"zina": return M.zina + Vector3(0, 0, 1.4)
		"storm": return M.zland + Vector3(sin(G.stats.time * 0.7) * 0.8, 0, 0)
		"boiler": return M.boilin
		"petr": return M.petr + Vector3(0, 0, 1.3)
		"valves":
			var b: Vector3 = p; var bd := 1e9
			for v in get_tree().get_nodes_in_group("valve5"): if v.usable() and v.global_position.distance_to(p) < bd: bd = v.global_position.distance_to(p); b = v.global_position + v.global_basis.z * 0.9 + Vector3.DOWN * 1.1
			return b
		"heat": return M.boilin + Vector3(sin(G.stats.time * 0.5) * 2.0, 0, -1.0)
		"roofb": return M.roofb
		"roofc": return M.rez1 + Vector3(-1.2, 0, 0.8)
		"ladder": return M.ladtop + Vector3(0, -0.1, 1.0)
	return p
func hop(to: Vector3) -> bool: # прямиком, через щели и уступы — прыжком
	var pl: Player = G.player; var d := to - pl.global_position; var up := d.y; d.y = 0.0; var h := d.length(); if h < 0.45 and absf(up) < 0.7: pl.auto.move = Vector3.ZERO; return true
	var n := d.normalized(); pl.auto.move = n * clampf(h * 1.2, 0.25, 0.55 if up > 0.3 else 1.0); aim(pl.cam.global_position + n + Vector3(0, -0.25, 0))
	if pl.is_on_floor():
		var w := pl.get_world_3d().direct_space_state; var q := pl.global_position + n * 0.75 + Vector3.UP * 0.4; var gap := w.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * (0.85 if Flip.live else 1.3), 1)).is_empty()
		if gap and h > 1.4 or up > 0.35 and h < 2.0 or Vector2(pl.velocity.x, pl.velocity.z).length() < 0.6 and hop_t > 0.7: pl.auto.jump = true; hop_t = 0.0
	return false
func climb5(L: Array, dt: float) -> void: # на будку по ящикам и вверх
	var pl: Player = G.player; hop_t += dt; var y := pl.global_position.y
	if hk > 0 and y < 16.2 and pl.is_on_floor() and (hop_t > 2.5 or hk > 1): hk = 0 # упал обратно на крышу: снова к ящикам
	if hk == 0:
		if walk(L[0], dt): hk = 1; hop_t = 0.0
	elif hk < L.size():
		if hop(L[hk]): hk += 1; hop_t = 0.0
	else:
		pl.auto.move = Vector3.ZERO; if pl.is_on_floor(): pl.auto.jump = true
		if y < 17.6 and pl.is_on_floor(): hk = 0
func town_move(a: Town, dt: float, e: Node3D) -> bool:
	var pl: Player = G.player; var p := pl.global_position
	if a.st == "ladder": for n in get_tree().get_nodes_in_group("use"): if n is Town.Rung and n.up and n.usable() and n.global_position.distance_to(pl.cam.global_position) < 2.2: aim(n.global_position); if pl.use_t == n: n.use(); print("ACT use лестница")
	if G.args.has("tm") and Engine.get_process_frames() % int(G.args.get("tmn", "120")) == 0: print("TM ", a.st, " hk ", hk, " фаза ", a.bird.phase if a.bird else -1, " вид ", int(a.bird.hp) if a.bird else 0, " поз ", a.bird.position.snapped(Vector3.ONE * 0.1) if a.bird else 0, " брюхо ", a.bird.belly if a.bird else 0, " выстр ", G.stats.shots, "/", G.stats.hits, " машин ", G.level.get_children().filter(func(q): return q is Bird).size(), " ствол ", pl.cur, " цел ", int(pl.ammo.rifle + pl.mag.rifle), " движение ", pl.auto.get("move", 0), " f1 ", pl.auto.get("f1", false), " пол ", pl.is_on_floor(), " ", p.snapped(Vector3.ONE * 0.1))
	if a.st == "hut" and not human and not Flip.on and p.y < 15.2 and pl.is_on_floor(): G.main.place(a.M("roofb"), 0.0); hk = 0; return true # провалился в люк
	if a.lost(): # с воды домой: по фонарям вокруг айсберга, по ступеням, с вершины вверх
		hop_t += dt; if a.way.sets.size() < 3: return true
		var bi := 0; for i in 3: if Vector2(Town.Way.top(i).x - p.x, Town.Way.top(i).z - p.z).length() < Vector2(Town.Way.top(bi).x - p.x, Town.Way.top(bi).z - p.z).length(): bi = i
		var c := Town.Way.top(bi); var Q: Array = a.way.sets[bi].road.duplicate(); var rn := Q.size()
		for k in 4: Q.append(Town.Way.step(bi, k))
		Q.append(c); if not has_meta("ls"): set_meta("ls", 1); print("ACT заблудился: айсберг ", bi, " фонарей ", a.way.sets[bi].N, " на льдине ", rn); hk = 0; for i in rn: if p.distance_to(Q[i]) < p.distance_to(Q[hk]): hk = i
		if hk < Q.size():
			if hop(Q[hk]): hk += 1; hop_t = 0.0; print("ACT фонарь ", hk, " высота ", snappedf(p.y, 0.1))
			elif not pl.is_on_floor(): var dv: Vector3 = (Q[hk] - p) * Vector3(1, 0, 1) * 0.9 - pl.velocity * Vector3(1, 0, 1) * 0.55; pl.auto.move = dv.limit_length(1.0) # в слабой тяжести полёт долгий: гасим снос
		else: pl.auto.move = Vector3.ZERO; if pl.is_on_floor(): pl.auto.jump = true
		if Engine.get_process_frames() % 240 == 0: print("ACT .. ", hk, " я ", p.snapped(Vector3.ONE * 0.1), " цель ", Q[mini(hk, Q.size() - 1)].snapped(Vector3.ONE * 0.1))
		return true
	if has_meta("ls") and pl.is_on_floor(): remove_meta("ls"); print("ACT ДОМА на крыше ", Flip.W(p).snapped(Vector3.ONE * 0.1), " цель: ", a.objective())
	if a.fell(): # мимо крыши: к пожарной лестнице
		hk = 0; var b: Node3D = a.lad.b; if pl.is_on_floor(): walk(Vector3(b.global_position.x, p.y, b.global_position.z) + a.lad.out * 0.5, dt)
		if b.global_position.distance_to(pl.cam.global_position) < 2.3: aim(b.global_position); if pl.use_t == b: b.use(); print("ACT use лестница снизу ", a.st)
		return true
	if a.st in ["hut", "ocean", "berg"] and not Flip.on and p.y > 15.2: climb5(HUTB if Flip.W(p).x > 1728.0 else HUTC, dt); return true
	if a.st in ["ocean", "berg"] and Flip.on:
		hop_t += dt; hk = clampi(hk, 0, 30); var L: Array = []
		for i in range(1, 8): L.append(a.W("fl%d" % i))
		for k in 4: L.append(a.W("bs%d" % k))
		L.append(a.W("berg")); if not has_meta("oc"): set_meta("oc", 1); hk = 0; for i in range(0, 7): if p.distance_to(L[i]) < 3.0: hk = i + 1
		if a.st == "berg" and hk < 7: hk = 7
		if p.y < 12.9 and hk > 7 and pl.is_on_floor(): hk = 7
		var ft: Vector3 = L[7] + ((L[7] - L[11]) * Vector3(1, 0, 1)).normalized() * 1.7 - Vector3.UP * 1.05 # подножие первой ступени айсберга
		if hk == 7 and p.y < 12.95 and pl.is_on_floor() and Vector2(p.x - ft.x, p.z - ft.z).length() > 1.1 and p.distance_to(L[11]) < 12.0 and not has_meta("ft"): walk(ft, dt); return true
		if hk == 7 and Vector2(p.x - ft.x, p.z - ft.z).length() < 1.3: set_meta("ft", 1)
		if p.y < 12.95 and Vector2(p.x - L[7].x, p.z - L[7].z).length() > 3.2: remove_meta("ft")
		if hk < L.size():
			var dl: Vector3 = L[hk] - p; if hop(L[hk]) or hk < 7 and pl.is_on_floor() and absf(dl.y) < 0.9 and Vector2(dl.x, dl.z).length() < 0.9: hk += 1; hop_t = 0.0; print("ACT льдина ", hk)
		else: pl.auto.move = Vector3.ZERO; if pl.is_on_floor(): pl.auto.jump = true
		if e and hop_t > 0.4 and e.global_position.distance_to(p) < 9.0 and sees(e.global_position + Vector3.UP * 0.6): fight(e, dt)
		return true
	if a.st == "bird" and a.bird:
		var b: Bird = a.bird; if b.dead: return false
		if not Flip.on and p.y < 9.0 and not human: print("ACT бот упал с крыши, возвращаю"); pl.global_position = a.M("roofc") + Vector3.UP * 0.1; pl.velocity = Vector3.ZERO; hk = 0; return true
		if not Flip.on and (p.y < 15.5 or b.phase == 1 and G.level.cur == "ZU"): walk(a.M("roofc"), dt); return true
		var tg: Vector3 = Vector3.INF
		if b.phase == 1:
			for i in 2: if b.pods[i] > 0.0 and (tg == Vector3.INF or b.podn[i].global_position.distance_to(p) < tg.distance_to(p)): tg = b.podn[i].global_position
		elif b.phase == 2:
			if not Flip.on: climb5(HUTC, dt); return true
			tg = b.parts.hub.global_position
		var run := Vector3.ZERO; for mk in b.marks: var o: Vector3 = (p - mk[0]) * Vector3(1, 0, 1); if mk[1] > b.t and o.length() < 4.2: run += (o + Vector3(0.01, 0, 0)).normalized()
		if tg == Vector3.INF: return false
		aim(tg, true); pl.auto.erase("f1"); if not human: pl.ammo.rifle = 90
		var w := "pistol"; for q in ["rifle", "pistol", "shotgun"]: if pl.have.has(q) and pl.ammo[q] + pl.mag.get(q, 0) > 0: w = q; break
		if pl.cur != w and pl.want == "": pl.select(w)
		if sees(tg) and (b.phase == 1 or b.belly < 0.5): pl.auto.f1 = true
		pl.auto.move = pl.global_basis.x * (side if human else sin(G.stats.time * 0.8)) * 0.7 if p.y < 13.5 or not Flip.on else Vector3.ZERO
		if run != Vector3.ZERO: pl.auto.move = run.normalized()
		return true
	return false
func town_use() -> void:
	var pl: Player = G.player
	for n in get_tree().get_nodes_in_group("use"):
		if not (n is Town.Res or n is Town.Valve) or not n.usable(): continue
		var g: Vector3 = n.aim_at() if n is Town.Res else n.global_position; if g.distance_to(pl.cam.global_position) > (3.0 if n is Town.Res else 2.3): continue
		aim(g); if pl.use_t == n: n.use(); print("ACT use ", n.name if n is Town.Valve else n.id, " ", G.main.act.st)
		return
# ---- глава 6: путь в координатах главы [u, v, y, прыжком]; на стороне 1 y считается от её пола
const K_WAY := {"w1": [[0, 17.6, 0, 0], [-0.4, 22.0, 0.05, 1], [0.4, 25.5, 0.3, 1], [-0.2, 28.9, 0.45, 1], [0, 33.2, 0, 1], [0, 38.4, 0, 0], [0, 40.6, 0, 1]],
	"v1": [[0, 46.2, 0, 0], [0.4, 49.6, 0, 1], [0.2, 54.8, 0, 0], [-2.0, 58.0, 0, 0], [-1.3, 60.6, 0, 0], [-1.35, 62.2, 0, 0], [-1.8, 65.6, 0.15, 1], [-3.6, 69.1, 0.35, 1], [-4.0, 72.9, 0.1, 1], [-4.0, 76.0, 0, 0], [-7.0, 82.0, 0, 0]],
	"w2": [[-1.0, 93.6, 0, 0], [-0.4, 97.0, 0, 1], [0, 100.4, 0, 1], [0, 104.0, 0, 1]],
	"v2": [[0.2, 108.6, 0, 0], [0.0, 112.6, 0, 1], [0.0, 115.8, 0, 0], [-4.0, 119.4, 0, 0]],
	"w3": [[-1.2, 130.2, 0, 0], [-1.1, 133.2, 0.1, 1], [-1.0, 137.4, 0, 1], [2.8, 144.0, 0, 0], [-0.4, 151.0, 0, 0], [-0.4, 154.1, 0.1, 1], [0, 157.0, 0, 1]],
	"v3": [[-3.4, 160.4, 0, 0], [-4.6, 162.0, 0.1, 1], [-7.8, 165.4, 0.6, 1], [-7.6, 176.6, 0.6, 0], [0, 173.0, 0.6, 0]],
	"w4": [[1.6, 181.2, 0.6, 0], [1.6, 184.5, 0.05, 1], [0.2, 187.9, 0.25, 1], [0, 191.0, 0, 1], [0, 195.0, 0, 1]],
	"hall": [[0, 199.6, 0, 0], [0, 202.9, 0, 1], [0, 206.6, 0, 1]]}
var ks := ""; var kt := 0.0
func hop6(to: Vector3) -> bool: # прыжок с расчётом: скорость такая, чтобы приземлиться на плиту, а не за ней
	var pl: Player = G.player; var d := to - pl.global_position; var up := d.y; d.y = 0.0; var h := d.length(); if h < 0.7 and absf(up) < 0.7: pl.auto.move = Vector3.ZERO; return true
	var n := d.normalized(); var vh := Vector2(pl.velocity.x, pl.velocity.z); pl.auto.move = n * clampf(h / 5.2, 0.3, 1.0); aim(pl.cam.global_position + n + Vector3(0, -0.3, 0))
	if pl.is_on_floor():
		var w := pl.get_world_3d().direct_space_state; var q := pl.global_position + n * 0.7 + Vector3.UP * 0.4; var gap := w.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * 0.9, 1)).is_empty()
		if gap and h > 1.0 or vh.length() < 0.6 and hop_t > 0.7: pl.auto.jump = true; hop_t = 0.0
	return false
func keeper_move(a: Keeper, dt: float, e: Node3D) -> bool:
	var pl: Player = G.player; var p := pl.global_position; var q := Flip.W(p); hop_t += dt; kt += dt
	if not human: pl.auto.speed = 5.6 # обычный шаг игрока: прыжки проверяются на той же скорости
	if G.args.has("tm") and Engine.get_process_frames() % int(G.args.get("tmn", "120")) == 0: print("TM ", a.st, " точка ", hk, " верх ", Flip.on, " u %.1f v %.1f y %.1f" % [q.x - 2200.0, -q.z, p.y], " пол ", pl.is_on_floor(), " жилы ", a.cut_n, " босс ", [int(a.boss.hp), a.boss.phase, a.boss.st, a.boss.position.snapped(Vector3.ONE * 0.1)] if a.boss else 0)
	if a.st == "choice":
		for n in a.picks: if n.id == G.args.get("fin6", "leave6"):
			if n.global_position.distance_to(pl.cam.global_position) < 2.6: aim(n.aim_at()); if pl.use_t == n: n.use(); print("ACT use ", n.id)
			walk(Vector3(n.global_position.x, p.y, n.global_position.z), dt)
		return true
	if a.st == "boss" and a.boss:
		var b: Sedov = a.boss; if e and e.global_position.distance_to(p) < 7.0 and sees(e.global_position + Vector3.UP * 0.6): fight(e, dt); return true
		aim(b.chest(), true); if not human: pl.ammo.rifle = 90; pl.ammo.zev = 60
		var w := "pistol"; for x in (["shotgun", "rifle", "arcgun", "zev", "pistol"] if b.chest().distance_to(p) < 11.0 else ["rifle", "zev", "pistol", "shotgun"]): if pl.have.has(x) and pl.ammo[x] + pl.mag.get(x, 0) > 0: w = x; break
		if pl.cur != w and pl.want == "": pl.select(w)
		if sees(b.chest()): pl.auto.f1 = true
		var c := a.W("arena"); var o := Vector3(p.x - c.x, 0, p.z - c.z); var away := (p - b.global_position) * Vector3(1, 0, 1); pl.auto.move = (pl.global_basis.x * side + (-o.normalized() * 0.8 if o.length() > 13.0 else Vector3.ZERO) + (away.normalized() * 0.7 if away.length() < 7.0 else Vector3.ZERO)).limit_length(1.0); if human and randf() < dt * 0.35: pl.auto.jump = true
		return true
	for v in a.veins: if not v.dead and Flip.side(v.global_position) == int(Flip.on) and v.global_position.distance_to(p) < 11.5 and (sees(v.global_position + v.global_basis.y * 1.5) or v.k == 2 and v.global_position.distance_to(p) < 6.0):
		aim(v.global_position + v.global_basis.y * 1.5, true); pl.auto.move = Vector3.ZERO; var w := "shotgun" if pl.ammo.shotgun + pl.mag.shotgun > 0 else "rifle" if pl.ammo.rifle + pl.mag.rifle > 0 else "pistol"
		if pl.cur != w and pl.want == "": pl.select(w)
		pl.auto.f1 = true; return true
	if not K_WAY.has(a.st): pl.auto.move = Vector3.ZERO; return true
	if (a.st in ["v1", "w2", "v3", "w4"]) != Flip.on: # не на той стороне: обратно в ближайший горящий колодец
		var bw: Node3D = null; var c := Vector3.ZERO
		for w in a.wells: var o := Vector3(w.position.x, p.y, -w.position.z if Flip.on else w.position.z); if w.on and (bw == null or o.distance_to(p) < c.distance_to(p)): bw = w; c = o
		ks = ""; hop6(c + (Vector3(4.0, 0, 0) if bw and not bw.armed and not bw.riding else Vector3.ZERO)); return true
	var L: Array = K_WAY[a.st]; var v := -q.z
	if ks != a.st or a.fall_t > 0.6: # новый этап или пустота выбросила обратно: ближайшая точка впереди
		ks = a.st; hk = 0; kt = 0.0; for i in L.size() - 1: if v > L[i][1] + 0.8: hk = i + 1
	if hk >= L.size():
		pl.auto.move = Vector3.ZERO; if kt > 6.0: ks = ""
		return true
	var g: Array = L[hk]; var to := Vector3(2200.0 + g[0], g[2], g[1] if Flip.on else -g[1]); if kt > 25.0: print("ACT застрял ", a.st, " точка ", hk, " u %.1f v %.1f y %.1f" % [q.x - 2200.0, v, p.y]); kt = 0.0; ks = ""; return true
	if hop6(to) if g[3] else (walk(to, dt) or Vector2(to.x - p.x, to.z - p.z).length() < 0.9): hk += 1; hop_t = 0.0; kt = 0.0; print("ACT точка ", a.st, " ", hk, "/", L.size())
	elif not g[3]: aim(pl.cam.global_position + (pl.auto.get("move", Vector3.FORWARD) as Vector3) + Vector3(0, -0.02, 0))
	return true
func ship_goal(a: Node, M: Dictionary, p: Vector3) -> Vector3:
	match a.st:
		"hold": return Vector3(1191.0 if absf(p.z + 2.0) > 0.35 else 1194.0, 0, -2.0) if p.z > -5.0 and p.x < 1192.4 and p.y < 2.0 else Vector3(1193.0, 4.0, -36.6)
		"lab": return M.zb_suit + Vector3(1.2, -1.2, 0) if not G.player.suited else find_pk("zev", M.zb_table)
		"cells", "squad": return M.zb_mid + Vector3(2, 0, -2)
		"arm": return Vector3(1208.4, 4.0, -43.8)
		"arm2":
			for n in get_tree().get_nodes_in_group("use") + G.level.find_children("*", "Area3D", true, false): if n is Ent.Pickup and not n.gone and n.kind in ["rifle", "shotgun", "arcgun"]: return n.global_position
			return Vector3(1209.0, 4.0, -38.0)
		"engine_go": return Vector3(1189.6, 4.0, -62.5) if p.z > -61.5 else Vector3(1200, 0, -72)
		"engine": return Vector3(1200, 0, -70) if G.level.alive() else Vector3(1200, 0, -83)
		"flood": return Vector3(1209.6, 1.0, -96.9) if a.water_n.on else M.lift0 + Vector3(-0.3, 0, 0.2)
		"deck": return Vector3(1200, 8, -103.6) if not a.once.has("br") else Vector3(1196.4, 11.6, -107.4)
		"bridge": return M.zd_br
		"bow": return Vector3(1201.8, 8, -113.5) if p.z > -113.0 else Vector3(1201.0, 8, -118.0)
		"boss": return M.ze_crane + Vector3(0.9, 0, 0) if a.kr and a.kr.st == "clamp" else Vector3(1200.0 + 0.9 * sin(G.stats.time * 0.6), 8.0, -141.5) if a.kr and a.kr.st in ["rise", "head"] else M.ze_mid + Vector3(3.0 * sin(G.stats.time * 0.5), -0.95, 3)
	return p
func ship_shoot(a: Node) -> bool: # босс: открытые присоски, потом пасть
	var pl: Player = G.player; var b: Node3D = null; var bd := 60.0
	for s in get_tree().get_nodes_in_group("hurt"):
		if not s is Kraken.Seg or s.collision_layer == 0: continue
		var d: float = s.global_position.distance_to(pl.cam.global_position); if s.own is Kraken.Head: d -= 30.0
		if s.own is Kraken.Head and s != s.own.core: continue
		if d < bd and sees(s.global_position): bd = d; b = s
	if b == null: return false
	aim(b.global_position, true); var w := "pistol"; bd = b.global_position.distance_to(pl.cam.global_position)
	for q in ["rifle", "arcgun", "pistol", "zev"]: if pl.have.has(q) and pl.ammo[q] + pl.mag.get(q, 0) > (0 if q != "arcgun" else 20) and (q != "arcgun" or bd < 14.0): w = q; break
	if w == "pistol" and pl.ammo.pistol < 5: pl.ammo.pistol = 30
	if pl.cur != w and pl.want == "": pl.select(w)
	if w == "zev": var ft := bd / 23.0; aim(b.global_position + Vector3.UP * (4.5 * G.grav * ft * ft - 1.3 * ft), true) # шар летит по дуге
	pl.auto.f1 = true; return true
func ship_use() -> void:
	var pl: Player = G.player
	for n in get_tree().get_nodes_in_group("use"):
		if not (n is Ent.Button3D or n is Ent.SuitStand or n is Ent.Pickup) or not n.usable() or n.global_position.distance_to(pl.cam.global_position) > 2.6: continue
		aim(n.global_position + (Vector3.UP * 0.2 if n is Ent.SuitStand else Vector3.ZERO)); if pl.use_t == n: n.use(); print("ACT use ", n.label(), " ", G.main.act.st)
		return
func chapter(dt: float) -> void:
	var a: Node = G.main.act; var pl: Player = G.player; if pl.dead != was_dead: was_dead = pl.dead; if was_dead: print("СМЕРТЬ ", G.level.cur, " ", a.st, " ", pl.global_position.snapped(Vector3.ONE * 0.1), " врагов ", G.level.alive(), " урон ", G.player.hits_by)
	if pl.dead: return
	if human: hum(dt)
	t += dt; log_t -= dt; if log_t <= 0: log_t = 2.0; print("AUTO act ", G.level.cur, " ", a.st, " ", int(a.get("left")) if a.get("left") is float else 0, " t ", int(G.stats.time), " pos ", pl.global_position.snapped(Vector3.ONE * 0.1), " alive ", G.level.alive(), " hp ", int(pl.hp), "/", int(pl.armor), " fps ", Engine.get_frames_per_second(), (" CAT %d u %.1f v %.1f stun %.1f" % [a.cat.hp, a.cat.u, a.cat.spd, a.cat.stun]) if a is Surface and is_instance_valid(a.cat) else "", (" KR %s ф%d голова %d щуп %s попад %d из %d патр %s %s запас %s rl%.1f cd%.1f want[%s] f1%s t%.1f" % [a.kr.st, a.kr.phase, int(a.kr.head.hp), a.kr.tents.map(func(k): return "%s:%d" % [k.st, int(k.hp)]), G.stats.hits, G.stats.shots, pl.cur, pl.mag, pl.ammo, pl.reloading, pl.cd, pl.want, pl.auto.get("f1", false), t]) if a is Ship and a.kr else "", (" [%s зев %d выстр %d попад %dt%.0f гл%s cd%.1f want[%s] rl%.1f f1%s]" % [pl.cur, pl.ammo.zev, G.stats.shots, G.stats.hits, t, a.beat, pl.cd, pl.want, pl.reloading, pl.auto.get("f1", false)]) if a is Ship and not a.kr else "", (" prog %.2f" % a.prog) if a is Abyss else "")
	if G.args.has("foes") and int(G.stats.time) % 8 == 0 and int(G.stats.time) != get_meta("ft", -1): set_meta("ft", int(G.stats.time)); print("FOES ", get_tree().get_nodes_in_group("enemy").filter(func(q): return not q.dead).map(func(q): return "%s%s hp%d d%d %s" % [q.kind, q.global_position.snapped(Vector3.ONE * 0.1), q.hp, q.global_position.distance_to(pl.global_position), q.st] + (" v%s упёрся %s сетка %s" % [q.velocity.snapped(Vector3.ONE * 0.1), range(q.get_slide_collision_count()).map(func(i): var c = q.get_slide_collision(i); return "%s:%s n%s" % [c.get_collider().get_class() if c.get_collider() else "", c.get_collider().get_meta("surf", "") if c.get_collider() else "", c.get_normal().snapped(Vector3.ONE * 0.1)]), q.path[q.pi].snapped(Vector3.ONE * 0.1) if q.pi < q.path.size() else "—"] if G.args.foes == "2" else "")))
	var e := near(); pl.auto.erase("f1"); var to := goal(); var ld: float = Vector2(to.x - pl.global_position.x, to.z - pl.global_position.z).length(); if not human: pl.ammo.pistol = 60; pl.ammo.shotgun = 30; pl.ammo.arcgun = 100
	var stay: bool = a.st in ["charge", "hold"] and not a is Ship; var run: bool = a.st in ["run", "fly"]
	if a is Surface and a.st == "cat" and is_instance_valid(a.cat) and not a.cat.dead and (e == null or e.global_position.distance_to(pl.global_position) > 9.0):
		var c: Vector3 = a.cat.can.global_position; var rear: float = (pl.global_position - c).normalized().dot(a.cat.global_basis.z); var tg: Vector3 = c if rear > -0.1 else a.cat.global_position + Vector3.UP * 1.6; aim(tg, true); var d := tg.distance_to(pl.global_position); var w := "shotgun" if d < 12 and pl.ammo.shotgun + pl.mag.shotgun > 0 else ("arcgun" if d < 15 and pl.ammo.arcgun > 0 else "pistol")
		if pl.cur != w and pl.want == "": pl.select(w)
		if sees(tg) and (rear > -0.1 or d < 14): pl.auto.f1 = true
		walk(to, dt); return
	if e and e.alert and not run and not (a is Ship and a.st == "hold") and (e.global_position.distance_to(pl.global_position) < (16.0 if stay or a is Ship and a.st != "boss" else 11.0)) and (sees(e.global_position + Vector3.UP * e.get_meta("h", 0.8)) or e.global_position.distance_to(pl.global_position) < 5.0) and t < 45:
		fight(e, dt); if stay and ld > 4.5: walk(to, dt)
		return
	if e == null or t > 52.0: t = 0
	if human and not run and not stay and (e == null or e.global_position.distance_to(pl.global_position) > 14):
		if grab == null or not is_instance_valid(grab) or grab.gone: grab = pickup(); grab_t = 0.0
		if grab:
			grab_t += dt; if grab_t > 8.0 or stuck > 0.9: skip[grab] = true; grab = null; stuck = 0.0; return
			aim(grab.global_position + Vector3.UP * 0.3); walk(grab.global_position, dt); if pl.global_position.distance_to(grab.global_position) < 0.8: grab_t += dt * 8
			return
	if a is Surface and a.st == "jam" and is_instance_valid(a.jam) and not a.jam.dead and ld < 13.0 and sees(a.jam.global_position + Vector3(0, 1.0, 0.9)):
		aim(a.jam.global_position + Vector3.UP); pl.auto.move = Vector3.ZERO; var w := "shotgun" if pl.ammo.shotgun + pl.mag.shotgun > 4 else "pistol"
		if pl.cur != w and pl.want == "": pl.select(w)
		pl.auto.f1 = true; return
	if a is Town and town_move(a, dt, e): return
	if a is Keeper and keeper_move(a, dt, e): return
	if a is Ship and a.st == "boss" and ship_shoot(a) and a.kr.st != "clamp": walk(to, dt); return
	if not stay or ld > 3.5: aim(pl.cam.global_position + (pl.auto.get("move", Vector3.FORWARD) as Vector3) + Vector3(0, -0.02, 0)); walk(to, dt)
	else: pl.auto.move = Vector3.ZERO
	if a is Abyss and a.st == "search" and a.done == 2 and ld < 15.0 and pl.global_position.z < -20.0: # на уступы — прыжками, мимо сетки путей
		var d := to - pl.global_position; d.y = 0; pl.auto.move = d.normalized() if ld > 0.5 else Vector3.ZERO; aim(pl.cam.global_position + d.normalized() + Vector3(0, -0.02, 0))
		if pl.is_on_floor() and (to.y - pl.global_position.y > 0.9 or Vector2(pl.velocity.x, pl.velocity.z).length() < 1.0) and ld > 0.8: pl.auto.jump = true
	if a is Ship: ship_use()
	if a is Town: town_use()
	for n in get_tree().get_nodes_in_group("use"):
		if (n is Ent.Lock or n is Surface.Beacon) and n.usable() and n.global_position.distance_to(pl.cam.global_position) < 4.6: aim(n.global_position + Vector3.UP * (1.5 if n is Ent.Lock else 1.0)); if pl.use_t == n: n.use(); print("ACT use ", n)
