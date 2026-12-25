class_name Boss extends AnimatableBody3D
# «Привратник»: щит питается от портала, снимается разрядом катушек. Три фазы.
const C := Vector3(-4, -9, -156)
var hp_max := 2400.0; var hp := 2400.0; var shield := 1.0; var live := false; var dead := false; var rig: Node3D; var sh: MeshInstance3D; var shm: ShaderMaterial; var st := "idle"; var stt := 0.0; var cd := 3.0; var ang := 0.0; var t := 0.0; var open_t := 0.0; var aim := Vector3.ZERO; var hitv := 0.0; var minions := 0.0; var beam: MeshInstance3D; var beam_m: StandardMaterial3D; var said_half := false; var tents: Array = []; var mats: Array = []; var eye_m: ShaderMaterial; var phase := 1; var sweep := 0.0; var wave := -1.0; var slam_y := 0.0; var idle_y := 2.6; var waves: Array = []; var ap: AnimationPlayer; var corem: Node3D
func _ready() -> void:
	set_meta("h", 2.5); set_meta("surf", "flesh"); add_to_group("hurt"); collision_layer = 4; collision_mask = 0; sync_to_physics = false; hp_max = [1700.0, 2400.0, 3100.0][G.diff]; hp = float(G.args.get("bosshp", str(hp_max)))
	var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = 1.5; cp.height = 5.2; cs.shape = cp; cs.position.y = 2.6; add_child(cs); build()
	sh = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 3.6; sm.height = 7.2; sh.mesh = sm; shm = ShaderMaterial.new(); shm.shader = load("res://shaders/shield.gdshader"); shm.set_shader_parameter("noise_tex", Mats.noise); sh.material_override = shm; sh.position.y = 2.8; add_child(sh)
	beam = MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.09; cy.bottom_radius = 0.09; cy.height = 1.0; beam.mesh = cy; beam_m = StandardMaterial3D.new(); beam_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; beam_m.albedo_color = Color(3.5, 1.2, 5.0); beam.material_override = Fx.hold(beam_m); beam.visible = false; beam.top_level = true; add_child(beam)
var g: Rig.R
const ANIM := {"idle": "idle", "slam": "slam", "volley": "volley", "beam": "beam", "stun": "stun", "summon": "roar"}
func build() -> void:
	rig = Node3D.new(); add_child(rig); var p: Vector3 = G.flags.boss_pos; g = Rig.from_glb("boss", p)
	if g:
		rig.add_child(g); mats = g.mats; g.set_all("rim", Vector3(0.16, 0.07, 0.34)); g.set_all("amb", 1.4)
		return
	build_prim(p)
func build_prim(p: Vector3) -> void:
	var skin := Rig.m(Color(0.20, 0.17, 0.22), 0.38, 0.0, p); var bone := Rig.m(Color(0.55, 0.5, 0.45), 0.5, 0.0, p); eye_m = Rig.m(Color(0.1, 0.02, 0.15), 0.2, 0.0, p, Vector3(2.0, 0.7, 4.0)); mats = [skin, bone]
	Rig.sph(rig, Vector3(0, 3.2, 0), Vector3(2.3, 2.8, 2.0), skin); Rig.sph(rig, Vector3(0, 4.7, -0.3), Vector3(1.7, 1.3, 2.0), skin, Vector3(0.3, 0, 0)); Rig.sph(rig, Vector3(0, 4.5, -1.15), Vector3(0.75, 0.5, 0.4), eye_m); corem = Rig.sph(rig, Vector3(0, 3.0, -0.95), Vector3(0.8, 1.0, 0.5), eye_m)
	for s in [-1.0, 1.0]:
		for i in 3: Rig.cap(rig, Vector3(s * 0.5, 5.0 + i * 0.1, 0.3 * i), Vector3(s * (1.6 + i * 0.3), 6.3 + i * 0.3, 0.6 * i + 0.4), 0.16, 0.02, bone)
		var a := Rig.piv(rig, Vector3(s * 1.2, 4.0, 0), 0.5, s * 0.5); Rig.cap(a, Vector3.ZERO, Vector3(s * 0.5, -1.9, 0), 0.34, 0.24, skin); Rig.cap(a, Vector3(s * 0.5, -1.9, 0), Vector3(s * 0.2, -3.6, -0.9), 0.24, 0.14, skin); for f in 3: Rig.cap(a, Vector3(s * 0.2, -3.6, -0.9), Vector3(s * 0.2 + (f - 1) * 0.3, -4.3, -1.3), 0.09, 0.01, bone)
		tents.append(a)
	for i in 7:
		var q := Rig.piv(rig, Vector3(cos(i * TAU / 7) * 0.7, 2.2, sin(i * TAU / 7) * 0.6))
		var pr := Vector3.ZERO
		for k in 5:
			var nx := pr + Vector3(cos(i * TAU / 7) * 0.12, -0.5, sin(i * TAU / 7) * 0.12)
			Rig.cap(q, pr, nx, 0.2 - k * 0.035, 0.17 - k * 0.035, skin)
			pr = nx
		tents.append(q)
	Ent.reg(self, [skin, bone, eye_m])
func core() -> Vector3: return global_position + Vector3(0, 3.0, 0)
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead or not live: return
	if shield > 0: shm.set_shader_parameter("hit", 1.0); hitv = 1.0; Sfx.at("shield_hit", p, -6); return
	if src == "blast": a *= 0.8
	hp -= a; hitv = 1.0; G.hud.hitmark(false)
	if hp < hp_max * 0.66 and phase == 1: phase = 2
	if hp < hp_max * 0.33 and phase == 2: phase = 3
	if hp < hp_max * 0.5 and not said_half: said_half = true; G.do_radio("r_half")
	if hp <= 0: dead = true; live = false; G.main.boss_dead()
func strip() -> void: open_t = 13.0; shield = 0.0; st = "stun"; stt = 0.0; Sfx.at("boss_pain", core(), 6, 0.05, 90); G.say_objective("Щит снят! Стреляйте!"); beam.visible = false
func pose(a: String) -> void:
	if g: g.play(a, 1.0, true)
func calm() -> void: st = "idle"; cd = 4.0; stt = 0; beam.visible = false; global_position = Vector3(-4, -9, -162)
func _physics_process(dt: float) -> void:
	t += dt; hitv = maxf(0, hitv - dt * 5); for m in mats: m.set_shader_parameter("hit", hitv * 0.4 if shield <= 0 else 0.0)
	shm.set_shader_parameter("hit", hitv if shield > 0 else 0.0); shm.set_shader_parameter("amt", shield); sh.visible = shield > 0.02
	for i in tents.size():
		var q: Node3D = tents[i]
		if i < 2: q.rotation.x = 0.4 + sin(t * 1.3 + i) * 0.15 + (1.6 * sin(clampf(stt / 0.9, 0, 1) * PI) if st == "slam" else 0.0) + (0.9 if st == "volley" else 0.0)
		else: q.rotation = Vector3(sin(t * 1.7 + i) * 0.25, 0, cos(t * 1.4 + i * 1.3) * 0.25)
	if g:
		if live: g.play(ANIM.get(st, "idle"), 1.0, stt == 0.0 and st in ["slam", "volley", "summon"])
		g.set_all("emit_e", (2.6 + 0.7 * sin(t * 2.3) + (3.5 if st in ["beam", "volley"] else 0.0)) * (1.0 if st != "stun" else 1.8 + 0.8 * sin(t * 17.0)))
	else: rig.position.y = sin(t * 1.1) * 0.18 - (1.4 if st == "stun" else 0.0) * smoothstep(0, 0.5, stt)
	if not live or G.in_cut: return
	var pl: Player = G.player; stt += dt; cd -= dt; minions -= dt
	if open_t > 0:
		open_t -= dt
		if open_t <= 0:
			Sfx.at("boss_roar", core(), 6, 0.05, 90)
			G.say_objective("Щит восстановлен. Ищите другую катушку")
	else: shield = move_toward(shield, 1.0, dt * 0.8)
	var to := pl.global_position - global_position; to.y = 0; var want := atan2(-to.x, -to.z); rotation.y = lerp_angle(rotation.y, want, clampf(dt * (2.2 if st != "beam" else 0.75 + phase * 0.2), 0, 1))
	do_waves(dt, pl)
	match st:
		"idle":
			ang += dt * (0.22 + phase * 0.06); var goal := C + Vector3(sin(ang) * 8.0, 0, cos(ang * 1.3) * 6.0 - 3.0); global_position = global_position.lerp(goal, clampf(dt * 0.7, 0, 1))
			if cd <= 0:
				var r := randf(); stt = 0; if to.length() < 6.5: go("slam")
				elif minions <= 0 and G.level.alive() < 2 + phase: go("summon")
				elif r < 0.45: go("volley")
				elif r < 0.72: go("beam")
				else: go("slam")
		"stun": if stt > 3.0: go("idle"); cd = 0.6
		"volley":
			var n := 3 + phase * 2; var k := int(stt / 0.28); if k != int((stt - dt) / 0.28) and k > 1 and k <= n + 1: var from := core() + global_basis * Vector3(sin(k * 2.0) * 1.8, 1.0, -1.5); G.main.void_orb(from, (pl.global_position + Vector3.UP + pl.velocity * 0.25 - from).normalized() * (11.0 + phase * 1.5), 14.0); Sfx.at("boss_shot", from, 2, 0.08, 80); Fx.flash(from, Color(0.6, 0.3, 1), 4, 9, 0.15)
			if stt > 0.28 * (n + 3): done(2.2)
		"slam":
			if stt > 0.85 and wave < 0:
				wave = 0.0
				waves.append(1.2)
				if phase == 3:
					get_tree().create_timer(0.55, false).timeout.connect(func(): if live: waves.append(1.2))
				Sfx.at("boss_slam", global_position, 8, 0.04, 90); G.shake(0.9, global_position); Fx.ring(global_position + Vector3.UP * 0.2, 9, Color(0.7, 0.4, 1), 0.6, 0.6)
			if stt > 1.6: wave = -1; done(1.8)
		"summon":
			if stt > 1.0 and minions <= 0: minions = 16.0 - phase * 2; Sfx.at("boss_roar", core(), 5, 0.1, 90); var D := ["v8a", "v8b", "v8c", "v8d"]; D.sort_custom(func(a, b): return G.level.dens[a].p.distance_to(G.player.global_position) > G.level.dens[b].p.distance_to(G.player.global_position)); D.pop_back(); for i in 1 + phase: G.level.ask({"kind": "mite" if i < 2 or phase < 3 else "hound", "p": [C.x, C.y, C.z], "zone": "Z8", "trig": "boss", "dens": [D[i % 3], D[(i + 1) % 3]]})
			if stt > 1.8: done(1.4)
		"beam":
			var from := core() + global_basis * Vector3(0, 1.5, -1.3)
			if stt < 1.0:
				aim = pl.global_position + Vector3.UP * 0.9
				beam.visible = true
				beam_m.albedo_color = Color(0.7, 0.2, 1.0)
				draw_beam(from, aim, 0.12)
				if int(stt * 8) != int((stt - dt) * 8):
					Sfx.at("boss_charge", from, -2, 0.02, 80)
			elif stt < 3.4 + phase * 0.4:
				aim = aim.lerp(pl.global_position + Vector3.UP * 0.8, clampf(dt * (1.5 + phase * 0.35), 0, 1)); beam_m.albedo_color = Color(4.5, 1.6, 6.0) * (0.8 + 0.2 * sin(t * 60)); var d := (aim - from).normalized(); var q := PhysicsRayQueryParameters3D.create(from, from + d * 60, 1); var r := get_world_3d().direct_space_state.intersect_ray(q); var e: Vector3 = r.position if r else from + d * 60; draw_beam(from, e, 1.0 + 0.3 * sin(t * 40)); Fx.flash(e, Color(0.7, 0.3, 1), 3, 6, 0.05); if randf() < 0.4: Fx.parts(e, Vector3.UP, {"n": 4, "life": 0.4, "size": 0.09, "v0": 2.0, "v1": 6.0})
				var cp := Geometry3D.get_closest_point_to_segment(pl.global_position + Vector3.UP, from, e); if cp.distance_to(pl.global_position + Vector3.UP) < 0.65 and int(t * 8) != int((t - dt) * 8): pl.hurt(6.0 * G.dmg_mul(), from, d)
				if int(t * 6) != int((t - dt) * 6): Sfx.at("boss_beam", from, 2, 0.05, 80)
			else: beam.visible = false; done(2.0)
func go(s: String) -> void: st = s; stt = 0.0
func done(c: float) -> void: st = "idle"; stt = 0; cd = c * [1.4, 1.0, 0.75][G.diff] / (0.85 + phase * 0.15)
func draw_beam(a: Vector3, b: Vector3, w: float) -> void: var d := b - a; beam.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())) * Basis.from_scale(Vector3(w, d.length(), w)), (a + b) / 2)
func do_waves(dt: float, pl: Player) -> void:
	for i in range(waves.size() - 1, -1, -1):
		var r0: float = waves[i]; waves[i] += dt * 12.0; var r: float = waves[i]; if int(r) != int(r0): Fx.ring(global_position + Vector3.UP * 0.15, r + 0.4, Color(0.6, 0.3, 1), 0.25, 0.35)
		var d := Vector2(pl.global_position.x - global_position.x, pl.global_position.z - global_position.z).length(); if d > r0 - 0.3 and d <= r + 0.3 and pl.global_position.y < -8.45 and pl.is_on_floor(): pl.hurt(20.0 * G.dmg_mul(), global_position, (pl.global_position - global_position).normalized()); pl.velocity.y = 6
		if r > 21: waves.remove_at(i)
