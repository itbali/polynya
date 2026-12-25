class_name Keeper extends Node
# Глава 6 «Привратник»: дверь помнит всё, что ей показали. Куски прежних мест висят в пустоте по обе стороны нейтральной плоскости,
# между сторонами носят колодцы света, три жилы держат Седова, а в зале кольца он сам.
const N := 14.0; const VOID := -6.5
const V_MID := [130.0, 52.0, 118.0] # где прячется первая половина пути, где показывается вторая, где появляется зал
var st := "w1"; var stt := 0.0; var t := 0.0; var once := {}; var pend_n := {}; var flip: Flip; var wells: Array = []; var veins: Array = []; var cut_n := 0; var dry := {}; var dry_t := 0.0; var fall_t := 0.0; var cp_up := false; var quiet := false; var amb := ""; var knock := 6.0; var boss: Sedov; var lift := 0.0; var glide := false; var old: Node3D; var pets: Array = []; var gate: MeshInstance3D; var gate_m: ShaderMaterial; var gate_p := 0.35; var motes: CPUParticles3D; var picks: Array = []; var near_v: Node = null; var fs := []
static var sky_m: ShaderMaterial
static func scenery(z: Dictionary) -> void:
	var s := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 330; sm.height = 660; sm.radial_segments = 64; sm.rings = 48; s.mesh = sm; sky_m = ShaderMaterial.new(); sky_m.shader = load("res://shaders/sky6.gdshader"); sky_m.set_shader_parameter("noise_tex", Mats.noise); s.material_override = sky_m; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.position = Vector3(2200, N, -115); G.level.add_child(s)
func M(k: String) -> Vector3: return G.level.marks[k]
func W(k: String) -> Vector3: return Flip.W(M(k))
func U(k: String) -> Vector3: return Flip.W(Vector3(M(k).x, 2.0 * N, M(k).z)) # то же место на стороне 1
func ready_up() -> void:
	Flip.open(N, 0.0); flip = Flip.new(); add_child(flip); flip.flipped.connect(_flipped); G.level.marks["pad"] = M("arena"); G.event.connect(_ev)
	var P: Player = G.player; for k in ["crowbar", "pistol", "shotgun", "grenade", "mine", "arcgun", "rifle", "zev"]: if G.args.get("cp", "") == "ZG" and not P.have.has(k): P.give(k)
	G.main.supply()
	for i in 4: var w := Well.new(); w.k = i + 1; w.on = i == 0; G.level.add_child(w); w.position = M("w%d" % (i + 1)); wells.append(w)
	for i in 3: var v := Vein.new(); v.k = i + 1; G.level.add_child(v); v.position = M("v%d" % (i + 1)); if i != 1: v.basis = Flip.X().basis
	for v in get_tree().get_nodes_in_group("vein6"): veins.append(v)
	gate = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * 9.4; pm.subdivide_width = 40; pm.subdivide_depth = 40; pm.orientation = PlaneMesh.FACE_Z; gate.mesh = pm; gate_m = ShaderMaterial.new(); gate_m.shader = load("res://shaders/portal.gdshader"); gate_m.set_shader_parameter("noise_tex", Mats.noise); gate_m.set_shader_parameter("power", 0.0); gate_m.set_shader_parameter("gain", 0.6); gate_m.set_shader_parameter("core_k", 0.5); gate_m.set_shader_parameter("col_a", Vector3(0.10, 0.30, 0.95)); gate_m.set_shader_parameter("col_b", Vector3(0.55, 0.45, 1.0)); gate.material_override = gate_m; gate.position = M("ring"); G.level.zones["ZH"].root.add_child(gate)
	motes = dust6(); add_child(motes); vis()
func start() -> void:
	var s: String = G.args.get("st", "")
	if s != "": jump(s)
	else: go("w1"); later(1.6, func(): say("r6_start")); later(8.5, func(): say("r6_same"))
func vis() -> void: # видны соседние куски пути: вся глава сразу слишком тяжела для браузера
	var v := -Flip.W(G.player.global_position).z; var L: Array = []; if v < V_MID[0]: L.append("ZG")
	if v > V_MID[1]: L.append("ZI")
	if v > V_MID[2]: L.append("ZH")
	if L != G.level.force_vis: G.level.force_vis = L; G.level.update_vis(G.player.global_position, true)
func later(d: float, f: Callable) -> void: get_tree().create_timer(d, false).timeout.connect(func(): if is_inside_tree() and is_instance_valid(self): f.call())
func go(s: String) -> void: st = s; stt = 0.0; G.hud.objective(objective())
func save(p: Vector3, r := 0.0) -> void: G.level.checkpoint = p + Vector3.UP * 0.05; G.level.check_rot = r; cp_up = Flip.on; G.hud.saved()
func here() -> void: save(dry.p if dry.size() and dry.up == Flip.on else G.player.global_position, G.player.yaw)
func say(id: String, d := 0.0) -> void:
	if d > 0.0: later(d, func(): G.radio.emit(id))
	else: G.radio.emit(id)
func did(k: String) -> bool:
	if once.has(k): return false
	once[k] = true; return true
func left(k: String) -> int:
	var n: int = G.level.fly.size(); for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.get_meta("trig", "") == k: n += 1
	for q in G.level.queue: if q.e.get("trig", "") == k: n += 1
	return n
func clear(k: String) -> bool: return left(k) == 0 and pend_n.get(k, 0) <= 0
func a3(p: Vector3) -> Array: return [p.x, p.y, p.z]
func echo(n: Node3D) -> void: # солдаты здесь не живые: дверь их запомнила
	if n is Enemy and n.man(): n.rig.set_all("rim", Vector3(0.10, 0.55, 0.85)); n.rig.set_all("tint", Vector3(0.50, 0.72, 0.86)); n.set_meta("echo", 1)
func squad(k: String, L: Array) -> void: # [вид, логова, задержка]: логово прячется за стеной или дверью
	for q in L:
		var e := {"kind": q[0], "p": a3(G.level.dens[q[1][0]].p), "zone": G.level.dens[q[1][0]].zone, "trig": k, "dens": q[1]}
		if q[2] <= 0.0: G.level.ask(e, echo); continue
		pend_n[k] = pend_n.get(k, 0) + 1; later(q[2], func(): pend_n[k] -= 1; G.level.ask(e, echo))
func climb(k: String, L: Array, c: Vector3, rr: float, y := 1.4) -> void: # [вид, задержка]: лезут из пустоты через край острова c (мировая точка)
	for q in L:
		pend_n[k] = pend_n.get(k, 0) + 1; var up := Flip.on
		later(q[1], func():
			pend_n[k] -= 1; if Flip.on != up or G.player.dead: return
			var e := edge(c, rr, y); if e.is_empty(): return
			Fx.parts(e.p + Vector3.UP * 0.1, Vector3.UP, {"n": 14, "life": 0.7, "v0": 0.6, "v1": 2.6, "spread": 60.0, "size": 0.07}); Sfx.at("step_snow", e.p, 6, 0.3, 30)
			later(0.45, func():
				if Flip.on != up: return
				var b: Vector3 = e.p + e.o * 0.95 - Vector3.UP * 1.5; var n: Enemy = G.level.spawn_at(q[0], Flip.F(b) if Flip.on else b); n.set_meta("trig", k); n.set_meta("home", e.p - e.o * 0.8); n.velocity = -e.o * 3.8 + Vector3.UP * 8.4; n.vy = 8.4; n.kb = -e.o * 2.4; echo(n); Sfx.at(q[0] + "_idle", e.p, 5, 0.12, 60)))
func edge(c: Vector3, rr: float, y: float) -> Dictionary: # край площадки: первая твёрдая точка на пути снаружи внутрь
	var w := G.player.get_world_3d().direct_space_state; var best := {}; var bs := 1e9; var P := G.player.global_position
	for i in 14:
		var a := randf() * TAU; var o := Vector3(cos(a), 0, sin(a)); var r := rr
		while r > 1.5:
			var p := c + o * r; var h := w.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * y, p + Vector3.DOWN * 0.9, 1))
			if h: var d: float = h.position.distance_to(P); var s := absf(d - 8.0) + (20.0 if d < 4.0 or h.normal.y < 0.8 else 0.0); if s < bs: bs = s; best = {"p": h.position, "o": o}
			if h: break
			r -= 0.4
	return best
func shower(k: String, L: Array, r: float, c := Vector3.INF) -> void: # падают из нейтральной плоскости, где нет ни верха, ни низа
	for i in L.size():
		pend_n[k] = pend_n.get(k, 0) + 1
		later(i * 0.8 + randf() * 0.3, func():
			pend_n[k] -= 1; var o0: Vector3 = G.player.global_position if c == Vector3.INF else c
			for j in 24:
				var a := randf() * TAU; var q := o0 + Vector3(cos(a), 0, sin(a)) * r * randf_range(0.6, 1.2) + Vector3.UP * 9.0; var o := G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * 11.0, 1))
				if o and absf(o.position.y - o0.y) < 0.8 and o.normal.y > 0.8: G.level.ask({"kind": L[i], "p": a3(Flip.F(o.position) if Flip.on else o.position), "zone": "ZG", "trig": k, "via": "sky"}, echo); return)
func skats(k: String, n: int, c: Vector3) -> void:
	for i in n:
		pend_n[k] = pend_n.get(k, 0) + 1; var up := Flip.on
		later(0.4 + i * 1.1, func():
			pend_n[k] -= 1; if Flip.on != up: return
			var a := randf() * TAU; var b := c + Vector3(cos(a) * 13.0, -4.0, sin(a) * 13.0); var s: Enemy = G.level.spawn_at("skat", Flip.F(b) if Flip.on else b); s.set_meta("trig", k); s.velocity = Vector3(0, 10.0, 0))
func jump(s: String) -> void: # проверка с середины главы: w1, up1, lab, v1d, w2, lab2, v2d, pump, w3, sch, v3d, last, boss, boss2, boss3, fall
	var L := ["w1", "up1", "lab", "w2", "lab2", "pump", "w3", "sch", "last", "boss", "boss2", "boss3", "fall"]; var i := L.find(s); var up := s in ["up1", "lab", "w2", "sch", "last"]
	for q in [[1, "a1"], [1, "up1"], [2, "b1"], [2, "k_flat"], [2, "b2"], [4, "b3"], [6, "b4"], [8, "b5"]]: if i >= q[0]: once[q[1]] = true
	for k in 3: if i >= [3, 5, 8][k]: veins[k].gone()
	cut_n = 0; for v in veins: cut_n += int(v.dead)
	for k in 4: wells[k].on = k <= cut_n
	st = "w%d" % (cut_n + 1); if up: flip.turn(true); G.level.update_vis(G.player.global_position, true)
	var p: Vector3 = {"w1": W("start6"), "up1": U("w1") + Vector3(0, 0, 2.8), "lab": W("lab6") + Vector3(0, 0, 0), "w2": U("w2") + Vector3(0, 0.1, -3.4), "lab2": W("w2") + Vector3(0, 0.1, -3.0), "pump": W("pump6"), "w3": W("w3") + Vector3(0, 0.1, 3.4), "sch": W("gym6") + Vector3(3.5, 0.2, 1.0), "last": U("w4") + Vector3(0, 0.1, -3.4)}.get(s, W("home6")); G.main.place(p + Vector3.UP * 0.1, PI if up else 0.0); vis()
	if s in ["up1", "lab", "lab2", "sch"]: st = "v%d" % (cut_n + 1)
	if s == "lab": cells()
	if s in ["boss", "boss2", "boss3", "fall"]: boss_on(); if s == "boss2": boss.hp = boss.hp_max * 0.66
	if s == "boss3": boss.hp = boss.hp_max * 0.32
	if s == "fall": later(1.5, func(): boss.hurt(99999.0, boss.chest(), Vector3.UP, "x"))
	if s == "boss" and G.args.has("rim"): # проверка: переворот на краю озера не должен выбросить за стену зала
		quiet = true; flip.turn(true); quiet = false; G.player.god = true; var an := deg_to_rad(float(G.args.rim)); var o := Vector3(cos(an), 0, sin(an)) * float(G.args.get("rr", "21")); G.main.place(W("arena1") + o + Vector3.UP * 2.6, 0.0)
		later(1.0, rim_holes)
		var say_r := func(n: String): var q := G.player.global_position; print("RIM ", n, " r ", snappedf(Vector2(q.x - W("arena").x, q.z - W("arena").z).length(), 0.1), " y ", snappedf(q.y, 0.1), " пол ", G.player.is_on_floor(), " верх ", Flip.on)
		later(2.5, func(): say_r.call("стоит"); lift = 6.0)
		for k in 7: later(4.0 + k, func(): say_r.call("+%d с" % (k + 2)))
	go(st if boss == null else "boss"); if G.args.has("ride"): ride_test()
func ride_test() -> void: # проверка колодца: ride=<поворот> — войти с этой стороны и не отпускать «вперёд»
	var P: Player = G.player; var n := "w%d" % (cut_n + 1); var a := deg_to_rad(float(G.args.ride)); var f := Vector3(-sin(a), 0, -cos(a)); P.god = true; G.main.place((U(n) if Flip.on else W(n)) - f * 2.6 + Vector3.UP * 0.2, a)
	var was := Flip.on; var end := Time.get_ticks_msec() + int(11000.0 / Engine.time_scale)
	var c := M(n); var nx := 0
	while Time.get_ticks_msec() < end:
		P.auto["move"] = P.basis * Vector3(0, 0, -1); await get_tree().physics_frame; nx += 1
		if G.args.has("trace") and nx % 6 == 0: var q := Flip.W(P.global_position); print("  ", nx, " d ", snappedf(Vector2(q.x - c.x, q.z - c.z).length(), 0.1), " y ", snappedf(P.global_position.y, 0.1), " v ", P.velocity.snapped(Vector3.ONE * 0.1), " пол ", P.is_on_floor(), " верх ", Flip.on, " готов ", wells[cut_n].armed, " несёт ", wells[cut_n].riding)
	P.auto.erase("move"); print("RIDE ", n, " поворот ", G.args.ride, " перевернулся ", was != Flip.on, " этап ", st, " здоровье ", int(P.hp), " место ", P.global_position.snapped(Vector3.ONE * 0.1)); get_tree().quit()
func rim_holes() -> void: # проверка стены зала лучами изнутри наружу
	for i in 72:
		var dr := Vector3(cos(i * TAU / 72.0), 0, sin(i * TAU / 72.0)); var o3: Vector3 = G.level.marks["arena"]
		var hh := G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Flip.W(o3 + dr * 18.6 + Vector3.UP * 3.4), Flip.W(o3 + dr * 26.0 + Vector3.UP * 3.4), 1))
		if hh.is_empty(): print("RIM дыра в стене ", i * 5)
func objective() -> String:
	match st:
		"w1": return "Идите на свет. Встаньте в колодец"
		"w2", "w3", "w4":
			var k := int(st.right(1)) - 1; return "Встаньте в колодец света. Жилы: %d из 3" % k
		"v1", "v2", "v3": return "Найдите и оборвите жилу. Оборвано: %d из 3" % cut_n
		"hall": return "Войдите в зал кольца"
		"boss": return "Бейте в кристалл на груди Седова"
		"talk": return "Подойдите к Седову"
		"choice": return "Решите, кто останется держать дверь"
	return ""
func music() -> Array:
	match st:
		"boss": return [Sfx.alt("mus_keeper", "mus_boss").trim_prefix("mus_"), -7]
		"talk", "choice": return [Sfx.alt("mus_home", "mus_ending").trim_prefix("mus_"), -11]
		"over", "cut": return ["", 0]
	return ["combat", -9] if G.main.fight > 0 else [Sfx.alt("mus_flip", "mus_beyond").trim_prefix("mus_"), -11]
# ---- жилы и колодцы ----
func cells() -> void: # в клетках ледокола дверь держит тех же троих
	if not did("cells"): return
	for k in ["carrier", "spitter", "hound"]: var p: Vector3 = G.level.dens["cl_" + k].p; var n: Enemy = G.level.spawn({"kind": k, "p": a3(p), "trig": "pets", "rot": 180.0}); n.alert = false; n.rig.play("idle"); pets.append(n)
func free_cells() -> void:
	for g in get_tree().get_nodes_in_group("hurt"): if g is Ent.Glass and g.global_position.distance_to(W("lab6")) < 14.0: g.hurt(99.0, g.global_position, Vector3(0, 0, 1), "")
	for n in pets: if is_instance_valid(n) and not n.dead: n.alert = true
func vein_dead(k: int) -> void:
	cut_n += 1; G.hud.show_boss(null); near_v = null; wells[mini(k, 3)].light(); go("w%d" % (k + 1)); say("r6_vein%d" % k, 1.0); here(); var c: Vector3 = W("v%d" % k)
	match k:
		1: later(0.8, free_cells); shower("x1", ["mite", "mite"] + (["hound"] if G.diff > 1 else []), 6.0, c)
		2: squad("x2", [["heavy", ["lwest", "kc2"], 1.0], ["soldier", ["lwest", "kc2"], 2.6]] + ([["soldier", ["lwest"], 5.0]] if G.diff > 1 else [])); shower("x2", ["hound", "mite", "mite"], 6.0, c)
		3: squad("x3", [["heavy" if G.diff > 1 else "soldier", ["scor", "sgx"], 1.4], ["soldier", ["scl1", "scor"], 2.6]]); climb("x3", [["hound", 0.8], ["spitter", 3.0]] + ([["hound", 4.5]] if G.diff > 0 else []), c, 11.0); say("r6_lost", 16.0)
func rode(w: Well) -> void: # приземлились по другую сторону колодца
	G.hud.objective(objective())
	match w.k:
		1: if Flip.on and did("up1"): here(); go("v1"); say("r6_flip", 0.4); say("r6_veins", 7.0); climb("b1", [["mite", 3.0], ["mite", 4.2], ["mite", 5.0]], W("w1"), 9.5); skats("b1", 1, W("w1")); cells()
		2: if not Flip.on and did("dn2"): here(); go("v2"); climb("b3", [["mite", 2.0], ["mite", 3.0], ["hound", 5.0]], W("w2"), 8.5)
		3: if Flip.on and did("up3"): here(); go("v3"); say("r6_weak", 0.8); climb("b4", [["mite", 2.5], ["mite", 3.4], ["spitter", 5.5]], W("w3"), 8.0)
		4: if not Flip.on and did("dn4"): here(); go("hall")
func _ev(id: String) -> void:
	match id:
		"k_cor": if did("k_cor"): say("r6_well", 0.4)
		"k_flat": if did("k_flat"): here(); squad("flat", [["mite", ["fbed", "fkit"], 0.0], ["mite", ["fbd2", "fliv"], 0.7], ["carrier", ["fliv", "fbd2"], 1.4]])
		"k_lab": if did("k_lab"): here(); squad("lab", [["soldier", ["lx"], 0.6], ["soldier", ["lx"], 3.0]])
		"k_lab2": if did("k_lab2"): here(); say("r6_lab", 0.5); squad("lab2", [["mite", ["kv2a", "kv2b"], 0.0], ["mite", ["kv2b", "kv2a"], 1.4], ["carrier", ["kc2"], 2.4], ["soldier", ["lwest"], 4.0]] + ([["soldier", ["lwest"], 6.0]] if G.diff > 0 else []))
		"k_pump": if did("k_pump"): here(); skats("pump", 2, W("pump6")); climb("pump", [["mite", 0.8], ["hound", 2.2]] + ([["hound", 4.0]] if G.diff > 0 else []), W("pump6") + Vector3(-3.8, 0, 0), 11.0)
		"k_sch": if did("k_sch"): here(); squad("sch", [["mite", ["scl2", "scl1"], 0.0], ["mite", ["scl1", "scl2"], 0.6], ["carrier", ["scl1", "scl2"], 1.4], ["soldier", ["scor", "sgx"], 2.4]])
		"k_gym": if did("k_gym"): here(); squad("gym", [["soldier", ["sgx", "scor"], 1.0]]); shower("gym", ["hound"] + (["hound"] if G.diff > 0 else []), 5.0, W("v3"))
# ---- каждый кадр ----
func _physics_process(dt: float) -> void: # колодец несёт вверх, пока мир не перевернётся; дальше мягко опускает
	if G.paused or G.in_cut or G.main.mode != "play" or G.player.dead: return
	var P: Player = G.player; var p := P.global_position; var q := Flip.W(p); var inw: Well = null
	for w in wells: # колодец снова готов, когда из него вышли
		var d := Vector2(q.x - w.position.x, q.z - w.position.z).length(); if d > 2.5: w.armed = true
		if w.riding: inw = w; break # перелёт засчитан, даже если унесло далеко: иначе с зажатым «вперёд» зал остаётся без Седова
		if d < 1.8: inw = w
	if boss and (lift > 0.0 or glide) and not Flip.on: # с края озера упал бы за стену зала: в полёте относит внутрь
		var ar := Vector2(p.x - W("arena").x, p.z - W("arena").z); var o2 := ar.length() - 17.6
		if o2 > 0.0 and p.y > 0.6: var ax := ar.normalized(); var vr := P.velocity.x * ax.x + P.velocity.z * ax.y; var k := -minf(o2 * 3.0, 9.0) - vr; P.velocity.x += ax.x * k; P.velocity.z += ax.y * k
	if lift > 0.0: lift -= dt; raise(P, 12.0, dt); return
	if glide: # после переворота в бою падение мягкое
		P.velocity.y = maxf(P.velocity.y, -11.0); P.fall = maxf(P.fall, -11.0); if P.is_on_floor(): glide = false
		return
	if inw == null: return
	if inw.riding:
		if P.is_on_floor(): inw.riding = false; inw.armed = false; P.fall = 0.0; rode(inw); return
		var o := Flip.W(inw.position) + Vector3(0, 0, 2.6 if Flip.on else -2.6) # опускает на шаг дальше по пути, чтобы не поднять снова
		var pull := Vector2(o.x - p.x, o.z - p.z).limit_length(7.0); var h2 := clampf(dt * 10.0, 0, 1); P.velocity.x = lerpf(P.velocity.x, pull.x * 1.6, h2); P.velocity.z = lerpf(P.velocity.z, pull.y * 1.6, h2); P.velocity.y = maxf(P.velocity.y, -7.5); P.fall = maxf(P.fall, -6.0); return
	if not inw.on:
		if inw.armed and P.is_on_floor() and Vector2(q.x - inw.position.x, q.z - inw.position.z).length() < 1.5: inw.armed = false; G.hud.tip("Колодец погас: сначала оборвите жилу")
		return
	if not inw.armed: return
	if P.is_on_floor() and not P.auto.has("jump"): Sfx.ui(Sfx.alt("well", "flip"), -6, 0.05)
	raise(P, 10.0, dt); var c := Vector3(W("w%d" % inw.k).x, p.y, W("w%d" % inw.k).z); var h := clampf(dt * 14.0, 0, 1); P.velocity.x = lerpf(P.velocity.x, (c.x - p.x) * 4.0, h); P.velocity.z = lerpf(P.velocity.z, (c.z - p.z) * 4.0, h); inw.up = true # держит, даже если идти не останавливаясь
func raise(P: Player, v: float, dt: float) -> void:
	if P.is_on_floor(): P.auto["jump"] = 1
	else: P.velocity.y = lerpf(P.velocity.y, v, clampf(dt * 5.0, 0, 1)) + 20.0 * G.grav * dt
func tick(dt: float) -> void:
	t += dt; stt += dt; var P: Player = G.player; var p := P.global_position; var q := Flip.W(p); var v := -q.z; vis(); void6(dt, P, p); weather(dt, P)
	if P.is_on_floor():
		if v > 30.0 and not Flip.on and did("a1"): here(); climb("a1", [["mite", 0.6], ["mite", 1.4], ["hound", 3.0]] + ([["spitter", 5.0]] if G.diff > 0 else []), W("c1"), 10.5)
		if v > 64.0 and v < 72.0 and Flip.on and did("b2"): skats("b2", 1 + int(G.diff > 1), p)
		if v > 96.0 and v < 110.0 and Flip.on and cut_n == 1 and did("b2s"): here()
		if v > 188.0 and Flip.on and cut_n == 3 and did("b5"): here(); climb("b5", [["mite", 0.8], ["hound", 2.0]], W("w4"), 8.5)
	if st == "hall" and v > 205.5 and not Flip.on and P.is_on_floor(): meet()
	near_v = null; for x in veins: if not x.dead and x.woke: near_v = x
	if boss == null: G.hud.show_boss(near_v)
	gate_p = lerpf(gate_p, {"boss": 0.75, "talk": 1.1, "choice": 1.1}.get(st, 0.45), dt * 0.8); gate_m.set_shader_parameter("power", gate_p * (0.96 + 0.04 * sin(t * 13.0)))
func firm(p: Vector3) -> bool:
	var w := G.player.get_world_3d().direct_space_state
	for i in 6: var q := p + Vector3(cos(i * TAU / 6.0), 0.0, sin(i * TAU / 6.0)) * 0.95 + Vector3.UP * 0.6; if w.intersect_ray(PhysicsRayQueryParameters3D.create(q, q + Vector3.DOWN * 1.4, 1)).is_empty(): return false
	return true
func void6(dt: float, P: Player, p: Vector3) -> void: # пустота не убивает: выбрасывает туда, где под ногами было твёрдо
	fall_t -= dt; dry_t -= dt; if P.is_on_floor(): fs = [p, Flip.on]
	if P.is_on_floor() and dry_t < 0.0 and p.y > -1.5 and not P.dead and firm(p): dry_t = 0.25; dry = {"p": p, "up": Flip.on, "r": P.yaw}
	if P.dead or p.y > VOID or fall_t > 0.0: return
	if dry.is_empty(): dry = {"p": G.level.checkpoint, "up": cp_up, "r": G.level.check_rot}
	if G.args.has("tm"): print("ПУСТОТА ", p.snapped(Vector3.ONE * 0.1), " прыжок от ", fs, " твёрдо ", dry.p.snapped(Vector3.ONE * 0.1))
	fall_t = 0.8; G.hud.flash = 0.45; Sfx.ui("flip", -5, 0.1); P.hurt([8.0, 13.0, 18.0][G.diff], p + Vector3.DOWN, Vector3.UP * 0.1, "void"); if P.dead: return
	if dry.up != Flip.on: quiet = true; flip.turn(true); quiet = false
	P.velocity = Vector3.ZERO; P.fall = 0.0; P.global_position = dry.p + Vector3.UP * 0.1; P.reset_physics_interpolation(); G.main.safe_p = P.global_position; G.hud.tip("Пустота выбросила обратно. Прыгайте с разбега")
func weather(dt: float, P: Player) -> void:
	motes.global_position = P.cam.global_position; knock -= dt; if knock < 0.0: knock = randf_range(14, 30); Sfx.at(["groan", "whale", "crystal_1", "ice_crack"].pick_random(), P.global_position + Vector3(randf_range(-30, 30), randf_range(-20, 24), randf_range(-30, 30)), -2, 0.2, 140)
	if amb == "": amb = "x"; Sfx.ambience(Sfx.alt("amb_keeper", "amb_beyond"), -12)
static func dust6() -> CPUParticles3D: # пыль, которой всё равно, где низ
	var c := CPUParticles3D.new(); c.amount = 150; c.lifetime = 9.0; c.preprocess = 9.0; c.local_coords = false; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; c.emission_box_extents = Vector3(14, 8, 14); c.gravity = Vector3.ZERO; c.direction = Vector3(0.2, 1, 0.1); c.spread = 180.0; c.initial_velocity_min = 0.05; c.initial_velocity_max = 0.35; c.scale_amount_min = 0.4; c.scale_amount_max = 1.5; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; c.add_to_group("noflip")
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.2, 0.8, 1.0]); g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.035; var m: StandardMaterial3D = Fx.add_mat.duplicate(); m.albedo_color = Color(0.45, 0.85, 1.0, 0.55); m.proximity_fade_enabled = false; q.material = Fx.hold(m); c.mesh = q; return c
func revived() -> void:
	if Flip.on != cp_up: quiet = true; flip.turn(true); quiet = false; G.level.update_vis(G.player.global_position, true)
	dry = {}; fall_t = 0.0; lift = 0.0; for w in wells: w.riding = false; w.armed = false
	vis(); if boss:
		for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: Fx.ring(e.global_position, 1.2, Color(0.5, 0.8, 1)); e.queue_free()
		G.level.forget(); boss.reset()
	else: for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.global_position.distance_to(G.player.global_position) < 12.0 and e.has_meta("home"): e.global_position = e.get_meta("home"); e.cd = 2.5
	G.hud.objective(objective())
func _flipped(up: bool) -> void:
	if quiet: return
	for w in wells: if w.up: w.up = false; w.riding = true
	if boss: boss.turned(up)
# ---- зал ----
func meet() -> void:
	go("cut"); G.level.forget(); for e in get_tree().get_nodes_in_group("enemy"): e.queue_free()
	await G.main.scene("meet6"); if not is_inside_tree(): return
	save(W("home6") + Vector3(0, 0, -3.0), 0.0); boss_on(); go("boss")
func boss_on() -> void: boss = Sedov.new(); G.main.add_child(boss); G.hud.show_boss(boss); boss.begin()
func boss_dead() -> void: # Седов снова сам: сначала он говорит, потом выбор за игроком
	lift = 0.0; glide = Flip.live; st = "over"; G.hud.show_boss(null); G.hud.objective(""); G.level.forget(); G.main.clear_shots()
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.process_mode = Node.PROCESS_MODE_INHERIT; e.hurt(9999, e.global_position, Vector3.UP, "blast")
	G.player.god = true; later(2.4, func():
		while G.player.dead: await get_tree().create_timer(0.5, false).timeout
		if not is_inside_tree(): return
		G.player.god = G.args.get("god", "0") == "1"
		if Flip.on: quiet = true; flip.turn(true); quiet = false
		await G.main.scene("fall6"); if not is_inside_tree(): return
		G.main.place(W("arena") + Vector3(0, 0.1, 2.0), 0.0); save(G.player.global_position, 0.0); go("choice")
		for w in wells: w.on = false # перед выбором уходить на другую сторону незачем
		for q in [["stay6", W("ring") * Vector3(1, 0, 1) + Vector3(0, 0.4, 2.6), "ВСТАТЬ У ДВЕРИ"], ["leave6", W("home6") + Vector3(0, 0, -2.0), "УЙТИ ДОМОЙ"]]: var c := Pick.new(); c.id = q[0]; c.text = q[2]; add_child(c); c.global_position = q[1]; picks.append(c)
		say("c6_choice", 0.6))
func chosen(id: String) -> void: G.flags["end6"] = id; go("over"); G.main.act_done("ZG")
func _exit_tree() -> void:
	if G.event.is_connected(_ev): G.event.disconnect(_ev)
	if is_instance_valid(boss): boss.queue_free()
	if is_instance_valid(old): old.queue_free()
	Flip.shut(); G.grav = 1.0; if G.level: G.level.force_vis = []
# ---- колодец света ----
class Well extends Node3D:
	var k := 1; var on := false; var armed := true; var riding := false; var up := false; var amt := 0.0; var m: ShaderMaterial; var ps: CPUParticles3D; var gl: Array = []
	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_PAUSABLE; var c := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 1.62; cy.bottom_radius = 1.62; cy.height = N * 2.0 - 0.3; cy.cap_top = false; cy.cap_bottom = false; cy.radial_segments = 48; cy.rings = 1; c.mesh = cy; m = ShaderMaterial.new(); m.shader = load("res://shaders/well6.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.render_priority = 2; c.material_override = m; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; c.position.y = N; add_child(c)
		ps = CPUParticles3D.new(); ps.amount = 46; ps.lifetime = 3.2; ps.preprocess = 3.2; ps.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; ps.emission_box_extents = Vector3(1.0, 0.4, 1.0); ps.direction = Vector3.UP; ps.spread = 4.0; ps.gravity = Vector3.ZERO; ps.initial_velocity_min = 3.0; ps.initial_velocity_max = 8.0; ps.scale_amount_min = 0.4; ps.scale_amount_max = 1.4; ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.06; var pm: StandardMaterial3D = Fx.add_mat.duplicate(); pm.albedo_color = Color(0.5, 0.9, 1.0, 0.8); pm.proximity_fade_enabled = false; q.material = Fx.hold(pm); ps.mesh = q; ps.position.y = 0.4; add_child(ps)
		for y in [1.2, N * 2.0 - 1.2]: var l := OmniLight3D.new(); l.light_color = Color(0.3, 0.85, 1.0); l.omni_range = 9.0; l.light_cull_mask = 11; l.position.y = y; add_child(l); gl.append(l)
		amt = float(on)
	func light() -> void: on = true; Sfx.at("shield_up" if Sfx.bank.has("shield_up") else "coil", global_position, 8, 0.05, 160)
	func _process(dt: float) -> void: amt = move_toward(amt, 1.0 if on else 0.0, dt * 0.7); m.set_shader_parameter("amt", amt); ps.emitting = on; for l in gl: l.light_energy = 2.0 * amt; l.visible = amt > 0.01
# ---- жила: кристалл, через который дверь пьёт Седова ----
class Vein extends StaticBody3D:
	var k := 1; var hp := 300.0; var hp_max := 300.0; var shield := 0.0; var phase := 1; var title := "ЖИЛА"; var hint := "СТРЕЛЯЙТЕ В КРИСТАЛЛ"; var dead := false; var woke := false; var t := randf() * 9.0; var cd := 4.0; var ch := 0.0; var hit := 0.0; var m: ShaderMaterial; var gems: Array = []; var core: Node3D; var gl: OmniLight3D; var ray: MeshInstance3D
	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_PAUSABLE; hp_max = [230.0, 320.0, 420.0][G.diff]; hp = hp_max; add_to_group("hurt"); add_to_group("vein6"); set_meta("h", 1.4); set_meta("surf", "glass"); collision_layer = 4; collision_mask = 0; var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = 0.75; cp.height = 3.0; cs.shape = cp; cs.position.y = 1.5; add_child(cs)
		m = ShaderMaterial.new(); m.shader = load("res://shaders/gem.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("rim", Vector3(0.55, 0.45, 1.0)); core = Node3D.new(); add_child(core); var r := RandomNumberGenerator.new(); r.seed = 40 + k
		for i in 13:
			var h := r.randf_range(1.0, 2.0) if i else 3.2; var g := Ent.Lock.gem(r.randf_range(0.10, 0.20) if i else 0.34, h, m); var a := i * 2.4; var tl := 0.0 if i == 0 else r.randf_range(0.35, 1.05); var d := Vector3(cos(a) * sin(tl), cos(tl), sin(a) * sin(tl)); g.position = d * h * 0.42 + Vector3(cos(a), 0, sin(a)) * (0.0 if i == 0 else 0.18); g.quaternion = Quaternion(Vector3.UP, d); core.add_child(g); gems.append(g)
		gl = OmniLight3D.new(); gl.light_color = Color(0.55, 0.45, 1.0); gl.omni_range = 11.0; gl.light_energy = 2.0; gl.light_cull_mask = 11; gl.position.y = 1.8; add_child(gl); ray = Abyss.beam(Vector3(0.16, 0.36, 40.0), Vector3(0.42, 0.34, 0.95), 1.3, -0.35, Vector2(0.5, 0.004)); ray.position.y = 21.0; add_child(ray)
	func gone() -> void: dead = true; core.visible = false; gl.visible = false; ray.visible = false; collision_layer = 0; remove_from_group("hurt")
	func hurt(a: float, p: Vector3, dir: Vector3, _src := "") -> void:
		if dead: return
		hp -= a; hit = 1.0; woke = true; G.hud.hitmark(false); Fx.parts(p, -dir, {"n": 8, "life": 0.5, "v0": 1.5, "v1": 6.0, "spread": 55.0, "size": 0.05, "gc": [Color(0.8, 0.7, 2.0, 1), Color(0.3, 0.2, 1.0, 0)]}); if hp <= 0.0: burst()
	func burst() -> void:
		var c := global_position + global_basis.y * 1.4; for i in 34: Fx.shard(c + Vector3(randf_range(-0.6, 0.6), randf_range(-1.0, 1.2), randf_range(-0.6, 0.6)), Vector3(randf_range(-5, 5), randf_range(0, 6), randf_range(-5, 5)), randf_range(0.10, 0.34))
		Fx.flash(c, Color(0.6, 0.5, 1.0), 14, 26, 0.5); Fx.ring(c, 7.0, Color(0.6, 0.5, 1.0, 0.8), 0.6); Sfx.at("crystal_1", c, 10, 0.05, 160); Sfx.at("glass_break", c, 6, 0.3, 120); G.shake(0.7, c); gone(); G.main.act.vein_dead(k)
	func _process(dt: float) -> void:
		if dead: return
		t += dt; hit = maxf(0.0, hit - dt * 5.0); var P: Player = G.player; var c := global_position + global_basis.y * 1.5; var d := P.global_position.distance_to(global_position); var act: bool = d < 12.5 and not P.dead and not G.in_cut and Flip.side(global_position) == int(Flip.on)
		if act and not woke and d < 10.0 and sees(P, c): woke = true
		if d > 22.0 or P.dead: woke = false
		var e := 0.55 + 0.25 * sin(t * 2.2) + hit * 1.6 + (4.0 * ch if ch > 0.0 else 0.0); m.set_shader_parameter("emit", Vector3(0.42, 0.34, 1.0) * e); gl.light_energy = 1.2 + e; core.scale = Vector3.ONE * (1.0 + 0.02 * sin(t * 3.0) + 0.05 * ch)
		if not act or not woke: ch = 0.0; return
		cd -= dt
		if ch > 0.0:
			ch += dt / 1.1; if ch < 1.0: return
			ch = 0.0; cd = [5.5, 4.5, 3.4][G.diff]
			if sees(P, c): var q := P.global_position + Vector3.UP; for j in 3: Fx.arc(c, q + Vector3(randf_range(-0.2, 0.2), randf_range(-0.4, 0.4), 0), Color(0.65, 0.55, 1.0), 0.05, 0.25, 0.9)
			if sees(P, c): P.hurt(13.0 * G.dmg_mul(), c, (P.global_position - c).normalized(), "arc")
			Fx.flash(c, Color(0.6, 0.5, 1.0), 6, 12, 0.2); Sfx.at("coil", c, 6, 0.08, 90)
		elif cd <= 0.0: ch = 0.01; Sfx.at("boss_charge", c, 0, 0.1, 70)
	func sees(P: Player, c: Vector3) -> bool: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c, P.global_position + Vector3.UP * 1.1, 1)).is_empty()
# ---- выбор ----
class Pick extends Node3D:
	var id := ""; var text := ""
	func _ready() -> void:
		add_to_group("use"); var b := Abyss.beam(Vector3(0.9, 0.7, 9.0), Vector3(0.30, 0.55, 1.0) if id == "stay6" else Vector3(1.0, 0.80, 0.50), 1.5, -0.2, Vector2(0.6, 0.01)); b.position.y = 4.5; add_child(b); var l := OmniLight3D.new(); l.light_color = Color(0.4, 0.6, 1.0) if id == "stay6" else Color(1.0, 0.82, 0.55); l.light_energy = 2.4; l.omni_range = 8.0; l.light_cull_mask = 11; l.position.y = 1.6; add_child(l)
	func usable() -> bool: return G.main.act is Keeper and G.main.act.st == "choice"
	func label() -> String: return text
	func aim_at() -> Vector3: return global_position + Vector3.UP * 1.2
	func use() -> void: if usable(): G.main.act.chosen(id)
