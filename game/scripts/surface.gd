class_name Surface extends Node
# Раунд «Поверхность»: из полыньи через лагерь «Полюса» к мачте, оборона маяка, вездеход и вертолёт.
const HOLD := 90.0; const C := Vector3(800, 0, 0)
static var sky: ShaderMaterial; static var drifts: Array = []
var st := "out"; var left := HOLD; var t := 0.0; var stage := 0; var waves := {}; var pend: Array = []; var feed_t := 0.0; var storm := 0.12; var storm_to := 0.12; var jam: Jammer; var bea: Beacon; var cat: Cat; var heli: Heli; var obs: Node3D; var obs_t := -1.0; var snow: CPUParticles3D; var obj_t := 0.0; var cold := 0.0; var wn := 0; var next := {}; var out_t := 0.0
static func scenery(z: Dictionary) -> void:
	var s := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 240; sm.height = 480; sm.radial_segments = 48; sm.rings = 24; s.mesh = sm; sky = ShaderMaterial.new(); sky.shader = load("res://shaders/sky.gdshader"); sky.set_shader_parameter("noise_tex", Mats.noise); sky.set_shader_parameter("line_tex", load("res://tex/skyline.png")); sky.set_shader_parameter("noon", 1.0); s.material_override = sky; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.position = C; z.root.add_child(s); drifts.clear()
	for i in 3:
		var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(150, 150); g.mesh = pm; var dm := ShaderMaterial.new(); dm.shader = load("res://shaders/drift.gdshader"); Mats.zone_params(dm, z); dm.set_shader_parameter("noise_tex", Mats.noise); dm.set_shader_parameter("k", [0.34, 0.24, 0.13][i]); dm.set_shader_parameter("sp", [0.8, 1.15, 1.6][i]); dm.set_shader_parameter("col", Vector3(0.30, 0.42, 0.66)); dm.render_priority = 1; g.material_override = dm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.position = C + Vector3(i * 7, [0.10, 0.34, 0.8][i], 14); z.root.add_child(g); drifts.append(dm)
static func set_storm(k: float) -> void: # 0 — ясно, 1 — метель стеной
	sky.set_shader_parameter("storm", k); G.level.lm_fog("ZS", 1.0 + k * 2.6)
	for i in drifts.size(): drifts[i].set_shader_parameter("k", [0.34, 0.24, 0.13][i] * (0.8 + k * 1.5))
static func flare(p: Vector3, par: Node3D) -> void: par.add_child(Flare.new(p))
static func ground(p: Vector3, up := 6.0) -> Dictionary: return G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p + Vector3.DOWN * 12.0, 1))
static func on_ground(p: Vector3) -> Vector3: var r := ground(p); return r.position if r else p
static func loop3(n: String, par: Node3D, db: float, dist: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new(); a.bus = "Fx"; a.unit_size = 10.0; a.max_distance = dist; a.volume_db = db; par.add_child(a)
	if Sfx.bank.has(n): a.stream = Sfx.bank[n]; a.play()
	return a
static func blizzard(n: int, zn := "ZS") -> CPUParticles3D: # снег летит по ветру вокруг камеры
	var c := CPUParticles3D.new(); c.amount = n; c.lifetime = 1.7; c.preprocess = 1.7; c.local_coords = false; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; c.emission_box_extents = Vector3(17, 6, 17); c.direction = Vector3(1, -0.22, 0.32); c.spread = 9; c.gravity = Vector3(0, -0.8, 0); c.initial_velocity_min = 6; c.initial_velocity_max = 13; c.scale_amount_min = 0.5; c.scale_amount_max = 1.5; c.particle_flag_align_y = true
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.15, 0.8, 1.0]); g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2(0.026, 0.15); var m := ShaderMaterial.new(); m.shader = load("res://shaders/flake.gdshader"); if G.level and G.level.zones.has(zn): Mats.zone_params(m, G.level.zones[zn])
	q.material = m; c.mesh = q; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; return c
# ---- ход раунда ----
func start() -> void:
	for k in G.level.spawns.keys(): if k in ["s_hole", "s_road", "s_camp", "s_jam", "s_mast", "s_cat", "h0", "h1", "h2", "h3"]: waves[k] = G.level.spawns[k]; G.level.spawns.erase(k)
	var M: Dictionary = G.level.marks; jam = Jammer.new(); jam.position = M.jam; add_child(jam); jam.process_mode = Node.PROCESS_MODE_PAUSABLE; bea = Beacon.new(); bea.position = M.beacon; add_child(bea); snow = blizzard(900); add_child(snow); set_storm(storm)
	var s: String = G.args.get("st", ""); if s != "": jump(s)
func jump(s: String) -> void: # для проверки: сразу к нужному этапу
	var M: Dictionary = G.level.marks; stage = 9
	match s:
		"jam": stage = 1; st = "road"; G.main.place(M.pad, 0.0)
		"beacon": jam.hp = 0; jam.fall(); st = "beacon"; G.main.place(M.jam + Vector3(3, 0.3, 3), 0.0)
		"hold": jam.queue_free(); st = "beacon"; G.main.place(M.beacon + Vector3(-1.5, 0.2, 1.4), 0.0); bea.use()
		"cat": jam.queue_free(); bea.light(); G.main.place(M.jam + Vector3(0, 0.3, 0), PI); left = 0.0; call_cat()
		"fly": jam.queue_free(); bea.light(); G.main.place(M.jam + Vector3(0, 0.3, 0), PI); call_heli()
func objective() -> String:
	match st:
		"out": return "Выберитесь на берег и идите к огням станции"
		"road": return "Пробейтесь к станции"
		"jam": return "Уничтожьте глушилку «Полюса» во дворе"
		"beacon": return "Включите маяк у мачты за станцией"
		"hold": return "Удержите маяк: %d:%02d%s" % [int(left) / 60, int(left) % 60, "" if near() else "  —  вернитесь к мачте"]
		"cat": return "Уничтожьте вездеход: топливо в бочках сзади"
		"fly": return "Вертолёт садится. Бегите к площадке" if heli and heli.down else "Дождитесь вертолёта у площадки"
	return ""
func near() -> bool: return Vector2(G.player.global_position.x - bea.global_position.x, G.player.global_position.z - bea.global_position.z).length() < 19.0
func goto(s: String) -> void: st = s; G.hud.objective(objective())
func save(p: Vector3, r := 0.0) -> void: G.level.checkpoint = on_ground(p) + Vector3.UP * 0.1; G.level.check_rot = r; G.hud.saved()
func spawn(k: String) -> void: # отряд встаёт в очередь: на поле одновременно не больше нескольких врагов
	for e in waves.get(k, []): pend.append([e, k])
func feed(dt: float) -> void:
	feed_t -= dt; if pend.is_empty() or feed_t > 0: return
	if G.main.foes_near(55.0) + G.level.queue.size() >= [5, 7, 10][G.diff]: return
	var it: Array = pend.pop_front(); var e: Dictionary = it[0]; feed_t = 0.12 if it[1] in ["s_hole", "s_road"] else 0.45
	if it[1] == "s_hole": var n: Node3D = G.level.spawn(e); n.set_meta("wv", 1); hop(n, n.global_position); return # выпрыгивает из полыньи
	G.level.ask(e, func(n: Node3D): n.set_meta("wv", 1))
func hop(n: Node3D, p: Vector3) -> void: # вылетает из воды на лёд
	var c: Vector3 = G.level.marks.hole; Fx.parts(c, Vector3.UP, {"n": 34, "life": 0.9, "v0": 3.0, "v1": 8.0, "spread": 24.0, "size": 0.07, "stretch": 2.5, "gc": [Color(0.5, 0.75, 1, 0.9), Color(0.4, 0.6, 1, 0)]}); Sfx.at("splash", c, 1, 0.2, 60); n.global_position = c + (p - c).normalized() * 1.2 + Vector3.UP * 0.4; n.velocity = Vector3((p - c).x * 1.6, 6.5, (p - c).z * 1.6)
func later(d: float, f: Callable) -> void: get_tree().create_timer(d, false).timeout.connect(func(): if is_inside_tree() and is_instance_valid(self): f.call())
func tick(dt: float) -> void:
	t += dt; obj_t -= dt; var p: Vector3 = G.player.global_position; var M: Dictionary = G.level.marks; var L := func(k: String) -> float: return Vector2(p.x - M[k].x, p.z - M[k].z).length()
	storm = move_toward(storm, storm_to, dt * 0.045); set_storm(storm); G.player.set_meta("wind", storm); var cam: Vector3 = G.player.cam.global_position; snow.global_position = cam + Vector3(-7.0, 2.0, -2.0); snow.speed_scale = 0.75 + storm * 0.8; snow.emitting = true
	watch(dt, p); bound(dt, p); feed(dt)
	match st:
		"out":
			if stage == 0 and (t > 3.2 or L.call("hole") > 7.0): stage = 1; spawn("s_hole"); G.shake(0.5, M.hole)
			if L.call("hole") > 14.5: goto("road"); save(p); G.radio.emit("r_pole"); see_obs(); storm_to = 0.2
		"road":
			if stage == 1 and L.call("obs") < 25.0: stage = 2; spawn("s_road")
			if L.call("yard") < 22.5: goto("jam"); save(p); G.radio.emit("r_jam"); spawn("s_camp"); storm_to = 0.3
		"beacon":
			if stage < 10 and L.call("mast") < 14.0: stage = 10; spawn("s_mast")
		"hold":
			if near(): left -= dt
			var k := HOLD - left
			while wn < 4 and k >= [0.6, 23.0, 46.0, 68.0][wn]: spawn("h%d" % wn); wn += 1
			if left <= 0.0: call_cat()
		"fly":
			if heli and heli.down and Vector2(p.x - heli.global_position.x, p.z - heli.global_position.z).length() < 4.3 and not G.player.dead: st = "over"; G.main.act_done("ZS")
	if obj_t < 0 and st == "hold": obj_t = 0.25; G.hud.objective(objective(), true)
func jammed() -> void: # глушилка сломана
	goto("beacon"); save(G.level.marks.jam + Vector3(3.0, 0.4, 1.5)); later(1.2, func(): G.radio.emit("r_jam2")); later(5.0, func(): spawn("s_jam")); storm_to = 0.42
func beacon_on() -> void:
	left = HOLD; wn = 0; goto("hold"); save(bea.global_position + Vector3(-1.6, 0.2, 1.2)); G.radio.emit("r_beacon"); storm_to = 0.85
func call_cat() -> void:
	goto("cat"); storm_to = 0.55; G.radio.emit("r_cat"); cat = Cat.new(); add_child(cat); G.hud.show_boss(cat); G.hud.objective(objective())
func cat_dead() -> void: pend.clear(); G.level.forget(); G.hud.show_boss(null); G.radio.emit("r_catdead"); G.level.checkpoint = on_ground(G.player.global_position) + Vector3.UP * 0.1; G.hud.saved(); call_heli()
func call_heli() -> void: storm_to = 0.25; heli = Heli.new(); add_child(heli); heli.come(G.level.marks.pad); goto("fly")
func landed() -> void: G.hud.objective(objective())
func see_obs() -> void: obs = Rig.human("observer", G.level.marks.obs); add_child(obs); obs.global_position = G.level.marks.obs; obs.play("tie"); obs_t = 0.0
func watch(dt: float, p: Vector3) -> void: # человек в костюме стоит у дороги и исчезает, стоит подойти
	if obs == null: return
	obs.look_at(Vector3(p.x, obs.global_position.y, p.z)); var cam: Camera3D = G.player.cam; var d := obs.global_position.distance_to(p)
	if (obs.global_position + Vector3.UP * 1.4 - cam.global_position).normalized().dot(-cam.global_basis.z) > 0.965: obs_t += dt
	if obs_t > 2.6 or d < 13.0: var o := obs.global_position; Fx.flash(o + Vector3.UP * 1.2, Color(0.4, 0.8, 1), 9, 14, 0.4); Fx.ring(o + Vector3.UP * 0.1, 2.4, Color(0.4, 0.85, 1), 0.5); Sfx.at("coil", o, -2, 0.0, 70); obs.queue_free(); obs = null
func bound(dt: float, p: Vector3) -> void: # за холмами только метель
	var q := p - C; var dd := Vector2(q.x / 1.02, (q.z - 20.0) / 1.18).length(); out_t -= dt
	if dd < 45.5: cold = maxf(0.0, cold - dt * 2.0); return
	cold += dt; if out_t < 0: out_t = 6.0; G.hud.tip("Дальше только метель. Вернитесь к станции")
	if cold > 3.0 and not G.player.dead: cold = 2.0; G.player.hurt(9.0, p + Vector3(-3, 1, 0), Vector3.RIGHT, "cold")
func revived() -> void: # новая попытка этапа
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.has_meta("wv") and st in ["hold", "cat", "fly"]: Fx.ring(e.global_position, 1.2, Color(0.5, 0.8, 1)); e.queue_free()
	if st in ["hold", "cat"]: pend.clear(); G.level.forget()
	if st == "hold": # вторая половина обороны засчитывается: переигрывать все полторы минуты не нужно
		var half := left < HOLD * 0.5; left = HOLD * 0.5 if half else HOLD; wn = 2 if half else 0
	elif st == "cat": cat.reset()
	G.hud.objective(objective())
func music() -> Array: return ["storm", -7] if st in ["hold", "cat"] else (["combat", -9] if G.main.fight > 0 else (["ending", -13] if st == "fly" else ["cold", -11]))
# ---- глушилка ----
class Jammer extends StaticBody3D:
	var hp := 300.0; var hpm := 300.0; var mast: Node3D; var mats: Array = []; var t := 0.0; var hum := 0.0; var gl: OmniLight3D; var dead := false
	func _ready() -> void:
		collision_layer = 1; set_meta("surf", "metal"); set_meta("h", 1.0); add_to_group("hurt"); add_child(Ent.model("jam_base", global_position)); mast = Ent.model("jam_mast", global_position); mast.position = Vector3(0, 0.86, -0.35); add_child(mast)
		for s in [[Vector3(1.9, 1.5, 1.35), Vector3(0, 0.75, 0)], [Vector3(0.55, 4.6, 0.55), Vector3(0, 3.1, -0.35)]]: var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = s[0]; cs.shape = b; cs.position = s[1]; add_child(cs)
		gl = OmniLight3D.new(); gl.light_color = Color(1, 0.22, 0.12); gl.omni_range = 9; gl.light_cull_mask = 11; gl.position = Vector3(0, 2.4, 0.8); add_child(gl)
	func _process(dt: float) -> void:
		if dead: return
		t += dt; hum -= dt; gl.light_energy = 1.1 + 0.8 * sin(t * 6.0); if hum < 0 and G.player: hum = 1.3; Sfx.at("jam_hum", global_position + Vector3.UP * 3.0, -2, 0.0, 34); Fx.ring(global_position + Vector3.UP * 4.4, 2.6, Color(1, 0.3, 0.2, 0.35), 1.1)
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
		if dead: return
		if src in ["soldier", "drone"]: return
		hp -= a * (1.5 if src in ["arc", "blast"] else 1.0); Fx.parts(p, -dir, {"n": 10, "life": 0.5, "v0": 1.5, "v1": 6.0, "size": 0.05, "stretch": 4.0}); Sfx.at("spark", p, -8, 0.2, 30)
		if G.main.act and G.main.act.st == "road": G.main.act.goto("jam")
		if hp <= 0: fall()
	func fall() -> void: # мачта теряет опору и валится во двор
		if dead: return
		dead = true; remove_from_group("hurt"); gl.queue_free(); var c := global_position; Fx.explode(c + Vector3(0, 1.1, 0.2), 60, 4.0, G.player); Sfx.at("groan", c, 6, 0.0, 70); get_child(3).set_deferred("disabled", true); var tw := create_tween(); tw.tween_property(mast, "rotation", Vector3(0.05, 0, -1.42), 1.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); tw.tween_callback(func(): var q := mast.global_position + Vector3(3.0, -0.6, 0); Sfx.at("clang", q, 5, 0.1, 70); Sfx.at("thump", q, 4); G.shake(0.6, q); for i in 4: Fx.parts(mast.global_position + Vector3(1.0 + i, -0.6, 0), Vector3.UP, {"n": 8, "life": 1.2, "v0": 0.8, "v1": 3.0, "spread": 80.0, "size": 0.9, "smoke": true, "sc": [0.5, 1.9], "gc": [Color(0.55, 0.66, 0.86, 0.5), Color(0.55, 0.66, 0.86, 0)]}))
		tw.tween_property(mast, "rotation:z", -1.36, 0.12); tw.tween_property(mast, "rotation:z", -1.42, 0.14); add_child(Smoke.new(Vector3(0, 1.0, 0)))
		if G.main.act: G.main.act.jammed()
class Smoke extends Node3D: # чёрный дым и огонь от подбитой техники
	func _init(p: Vector3, k := 1.0) -> void:
		position = p; var c := CPUParticles3D.new(); c.amount = 26; c.lifetime = 3.2; c.direction = Vector3.UP; c.spread = 10; c.initial_velocity_min = 1.2 * k; c.initial_velocity_max = 2.6 * k; c.gravity = Vector3(1.6, 0.7, 0.4); c.angle_max = 360; c.angular_velocity_min = -30; c.angular_velocity_max = 30; var cv := Curve.new(); cv.max_value = 4; cv.add_point(Vector2(0, 0.4)); cv.add_point(Vector2(1, 3.2)); c.scale_amount_curve = cv
		var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.08, 0.25, 1.0]); g.colors = PackedColorArray([Color(2.0, 0.9, 0.3, 0.8), Color(0.9, 0.3, 0.1, 0.7), Color(0.05, 0.05, 0.06, 0.62), Color(0.10, 0.11, 0.14, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.75 * k; var m: StandardMaterial3D = Fx.add_mat.duplicate(); m.albedo_texture = Fx.smoke_tex; m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; q.material = Fx.hold(m); c.mesh = q; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(c)
		var l := OmniLight3D.new(); l.light_color = Color(1, 0.5, 0.2); l.omni_range = 7 * k; l.light_energy = 1.8; l.light_cull_mask = 11; l.position.y = 0.6; add_child(l); fl = l
	var fl: OmniLight3D
	func _process(_dt: float) -> void: fl.light_energy = 1.5 + 0.5 * sin(Time.get_ticks_msec() * 0.017) + 0.4 * sin(Time.get_ticks_msec() * 0.041)
class Flare extends Node3D: # фальшфейер на снегу: мерцает и дымит
	var l: OmniLight3D; var t := randf() * 9.0
	func _init(p: Vector3) -> void: position = p
	func _ready() -> void:
		l = OmniLight3D.new(); l.light_color = Color(1, 0.16, 0.07); l.omni_range = 6; l.light_cull_mask = 11; l.position.y = 0.3; add_child(l)
		for k in 2: # искры и красный дым
			var c := CPUParticles3D.new(); c.amount = 14 if k else 12; c.lifetime = 2.6 if k else 0.5; c.preprocess = 2.0; c.direction = Vector3(0.6, 1, 0.1); c.spread = 12 if k else 40; c.initial_velocity_min = 0.6 if k else 1.0; c.initial_velocity_max = 1.4 if k else 2.6; c.gravity = Vector3(1.2, 0.3, 0.3) if k else Vector3(0.3, -5, 0); var q := QuadMesh.new(); q.size = Vector2.ONE * (0.5 if k else 0.05); var m: StandardMaterial3D = Fx.add_mat.duplicate(); var g := Gradient.new()
			if k: m.albedo_texture = Fx.smoke_tex; m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; g.colors = PackedColorArray([Color(1.0, 0.16, 0.08, 0.34), Color(0.4, 0.12, 0.14, 0)]); var cv := Curve.new(); cv.max_value = 3; cv.add_point(Vector2(0, 0.4)); cv.add_point(Vector2(1, 2.6)); c.scale_amount_curve = cv
			else: g.colors = PackedColorArray([Color(3.0, 0.9, 0.5, 1), Color(1.5, 0.2, 0.1, 0)])
			c.color_ramp = g; q.material = Fx.hold(m); c.mesh = q; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(c)
	func _process(dt: float) -> void: t += dt; l.light_energy = 1.5 + 0.5 * sin(t * 23.0) * sin(t * 7.0)
# ---- маяк ----
class Beacon extends Node3D:
	var on := false; var t := 0.0; var arm: Node3D; var gl: OmniLight3D
	func _ready() -> void: add_to_group("use"); add_child(Ent.model("beacon", global_position)); rotation.y = PI
	func usable() -> bool: return not on and G.main.act is Surface and G.main.act.st == "beacon"
	func label() -> String: return "ВКЛЮЧИТЬ МАЯК"
	func aim_at() -> Vector3: return global_position + Vector3.UP * 1.1
	func use() -> void: light(); G.main.act.beacon_on()
	func light() -> void:
		on = true; Sfx.at("switch", global_position, 4); Sfx.at("coil", global_position, 0, 0.0, 60); arm = Node3D.new(); arm.position.y = 2.45; add_child(arm); gl = OmniLight3D.new(); gl.light_color = Color(1, 0.62, 0.3); gl.omni_range = 26; gl.light_cull_mask = 11; arm.add_child(gl)
		for s in [-1.0, 1.0]: var b := Abyss.beam(Vector3(1.9, 0.12, 24.0), Vector3(1.0, 0.55, 0.22) * 0.34, 1.6, 0.05, Vector2(0.75, 0.02)); arm.add_child(b); b.rotation.z = PI / 2 * s; b.position.x = -12.0 * s
		var up := Abyss.beam(Vector3(0.9, 0.35, 80.0), Vector3(1.0, 0.42, 0.18) * 0.5, 1.5, -0.2, Vector2(0.4, 0.01)); up.position.y = 42.0; add_child(up)
	func _process(dt: float) -> void: if on: t += dt; arm.rotation.y = t * 1.9; gl.light_energy = 1.6 + 1.2 * pow(maxf(0.0, sin(t * 1.9)), 6.0)
# ---- вездеход «Полюс» ----
class Can extends StaticBody3D: # бочки с топливом: уязвимое место
	var cat: Cat
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void: cat.wound(a * (2.6 if src != "blast" else 1.0), p, dir, true)
class Cat extends AnimatableBody3D:
	var hp_max := 1000.0; var hp := 1000.0; var shield := 0.0; var title := "ВЕЗДЕХОД «ПОЛЮС»"; var dead := false; var alert := true; var kind := "cat"
	var g: Rig.R; var gun: Node3D; var pit: Node3D; var u := 0.0; var spd := 0.0; var pts: Array = []; var lens: Array = []; var burst := 0; var bt := 0.0; var cd := 2.5; var wind := 0.0; var stun := 0.0; var hitv := 0.0; var yaw := 0.0; var barrels: Array = []; var can: Can; var ram := 0.0; var said := false; var shells := 6.0; var eng: AudioStreamPlayer3D; var hold := 0.0; var t := 0.0; var nrm := Vector3.UP; var loop0 := 0.0
	func _ready() -> void:
		set_meta("h", 1.6); set_meta("surf", "metal"); add_to_group("hurt"); collision_layer = 4; collision_mask = 0; sync_to_physics = false; hp_max = [900.0, 1300.0, 1900.0][G.diff]; hp = float(G.args.get("cathp", str(hp_max))); process_mode = Node.PROCESS_MODE_PAUSABLE
		var M: Dictionary = G.level.marks; for i in 12: pts.append(Surface.on_ground(M["cat%d" % i]));
		for i in range(5, 12): pts.append(pts[i]) # дальше кругами по двору
		for s in [[Vector3(2.9, 1.5, 5.4), Vector3(0, 1.0, 0)], [Vector3(2.3, 1.2, 3.9), Vector3(0, 2.3, -0.3)]]: var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = s[0]; cs.shape = b; cs.position = s[1]; add_child(cs)
		g = Rig.from_glb("snowcat", pts[0]); add_child(g); g.set_all("tint", Vector3(0.62, 0.66, 0.72)); g.set_all("sat", 0.22); g.set_all("rim", Vector3(0.05, 0.07, 0.10))
		can = Can.new(); can.cat = self; can.collision_layer = 4; can.collision_mask = 0; can.set_meta("surf", "metal"); can.set_meta("h", 0.0); can.add_to_group("hurt"); add_child(can); can.position = Vector3(0, 1.35, 3.05); var cc := CollisionShape3D.new(); var cb := BoxShape3D.new(); cb.size = Vector3(2.3, 1.2, 0.8); cc.shape = cb; can.add_child(cc)
		for i in 3:
			var q := Ent.model("barrel_ex", pts[0]); can.add_child(q); q.position = Vector3((i - 1) * 0.72, -0.45, 0.02); q.rotation.y = i * 1.3; red(q)
			barrels.append(q)
		var rk := Ent.slab(Vector3(2.4, 0.08, 0.85), Ent.mat_in("steel_dark", pts[0]), Vector3(0, -0.5, 0)); can.add_child(rk)
		pit = Node3D.new(); pit.position = Vector3(0, 3.0, 0.2); add_child(pit); gun = Ent.model("cat_gun", pts[0]); pit.add_child(gun)
		for s in [-1.0, 1.0]: var l := SpotLight3D.new(); l.spot_range = 26; l.spot_angle = 30; l.light_color = Color(1, 0.93, 0.8); l.light_energy = 6.0; l.light_cull_mask = 11; l.position = Vector3(s * 0.95, 1.5, -2.9); l.rotation.x = -0.1; add_child(l); var h := Abyss.beam(Vector3(0.10, 1.5, 9.0), Vector3(1, 0.9, 0.72) * 0.075, 1.8, 0.05, Vector2(0.01, 0.85)); add_child(h); h.position = Vector3(s * 0.95, 1.2, -7.3); h.rotation.x = PI / 2 + 0.06
		eng = Surface.loop3("loop_engine", self, 2, 90.0); cut_len(); put(0.0, 1.0)
	func red(q: Node3D) -> void:
		for m in q.get_meta("mats"): m.set_shader_parameter("tint", Vector3(1.9, 0.42, 0.30)); m.set_shader_parameter("rim", Vector3(0.35, 0.05, 0.02))
	func cut_len() -> void:
		lens = [0.0]; for i in range(1, pts.size()): lens.append(lens[i - 1] + pts[i].distance_to(pts[i - 1]))
		loop0 = lens[4]
	func spot(s: float) -> Vector3: # точка сглаженного пути через s метров от начала
		var i := 0
		while i < lens.size() - 2 and lens[i + 1] < s: i += 1
		var k := clampf((s - lens[i]) / maxf(lens[i + 1] - lens[i], 0.01), 0, 1); var a: Vector3 = pts[maxi(i - 1, 0)]; var d: Vector3 = pts[mini(i + 2, pts.size() - 1)]; return pts[i].cubic_interpolate(pts[i + 1], a, d, k)
	func put(dt: float, k: float) -> void:
		var p := spot(u); var f := (spot(u + 1.6) - spot(maxf(u - 1.2, 0.0))); f.y = 0; f = f.normalized(); var r := f.cross(Vector3.UP); var h := func(q: Vector3) -> Vector3: var o := Surface.ground(q + Vector3.UP * 2.0, 3.0); return o.position if o else q
		var a: Vector3 = h.call(p + f * 2.0); var b: Vector3 = h.call(p - f * 2.0); var c: Vector3 = h.call(p + r * 1.2); var d: Vector3 = h.call(p - r * 1.2); var n := (a - b).cross(d - c).normalized(); if n.y < 0: n = -n
		nrm = nrm.lerp(n, clampf(dt * 5.0 + k, 0, 1)).normalized(); var y := (a.y + b.y + c.y + d.y) * 0.25; var o := Vector3(p.x, lerpf(global_position.y, y, clampf(dt * 8.0 + k, 0, 1)), p.z); var z := -(f - nrm * f.dot(nrm)).normalized(); global_transform = Transform3D(Basis(nrm.cross(z).normalized(), nrm, z), o)
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void: # броня: пули почти не берут
		if src in ["soldier", "drone"]: return
		wound(a * {"blast": 1.0, "arc": 0.75, "melee": 0.3}.get(src, 0.35), p, dir, false); if src == "arc" and a > 25.0: stun = maxf(stun, 3.2); Sfx.at("spark", global_position, 4, 0.1, 70)
	func wound(a: float, p: Vector3, dir: Vector3, weak: bool) -> void:
		if dead: return
		hp -= a; hitv = 1.0; G.hud.hitmark(false); Fx.parts(p, -dir, {"n": 14 if weak else 6, "life": 0.5, "v0": 2.0, "v1": 7.0, "size": 0.05, "stretch": 4.0}); if weak: Fx.parts(p, -dir + Vector3.UP, {"n": 5, "life": 0.6, "v0": 1.0, "v1": 3.0, "size": 0.35, "tex": Fx.smoke_tex, "add": true, "gc": [Color(1, 0.6, 0.2, 0.9), Color(0.8, 0.15, 0.0, 0)]})
		while barrels.size() > 0 and hp < hp_max * [0.0, 0.33, 0.66][barrels.size() - 1]: pop()
		if hp < hp_max * 0.6 and not said: said = true; G.main.act.spawn("s_cat"); for s in [-0.7, 0.7].slice(0, 1 + mini(G.diff, 1)): var n: Node3D = G.level.spawn_at("drone", global_position + Vector3(s, 2.9, 0)); n.set_meta("wv", 1); n.velocity = Vector3(s * 3.0, 6.0, 0); Fx.parts(n.global_position, Vector3.UP, {"n": 14, "life": 0.8, "v0": 1.0, "v1": 4.0, "size": 0.12})
		if hp <= 0: die()
	func pop() -> void: # взрывается ещё одна бочка
		var b: Node3D = barrels.pop_back(); var p: Vector3 = b.global_position + Vector3.UP * 0.4; b.queue_free(); Fx.explode(p, 40, 4.0, G.player); stun = maxf(stun, 1.6); if barrels.size() < 3 and barrels.size() > 0: add_child(Surface.Smoke.new(can.position + Vector3((barrels.size() - 1) * 0.7, 0.2, 0.2), 0.8))
	func die() -> void:
		dead = true; remove_from_group("hurt"); can.remove_from_group("hurt"); G.stats.kills += 1; eng.stop(); spd = 0.0; var p := global_position
		for i in 5: get_tree().create_timer(0.1 + i * 0.32, false).timeout.connect(func(): if is_instance_valid(self): Fx.explode(global_transform * Vector3(randf_range(-1.1, 1.1), randf_range(0.8, 2.6), randf_range(-2.2, 2.4)), 0, 1.0); g.set_all("tint", Vector3(0.62, 0.66, 0.72) * (0.8 - i * 0.16)))
		get_tree().create_timer(1.75, false).timeout.connect(func():
			if not is_instance_valid(self): return
			Fx.explode(p + Vector3.UP * 1.4, 70, 6.5); G.shake(1.6, p); Sfx.at("blast_far", p, 6, 0.0, 200); g.set_all("tint", Vector3(0.09, 0.09, 0.10)); g.set_all("emit", Vector3.ZERO); pit.visible = false; add_child(Surface.Smoke.new(Vector3(0, 2.0, 0.6), 1.8)); add_child(Surface.Smoke.new(Vector3(0.6, 1.4, -1.6), 1.1)); for c in get_children(): if c is SpotLight3D or (c is MeshInstance3D and c.material_override is ShaderMaterial): c.queue_free()
			for i in 12: var a := Vector3(randf_range(-1, 1), randf_range(0.4, 1.2), randf_range(-1, 1)); Fx.chunk(p + Vector3.UP * 1.8 + a * 0.6, a * 7.0, Vector3(randf_range(0.15, 0.5), 0.05, randf_range(0.2, 0.7)), Ent.mat_in("steel_dark", p))
			if G.main.act is Surface: G.main.act.cat_dead())
	func reset() -> void: # новая попытка: уезжает на дальний край, часть урона остаётся
		if dead: return
		hp = maxf(hp, hp_max * 0.35); while barrels.size() < 3 and hp > hp_max * [0.33, 0.66, 9.0][barrels.size()]: var q := Ent.model("barrel_ex", global_position); red(q); can.add_child(q); q.position = Vector3((barrels.size() - 1) * 0.72, -0.45, 0.02); barrels.append(q)
		u = 0.0; nrm = Vector3.UP; put(0.0, 1.0); cd = 4.0; burst = 0; stun = 0.0; hold = 0.0
	func _physics_process(dt: float) -> void:
		if G.in_cut: return
		t += dt; hitv = maxf(0, hitv - dt * 6.0); g.set_all("hit", hitv * 0.22); if dead: return
		var pl: Player = G.player; stun -= dt; cd -= dt; ram -= dt; shells -= dt; hold -= dt; var to := pl.global_position + Vector3.UP * 1.1 - pit.global_position; var fwd := -global_basis.z; var ahead := (pl.global_position - global_position).dot(fwd)
		var want := 0.0 if stun > 0.0 or pl.dead or hold > 0.0 else (7.5 if u < loop0 else 4.4 + 1.6 * (1.0 - hp / hp_max)); spd = move_toward(spd, want, dt * (7.0 if want < spd else 2.6)); u += spd * dt
		if u > lens[lens.size() - 1] - 0.5: u = loop0 + (u - lens[lens.size() - 1] + 0.5) # круг замкнут: конец совпадает с cat11
		put(dt, 0.0); if u > loop0 and hold < -9.0 and to.length() < 24.0: hold = randf_range(2.0, 3.4) # остановка для стрельбы
		eng.pitch_scale = 0.8 + spd * 0.07; if stun > 0 and randf() < dt * 14.0: var q := global_transform * Vector3(randf_range(-1.3, 1.3), randf_range(1.0, 3.2), randf_range(-2.2, 2.2)); Fx.arc(q, q + Vector3(randf_range(-0.8, 0.8), randf_range(-0.4, 0.8), randf_range(-0.8, 0.8)), Color(0.45, 0.85, 1), 0.02, 0.1, 0.4)
		if spd > 1.0 and randf() < dt * spd * 4.0: for s in [-1.0, 1.0]: Fx.parts(global_transform * Vector3(s * 1.15, 0.1, 2.5), global_basis.z + Vector3.UP * 0.7, {"n": 3, "life": 0.9, "v0": 1.0, "v1": 3.4, "spread": 30.0, "size": 0.65, "smoke": true, "g": -2.0, "sc": [0.4, 1.6], "gc": [Color(0.55, 0.66, 0.86, 0.45), Color(0.55, 0.66, 0.86, 0)]})
		var l := global_transform.affine_inverse() * pl.global_position # таран
		if ram < 0 and absf(l.x) < 1.85 and absf(l.z) < 3.4 and l.y > -1.0 and l.y < 2.6 and spd > 2.0: ram = 1.0; var side := signf(l.x) if l.x != 0 else 1.0; pl.velocity += fwd * 7.0 + global_basis.x * side * 6.0 + Vector3.UP * 4.0; pl.hurt(24.0 * G.dmg_mul(), global_position, (pl.global_position - global_position).normalized(), "ram"); Sfx.at("thump", pl.global_position, 6)
		if ahead > 0 and ahead < 7.0 and absf(l.x) < 1.6 and spd > 2.0: spd = maxf(spd - dt * 1.0, 3.0)
		if stun > 0.0 or pl.dead: burst = 0; wind = 0.0; pit.rotation.x = 0.0; gun.rotation.x = lerpf(gun.rotation.x, -0.35, clampf(dt * 4.0, 0, 1)); return
		var loc := global_basis.inverse() * to; var ty := atan2(-loc.x, -loc.z); var dy := wrapf(ty - yaw, -PI, PI); yaw += clampf(dy, -dt * (1.1 if burst > 0 else 2.0), dt * (1.1 if burst > 0 else 2.0)); pit.rotation.y = yaw; gun.rotation.x = lerpf(gun.rotation.x, clampf(atan2(loc.y, Vector2(loc.x, loc.z).length()), -0.6, 0.6), clampf(dt * 5.0, 0, 1)); shoot(dt, to, absf(dy)); mortar(pl)
	func muzzle() -> Vector3: return gun.global_transform * Vector3(0, 0.53, -1.45)
	func shoot(dt: float, to: Vector3, off: float) -> void:
		if burst <= 0:
			if cd < 0 and to.length() < 46.0 and off < 0.35:
				if wind == 0.0: Sfx.at("mg_spin", pit.global_position, 2, 0.02, 60)
				wind += dt; var q := muzzle(); if fmod(wind, 0.12) < dt: Fx.flash(q, Color(1, 0.25, 0.1), 1.6, 4, 0.08) # раскрутка — предупреждение
				if wind > 0.85: wind = 0.0; burst = [12, 16, 20][G.diff]; bt = 0.0
			elif wind > 0.0: wind = maxf(0.0, wind - dt)
			return
		bt -= dt; if bt > 0: return
		bt = 0.085; burst -= 1; if burst <= 0: cd = randf_range(2.1, 3.3) - 0.3 * G.diff
		var o := muzzle(); var dir := (-gun.global_basis.z + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * (0.027 + 0.02 * clampf(G.player.velocity.length() / 6.0, 0, 1))).normalized(); Fx.flash(o, Color(1, 0.72, 0.35), 3.2, 9, 0.05); Fx.parts(o, dir, {"n": 1, "life": 0.05, "v0": 0.1, "v1": 0.2, "size": 0.75, "g": 0.0}); Sfx.at("mg", o, 4, 0.05, 90); var rq := PhysicsRayQueryParameters3D.create(o, o + dir * 70.0, 1 | 2 | 4); rq.exclude = [get_rid(), can.get_rid()]; var r := get_world_3d().direct_space_state.intersect_ray(rq); var e: Vector3 = r.position if r else o + dir * 70.0; Fx.tracer(o, e, Color(1, 0.55, 0.25, 0.95), 0.022, 0.07)
		if r:
			if r.collider == G.player: G.player.hurt([4.5, 4.8, 6.0][G.diff] * G.dmg_mul(), o, dir, "soldier")
			elif r.collider is Enemy: r.collider.hurt(9.0, r.position, dir, "soldier")
			elif r.collider.has_method("hurt"): r.collider.hurt(6.0, r.position, dir, "soldier")
			else: Fx.impact(r.position, r.normal, r.collider.get_meta("surf", "snow"))
	func mortar(pl: Player) -> void: # после второй бочки — мины навесом: красный круг, потом удар
		if hp > hp_max * 0.66 or shells > 0.0: return
		shells = randf_range(8.0, 11.0); for i in 3: Sfx.at("rifle", pit.global_position, 4, 0.3, 60)
		for i in 3:
			var a := randf() * TAU; var q := Surface.on_ground(pl.global_position + Vector3(pl.velocity.x, 0, pl.velocity.z) * (0.5 + i * 0.4) + Vector3(cos(a), 0, sin(a)) * (i * 2.0)); get_tree().create_timer(0.25 * i, false).timeout.connect(func(): if is_instance_valid(self): Fx.ring(q + Vector3.UP * 0.15, 3.2, Color(1, 0.25, 0.12, 0.9), 1.5); Sfx.at("mine_beep", q, -2, 0.0, 40))
			get_tree().create_timer(1.6 + 0.25 * i, false).timeout.connect(func(): if is_instance_valid(self) and not dead and not G.in_cut: Fx.tracer(q + Vector3(3, 30, 3), q, Color(1, 0.6, 0.3), 0.08, 0.1); Fx.explode(q, 52, 3.6))
# ---- вертолёт ----
class Heli extends Node3D:
	var g: Rig.R; var rot: Node3D; var tail: Node3D; var disc: MeshInstance3D; var dm: StandardMaterial3D; var rpm := 1.0; var down := false; var going := false; var k := 0.0; var a := Vector3.ZERO; var b := Vector3.ZERO; var t := 0.0; var snd: AudioStreamPlayer3D; var spot: SpotLight3D; var cone: MeshInstance3D; var T := 13.0; var prev := Vector3.ZERO; var red: OmniLight3D; var dustt := 0.0; var free := false; var at := Vector3(800, 0, 0)
	func _init() -> void: physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_PAUSABLE; g = Rig.from_glb("heli", at); add_child(g); g.set_all("rim", Vector3(0.05, 0.07, 0.12)); rot = Ent.model("rotor_main", at); rot.position = Vector3(0, 6.96, 0); add_child(rot); tail = Ent.model("rotor_tail", at); tail.position = Vector3(0.42, 5.55, 9.9); add_child(tail)
		disc = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * 18.4; q.orientation = PlaneMesh.FACE_Y; disc.mesh = q; dm = StandardMaterial3D.new(); dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; dm.cull_mode = BaseMaterial3D.CULL_DISABLED; dm.albedo_texture = Surface.disc_tex(); dm.albedo_color = Color(0.10, 0.13, 0.19, 0.55); disc.material_override = Fx.hold(dm); disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; disc.position = Vector3(0, 6.9, 0); add_child(disc)
		spot = SpotLight3D.new(); spot.spot_range = 46; spot.spot_angle = 20; spot.light_energy = 12; spot.light_color = Color(0.86, 0.94, 1); spot.light_cull_mask = 11; spot.position = Vector3(0, 1.0, -5.0); spot.rotation.x = -1.0; add_child(spot); cone = Abyss.beam(Vector3(0.16, 4.6, 26.0), Vector3(0.75, 0.88, 1.0) * 0.12, 1.7, 0.08, Vector2(0.01, 0.8)); add_child(cone); cone.position = Vector3(0, 1.0, -5.0) + Vector3(0, -sin(1.0), -cos(1.0)) * 13.0; cone.rotation.x = PI / 2 - 1.0
		red = OmniLight3D.new(); red.light_color = Color(1, 0.2, 0.1); red.omni_range = 9; red.light_cull_mask = 11; red.position = Vector3(0, 0.4, 0); add_child(red); snd = Surface.loop3("loop_heli", self, 6, 320.0); snd.unit_size = 22.0
	func come(p: Vector3) -> void: b = p; a = p + Vector3(-95, 46, 120); global_position = a; prev = a
	func leave() -> void: going = true; down = false; k = 0.0; a = global_position
	func path(u: float) -> Vector3: # подлёт дугой с выравниванием над площадкой
		if going: return a + Vector3(-60, 34, 110) * u * u + Vector3.UP * 9.0 * sin(minf(u * 3.0, 1.0) * PI * 0.5)
		var h := b + Vector3(-2, 13, 3); if u < 0.72: var e := u / 0.72; e = 1.0 - pow(1.0 - e, 2.2); return a.lerp(h, e) + Vector3(sin(e * PI) * 26.0, 0, 0)
		var w := smoothstep(0.72, 1.0, u); return h.lerp(b, w)
	func _process(dt: float) -> void:
		t += dt; rot.rotation.y += dt * 26.0 * rpm; tail.rotation.x += dt * 70.0 * rpm; disc.visible = rpm > 0.25; dm.albedo_color.a = 0.55 * rpm; red.light_energy = 2.4 if fmod(t, 1.1) < 0.12 else 0.0
		if not down and not free:
			k = minf(k + dt / (T if not going else 9.0), 1.0); var p := path(k); var v := (p - prev) / maxf(dt, 0.001); prev = p; global_position = p + Vector3(sin(t * 1.3) * 0.12, sin(t * 1.9) * 0.10, 0) * (1.0 if k < 1.0 else 0.0); var f := Vector3(v.x, 0, v.z); var sp := f.length()
			var yw := rotation.y; if sp > 1.5: yw = atan2(-f.x, -f.z)
			rotation.y = lerp_angle(rotation.y, yw, clampf(dt * 1.6, 0, 1)) if k > 0.03 else yw; rotation.x = lerpf(rotation.x, -clampf(sp * 0.012, 0, 0.22) if not going else -0.16, clampf(dt * 1.5, 0, 1)); rotation.z = lerpf(rotation.z, sin(t * 0.8) * 0.02, clampf(dt * 2, 0, 1))
			if k >= 1.0 and not going: down = true; rotation.x = 0; rotation.z = 0; global_position = b; G.shake(0.5, b); Sfx.at("thump", b, 4); if G.main.act is Surface: G.main.act.landed()
		dustt -= dt; var gr: float = G.level.marks.pad.y; var hh := global_position.y - gr
		if dustt < 0 and hh < 16.0 and not Flip.on: # снежный вихрь от винта
			dustt = 0.07; var c := Vector3(global_position.x, gr + 0.2, global_position.z); var q := randf() * TAU; var d := Vector3(cos(q), 0, sin(q)); Fx.parts(c + d * randf_range(3.0, 6.0), d + Vector3.UP * 0.25, {"n": 5, "life": 1.3, "v0": 4.0, "v1": 10.0, "spread": 16.0, "size": 1.5, "smoke": true, "g": 0.4, "damp": 2.0, "sc": [0.4, 2.2], "gc": [Color(0.55, 0.66, 0.88, 0.32 * (1.0 - hh / 18.0)), Color(0.55, 0.66, 0.88, 0)]}); if G.player and hh < 8.0: G.shake(0.10, c)
static var dtex: ImageTexture
static func disc_tex() -> Texture2D: # размытый круг винта с пятью светлыми полосами
	if dtex: return dtex
	var n := 128; var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var p := Vector2(x + 0.5, y + 0.5) / n * 2.0 - Vector2.ONE; var r := p.length(); var k := smoothstep(1.0, 0.94, r) * smoothstep(0.02, 0.12, r) * (0.35 + 0.25 * r + 0.35 * smoothstep(0.86, 0.93, r) + 0.22 * pow(absf(cos(p.angle() * 2.5)), 3.0)); im.set_pixel(x, y, Color(1, 1, 1, clampf(k, 0, 1)))
	dtex = ImageTexture.create_from_image(im); return dtex
