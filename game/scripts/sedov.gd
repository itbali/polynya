class_name Sedov extends AnimatableBody3D
# Седов, сросшийся с кристаллом. Парит над залом, бьёт осколками, лучом, шипами и волной, а со второй фазы сам переворачивает мир.
# Ребёнок главной сцены, живёт в мировых координатах: после переворота летит вниз вместе с игроком и выпрямляется.
const S := 1.75; const FLOAT := 2.6
var title := "СЕДОВ"; var hint := "КРИСТАЛЛ НА ГРУДИ"; var hp := 1700.0; var hp_max := 1700.0; var shield := 0.0; var phase := 1
var live := false; var dead := false; var g: Rig.R; var body: Node3D; var st := "idle"; var stt := 0.0; var cd := 2.6; var t := 0.0; var ang := 0.6; var roll := 0.0; var flip_t := 16.0; var hitv := 0.0; var core: MeshInstance3D; var cm: StandardMaterial3D; var cl: OmniLight3D; var halo: Array = []; var hm: ShaderMaterial; var beam: MeshInstance3D; var bm: StandardMaterial3D; var aim := Vector3.ZERO; var waves: Array = []; var shot_n := 0; var sum_t := 5.0; var last := ""; var said := {}; var from := Vector3.ZERO; var fly := 0.0; var spikes: Array = []; var ready_shards: Array = []; var down := 0.0; var free_t := 0.0
func C() -> Vector3: return Flip.W(G.level.marks["arena1" if Flip.on else "arena"])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; sync_to_physics = false; hp_max = [1250.0, 1700.0, 2250.0][G.diff]; hp = float(G.args.get("bosshp", str(hp_max))); add_to_group("hurt"); set_meta("surf", "flesh"); set_meta("h", 1.45 * S); collision_layer = 0; collision_mask = 0
	var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = 0.38 * S; cp.height = 1.9 * S; cs.shape = cp; cs.position.y = 0.95 * S; add_child(cs)
	body = Node3D.new(); body.scale = Vector3.ONE * S; add_child(body); g = Rig.human("sedov" if ResourceLoader.exists("res://models/en_sedov.glb") else "sci", G.level.marks.arena); if not ResourceLoader.exists("res://models/en_sedov.glb"): print("FALLBACK en_sedov")
	body.add_child(g); play("hover")
	hm = ShaderMaterial.new(); hm.shader = load("res://shaders/gem.gdshader"); hm.set_shader_parameter("noise_tex", Mats.noise); hm.set_shader_parameter("rim", Vector3(0.5, 0.45, 1.0))
	for i in 9: # венец: осколки той стороны держатся за его спиной
		var h := 1.1 + 0.9 * absf(sin(i * 1.9)); var q := Ent.Lock.gem(0.09 + 0.03 * (i % 3), h, hm); var n := Node3D.new(); n.add_child(q); add_child(n); halo.append([n, q, TAU * i / 9.0, h])
	core = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 0.17 * S; sm.height = 0.34 * S; core.mesh = sm; cm = StandardMaterial3D.new(); cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; cm.albedo_color = Color(1.6, 1.3, 3.4); core.material_override = Fx.hold(cm); core.scale = Vector3(1, 1.25, 0.6); add_child(core); core.position = Vector3(0, 1.36, -0.20) * S
	cl = OmniLight3D.new(); cl.light_color = Color(0.55, 0.5, 1.0); cl.omni_range = 14.0; cl.light_energy = 2.4; cl.light_cull_mask = 11; add_child(cl); cl.position = Vector3(0, 1.4, -0.8) * S
	beam = MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = 0.09; cy.bottom_radius = 0.09; cy.height = 1.0; beam.mesh = cy; bm = StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.albedo_color = Color(1.4, 1.6, 5.0); beam.material_override = Fx.hold(bm); beam.visible = false; beam.top_level = true; add_child(beam)
	global_position = C() + Vector3(0, FLOAT, -7.0)
func play(a: String, r := false) -> void: if g: g.play(a if g.ap and g.ap.has_animation(a) else "idle", 1.0, r)
func begin() -> void: live = true; collision_layer = 4; flip_t = 14.0; say("s1", "r6_s1", 3.0)
func say(k: String, id: String, d := 0.0) -> void: if not said.has(k): said[k] = true; G.main.act.say(id, d)
func reset() -> void: # новая попытка: кристалл частично затягивается
	st = "idle"; stt = 0.0; cd = 3.0; beam.visible = false; waves.clear(); roll = 0.0; fly = 0.0; flip_t = 16.0; hp = minf(hp_max, hp + hp_max * 0.12); phase = 1 if hp > hp_max * 0.7 else (2 if hp > hp_max * 0.35 else 3); wipe(); global_position = C() + Vector3(0, FLOAT, -7.0)
func wipe() -> void:
	for s in spikes: if is_instance_valid(s): s.queue_free()
	spikes.clear(); for s in ready_shards: if is_instance_valid(s[0]): s[0].queue_free()
	ready_shards.clear()
func chest() -> Vector3: return core.global_position
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead or not live or G.in_cut: return
	var c := chest(); var off := (c - p).cross(dir.normalized()).length() if dir.length() > 0.1 and src != "blast" else 0.6; var crit := off < 0.36 * S; a *= 1.55 if crit else 0.6; hp -= a; hitv = 1.0; G.hud.hitmark(crit)
	Fx.parts(p, -dir, {"n": 9 if crit else 4, "life": 0.5, "v0": 1.5, "v1": 7.0, "spread": 55.0, "size": 0.06, "gc": [Color(0.9, 0.8, 2.4, 1), Color(0.3, 0.2, 1.0, 0)]}); if crit and randf() < 0.3: Sfx.at("crystal_%d" % (randi() % 3 + 1) if Sfx.bank.has("crystal_2") else "crystal_1", p, 0, 0.2, 60)
	if phase == 1 and hp < hp_max * 0.70: phase = 2; flip_t = 1.5
	if phase == 2 and hp < hp_max * 0.35: phase = 3; flip_t = minf(flip_t, 6.0)
	if hp < hp_max * 0.52: say("s3", "r6_s3")
	if hp <= 0.0: die()
func die() -> void:
	dead = true; live = false; hp = 0.0; collision_layer = 0; beam.visible = false; waves.clear(); wipe(); st = "down"; stt = 0.0; roll = 0.0; from = global_position; var c := chest(); for i in 46: Fx.shard(c + Vector3(randf_range(-1, 1), randf_range(-1, 1.6), randf_range(-1, 1)), Vector3(randf_range(-7, 7), randf_range(1, 8), randf_range(-7, 7)), randf_range(0.12, 0.42))
	Fx.flash(c, Color(0.6, 0.55, 1.0), 20, 40, 0.8); Fx.ring(c, 14.0, Color(0.6, 0.55, 1.0, 0.9), 0.9); Sfx.at("crystal_1", c, 14, 0.05, 200); Sfx.at("glass_break", c, 12, 0.1, 160); Sfx.at("boss_pain", c, 4, 0.05, 160); G.shake(1.0, c); G.hud.flash = 0.35; cm.albedo_color = Color(0.5, 0.42, 0.9); play("fall", true); G.main.act.boss_dead()
func turned(_up: bool) -> void: # мир перевернулся вместе с ним: летит на новую сторону и выпрямляется
	if dead or not G.main.act is Keeper: return
	G.main.act.lift = 0.0; G.main.act.glide = true
	var f := -global_basis.z; rotation = Vector3(0, atan2(-f.x, -f.z), 0); roll = PI; fly = 1.0; from = global_position; st = "idle"; stt = 0.0; cd = 1.9; flip_t = [26.0, 21.0, 17.0][G.diff] - (4.0 if phase == 3 else 0.0); waves.clear(); beam.visible = false; wipe()
func _physics_process(dt: float) -> void:
	t += dt; stt += dt; hitv = maxf(0.0, hitv - dt * 5.0); looks(dt); if G.in_cut: return
	if st == "down": var q := C() + Vector3(0, 0, -5.0); global_position = Vector3(lerpf(from.x, q.x, minf(stt / 2.0, 1.0)), lerpf(from.y, C().y, pow(minf(stt / 2.0, 1.0), 2.0)), lerpf(from.z, q.z, minf(stt / 2.0, 1.0))); return
	if not live: return
	var P: Player = G.player; var c := C(); var to := P.global_position - global_position; to.y = 0.0; rotation.y = lerp_angle(rotation.y, atan2(-to.x, -to.z), clampf(dt * (2.6 if st != "beam" else 1.1 + phase * 0.15), 0, 1)); do_waves(dt, P, c); shards(dt, P)
	if P.dead: beam.visible = false; return
	if fly > 0.0: fly = maxf(0.0, fly - dt / 1.6); var k := 1.0 - fly; k = k * k * (3.0 - 2.0 * k); roll = PI * (1.0 - smoothstep(0.15, 0.95, k)); global_position = from.lerp(c + Vector3(sin(ang) * 7.0, FLOAT, cos(ang) * 7.0), k); return
	cd -= dt; sum_t -= dt; flip_t -= dt if phase > 1 else 0.0
	match st:
		"idle":
			ang += dt * (0.20 + phase * 0.05); var goal := c + Vector3(sin(ang) * 8.0, FLOAT + 0.5 * sin(t * 0.9), cos(ang * 1.3) * 8.0); global_position = global_position.lerp(goal, clampf(dt * 0.9, 0, 1)); play("hover")
			if cd <= 0.0: choose(P, to.length())
		"volley":
			var n := 3 + phase * 2; if shot_n < n and stt > 0.35 + shot_n * 0.14: shot_n += 1; load_shard(shot_n, n)
			if stt > 0.35 + n * 0.14 + 1.3: done(1.7)
		"spikes":
			var n := 3 + phase; if shot_n < n and stt > 0.5 + shot_n * 0.55: shot_n += 1; var q := P.global_position + Vector3(P.velocity.x, 0, P.velocity.z) * randf_range(0.1, 0.7); var r := Surface.ground(q, 1.0); if r: var s := Spike.new(); G.main.add_child(s); s.global_position = r.position; spikes.append(s)
			if stt > 0.5 + n * 0.55 + 0.7: done(1.6)
		"slam":
			var fl := c.y; var y := FLOAT + 1.6 * smoothstep(0.0, 0.55, stt) if stt < 0.6 else lerpf(FLOAT + 1.6, 0.15, minf((stt - 0.6) / 0.16, 1.0)); global_position.y = fl + (y if stt < 1.5 else lerpf(0.15, FLOAT, smoothstep(1.5, 2.2, stt)))
			if stt > 0.76 and shot_n == 0: shot_n = 1; waves.append([1.2, global_position]); Sfx.at("boss_slam", global_position, 8, 0.04, 90); G.shake(0.9, global_position); Fx.ring(global_position + Vector3.UP * 0.2, 9, Color(0.6, 0.55, 1.0), 0.6, 0.6)
			if stt > 1.35 and shot_n == 1 and phase > 1: shot_n = 2; waves.append([1.2, global_position])
			if stt > 2.3: done(1.6)
		"beam": ray(dt, P)
		"call":
			if stt > 1.0 and shot_n == 0: shot_n = 1; sum_t = [22.0, 17.0, 13.0][G.diff]; Sfx.at("boss_roar", chest(), 2, 0.2, 120); var L := [["mite", "mite", "mite"], ["hound", "mite", "mite"], ["hound", "spitter", "mite"]][phase - 1] as Array; G.main.act.shower("boss", L.slice(0, 2 + int(G.diff > 0)), 7.0, c)
			if stt > 1.8: done(1.2)
		"flip": # мир готовится перевернуться: всё незакреплённое теряет вес
			if int(stt * 7.0) != int((stt - dt) * 7.0): var a := randf() * TAU; Fx.parts(P.global_position + Vector3(cos(a) * 3.0, 0.1, sin(a) * 3.0), Vector3.UP, {"n": 6, "life": 1.4, "v0": 1.0, "v1": 4.0, "g": 3.0, "spread": 8.0, "r": 1.4, "size": 0.07, "gc": [Color(0.6, 0.9, 2.0, 1), Color(0.3, 0.4, 1.0, 0)]}); G.shake(0.08, P.global_position)
			if stt > 1.9 and shot_n == 0: shot_n = 1; G.main.act.lift = 4.0; Sfx.ui("flip", 0, 0.05); Fx.ring(c + Vector3.UP * 0.4, 20.0, Color(0.5, 0.75, 1.0, 0.8), 1.1)
			if stt > 6.5: done(1.0); flip_t = 8.0
func choose(P: Player, d: float) -> void:
	stt = 0.0; shot_n = 0
	if phase > 1 and flip_t <= 0.0 and P.is_on_floor(): go("flip"); play("spread", true); Sfx.at("boss_charge", chest(), 8, 0.02, 160); G.hud.tip("Он переворачивает мир. Держитесь!"); say("s2", "r6_s2"); return
	if sum_t <= 0.0 and G.level.alive() < 2 + phase: go("call"); play("spread", true); return
	var L := ["volley", "spikes", "volley", "slam"]; if phase > 1: L.append("beam")
	if d < 7.0: L.append("slam")
	L = L.filter(func(q): return q != last); last = L.pick_random(); go(last)
	play({"volley": "cast", "spikes": "press", "slam": "slam", "beam": "ray"}[last], true); Sfx.at("boss_charge", chest(), 0, 0.12, 90)
	if last == "beam": aim = P.global_position + Vector3.UP * 0.9
func go(s: String) -> void: st = s; stt = 0.0
func done(c: float) -> void: st = "idle"; stt = 0.0; shot_n = 0; cd = c * [1.4, 1.0, 0.75][G.diff] / (0.8 + phase * 0.2)
func load_shard(i: int, n: int) -> void: # осколок повисает рядом с ним, целится и летит
	var a := PI * (0.5 + (i - 0.5) / n - 0.5) ; var q := Ent.Lock.gem(0.085, 0.95, hm); G.main.add_child(q); q.add_to_group("noflip"); ready_shards.append([q, Vector3(cos(a) * 2.6, 1.9 + sin(a) * 1.7, -0.4), 0.0, false, Vector3.ZERO, 0.85 - 0.02 * i]); Sfx.at("crystal_1", chest(), -4, 0.3, 60)
func shards(dt: float, P: Player) -> void:
	for s in ready_shards.duplicate():
		var n: Node3D = s[0]; if not is_instance_valid(n): ready_shards.erase(s); continue
		s[2] += dt; var tg := P.global_position + Vector3.UP * 1.05
		if not s[3]:
			n.global_position = global_transform * s[1]; var d := (tg - n.global_position).normalized(); n.global_basis = Basis(Quaternion(Vector3.UP, d)) * Basis.from_scale(Vector3.ONE * minf(s[2] * 3.0, 1.0))
			if s[2] > s[5]: s[3] = true; s[4] = (tg + P.velocity * randf_range(0.0, 0.35) - n.global_position).normalized() * (17.0 + phase * 2.0); s[2] = 0.0; Sfx.at("boss_shot", n.global_position, -4, 0.15, 70)
			continue
		var a := n.global_position; var b: Vector3 = a + s[4] * dt; var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)); var near := Geometry3D.get_closest_point_to_segment(tg, a, b).distance_to(tg) < 0.62
		if near and not P.dead: P.hurt(9.0 * G.dmg_mul(), a, s[4].normalized(), "shard")
		if near or r or s[2] > 4.0:
			var e: Vector3 = r.position if r else b; for i in 4: Fx.shard(e, -s[4] * 0.12 + Vector3(randf_range(-3, 3), randf_range(0, 3), randf_range(-3, 3)), randf_range(0.06, 0.16))
			Fx.flash(e, Color(0.55, 0.6, 1.0), 2.5, 6, 0.15); Sfx.at("glass_break", e, -8, 0.3, 40); n.queue_free(); ready_shards.erase(s); continue
		n.global_position = b; if randf() < 0.4: Fx.parts(b, Vector3.UP, {"n": 1, "life": 0.35, "size": 0.12, "v0": 0.0, "v1": 0.3, "g": 0.0, "gc": [Color(0.6, 0.6, 2.0, 0.8), Color(0.2, 0.3, 1.0, 0)]})
func ray(dt: float, P: Player) -> void:
	var o := chest() - global_basis.z * 0.3
	if stt < 1.1: aim = P.global_position + Vector3.UP * 0.9; beam.visible = true; bm.albedo_color = Color(0.4, 0.45, 1.2); draw_beam(o, aim, 0.12)
	elif stt < 3.6 + phase * 0.3:
		aim = aim.lerp(P.global_position + Vector3.UP * 0.8, clampf(dt * (1.3 + phase * 0.25), 0, 1)); bm.albedo_color = Color(1.4, 1.8, 6.0) * (0.8 + 0.2 * sin(t * 60)); var d := (aim - o).normalized(); var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 60, 1)); var e: Vector3 = r.position if r else o + d * 60; draw_beam(o, e, 1.0 + 0.3 * sin(t * 40)); Fx.flash(e, Color(0.5, 0.6, 1), 3, 6, 0.05); if randf() < 0.4: Fx.parts(e, Vector3.UP, {"n": 4, "life": 0.4, "size": 0.09, "v0": 2.0, "v1": 6.0, "gc": [Color(0.8, 0.9, 2.5, 1), Color(0.3, 0.4, 1, 0)]})
		var w := P.global_position + Vector3.UP; if Geometry3D.get_closest_point_to_segment(w, o, e).distance_to(w) < 0.62 and int(t * 8) != int((t - dt) * 8): P.hurt(5.0 * G.dmg_mul(), o, d, "ray")
		if int(t * 6) != int((t - dt) * 6): Sfx.at("boss_beam", o, 0, 0.05, 80)
	else: beam.visible = false; done(1.9)
func draw_beam(a: Vector3, b: Vector3, w: float) -> void: var d := b - a; beam.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, d.normalized())) * Basis.from_scale(Vector3(w, d.length(), w)), (a + b) / 2)
func do_waves(dt: float, P: Player, c: Vector3) -> void:
	for i in range(waves.size() - 1, -1, -1):
		var r0: float = waves[i][0]; waves[i][0] += dt * 11.5; var r: float = waves[i][0]; var o: Vector3 = waves[i][1]; if int(r) != int(r0): Fx.ring(Vector3(o.x, c.y + 0.18, o.z), r + 0.4, Color(0.5, 0.55, 1), 0.25, 0.35)
		var d := Vector2(P.global_position.x - o.x, P.global_position.z - o.z).length(); if d > r0 - 0.3 and d <= r + 0.3 and P.global_position.y < c.y + 0.9 and P.is_on_floor(): P.hurt(18.0 * G.dmg_mul(), o, (P.global_position - o).normalized(), "wave"); P.velocity.y = 6
		if r > 24: waves.remove_at(i)
func looks(dt: float) -> void: # венец, кристалл на груди, крен
	body.rotation.z = roll; body.position = Vector3(0, 0.95 * S, 0) - Basis(Vector3.BACK, roll) * Vector3(0, 0.95 * S, 0); var e := 0.5 + 0.2 * sin(t * 2.0) + hitv * 1.4 + (1.6 if st in ["volley", "beam", "flip"] else 0.0); hm.set_shader_parameter("emit", Vector3(0.36, 0.36, 1.0) * e); cl.light_energy = 1.6 + e; core.position = body.position + body.basis * Vector3(0, 1.36, -0.20); core.rotation.z = roll; core.scale = Vector3(1, 1.25, 0.6) * (1.0 + 0.06 * sin(t * 5.0) + hitv * 0.12); for m in g.mats: m.set_shader_parameter("hit", hitv * 0.35)
	free_t = move_toward(free_t, 1.0 if dead else 0.0, dt * 0.8)
	for h in halo:
		var n: Node3D = h[0]; var a: float = h[2] + t * 0.18; var r: float = 1.55 + 0.12 * sin(t * 1.4 + h[2] * 3.0) + (0.7 if st == "flip" or st == "call" else 0.0) + free_t * 5.0; n.position = body.position + body.basis * Vector3(cos(a) * r / S * 1.05, 1.30 + sin(a) * r / S, 0.38); n.basis = Basis(Vector3.BACK, a - PI / 2 + roll) ; n.scale = Vector3.ONE * maxf(0.001, 1.0 - free_t); n.visible = free_t < 0.98
# ---- шип: круг на полу предупреждает, потом кристаллы пробивают пол
class Spike extends Node3D:
	var t := 0.0; var up := false; var gems: Array = []; var m: ShaderMaterial; var ring: MeshInstance3D; var rm: StandardMaterial3D; var gl: OmniLight3D
	func _ready() -> void:
		process_mode = Node.PROCESS_MODE_PAUSABLE; ring = MeshInstance3D.new(); var tm := TorusMesh.new(); tm.inner_radius = 1.42; tm.outer_radius = 1.55; tm.rings = 40; tm.ring_segments = 6; ring.mesh = tm; rm = StandardMaterial3D.new(); rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; rm.albedo_color = Color(0.7, 0.8, 3.0); ring.material_override = Fx.hold(rm); ring.scale = Vector3(1, 0.25, 1); ring.position.y = 0.05; add_child(ring)
		m = ShaderMaterial.new(); m.shader = load("res://shaders/gem.gdshader"); m.set_shader_parameter("noise_tex", Mats.noise); m.set_shader_parameter("emit", Vector3(0.36, 0.42, 1.0) * 1.2); gl = OmniLight3D.new(); gl.light_color = Color(0.5, 0.6, 1.0); gl.omni_range = 5.0; gl.light_energy = 1.0; gl.position.y = 0.6; add_child(gl); Sfx.at("ice_crack", global_position, -2, 0.3, 50)
	func _process(dt: float) -> void:
		t += dt; var k := minf(t / 1.0, 1.0); if not up: ring.scale = Vector3(0.35 + 0.65 * k, 0.25, 0.35 + 0.65 * k); rm.albedo_color = Color(0.7, 0.8, 3.0) * (0.5 + k + 0.5 * sin(t * 30.0) * k)
		if t > 1.0 and not up:
			up = true; ring.visible = false; for i in 9: var h := randf_range(1.2, 2.6); var a := i * 2.4; var tl := randf_range(0.05, 0.5); var d := Vector3(cos(a) * sin(tl), cos(tl), sin(a) * sin(tl)); var q := Ent.Lock.gem(randf_range(0.10, 0.22), h, m); q.quaternion = Quaternion(Vector3.UP, d); q.position = Vector3(cos(a), 0, sin(a)) * randf_range(0.1, 0.9); q.set_meta("p", q.position + d * h * 0.30); q.set_meta("d", d * h); add_child(q); gems.append(q)
			Sfx.at("crystal_1", global_position, 4, 0.2, 70); Sfx.at("ice_crack", global_position, 4, 0.2, 70); G.shake(0.3, global_position); Fx.parts(global_position + Vector3.UP * 0.2, Vector3.UP, {"n": 26, "life": 0.9, "v0": 2.0, "v1": 8.0, "spread": 40.0, "size": 0.08, "gc": [Color(0.8, 0.9, 2.0, 1), Color(0.3, 0.4, 1.0, 0)]})
			var P: Player = G.player; var v := P.global_position - global_position; if Vector2(v.x, v.z).length() < 1.75 and v.y > -0.5 and v.y < 1.6: P.hurt(19.0 * G.dmg_mul(), global_position, Vector3(v.x, 0.2, v.z).normalized(), "spike"); P.velocity.y = 6.5
		if up: var u := clampf((t - 1.0) / 0.10, 0, 1) - smoothstep(2.4, 3.2, t); for q in gems: q.position = q.get_meta("p") - q.get_meta("d") * (1.0 - u) * 0.9
		gl.light_energy = 1.0 + 2.0 * float(up) * (1.0 - smoothstep(1.0, 3.0, t)); if t > 3.3: queue_free()
