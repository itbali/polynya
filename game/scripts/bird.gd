class_name Bird extends Node3D
# Вертолёт «Полюс», финал пятой главы. Ребёнок уровня: живёт в осях главы, поэтому переворачивается вместе с посёлком.
# Узел — центр корпуса. 1: два ракетных блока. 2: снизу щит, открыт только винт, а он виден с океана. 3: повисает мёртвым в нейтральной плоскости.
const C := Vector3(1703, 0, 0); const POD := 340.0; const HUB := 820.0; const HP := POD * 2.0 + HUB
class Part extends AnimatableBody3D:
	var own: Bird; var id := ""
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void: own.wound(id, a, p, dir, src)
var title := "ВЕРТОЛЁТ «ПОЛЮС»"; var hint := ""; var hp := HP; var hp_max := HP; var shield := 0.0; var phase := 0; var pods := [POD, POD]; var hub := HUB; var heli: Surface.Heli; var parts := {}; var dead := false; var marks: Array = [] # куда летят ракеты
var a := 0.0; var dir_s := 1.0; var alt := 34.0; var t := 0.0; var yw := 0.0; var bank := 0.0; var belly := 0.0; var belly_to := 0.0; var bel_t := 9.0; var cd := 3.0; var wind := 0.0; var burst := 0; var bt := 0.0; var rk := 6.0; var dr := 14.0; var hitv := 0.0; var vel := Vector3.ZERO; var dome: MeshInstance3D; var dm: ShaderMaterial; var core: MeshInstance3D; var cm: StandardMaterial3D; var cl: OmniLight3D; var podn: Array = []; var sm_t := 0.0; var warn := 0.0; var die_t := 0.0; var spin := 0.0; var said := {}
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; position = C + Vector3(0, alt, -30)
	heli = Surface.Heli.new(); heli.free = true; heli.at = C + Vector3.UP * 10.0; add_child(heli); heli.position = Vector3(0, -3.6, 0); heli.g.set_all("tint", Vector3(0.58, 0.64, 0.74)); heli.g.set_all("rim", Vector3(0.10, 0.20, 0.28))
	for q in [["body", Vector3(2.5, 2.7, 9.0), Vector3(0, 0, -0.6)], ["tail", Vector3(0.9, 1.3, 8.0), Vector3(0, 1.2, 7.4)], ["pod0", Vector3(1.4, 1.35, 2.7), Vector3(-2.35, -0.9, -0.4)], ["pod1", Vector3(1.4, 1.35, 2.7), Vector3(2.35, -0.9, -0.4)], ["hub", Vector3(2.8, 1.8, 2.8), Vector3(0, 3.0, 0)]]:
		var b := Part.new(); b.own = self; b.id = q[0]; b.sync_to_physics = false; b.collision_layer = 4; b.collision_mask = 0; b.set_meta("surf", "metal"); b.set_meta("h", 0.0); b.add_to_group("hurt"); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = q[1]; cs.shape = bs; b.add_child(cs); b.position = q[2]; add_child(b); parts[q[0]] = b
	for i in 2: # блоки ракет: труба с шестью стволами на пилоне
		var n := Node3D.new(); n.position = parts["pod%d" % i].position; add_child(n); podn.append(n); var dk := Ent.mat_in("steel_dark", heli.at); var gr := Ent.mat_in("steel_green", heli.at); var y := Ent.mat_in("steel_yellow", heli.at)
		var cy := CylinderMesh.new(); cy.top_radius = 0.40; cy.bottom_radius = 0.40; cy.height = 1.9; cy.radial_segments = 24; var m := MeshInstance3D.new(); m.mesh = cy; m.material_override = gr; m.rotation.x = PI / 2; m.layers = 2; n.add_child(m); n.add_child(Ent.box_mesh(Vector3(1.2, 0.10, 0.5), dk, Vector3(1.0 if i == 0 else -1.0, 0.45, 0))); var rg := MeshInstance3D.new(); var rc := CylinderMesh.new(); rc.top_radius = 0.42; rc.bottom_radius = 0.42; rc.height = 0.10; rg.mesh = rc; rg.material_override = y; rg.rotation.x = PI / 2; rg.position.z = -0.80; rg.layers = 2; n.add_child(rg)
		for k in 7: var h := MeshInstance3D.new(); var hc := CylinderMesh.new(); hc.top_radius = 0.085; hc.bottom_radius = 0.085; hc.height = 0.04; hc.radial_segments = 14; h.mesh = hc; h.material_override = Fx.hold(blk()); h.rotation.x = PI / 2; var an := TAU * k / 6.0; h.position = Vector3(cos(an) * 0.24, sin(an) * 0.24, -0.965) if k < 6 else Vector3(0, 0, -0.965); h.layers = 2; n.add_child(h)
		var li := OmniLight3D.new(); li.light_color = Color(1, 0.35, 0.1); li.light_energy = 1.4; li.omni_range = 3.0; li.position.z = -1.2; n.add_child(li); Ent.reg(n, [gr, dk, y])
	dome = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 7.6; sm.height = 7.6; sm.is_hemisphere = true; sm.radial_segments = 48; sm.rings = 16; dome.mesh = sm; dm = ShaderMaterial.new(); dm.shader = load("res://shaders/shield.gdshader"); dm.set_shader_parameter("noise_tex", Mats.noise); dm.set_shader_parameter("amt", 0.0); dome.material_override = dm; dome.rotation.x = PI; dome.scale = Vector3(1, 0.72, 1.35); dome.position.y = 1.9; dome.visible = false; add_child(dome)
	core = MeshInstance3D.new(); var cs2 := SphereMesh.new(); cs2.radius = 0.62; cs2.height = 1.24; core.mesh = cs2; cm = StandardMaterial3D.new(); cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; cm.albedo_color = Color(1.6, 0.5, 0.12); core.material_override = Fx.hold(cm); core.position = Vector3(0, 3.55, 0); core.scale = Vector3(1.25, 0.6, 1.25); core.visible = false; add_child(core); cl = OmniLight3D.new(); cl.light_color = Color(1, 0.4, 0.12); cl.omni_range = 9.0; cl.light_energy = 0.0; core.add_child(cl)
static func blk() -> StandardMaterial3D: var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(0.004, 0.004, 0.005); return m
func begin() -> void: stage(1); for b in parts.values(): b.collision_layer = 4 | 8
func objective() -> String: return ["", "Сбейте с вертолёта ракетные блоки", "Щит закрывает его снизу. Бейте по винту со стороны океана", "Уходите от падающего вертолёта"][clampi(phase, 0, 3)]
func stage(n: int) -> void:
	phase = n
	if n == 2: pods = [0.0, 0.0]; for i in 2: podn[i].visible = false; parts["pod%d" % i].collision_layer = 0
	if n == 2: hp = hub; dome.visible = true; core.visible = true; hint = "ЩИТ СНИЗУ — БЕЙТЕ ПО ВИНТУ С ОКЕАНА"; Sfx.at(Sfx.alt("shield_up", "coil"), global_position, 8, 0.0, 160); if once("sh"): G.main.act.say("r5_shield", 0.6)
	if n == 1: hint = "БЕЙТЕ ПО РАКЕТНЫМ БЛОКАМ"
	if G.main.act is Town: G.hud.objective(G.main.act.objective())
func once(k: String) -> bool:
	if said.has(k): return false
	said[k] = true; return true
func reset() -> void: # новая попытка: блоки и винт частично чинятся
	burst = 0; wind = 0.0; cd = 3.0; rk = 7.0; dr = 12.0; belly_to = 0.0; bel_t = 8.0
	if phase == 1: for i in 2: if pods[i] > 0.0: pods[i] = maxf(pods[i], POD * 0.5)
	if phase == 2: hub = maxf(hub, HUB * 0.45)
	sync()
func sync() -> void: hp = hub + pods[0] + pods[1]
func wound(id: String, d: float, p: Vector3, dir: Vector3, src: String) -> void:
	if dead or phase == 0 or G.in_cut: return
	hitv = 1.0
	if phase == 1 and id.begins_with("pod"):
		var i := int(id.right(1)); if pods[i] <= 0.0: return
		pods[i] -= d; G.hud.hitmark(false); Fx.parts(p, -dir, {"n": 7, "life": 0.4, "v0": 2.0, "v1": 8.0, "spread": 50.0, "size": 0.05, "stretch": 3.0}); sync(); if pods[i] <= 0.0: pop(i)
		return
	if phase == 2 and id == "hub" and Flip.on:
		hub -= d; sync(); G.hud.hitmark(false); Fx.parts(p, -dir, {"n": 9, "life": 0.5, "v0": 3.0, "v1": 10.0, "spread": 60.0, "size": 0.06, "stretch": 3.0}); if hub <= 0.0: fall()
	elif phase == 2: # щит
		dm.set_shader_parameter("hit", 1.0); if warn <= 0.0: warn = 0.12; Fx.ring(p, 1.4, Color(0.35, 0.75, 1.0, 0.8), 0.3); Sfx.at("orb_hit", p, -10, 0.2, 60)
	else: Fx.parts(p, -dir, {"n": 4, "life": 0.3, "v0": 2.0, "v1": 5.0, "spread": 50.0, "size": 0.04, "stretch": 3.0}); Sfx.at("clang", p, -9, 0.2, 60)
	if src == "blast" and phase == 1: # граната или мина достаёт ближний блок
		for i in 2: if pods[i] > 0.0 and podn[i].global_position.distance_to(p) < 4.5: wound("pod%d" % i, d * 0.6, podn[i].global_position, dir, "x")
func pop(i: int) -> void:
	pods[i] = 0.0; var p: Vector3 = podn[i].global_position; Fx.explode(p, 0, 1.0); Fx.flash(p, Color(1, 0.6, 0.25), 16, 30, 0.5); G.shake(1.0, p); podn[i].visible = false; parts["pod%d" % i].collision_layer = 0; vel += Vector3(3.0 if i == 0 else -3.0, 2.0, 0); bank += 0.5 if i == 0 else -0.5; sync()
	if pods[0] <= 0.0 and pods[1] <= 0.0:
		burst = 0; cd = 5.0; get_tree().create_timer(1.6, false).timeout.connect(shielded)
	else: G.main.act.say("r5_pod")
func shielded() -> void: if not dead: stage(2)
func fall() -> void: # винт встал: машину несёт в плоскость, где нет ни верха, ни низа
	if dead: return
	dead = true; phase = 3; die_t = 0.0; hp = 0.0; hint = ""; dome.visible = false; core.visible = false; G.hud.objective(objective()); for b in parts.values(): b.collision_layer = 0
	var p := global_position; Fx.explode(core.global_position, 0, 1.0); Fx.flash(p, Color(1, 0.6, 0.3), 24, 60, 0.8); G.shake(1.6); Sfx.ui("blast_far", 4); heli.snd.create_tween().tween_property(heli.snd, "volume_db", -40.0, 3.5); if G.main.act.st == "bird": G.main.act.bird_dead()
	for i in 6: get_tree().create_timer(0.4 + i * 0.55, false).timeout.connect(func(): if is_instance_valid(self): Fx.explode(global_transform * Vector3(randf_range(-1.4, 1.4), randf_range(-1, 2.4), randf_range(-3, 7)), 0, 1.0); heli.g.set_all("tint", Vector3(0.30, 0.34, 0.40) * (0.8 - i * 0.11)))
func _process(dt: float) -> void:
	if G.paused: return
	t += dt; hitv = lerpf(hitv, 0.0, clampf(dt * 5.0, 0, 1)); warn -= dt; dm.set_shader_parameter("hit", hitv); dm.set_shader_parameter("amt", move_toward(float(dm.get_shader_parameter("amt")), 0.85 if phase == 2 else 0.0, dt)); if core.visible: var k := 0.75 + 0.25 * sin(t * 7.0); cm.albedo_color = Color(2.2, 0.62, 0.14) * k; cl.light_energy = 3.0 * k
	smoke(dt)
	if dead: drift(dt); return
	var P: Player = G.player; var q := Flip.W(P.global_position) # игрок в осях главы
	var high: bool = q.y > 14.0; var A := 19.0 if Flip.on else (19.5 if high else 12.5); if phase == 2 and Flip.on: A = 18.0
	alt = move_toward(alt, A, dt * 3.5); a += dt * dir_s * (0.20 if phase == 1 else 0.26); if randf() < dt * 0.05: dir_s = -dir_s
	var want := C + Vector3(cos(a) * 12.0, alt + sin(t * 0.9) * 0.5, sin(a) * 9.5 + 8.0); var pv := position; vel = vel.lerp((want - position) * 0.9, clampf(dt * 1.1, 0, 1)); position += vel * dt
	var to := q + Vector3.UP * (1.0 if not Flip.on else -1.0) - position; yw = lerp_angle(yw, atan2(-to.x, -to.z), clampf(dt * 1.3, 0, 1)); bel_t -= dt
	if phase == 2: # то подставляет винт океану, то переворачивается брюхом и стреляет
		if bel_t <= 0.0: belly_to = 0.0 if belly_to > 0.5 or not Flip.on else 1.0; bel_t = 6.5 if belly_to < 0.5 else 5.0; if belly_to > 0.5: Sfx.at("groan", global_position, 2, 0.1, 120)
	belly = move_toward(belly, belly_to if Flip.on else 0.0, dt * 0.75); var fwd := Basis(Vector3.UP, yw) * Vector3.FORWARD; var side := fwd.cross(Vector3.UP); bank = lerpf(bank, -vel.dot(side) * 0.055, clampf(dt * 1.6, 0, 1))
	basis = Basis(Vector3.UP, yw) * Basis(Vector3.BACK, smoothstep(0.0, 1.0, belly) * PI + bank) * Basis(Vector3.RIGHT, clampf(vel.dot(fwd) * -0.03, -0.2, 0.2) + (0.10 if not high and not Flip.on else 0.0))
	if phase == 0 or G.in_cut or P.dead or G.main.mode != "play": burst = 0; wind = 0.0; return
	cd -= dt; rk -= dt; dr -= dt; gun(dt, P); if rk < 0.0 and phase == 1: rockets(P)
	if phase == 2 and rk < 0.0 and not Flip.on: rockets(P)
	if dr < 0.0: dr = [24.0, 17.0, 13.0][G.diff]; if G.level.alive() < [2, 2, 3][G.diff]: drones(1 + int(phase == 2))
	if phase == 2 and not Flip.on and t > 20.0 and once("up"): G.main.act.say("r5_rotor")
func muzzle() -> Vector3: return global_transform * Vector3(0, -1.75, -4.3)
func open_gun() -> bool: return not Flip.on and belly < 0.3 or Flip.on and (belly > 0.75 or phase == 1) # ствол под брюхом
func gun(dt: float, P: Player) -> void:
	var o := muzzle(); var to := P.global_position + Vector3.UP * 0.9 - o
	if burst <= 0:
		if cd < 0.0 and open_gun() and to.length() < 60.0:
			if wind == 0.0: Sfx.at("mg_spin", o, 6, 0.02, 90)
			wind += dt; if fmod(wind, 0.12) < dt: Fx.flash(o, Color(1, 0.25, 0.1), 2.2, 6, 0.08)
			if wind > 1.0: wind = 0.0; burst = [12, 16, 20][G.diff]; bt = 0.0
		elif wind > 0.0: wind = maxf(0.0, wind - dt)
		return
	bt -= dt; if bt > 0.0: return
	bt = 0.085; burst -= 1; if burst <= 0: cd = randf_range(2.8, 4.2) - 0.5 * G.diff
	var spr := 0.024 + 0.02 * clampf(P.velocity.length() / 6.0, 0, 1); var d := (to.normalized() + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * spr).normalized(); Fx.flash(o, Color(1, 0.72, 0.35), 3.4, 10, 0.05); Sfx.at("mg", o, 5, 0.05, 110)
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 90.0, 1 | 2)); var e: Vector3 = r.position if r else o + d * 90.0; Fx.tracer(o, e, Color(1, 0.55, 0.25, 0.95), 0.026, 0.07)
	if r and r.collider == P: P.hurt([3.4, 4.4, 6.0][G.diff] * G.dmg_mul(), o, d, "soldier")
	elif r: Fx.impact(r.position, r.normal, r.collider.get_meta("surf", "snow"))
	elif Flip.on and d.y < 0.0: var w: Vector3 = o + d * ((Town.LOW - o.y) / d.y); if randf() < 0.4: Town.splash(w, 0.5)
func rockets(P: Player) -> void: # красный круг на земле, потом ракета
	rk = randf_range(7.4, 9.6) - 1.1 * G.diff; var n := 0; var src: Array = []; for i in 2: if pods[i] > 0.0: src.append(podn[i])
	if src.is_empty(): src = [self]
	for s in src:
		for j in 3 if src.size() == 1 else 2:
			n += 1; var an := randf() * TAU; var q := P.global_position + Vector3(P.velocity.x, 0, P.velocity.z) * (0.4 + n * 0.25) + Vector3(cos(an), 0, sin(an)) * (n * 1.1); var g := Surface.ground(q + Vector3.UP * 1.0, 2.0); q = g.position if g else Vector3(q.x, Town.LOW if Flip.on else q.y, q.z)
			get_tree().create_timer(0.28 * n, false).timeout.connect(fire.bind(s, q))
func fire(s: Node3D, q: Vector3) -> void:
	if dead or G.in_cut or not is_instance_valid(s): return
	marks.append([q, t + 1.35]); while marks.size() > 8: marks.pop_front()
	var side0 := Flip.on; Fx.ring(q + Vector3.UP * 0.15, 3.2, Color(1, 0.25, 0.12, 0.9), 1.3); Sfx.at("mine_beep", q, -2, 0.0, 40); var o := s.global_position; Sfx.at(Sfx.alt("rocket", "whoosh"), o, 5, 0.1, 110); Fx.flash(o, Color(1, 0.7, 0.35), 6, 14, 0.15)
	var n := MeshInstance3D.new(); var m := SphereMesh.new(); m.radius = 0.12; m.height = 0.7; n.mesh = m; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(2.4, 1.1, 0.35); n.material_override = mt; var l := OmniLight3D.new(); l.light_color = Color(1, 0.6, 0.25); l.omni_range = 9.0; l.light_energy = 3.0; n.add_child(l); G.main.add_child(n); n.global_position = o; var mid := (o + q) * 0.5 + Vector3(randf_range(-3, 3), 3.0, randf_range(-3, 3)); var tw := n.create_tween(); var ls := [o]
	tw.tween_method(func(u: float):
		var p := o.lerp(mid, u).lerp(mid.lerp(q, u), u); if p.distance_to(ls[0]) > 0.02: n.look_at_from_position(p, p + (p - ls[0]).normalized().rotated(Vector3.RIGHT, 0.001)); n.rotate_object_local(Vector3.RIGHT, PI / 2)
		if p.distance_to(ls[0]) > 0.9: ls[0] = p; Fx.parts(p, Vector3.UP, {"n": 1, "life": 1.2, "v0": 0.1, "v1": 0.4, "spread": 90.0, "size": 0.55, "smoke": true, "sc": [0.4, 1.6], "gc": [Color(0.55, 0.55, 0.6, 0.45), Color(0.4, 0.4, 0.45, 0)]}), 0.0, 1.0, 1.25)
	tw.tween_callback(func(): if is_instance_valid(n): n.queue_free(); if side0 == Flip.on: Fx.explode(q, [30.0, 42.0, 56.0][G.diff], 3.4); if Flip.on and q.y < Town.LOW + 0.1: Town.splash(q, 1.6))
func drones(n: int) -> void: # выпускает дроны из люка
	for i in n: get_tree().create_timer(0.5 * i, false).timeout.connect(func():
		if dead or G.in_cut or not is_instance_valid(self): return
		var p := global_transform * Vector3(1.9 if i % 2 else -1.9, 0.2, 1.5); var e: Enemy = G.level.spawn_at("drone", Flip.F(p) if Flip.on else p); e.alert = true; e.set_meta("trig", "bird"); Sfx.at(Sfx.alt("drone_alert", "whoosh"), p, 0, 0.1, 60))
func smoke(dt: float) -> void:
	sm_t -= dt; if sm_t > 0.0 or phase == 0: return
	sm_t = 0.10 if dead else 0.16
	for i in 2: if pods[i] <= 0.0 and (phase >= 2 or podn[i].visible == false): Fx.parts(global_transform * Vector3(-2.2 if i == 0 else 2.2, -0.4, -0.2), Vector3.UP, {"n": 2 if dead else 1, "life": 1.8, "v0": 0.4, "v1": 1.5, "spread": 30.0, "size": 0.9, "g": 0.6, "smoke": true, "sc": [0.4, 2.0], "gc": [Color(0.06, 0.06, 0.07, 0.6), Color(0.12, 0.12, 0.13, 0)]})
	if dead: Fx.parts(global_transform * Vector3(0, 3.0, 0.5), Vector3.UP, {"n": 3, "life": 1.0, "v0": 0.5, "v1": 3.0, "spread": 60.0, "size": 1.0, "g": 1.0, "add": true, "tex": Fx.smoke_tex, "gc": [Color(1.2, 0.6, 0.2, 0.8), Color(0.4, 0.08, 0.0, 0)]})
func drift(dt: float) -> void: # медленно кувыркается и замирает между двух миров
	die_t += dt; heli.rpm = move_toward(heli.rpm, 0.0, dt * 0.22); position = position.lerp(Vector3(C.x, Flip.N, 0), clampf(dt * 0.55, 0, 1)); spin = move_toward(spin, 0.16, dt * 0.2) if die_t > 2.0 else 0.9 * exp(-die_t); basis = basis * Basis(Vector3(0.35, 0.5, 0.8).normalized(), dt * spin * 1.4); basis = basis.orthonormalized()
