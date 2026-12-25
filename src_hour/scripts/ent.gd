class_name Ent
# Сущности уровня: двери, предметы, кнопки, стекло, бочки…
const AMMO := {"ammo_pistol": ["pistol", 24, "Пистолетные патроны"], "ammo_shotgun": ["shotgun", 10, "Картечь"], "cells": ["arcgun", 40, "Энергоячейки"], "grenade": ["grenade", 3, "Гранаты"], "mine": ["mine", 2, "Мины"]}
const WEP := {"crowbar": "Монтировка", "pistol": "Пистолет ПСС-9", "shotgun": "Дробовик «Кедр»", "arcgun": "Разрядник «Ольха»"}
static func trigger(e: Dictionary, p: Vector3) -> Area3D:
	var a := Area3D.new(); a.collision_layer = 0; a.collision_mask = 2; var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(e.s[0], e.s[1], e.s[2]); cs.shape = b; a.add_child(cs); a.position = p
	a.body_entered.connect(func(bd):
		if bd != G.player or a.has_meta("done"): return
		if e.t == "kill": bd.hurt(9999.0, bd.global_position, Vector3.UP, "fall"); return
		a.set_meta("done", true)
		if e.t == "msg": G.do_radio(e.radio)
		else: G.level.trigger(e.id))
	return a
static func box_mesh(s: Vector3, m: Material, p := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = s; mi.mesh = b; mi.material_override = m; mi.position = p; mi.layers = 2; return mi
static func reg(n: Node3D, ms: Array) -> void: n.set_meta("mats", ms); n.add_to_group("dynmat")
static func mat_in(name: String, pos: Vector3) -> ShaderMaterial:
	var m := Mats.dyn_mat(name); Mats.zone_params(m, G.level.zones[G.level.zone_of(pos)]); return m
static func model(name: String, pos: Vector3, flat := {}) -> Node3D:
	var path := "res://models/%s.glb" % name
	if not ResourceLoader.exists(path): return box_mesh(Vector3(0.3, 0.2, 0.3), mat_in("steel_yellow", pos))
	var n: Node3D = load(path).instantiate(); var ms := []
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 2
		for i in mi.mesh.get_surface_count():
			var sm: Material = mi.mesh.surface_get_material(i); var mn: String = sm.resource_name if sm else "steel_grey"; var m := mat_in(mn, pos); mi.set_surface_override_material(i, m); ms.append(m)
	reg(n, ms); return n
class Door extends Node3D:
	var id := ""; var lock := ""; var style := "slide"; var open_amt := 0.0; var want := false; var w := 2.0; var h := 2.4; var leaves := []; var locked := false; var lamp: ShaderMaterial; var sealed := false; var body := []; var said := 0.0
	func setup(e: Dictionary) -> void:
		id = e.id; lock = e.lock; style = e.style; w = e.w; h = e.h; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); locked = lock != ""; var ms := []
		var base := Ent.mat_in("steel_blue" if style == "slide" else "steel_yellow", position); var dk := Ent.mat_in("steel_dark", position); var hz := Ent.mat_in("hazard", position); lamp = Mats.dyn_mat("", Color(0.05, 0.05, 0.05)); ms = [base, dk, hz, lamp]
		for s in [-1, 1]:
			var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_layer = 1; b.set_meta("surf", "metal"); var lw := w / 2; var t := 0.12 if style == "slide" else 0.34; var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(lw, h, t); cs.shape = bs; cs.position.y = h / 2; b.add_child(cs)
			b.add_child(Ent.box_mesh(Vector3(lw, h, t * 0.7), base, Vector3(0, h / 2, 0)))
			for y in [0.18, 0.5, 0.82]: b.add_child(Ent.box_mesh(Vector3(lw * 0.86, h * 0.22, t), dk, Vector3(0, h * y, 0)))
			b.add_child(Ent.box_mesh(Vector3(0.09, h, t * 1.06), hz, Vector3(-s * (lw / 2 - 0.05), h / 2, 0)))
			if style == "blast":
				for y in [0.34, 0.66]: b.add_child(Ent.box_mesh(Vector3(lw, 0.16, t * 1.25), base, Vector3(0, h * y, 0)))
			b.position.x = s * lw / 2; b.set_meta("side", s); add_child(b); leaves.append(b)
		for z in [-0.34, 0.34] if style == "slide" else [-1.05, 1.05]: add_child(Ent.box_mesh(Vector3(0.5, 0.07, 0.05), lamp, Vector3(0, h + 0.09, z)))
		Ent.reg(self, ms); G.event.connect(_ev)
	func _ev(ev: String) -> void:
		if not locked: return
		if ev == lock or (lock == "pumps" and ev == "pumps_all"): unlock()
	func unlock() -> void: locked = false; Sfx.at("unlock", global_position, 0)
	func _process(dt: float) -> void:
		var pl := G.player; lamp.set_shader_parameter("emit", Vector3(3, 0.1, 0.05) if locked or sealed else Vector3(0.1, 2.2, 0.5))
		if pl == null: return
		var d: float = pl.global_position.distance_to(global_position); var w0 := want; want = not locked and not sealed and (d < (3.6 if style == "slide" else 6.0) or (want and d < 9.0)) or has_meta("force")
		said -= dt
		if locked and d < 2.6 and said < 0 and not G.in_cut:
			said = 9.0; G.say_objective({"barricade": "Дверь завалена. Нужен инструмент покрепче — монтировка на полке", "sw_lab": "Заблокировано. Пульт блокировки — у восточной стены лаборатории", "pumps": "Нет давления. Запустите насосы 1–3 в машинном зале", "clear_soldier": "Ворота откроются, когда склад будет зачищен"}.get(lock, "Заперто"))
		if want != w0: Sfx.at("door_open" if style == "slide" else "blast_door", global_position, 0 if want else -4)
		var sp := 2.6 if style == "slide" else 0.7; open_amt = move_toward(open_amt, 1.0 if want else 0.0, dt * sp); var k := smoothstep(0.0, 1.0, open_amt)
		for b in leaves: b.position.x = b.get_meta("side") * (w / 4 + k * (w / 2 - 0.06))
class Pickup extends Area3D:
	var kind := ""; var vis: Node3D; var t := 0.0; var resp := 0.0; var gone := false; var y0 := 0.0
	func setup(k: String, p: Vector3, r) -> void:
		kind = k; position = p; resp = float(r); collision_layer = 0; collision_mask = 2; var cs := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.75; cs.shape = s; cs.position.y = 0.3; add_child(cs); vis = Ent.model("pk_" + k, p); add_child(vis); t = randf() * 6
		var l := OmniLight3D.new(); l.light_color = {"medkit": Color(1, 0.35, 0.3), "battery": Color(0.3, 0.7, 1), "cells": Color(0.3, 0.9, 1)}.get(k, Color(1, 0.75, 0.35)); l.light_energy = 0.35; l.omni_range = 1.6; l.position.y = 0.35; add_child(l)
		body_entered.connect(func(b): if b == G.player: try_take())
	func try_take() -> void:
		if gone: return
		var ok: bool = G.player.give(kind)
		if ok:
			gone = true; visible = false
			if resp > 0: get_tree().create_timer(resp).timeout.connect(func(): gone = false; visible = true; for b in get_overlapping_bodies(): if b == G.player: try_take())
			else: queue_free()
	func _process(dt: float) -> void:
		t += dt
		if kind in ["crowbar", "pistol", "shotgun", "arcgun"] and vis: vis.rotation.y += dt * 0.0
		for b in get_overlapping_bodies(): if b == G.player and Engine.get_process_frames() % 30 == 0: try_take()
class Button3D extends Node3D:
	var e := {}; var used := false; var lamp: ShaderMaterial; var cd := 0.0
	func setup(d: Dictionary) -> void:
		e = d; position = Vector3(d.p[0], d.p[1], d.p[2]); rotation.y = deg_to_rad(d.rot); var y := Ent.mat_in("steel_yellow", position); lamp = Mats.dyn_mat("", Color(0.3, 0.02, 0.02)); add_child(Ent.box_mesh(Vector3(0.24, 0.24, 0.07), y)); var c := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = 0.065; cm.bottom_radius = 0.075; cm.height = 0.06; c.mesh = cm; c.material_override = lamp; c.rotation.x = PI / 2; c.position.z = 0.06; c.layers = 2; add_child(c); Ent.reg(self, [y, lamp]); add_to_group("use")
	func usable() -> bool: return not used and cd <= 0 and (e.get("group", "") != "coils" or G.flags.has("boss_live"))
	func label() -> String: return e.label
	func use() -> void:
		Sfx.at("button", global_position, 2)
		if e.get("group", "") == "coils": cd = 22.0; G.fire("use_" + e.id); return
		used = true; G.level.trigger(e.id)
		if e.has("trig"): G.level.trigger(e.trig)
		if e.get("group", "") == "pumps":
			var n := 0
			for i in 3: if G.flags.has("pump%d" % (i + 1)): n += 1
			Sfx.at("turbine_start", global_position, 6, 0.0, 80); G.say_objective("Насосы запущены: %d из 3" % n)
			if n == 3: G.level.trigger("pumps_all"); G.do_radio("r_pumps")
	func _process(dt: float) -> void: cd -= dt; lamp.set_shader_parameter("emit", Vector3(0.1, 2.5, 0.5) if used else (Vector3(0.2, 0.05, 0.02) if not usable() else Vector3(3.0, 0.4, 0.05) * (0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.006))))
class Glass extends StaticBody3D:
	var hp := 30.0; var mi: MeshInstance3D; var w := 1.0; var h := 1.0
	func setup(e: Dictionary, z: Dictionary) -> void:
		w = e.w; h = e.h; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); set_meta("surf", "glass"); collision_layer = 1; add_to_group("hurt"); add_to_group("navsrc"); set_meta("h", 0.0); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(w, h, 0.06); cs.shape = b; add_child(cs); mi = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(w, h); mi.mesh = q; mi.material_override = Mats.glass_mat("glass", z); add_child(mi)
	func hurt(d: float, p: Vector3, dir: Vector3, _s := "") -> void:
		hp -= d
		if hp <= 0 and not is_queued_for_deletion():
			for i in 3: Fx.parts(global_position + global_basis.x * (i - 1) * w * 0.3, dir, {"n": 26, "life": 1.1, "v0": 0.5, "v1": 4.5, "spread": 70.0, "size": 0.11, "r": h * 0.4, "g": -11.0, "tex": Fx.hole_tex, "gc": [Color(3, 3.6, 4, 0.9), Color(2.5, 3, 3.5, 0.5)]})
			Sfx.at("glass_break", global_position, 4); queue_free()
class Barrel extends RigidBody3D:
	var hp := 25.0; var lit := -1.0
	func _ready() -> void:
		mass = 40; collision_layer = 5; collision_mask = 5; set_meta("surf", "metal"); set_meta("h", 0.45); add_to_group("hurt"); var cs := CollisionShape3D.new(); var c := CylinderShape3D.new(); c.radius = 0.29; c.height = 0.88; cs.shape = c; cs.position.y = 0.44; add_child(cs); var m := Ent.model("barrel_ex", global_position); add_child(m); freeze = true; freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	func hurt(d: float, p: Vector3, dir: Vector3, s := "") -> void:
		hp -= d; if s == "blast": hp -= 100
		if hp <= 0 and lit < 0: lit = 0.12 if s == "blast" else 0.9; Fx.parts(p, Vector3.UP, {"n": 30, "life": 0.9, "ex": 0.0, "v0": 1.0, "v1": 3.0, "spread": 15.0, "g": 3.0, "size": 0.4, "tex": Fx.smoke_tex, "add": true, "gc": [Color(1, 0.7, 0.3, 1), Color(1, 0.2, 0.0, 0)]})
	func _process(dt: float) -> void:
		if lit > 0:
			lit -= dt
			if lit <= 0: var p := global_position + Vector3.UP * 0.4; remove_from_group("hurt"); queue_free(); Fx.explode(p, 130.0, 6.0)
class Barricade extends StaticBody3D:
	var hp := 60.0; var planks := []
	func setup(e: Dictionary) -> void:
		position = Vector3(e.p[0], e.p[1], e.p[2]); set_meta("surf", "wood"); set_meta("h", 1.0); collision_layer = 1; add_to_group("hurt"); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(e.w, e.h, 0.22); cs.shape = b; cs.position.y = e.h / 2; add_child(cs); var m := Ent.mat_in("lino", position); var ms := [m]
		for i in 6: var pl := Ent.box_mesh(Vector3(2.3, 0.2, 0.05), m, Vector3(0, 0.3 + i * 0.36, 0.05 * (i % 2))); pl.rotation.z = randf_range(-0.22, 0.22); add_child(pl); planks.append(pl)
		Ent.reg(self, ms)
	func hurt(d: float, p: Vector3, dir: Vector3, s := "") -> void:
		if s != "melee" and s != "blast": Sfx.at("hit_wood", p, -4); return
		hp -= d; Fx.parts(p, -dir, {"n": 10, "life": 0.7, "v0": 1.0, "v1": 4.0, "size": 0.08, "tex": Fx.hole_tex, "gc": [Color(3, 2, 1, 1), Color(2, 1.4, 0.8, 0)]}); Sfx.at("wood_break", p, 2)
		if planks.size() > 0 and hp < planks.size() * 10: var q = planks.pop_back(); Fx.parts(q.global_position, -dir, {"n": 14, "life": 0.9, "v0": 1.0, "v1": 4.0, "r": 0.5, "size": 0.14, "tex": Fx.hole_tex, "gc": [Color(3, 2, 1, 1), Color(2, 1.4, 0.8, 0)]}); q.queue_free()
		if hp <= 0: G.fire("barricade"); queue_free()
class Charger extends Node3D:
	var left := 60.0; var tick := 0.0
	func _ready() -> void: add_to_group("use")
	func usable() -> bool: return left > 0
	func label() -> String: return "ЗАРЯДИТЬ КОСТЮМ (%d)" % left
	func use() -> void: hold(0.2)
	func hold(dt: float) -> void:
		tick -= dt
		if tick <= 0 and left > 0 and G.player.armor < 100: tick = 0.08; left -= 1; G.player.armor = minf(100, G.player.armor + 1); Sfx.ui("charge", -10)
class Fan extends Node3D:
	var hub: Node3D
	func setup(p: Vector3, r: float, z: Dictionary) -> void:
		position = p; hub = Node3D.new(); add_child(hub); var m := Mats.dyn_mat("steel_grey"); Mats.zone_params(m, z)
		for i in 5: var a := Node3D.new(); a.rotation.z = TAU * i / 5; var b := Ent.box_mesh(Vector3(r * 0.42, r * 0.9, 0.02), m, Vector3(0, r * 0.5, 0)); b.rotation.y = 0.5; a.add_child(b); hub.add_child(a)
	func _process(dt: float) -> void: hub.rotation.z += dt * (9.0 if G.flags.has("pumps_all") else 1.6)
class Sparks extends Node3D:
	var t := 1.0
	func _process(dt: float) -> void:
		t -= dt
		if t < 0 and is_visible_in_tree() and G.player and G.player.global_position.distance_to(global_position) < 25: t = randf_range(0.4, 3.2); Fx.parts(global_position, Vector3.DOWN, {"n": 22, "life": 0.7, "v0": 1.0, "v1": 5.0, "spread": 60.0, "size": 0.05, "stretch": 3.0, "gc": [Color(0.7, 0.9, 1, 1), Color(0.3, 0.5, 1, 0)]}); Fx.flash(global_position, Color(0.6, 0.8, 1), 3.0, 6.0, 0.12); Sfx.at("spark", global_position, -6)
static func steam(par: Node3D, p: Vector3, d: Vector3) -> void:
	var c := CPUParticles3D.new(); c.amount = 26; c.lifetime = 1.4; c.direction = d; c.spread = 9; c.initial_velocity_min = 2.0; c.initial_velocity_max = 3.2; c.gravity = Vector3(0, 0.9, 0); c.damping_min = 1.2; c.damping_max = 1.6; c.scale_amount_min = 0.5; c.scale_amount_max = 1.0; var cv := Curve.new(); cv.max_value = 4; cv.add_point(Vector2(0, 0.2)); cv.add_point(Vector2(1, 2.4)); c.scale_amount_curve = cv; c.angle_max = 360
	var g := Gradient.new(); g.colors = PackedColorArray([Color(0.7, 0.75, 0.78, 0.22), Color(0.7, 0.75, 0.78, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2(0.6, 0.6); var m := Fx.add_mat.duplicate(); m.albedo_texture = Fx.smoke_tex; m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; m.proximity_fade_enabled = true; m.proximity_fade_distance = 0.4; q.material = m; c.mesh = q; c.position = p; par.add_child(c)
static func corpse(par: Node3D, e: Dictionary, p: Vector3) -> void:
	var n := Rig.human(e.kind, p); n.position = p; n.rotation.y = deg_to_rad(e.rot); par.add_child(n); Rig.lay(n)
static func tankbody(par: Node3D, p: Vector3, k: int) -> void:
	var n := Rig.creature(["mite", "hound", "spitter"][k], p); n.position = p + Vector3(0, 0.75, 0); n.scale = Vector3.ONE * [0.8, 0.5, 0.42][k]; n.rotation = Vector3(0.6, -PI / 2, 0.3); par.add_child(n)
