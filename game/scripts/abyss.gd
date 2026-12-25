class_name Abyss extends Node
# Раунд «По ту сторону»: сухое дно под висящим океаном. Три замка, волны хищников и бегство к закрывающемуся кольцу.
var RUN: float = [52.0, 38.0, 32.0][G.diff]; const SUN := Vector3(-0.45, 0.84, -0.30)
static var gate: MeshInstance3D; static var gate_mat: ShaderMaterial; static var gate_light: OmniLight3D; static var sky: ShaderMaterial; static var levi: Node3D
var st := "search"; var lk: Ent.Lock; var done := 0; var prog := 0.0; var left := 0.0; var waves := {}; var pend: Array = []; var feed_t := 0.0; var pw := 1.0; var pw_to := 1.0; var obj_t := 0.0; var hint := 0.0; var fall_t := 0.0; var call_t := 9.0; var late := false; var lit_l: Array = []
static func scenery(z: Dictionary) -> void:
	var r: Node3D = z.root; var s := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 235; sm.height = 470; sm.radial_segments = 64; sm.rings = 32; s.mesh = sm; sky = ShaderMaterial.new(); sky.shader = load("res://shaders/abyss.gdshader"); Mats.zone_params(sky, z); sky.set_shader_parameter("sun", SUN.normalized()); s.material_override = sky; s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.position = Vector3(-400, 0, 0); r.add_child(s)
	var d := SUN.normalized()
	for q in [[-1.5, 26, 2.2, 1.0], [2.5, 14, 1.6, 0.8], [-5, -3, 3.4, 1.1], [13, -9, 2.6, 0.9], [-18.2, -11.5, 1.2, 1.5], [35, -15, 1.0, 1.3], [7, -26, 3.0, 1.0], [-9, -30, 2.2, 0.9], [25, -4, 2.8, 0.8], [0, -37, 3.6, 1.2], [24, -30, 3.2, 0.7]]:
		var m := beam(Vector3(q[2], q[2] * 1.5, 58.0), Vector3(1.0, 0.80, 0.52) * 0.115 * q[3], 2.4); m.material_override.set_shader_parameter("gnd", Vector2(0.6, 9.0)); r.add_child(m); m.position = Vector3(-400 + q[0], 0, q[1]) + d * 26.0; m.quaternion = Quaternion(Vector3.UP, d)
static func beam(sz: Vector3, col: Vector3, soft := 2.2, flow := 0.02, ends := Vector2(0.25, 0.30)) -> MeshInstance3D: # sz: радиус сверху, снизу, длина
	var c := CylinderMesh.new(); c.top_radius = sz.x; c.bottom_radius = sz.y; c.height = sz.z; c.cap_top = false; c.cap_bottom = false; c.radial_segments = 32; c.rings = 1; var mi := MeshInstance3D.new(); mi.mesh = c; var m := ShaderMaterial.new(); m.shader = load("res://shaders/shaft.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("col", col); m.set_shader_parameter("soft", soft); m.set_shader_parameter("flow", flow); m.set_shader_parameter("ends", ends); m.render_priority = 2; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
static func gate_at(p: Vector3, r: float, par: Node3D) -> void:
	gate = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * r * 2.0; pm.subdivide_width = 32; pm.subdivide_depth = 32; pm.orientation = PlaneMesh.FACE_Z; gate.mesh = pm; gate_mat = ShaderMaterial.new(); gate_mat.shader = load("res://shaders/portal.gdshader"); gate_mat.set_shader_parameter("noise_tex", Mats.noise); gate_mat.set_shader_parameter("power", 0.78); gate_mat.set_shader_parameter("eye", 0.0); gate_mat.set_shader_parameter("gain", 0.55); gate_mat.set_shader_parameter("core_k", 0.35); gate.material_override = gate_mat; gate.position = p; gate.rotation.y = PI; par.add_child(gate)
	gate_light = OmniLight3D.new(); gate_light.position = p + Vector3(0, 0, -2.5); gate_light.omni_range = 20; gate_light.light_color = Color(0.35, 0.75, 1.0); gate_light.light_energy = 2.0; gate_light.light_cull_mask = 11; par.add_child(gate_light)
static func vent(p: Vector3, par: Node3D) -> void: # чёрный курильщик
	var c := CPUParticles3D.new(); c.amount = 22; c.lifetime = 5.0; c.preprocess = 5.0; c.direction = Vector3.UP; c.spread = 7; c.initial_velocity_min = 0.9; c.initial_velocity_max = 1.7; c.gravity = Vector3(0.14, 0.12, 0.05); c.damping_min = 0.05; c.damping_max = 0.2; c.scale_amount_min = 0.7; c.scale_amount_max = 1.2; c.angle_max = 360; c.angular_velocity_min = -14; c.angular_velocity_max = 14; var cv := Curve.new(); cv.max_value = 5; cv.add_point(Vector2(0, 0.25)); cv.add_point(Vector2(0.3, 1.5)); cv.add_point(Vector2(1, 4.2)); c.scale_amount_curve = cv
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.06, 0.2, 1.0]); g.colors = PackedColorArray([Color(1.6, 0.6, 0.2, 0.55), Color(0.5, 0.22, 0.16, 0.5), Color(0.10, 0.08, 0.13, 0.42), Color(0.16, 0.13, 0.22, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.62; var m: StandardMaterial3D = Fx.add_mat.duplicate(); m.albedo_texture = Fx.smoke_tex; m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; q.material = Fx.hold(m); c.mesh = q; c.position = p; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(c)
func start() -> void:
	for k in G.level.spawns.keys(): if String(k).begins_with("lk") or k == "t9_run": waves[k] = G.level.spawns[k]; G.level.spawns.erase(k)
	left = RUN; G.radio.emit("r_locks"); sky.set_shader_parameter("fall", 0.0); G.level.lm_fog("Z9", 1.0)
	var s: String = G.args.get("st", "")
	if s != "": # для проверки: сразу к верхнему замку или к бегству
		for l in get_tree().get_nodes_in_group("lock"): if l.k < 2 or s == "run": l.finish()
		done = 3 if s == "run" else 2; pw_to = 1.0 - done * 0.2; G.main.place(Vector3(-400, 0.6, -14), 0.0); if s == "run": G.main.place(Vector3(-400, 8.4, -33), PI); run()
func objective() -> String:
	match st:
		"charge": return "Замок пробуждается: %d %%%s" % [int(prog * 100), "" if lk.near else "  —  вернитесь к кристаллу"]
		"run": return "Вернитесь к кольцу!  %d:%02d" % [int(left) / 60, int(left) % 60]
	return "Зажгите замки той стороны: %d из 3" % done
func spawn(k: String) -> void: # волна встаёт в очередь: одновременно не больше нескольких врагов рядом
	for e in waves.get(k, []): pend.append(e)
func feed(dt: float) -> void:
	feed_t -= dt; if pend.is_empty() or feed_t > 0: return
	if G.main.foes_near(45.0) + G.level.queue.size() >= [4, 6, 9][G.diff]: return
	feed_t = 0.4; G.level.ask(pend.pop_front(), func(n: Node3D): n.set_meta("wv", 1))
func wake(l: Ent.Lock) -> void:
	lk = l; st = "charge"; prog = l.prog; Sfx.at("lock_on", l.global_position, 4, 0.0, 90); G.shake(0.35, l.global_position); G.hud.objective(objective())
func tick(dt: float) -> void:
	var p: Vector3 = G.player.global_position; obj_t -= dt; call_t -= dt; pw = lerpf(pw, pw_to, clampf(dt * 0.8, 0, 1))
	if call_t < 0: call_t = randf_range(24, 40); Sfx.at("whale", levi.global_position if levi else p + Vector3(0, 30, 0), 4, 0.05, 400)
	feed(dt)
	match st:
		"charge":
			prog = clampf(prog + (dt / 15.0 if lk.near else -dt / 24.0), 0.0, 1.0); lk.prog = prog
			while lk.wave < 3 and prog >= [0.0, 0.34, 0.68][lk.wave]: spawn("lk%d_%d" % [lk.k, lk.wave]); lk.wave += 1
			if prog >= 1.0: lit()
			elif prog <= 0.0 and not lk.near: st = "search"; lk.sleep(); G.hud.objective(objective())
		"run":
			left -= dt; fall_t -= dt; var k := 1.0 - left / RUN; sky.set_shader_parameter("fall", clampf(k * 1.1, 0, 1)); G.level.lm_fog("Z9", 1.0 + k * 1.2)
			if fall_t < 0: fall_t = lerpf(2.6, 0.9, k); column(p)
			if left < RUN * 0.55 and not late: late = true; G.radio.emit("r_late")
			if left <= 0.0 and not G.player.dead: Sfx.ui("splash", 4); G.player.hurt(9999, p + Vector3.UP * 4.0, Vector3.DOWN, "fall")
			if gate and p.distance_to(Vector3(gate.global_position.x, p.y, gate.global_position.z)) < 2.3 and not G.player.dead: st = "over"; G.main.act_done("Z9")
	if obj_t < 0 and st != "search" and st != "over": obj_t = 0.25; G.hud.objective(objective(), true)
	gate_mat.set_shader_parameter("power", (0.26 + pw * 0.52) * (1.0 + 0.05 * sin(Time.get_ticks_msec() * 0.011))); gate_light.light_energy = 2.4 * pw + 0.4 * sin(Time.get_ticks_msec() * 0.02)
func lit() -> void:
	pend.clear(); G.level.forget(); done += 1; st = "search"; lk.finish(); pw_to = 1.0 - done * 0.2; var c := lk.global_position; Sfx.at("lock_done", c, 7, 0.0, 200); G.shake(0.7, c); G.level.checkpoint = lk.stand(); G.level.check_rot = 0.0 if done < 3 else PI; G.hud.saved(); G.radio.emit("r_lock%d" % done)
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.global_position.distance_to(c) < 10.0: Fx.arc(c + Vector3.UP, e.global_position + Vector3.UP * 0.4, Color(0.45, 0.9, 1), 0.04, 0.2, 0.8); e.hurt(60.0, e.global_position + Vector3.UP * 0.4, (e.global_position - c).normalized(), "arc")
	if done >= 3: run()
	else: G.hud.objective(objective())
func run() -> void: st = "run"; left = RUN; late = false; fall_t = 2.0; spawn("t9_run"); G.hud.objective(objective()); G.shake(1.0); Sfx.ui("portal_surge", 2)
func column(p: Vector3) -> void: # с потолка срывается столб воды: сначала тень и капли, потом удар
	var a := randf() * TAU; var v: Vector3 = G.player.velocity; var q := p + Vector3(v.x, 0, v.z) * randf_range(0.6, 1.6) + Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 9.0); var r := G.player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 26.0, q + Vector3.DOWN * 8.0, 1)); if r.is_empty() or r.position.y > p.y + 5.0: return
	q = r.position; Fx.ring(q + Vector3.UP * 0.12, 2.4, Color(0.22, 0.36, 0.52, 0.6), 1.1, 0.15, 0.08); Fx.parts(q + Vector3.UP * 16.0, Vector3.DOWN, {"n": 40, "life": 1.1, "v0": 13.0, "v1": 18.0, "spread": 3.0, "r": 1.2, "size": 0.05, "stretch": 6.0, "ex": 0.2, "gc": [Color(0.6, 0.75, 1, 0.8), Color(0.6, 0.75, 1, 0.5)]})
	get_tree().create_timer(1.0, false).timeout.connect(func():
		if not is_inside_tree(): return
		var m := beam(Vector3(1.0, 1.5, 34.0), Vector3(0.20, 0.27, 0.42) * 0.75, 1.2, -1.3, Vector2(0.1, 0.02)); G.main.add_child(m); m.global_position = q + Vector3.UP * 17.0; var tw := m.create_tween(); tw.tween_interval(0.5); tw.tween_property(m, "scale", Vector3(0.02, 1, 0.02), 0.7); tw.tween_callback(m.queue_free)
		Sfx.at("splash", q, 6, 0.12, 90); G.shake(0.5, q); Fx.parts(q, Vector3.UP, {"n": 60, "life": 1.0, "v0": 3.0, "v1": 10.0, "spread": 65.0, "size": 0.08, "stretch": 2.5, "gc": [Color(0.7, 0.82, 1, 0.9), Color(0.6, 0.75, 1, 0)]}); Fx.parts(q, Vector3.UP, {"n": 14, "life": 1.6, "v0": 1.0, "v1": 4.0, "spread": 85.0, "size": 1.7, "smoke": true, "g": -1.0, "sc": [0.5, 2.0], "gc": [Color(0.55, 0.6, 0.78, 0.4), Color(0.55, 0.6, 0.78, 0)]})
		if G.player.global_position.distance_to(q) < 2.4: G.player.hurt(26.0 * G.dmg_mul(), q + Vector3.UP * 3.0, (G.player.global_position - q + Vector3.UP).normalized(), "water"))
func revived() -> void: # новая попытка: волна снята, замок начинает заново
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.has_meta("wv"): Fx.ring(e.global_position, 1.2, Color(1, 0.6, 0.3)); e.queue_free()
	pend.clear(); G.level.forget()
	if st == "charge": prog = 0.0; lk.wave = 0; lk.sleep(); st = "search"
	elif st == "run": left = RUN; late = true; spawn("t9_run")
	G.hud.objective(objective())
func music() -> Array: return ["tension", -7] if st == "run" else (["combat", -9] if G.main.fight > 0 else ["beyond", -10])
class Levi extends Node3D: # левиафан проплывает в толще воды над головой
	var t := 0.62; var mats: Array = []; var body: Node3D
	func _ready() -> void:
		body = Rig.from_glb("leviathan", Vector3(-400, 0, 0)); if body == null: return
		add_child(body); mats = body.mats; body.set_process(false); physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		for m in mats: m.set_shader_parameter("swim", 1.0)
		for mi in body.find_children("*", "MeshInstance3D", true, false): mi.extra_cull_margin = 30.0; mi.layers = 1; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	func at(k: float) -> Vector3: var a := k * TAU; return Vector3(-400 + cos(a) * 46.0 + sin(a * 2.0) * 10.0, 33.0 + sin(a * 3.0) * 4.5, -10.0 + sin(a) * 40.0)
	func _process(dt: float) -> void: t = fmod(t + dt / 95.0, 1.0); var p := at(t); global_position = p; look_at(at(t + 0.01)); rotation.z = sin(t * TAU * 2.0) * 0.22
