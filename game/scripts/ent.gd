class_name Ent
# Сущности уровня: двери, предметы, кнопки, стекло, бочки…
const AMMO := {"ammo_pistol": ["pistol", 24, "Пистолетные патроны"], "ammo_shotgun": ["shotgun", 10, "Картечь"], "cells": ["arcgun", 40, "Энергоячейки"], "grenade": ["grenade", 3, "Гранаты"], "mine": ["mine", 2, "Мины"], "ammo_rifle": ["rifle", 30, "Винтовочные патроны"]}
const WEP := {"crowbar": "Монтировка", "pistol": "Пистолет ПСС-9", "shotgun": "Дробовик «Кедр»", "arcgun": "Разрядник «Ольха»", "rifle": "Винтовка «Граб»", "zev": "Живая железа «Зев»", "wrench": "Разводной ключ"}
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
static func slab(s: Vector3, m: Material, p: Vector3, k := 0.7) -> MeshInstance3D: # коробка с развёрткой в метрах: фактура не растягивается
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a in 3:
		for sg in [-1.0, 1.0]:
			var n := Vector3.ZERO; n[a] = sg; var u := Vector3.ZERO; var v := Vector3.ZERO; u[(a + 1) % 3 if a != 1 else 0] = 1.0; v[1 if a != 1 else 2] = 1.0; if a == 2: u = Vector3.RIGHT
			if a == 0: u = Vector3.BACK
			var q := []; for c in [[-1, -1], [1, -1], [1, 1], [-1, 1]]: q.append((n + u * c[0] + v * c[1]) * s * 0.5)
			var o := [0, 2, 1, 0, 3, 2] if u.cross(v).dot(n) > 0 else [0, 1, 2, 0, 2, 3]
			for i in o: st.set_normal(n); st.set_uv(Vector2((q[i] + p).dot(u), -(q[i] + p).dot(v)) * k); st.add_vertex(q[i])
	st.generate_tangents(); var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = m; mi.position = p; mi.layers = 2; return mi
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
	var id := ""; var lock := ""; var style := "slide"; var open_amt := 0.0; var want := false; var w := 2.0; var h := 2.4; var leaves := []; var locked := false; var lamp: ShaderMaterial; var sealed := false; var glow := []; var said := 0.0; var fire := ""
	func setup(e: Dictionary) -> void:
		id = e.id; lock = e.lock; fire = e.get("fire", ""); style = e.style; w = e.w; h = e.h; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); locked = lock != ""; lamp = Mats.dyn_mat("", Color(0.05, 0.05, 0.05)); var nom := Vector3(1.0, 2.4, 1.0) if style == "slide" else Vector3(2.0, 3.6, 1.0)
		for s in [-1, 1]:
			var b := AnimatableBody3D.new(); b.sync_to_physics = false; b.collision_layer = 1; b.set_meta("surf", "metal"); var lw := w / 2; var t := 0.12 if style == "slide" else 0.34; var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(lw, h, t); cs.shape = bs; cs.position.y = h / 2; b.add_child(cs)
			var lf := Ent.model("door_" + style, position); lf.scale = Vector3(lw / nom.x, h / nom.y, 1.0); if s < 0: lf.rotation.y = PI
			b.add_child(lf)
			b.position.x = s * lw / 2; b.set_meta("side", s); add_child(b); leaves.append(b)
		for z in [-0.34, 0.34] if style == "slide" else [-1.05, 1.05]:
			add_child(Ent.box_mesh(Vector3(0.5, 0.07, 0.05), lamp, Vector3(0, h + 0.09, z)))
			var o := OmniLight3D.new(); o.position = Vector3(0, h - 0.12, z + signf(z) * 0.28); o.omni_range = 2.6 if style == "slide" else 4.0; o.omni_attenuation = 1.3; o.light_specular = 0.7; o.light_energy = 1.5; o.visible = false; add_child(o); glow.append(o)
		# обшивка проёма: своя у каждой двери, чтобы за закрытыми створками не зияла пустота соседнего зала
		var D := 0.31 if style == "slide" else 1.01
		for z in [-1.0, 1.0]:
			var wp: Vector3 = position + Basis(Vector3.UP, rotation.y) * Vector3(0, 1, z * (D + 0.6)); var a := Ent.mat_in("steel_dark", wp); var f := Ent.mat_in("steel_grey" if style == "slide" else "steel_yellow", wp); var zc: float = z * D * 0.5
			for s in [-1.0, 1.0]: add_child(Ent.slab(Vector3(0.06, h, D), a, Vector3(s * (w / 2 + 0.018), h / 2, zc))); add_child(Ent.slab(Vector3(0.12, h + 0.12, 0.05), f, Vector3(s * (w / 2 + 0.05), h / 2 + 0.06, z * (D + 0.012))))
			add_child(Ent.slab(Vector3(w, 0.06, D), a, Vector3(0, h + 0.018, zc))); add_child(Ent.slab(Vector3(w, 0.02, D), a, Vector3(0, -0.004, zc))); add_child(Ent.slab(Vector3(w - 0.02, 0.12, 0.05), f, Vector3(0, h + 0.05, z * (D + 0.012))))
		Ent.reg(self, [lamp]); G.event.connect(_ev)
	func _ev(ev: String) -> void:
		if not locked: return
		if ev == lock or (lock == "pumps" and ev == "pumps_all"): unlock()
	var foe := false; var foe_t := 0.0
	func foe_near(dt: float) -> bool: # в новых главах дверь пропускает и врагов, которые уже гонятся за игроком
		foe_t -= dt
		if foe_t <= 0.0 and G.main.act:
			foe_t = 0.2; foe = false; for e in get_tree().get_nodes_in_group("enemy"): if e.alert and not e.dead and e.kind != "drone" and e.global_position.distance_squared_to(global_position) < (5.0 if style == "slide" else 16.0): foe = true; break
		return foe
	func unlock() -> void: locked = false; Sfx.at("unlock", global_position, 0)
	func _process(dt: float) -> void:
		var pl := G.player; lamp.set_shader_parameter("emit", Vector3(3, 0.1, 0.05) if locked or sealed else Vector3(0.1, 2.2, 0.5))
		var cm := get_viewport().get_camera_3d(); var near := cm != null and cm.global_position.distance_squared_to(global_position) < 324.0
		for o in glow: o.visible = near; o.light_color = Color(1.0, 0.16, 0.10) if locked or sealed else Color(0.35, 1.0, 0.55); o.light_energy = move_toward(o.light_energy, (0.6 if style == "slide" else 1.2) * (0.42 if not locked else 0.82 + 0.18 * sin(Time.get_ticks_msec() * 0.004)), dt * 6.0)
		if pl == null: return
		var d: float = pl.global_position.distance_to(global_position); var w0 := want; want = not locked and not sealed and (d < (3.6 if style == "slide" else 6.0) or (want and d < 9.0) or foe_near(dt)) or has_meta("force")
		said -= dt
		if locked and d < 2.6 and said < 0 and not G.in_cut and pl.suited:
			said = 9.0; G.say_objective({"barricade": "Дверь завалена. Нужен инструмент покрепче — монтировка на полке", "sw_lab": "Заблокировано. Пульт блокировки — у восточной стены лаборатории", "pumps": "Нет давления. Запустите насосы 1–3 в машинном зале", "clear_soldier": "Ворота откроются, когда склад будет зачищен", "zb_clear": "Заперто. Сначала вооружитесь", "sw_arm": "Оружейная. Пульт — в кабинете наблюдателя", "sw_water": "Дверь под напряжением. Обесточьте отсек", "zd_clear": "Выход на бак. Сначала — рубка"}.get(lock, "Заперто"))
		if want and fire != "": G.level.behind(fire); fire = ""
		if want != w0: Sfx.at("door_open" if style == "slide" else "blast_door", global_position, 0 if want else -4)
		var sp := 2.6 if style == "slide" else 0.7; open_amt = move_toward(open_amt, 1.0 if want else 0.0, dt * sp); var k := smoothstep(0.0, 1.0, open_amt)
		for b in leaves: b.position.x = b.get_meta("side") * (w / 4 + k * (w / 2 - 0.06))
static var blk: StandardMaterial3D
static func black() -> StandardMaterial3D:
	if blk == null: blk = StandardMaterial3D.new(); blk.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; blk.albedo_color = Color.BLACK
	return blk
static func merge(parts: Array, m: Material) -> MeshInstance3D: # несколько коробок одной сеткой
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in parts: var b := slab(q[0], m, q[1]); st.append_from(b.mesh, 0, Transform3D(Basis(), q[1])); b.free()
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = m; mi.layers = 2; return mi
class Burst extends StaticBody3D: # дверь кладовой или решётка короба: стоит закрытой, пока её не вышибут изнутри. Ломом тоже можно
	var id := ""; var kind := "door"; var w := 1.2; var h := 2.2; var hp := 70.0; var done := false; var busy := false; var out := Vector3.BACK; var leaf: Node3D; var cs: CollisionShape3D
	func setup(e: Dictionary) -> void:
		id = e.id; kind = e.kind; w = e.w; h = e.h; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); out = Basis(Vector3.UP, rotation.y) * Vector3.BACK; collision_layer = 1; set_meta("surf", "metal"); set_meta("h", h * 0.5); add_to_group("hurt")
		cs = CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(w, h, 0.07); cs.shape = b; cs.position.y = h / 2; add_child(cs); leaf = Node3D.new(); add_child(leaf); var at := position + out * 0.6 + Vector3.UP; var m := Ent.mat_in(e.get("mat", "steel_grey"), at); var k := Ent.mat_in("steel_dark", at)
		if kind == "door":
			leaf.add_child(Ent.merge([[Vector3(w + 0.03, h + 0.025, 0.05), Vector3(0, h / 2 + 0.01, 0.01)], [Vector3(w - 0.28, h * 0.36, 0.075), Vector3(0, h * 0.74, 0)], [Vector3(w - 0.28, h * 0.36, 0.075), Vector3(0, h * 0.28, 0)]], m))
			leaf.add_child(Ent.merge([[Vector3(0.05, 0.18, 0.15), Vector3(w * 0.40, h * 0.48, 0)], [Vector3(w - 0.02, 0.05, 0.085), Vector3(0, h * 0.51, 0)], [Vector3(0.04, 0.16, 0.10), Vector3(-w * 0.47, h * 0.82, 0)], [Vector3(0.04, 0.16, 0.10), Vector3(-w * 0.47, h * 0.18, 0)]], k))
		else:
			var L := [[Vector3(w, 0.06, 0.04), Vector3(0, 0.03, 0)], [Vector3(w, 0.06, 0.04), Vector3(0, h - 0.03, 0)], [Vector3(0.06, h, 0.04), Vector3(-w / 2 + 0.03, h / 2, 0)], [Vector3(0.06, h, 0.04), Vector3(w / 2 - 0.03, h / 2, 0)], [Vector3(0.03, h, 0.03), Vector3(0, h / 2, 0)]]; var n := int(h / 0.085)
			for i in n: L.append([Vector3(w - 0.1, 0.022, 0.03), Vector3(0, 0.08 + (h - 0.14) * i / n, 0)])
			leaf.add_child(Ent.merge(L, m)); leaf.add_child(Ent.box_mesh(Vector3(w - 0.02, h - 0.02, 0.005), Ent.black(), Vector3(0, h / 2, -0.05)))
		Ent.reg(self, [m, k])
	func thud(k: float) -> void:
		var c := global_position + Vector3.UP * h * 0.5; Sfx.at("clang", c, 3 + k * 5, 0.15, 60); Sfx.at("hit_metal", c, 2, 0.2, 40); G.shake(0.16 * k, c)
		Fx.parts(c + out * 0.1, out, {"n": 12, "life": 0.9, "v0": 0.4, "v1": 2.2, "spread": 60.0, "r": w * 0.4, "size": 0.3, "smoke": true, "gc": [Color(0.5, 0.48, 0.44, 0.3 * k), Color(0.5, 0.48, 0.44, 0)]})
		var tw := create_tween(); tw.tween_property(leaf, "position", Vector3(0, 0, 0.05 * k), 0.04); tw.parallel().tween_property(leaf, "rotation", Vector3(0.02 * k, 0.03 * k, 0), 0.04); tw.tween_property(leaf, "position", Vector3(0, 0, 0.012 * k), 0.12)
	func burst() -> void:
		if done: Sfx.at("hit_metal", global_position, -6, 0.2, 30); return
		if busy:
			while not done and is_inside_tree(): await get_tree().process_frame
			return
		busy = true; var big := kind == "door"
		for k in ([0.6, 0.8, 1.0] if big else [0.7]):
			thud(k); await get_tree().create_timer(0.34 if big else 0.22, false).timeout
			if not is_inside_tree() or done: return
		open(1.0)
	func open(k: float) -> void:
		if done: return
		done = true; thud(1.0); cs.set_deferred("disabled", true); remove_from_group("hurt")
		var rb := RigidBody3D.new(); rb.mass = 25.0 if kind == "door" else 6.0; rb.collision_layer = 0; rb.collision_mask = 1; var c := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(w - 0.04, h - 0.04, 0.07); c.shape = b; c.position.y = h / 2; rb.add_child(c); get_parent().add_child(rb); rb.global_transform = global_transform.translated(out * 0.12); rb.add_collision_exception_with(self)
		leaf.reparent(rb, false); leaf.transform = Transform3D(); if kind != "door": leaf.get_child(1).visible = false
		rb.linear_velocity = out * (2.6 + 2.4 * k) + Vector3.UP * 0.8; rb.angular_velocity = Basis(Vector3.UP, rotation.y) * Vector3(2.6 * k, randf_range(-0.7, 0.7), randf_range(-0.5, 0.5)); get_tree().create_timer(5.0, false).timeout.connect(func(): if is_instance_valid(rb): rb.freeze = true)
		if kind != "door": Sfx.at("wood_break", global_position, -6, 0.2, 30)
	func hurt(d: float, p: Vector3, dir: Vector3, src := "") -> void:
		if done: return
		if not src in ["melee", "blast"]: return
		hp -= d; thud(0.4); if hp <= 0: open(0.4)
class Pickup extends Area3D:
	var kind := ""; var vis: Node3D; var t := 0.0; var resp := 0.0; var gone := false; var y0 := 0.0
	func setup(k: String, p: Vector3, r) -> void:
		kind = k; position = p; resp = float(r); collision_layer = 0; collision_mask = 2; var cs := CollisionShape3D.new(); var s := SphereShape3D.new(); s.radius = 0.75; cs.shape = s; cs.position.y = 0.3; add_child(cs); vis = Ent.model("pk_" + k, p); add_child(vis); t = randf() * 6
		var l := OmniLight3D.new(); l.light_color = {"medkit": Color(1, 0.35, 0.3), "battery": Color(0.3, 0.7, 1), "cells": Color(0.3, 0.9, 1)}.get(k, Color(1, 0.75, 0.35)); l.light_energy = 0.05 if G.level.dark_at(p + Vector3.UP * 0.4) > 0.5 else 0.16; l.omni_range = 2.8; l.omni_attenuation = 1.9; l.light_specular = 0.25; l.position.y = 0.42; add_child(l) # широкий мягкий отсвет: короткий радиус рисовал на стене круг с кромкой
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
	func usable() -> bool: return not used and cd <= 0 and (e.get("group", "") != "coils" or G.flags.has("boss_live")) and (e.get("group", "") != "crane" or G.main.act is Ship and G.main.act.crane_ok())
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
	var hp := 30.0; var mi: MeshInstance3D; var w := 1.0; var h := 1.0; var id := ""
	func setup(e: Dictionary, z: Dictionary) -> void:
		id = e.get("id", ""); if id != "": hp = 9999.0
		w = e.w; h = e.h; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); set_meta("surf", "glass"); collision_layer = 1; add_to_group("hurt"); if not e.has("nonav"): add_to_group("navsrc")
		set_meta("h", 0.0); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(w, h, 0.06); cs.shape = b; add_child(cs); mi = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(w, h); mi.mesh = q; mi.material_override = Mats.glass_mat("glass", z); add_child(mi)
	func hurt(d: float, p: Vector3, dir: Vector3, _s := "") -> void:
		hp -= d
		if hp <= 0 and not is_queued_for_deletion():
			for i in 34:
				var q := global_position + global_basis.x * randf_range(-0.5, 0.5) * w + Vector3.UP * randf_range(-0.5, 0.5) * h
				Fx.shard(q, dir * randf_range(0.4, 2.6) + Vector3(randf_range(-1, 1), randf_range(-0.2, 1.4), randf_range(-1, 1)), randf_range(0.06, 0.26))
			for i in 3: Fx.parts(global_position + global_basis.x * (i - 1) * w * 0.3, dir, {"n": 16, "life": 0.9, "v0": 0.5, "v1": 4.5, "spread": 70.0, "size": 0.035, "r": h * 0.4, "g": -11.0, "tex": Fx.soft, "gc": [Color(0.9, 1.0, 1.1, 0.9), Color(0.8, 0.9, 1.0, 0.4)]})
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
class Crate extends StaticBody3D: # ящик с припасами: внутри то, чего игроку сейчас не хватает
	var hp := 34.0; var loot := ""
	func _ready() -> void:
		collision_layer = 1; set_meta("surf", "wood"); set_meta("h", 0.4); add_to_group("hurt"); add_to_group("navsrc"); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3.ONE * 0.8; cs.shape = b; cs.position.y = 0.4; add_child(cs); add_child(Ent.model("crate", global_position))
		var q := QuadMesh.new(); q.size = Vector2.ONE * 1.5; q.orientation = PlaneMesh.FACE_Y; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = Fx.soft; m.albedo_color = Color(0, 0, 0, 0.9); q.material = Fx.hold(m); var mi := MeshInstance3D.new(); mi.mesh = q; mi.position.y = 0.02; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	func hurt(d: float, p: Vector3, dir: Vector3, s := "") -> void:
		if hp <= 0: return
		hp -= d * (1.6 if s == "melee" else 1.0); Fx.parts(p, -dir, {"n": 8, "life": 0.6, "v0": 1.0, "v1": 4.0, "size": 0.05, "tex": Fx.chip_tex, "go": [0.6, 1.0], "gc": [Color(0.75, 0.55, 0.34, 1), Color(0.5, 0.36, 0.22, 0)]}); if s == "melee": Sfx.at("hit_wood", p, 0)
		if hp > 0: return
		var c := global_position + Vector3.UP * 0.4; Sfx.at("wood_break", c, 5); var m := Ent.mat_in("P_supply_crate", c)
		for i in 14: var a := Vector3(randf_range(-1, 1), randf_range(-0.6, 1), randf_range(-1, 1)); Fx.chunk(c + a * 0.3, dir * 1.6 + a * 2.4 + Vector3.UP * 2.0, Vector3(randf_range(0.07, 0.13), 0.02, randf_range(0.28, 0.6)), m)
		Fx.parts(c, Vector3.UP, {"n": 30, "life": 0.9, "v0": 0.8, "v1": 4.0, "spread": 90.0, "r": 0.35, "size": 0.06, "tex": Fx.chip_tex, "go": [0.6, 1.0], "gc": [Color(0.75, 0.55, 0.34, 1), Color(0.5, 0.36, 0.22, 0)]}); Fx.parts(c, Vector3.UP, {"n": 8, "life": 1.2, "v0": 0.3, "v1": 1.2, "g": 0.2, "damp": 1.0, "size": 0.9, "smoke": true, "gc": [Color(0.5, 0.45, 0.4, 0.3), Color(0.5, 0.45, 0.4, 0)]})
		G.main.drop(loot if loot != "" else need(), global_position); queue_free()
	func need() -> String:
		var pl: Player = G.player; var o := [["medkit", pl.hp / 100.0], ["battery", pl.armor / 100.0 + 0.25]]
		for k in ["ammo_pistol", "ammo_shotgun", "cells", "grenade", "ammo_rifle"]: var w: String = Ent.AMMO[k][0]; if pl.have.has(w) or k == "grenade": o.append([k, float(pl.ammo[w]) / Player.W[w].max * 1.6 + (0.3 if k == "grenade" else 0.05)])
		o.sort_custom(func(a, b): return a[1] < b[1]); return o[0][0]
class Barricade extends StaticBody3D: # доски поперёк двери: каждая ломается отдельно, обломки падают на пол
	var hp := 60.0; var planks := []; var kit := {}; var m: ShaderMaterial
	func setup(e: Dictionary) -> void:
		position = Vector3(e.p[0], e.p[1], e.p[2]); set_meta("surf", "wood"); set_meta("h", 1.0); collision_layer = 1; add_to_group("hurt"); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(e.w, e.h, 0.22); cs.shape = b; cs.position.y = e.h / 2; add_child(cs); m = Ent.mat_in("P_plank", position)
		var src: Node = load("res://models/plank.glb").instantiate(); for mi in src.find_children("*", "MeshInstance3D", true, false): kit[String(mi.name)] = mi.mesh
		src.free(); var rz := [0.05, -0.13, 0.17, -0.06, 0.10, -0.19]
		for i in 6:
			var pl := board("w%d" % (i % 3)); pl.position = Vector3(randf_range(-0.05, 0.05), 0.3 + i * 0.36, 0.055 * (i % 2)); pl.rotation.z = rz[i] + (PI if i >= 3 else 0.0); add_child(pl); planks.append(pl)
		Ent.reg(self, [m])
	func board(k: String) -> MeshInstance3D: var mi := MeshInstance3D.new(); mi.mesh = kit[k]; mi.material_override = m; mi.layers = 2; return mi
	func snap_off(pl: MeshInstance3D, dir: Vector3) -> void:
		for s in [-1.0, 1.0]:
			var rb := RigidBody3D.new(); rb.mass = 3.0; rb.collision_layer = 0; rb.collision_mask = 1; rb.angular_damp = 0.6; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.1, 0.19, 0.045); cs.shape = bx; rb.add_child(cs); rb.add_child(board("h0" if s < 0 else "h1")); rb.add_collision_exception_with(self); get_parent().add_child(rb)
			rb.global_transform = Transform3D(pl.global_basis, pl.global_position + pl.global_basis.x * 0.59 * s + Vector3.BACK * 0.12); rb.linear_velocity = -dir * randf_range(0.5, 1.5) + Vector3(randf_range(-0.6, 0.6), randf_range(0.6, 1.8), 0.9); rb.angular_velocity = Vector3(randf_range(-3, 3), randf_range(-2, 2), randf_range(-3.5, 3.5))
		pl.queue_free()
	func hurt(d: float, p: Vector3, dir: Vector3, s := "") -> void:
		if s != "melee" and s != "blast": Sfx.at("hit_wood", p, -4); return
		if hp <= 0: return
		hp -= d; Fx.parts(p, -dir, {"n": 14, "life": 0.7, "v0": 1.0, "v1": 4.0, "size": 0.05, "tex": Fx.chip_tex, "go": [0.6, 1.0], "gc": [Color(0.75, 0.55, 0.34, 1), Color(0.5, 0.36, 0.22, 0)]}); Sfx.at("wood_break", p, 2)
		for i in 5: var a := Vector3(randf_range(-1, 1), randf_range(-0.4, 1), randf_range(0, 1)); Fx.chunk(p + a * 0.05, -dir * 1.2 + a * 2.0 + Vector3.UP, Vector3(0.02, 0.012, randf_range(0.08, 0.2)), m)
		while planks.size() > 0 and hp < planks.size() * 10:
			var q: MeshInstance3D = planks[0]; for c in planks: if absf(c.global_position.y - p.y) < absf(q.global_position.y - p.y): q = c
			planks.erase(q); Fx.parts(q.global_position, -dir, {"n": 14, "life": 0.9, "v0": 1.0, "v1": 4.0, "r": 0.5, "size": 0.06, "tex": Fx.chip_tex, "go": [0.6, 1.0], "gc": [Color(0.75, 0.55, 0.34, 1), Color(0.5, 0.36, 0.22, 0)]}); snap_off(q, dir)
		for q in planks: q.rotation.z += randf_range(-0.015, 0.015)
		if hp <= 0: G.fire("barricade"); queue_free()
class Tape extends Node3D: # кассетный диктофон: чья-то последняя запись
	var id := ""; var led: ShaderMaterial; var hubs := []; var glow: OmniLight3D; var t := randf() * 3.0
	func setup(e: Dictionary) -> void:
		id = e.id; position = Vector3(e.p[0], e.p[1], e.p[2]); rotation.y = deg_to_rad(e.rot); add_child(Ent.model("recorder", position)); add_to_group("use")
		led = Mats.dyn_mat("", Color(0.25, 0.01, 0.01)); var l := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = 0.0042; sm.height = 0.0075; sm.radial_segments = 12; sm.rings = 6; l.mesh = sm; l.material_override = led; l.position = Vector3(0.0985, 0.0625, -0.0815); l.layers = 2; add_child(l)
		var w := Ent.mat_in("plaster_white", position)
		for s in [-1.0, 1.0]:
			var h := Node3D.new(); h.position = Vector3(0.073 + s * 0.021, 0.0668, -0.038); h.rotation.y = randf() * 3.0; for i in 3: var b := Ent.box_mesh(Vector3(0.0105, 0.0012, 0.0022), w); b.rotation.y = i * PI / 3.0; h.add_child(b)
			add_child(h); hubs.append(h)
		glow = OmniLight3D.new(); glow.light_color = Color(1.0, 0.18, 0.10); glow.omni_range = 1.8; glow.omni_attenuation = 1.9; glow.light_energy = 0.0; glow.position = Vector3(0.0985, 0.16, -0.06); add_child(glow); Ent.reg(self, [led, w])
	func usable() -> bool: return not G.flags.has("said_" + id)
	func label() -> String: return "ПРОСЛУШАТЬ ЗАПИСЬ"
	func use() -> void: Sfx.at("button", global_position, 0); G.do_radio(id); G.fire("tape")
	func _process(dt: float) -> void:
		var cm := get_viewport().get_camera_3d(); glow.visible = cm != null and cm.global_position.distance_squared_to(global_position) < 144.0
		if not glow.visible: return
		t += dt; var on: bool = G.main.radio_id == id; var k := 1.0 if on else (0.0 if not usable() else (1.0 if fmod(t, 1.3) < 0.45 else 0.0)); glow.light_energy = move_toward(glow.light_energy, k * 0.5, dt * 4.0); led.set_shader_parameter("emit", Vector3(5.0, 0.35, 0.15) * (glow.light_energy * 2.0 + 0.02))
		if on: for h in hubs: h.rotation.y -= dt * 3.4
class Lock extends Node3D: # замок той стороны: кристалл, который разгорается от костюма
	const R := 9.0
	var k := 0; var prog := 0.0; var wave := 0; var done := false; var on := false; var near := false; var t := randf() * 5.0; var mat: ShaderMaterial; var core: Node3D; var shards: Array = []; var ray: MeshInstance3D; var glow: OmniLight3D; var pulse := 0.0
	func _ready() -> void:
		add_to_group("use"); add_to_group("lock"); mat = ShaderMaterial.new(); mat.shader = load("res://shaders/gem.gdshader"); mat.set_shader_parameter("noise_tex", load("res://tex/noise.png")); core = Node3D.new(); core.position.y = 1.55; add_child(core); core.add_child(prism(0.30, 1.9))
		for i in 5: var h := Node3D.new(); h.rotation.y = TAU * i / 5.0; var q := prism(0.075, 0.62); q.position = Vector3(0.72, 0, 0); q.rotation.z = 0.22; h.add_child(q); core.add_child(h); shards.append(q)
		ray = Abyss.beam(Vector3(0.55, 0.42, 60.0), Vector3(0.20, 0.62, 0.95), 1.3, -0.25, Vector2(0.45, 0.004)); ray.position.y = 30.0; ray.visible = false; add_child(ray); glow = OmniLight3D.new(); glow.light_color = Color(0.3, 0.8, 1.0); glow.omni_range = 12.0; glow.light_energy = 0.6; glow.light_cull_mask = 10; glow.position.y = 1.7; add_child(glow)
	func prism(r: float, h: float) -> MeshInstance3D: return gem(r, h, mat)
	static func gem(r: float, h: float, mat: Material) -> MeshInstance3D: # шестигранник с острыми концами
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var P := [Vector3(0, h * 0.5, 0), Vector3(0, -h * 0.5, 0)]; var a := h * 0.24; var b := -h * 0.30
		for i in 6:
			var u := Vector3(cos(TAU * i / 6.0), 0, sin(TAU * i / 6.0)) * r; var v := Vector3(cos(TAU * (i + 1) / 6.0), 0, sin(TAU * (i + 1) / 6.0)) * r
			for q in [[P[0], u + Vector3.UP * a, v + Vector3.UP * a], [u + Vector3.UP * a, u + Vector3.UP * b, v + Vector3.UP * b], [u + Vector3.UP * a, v + Vector3.UP * b, v + Vector3.UP * a], [u + Vector3.UP * b, P[1], v + Vector3.UP * b]]:
				var n: Vector3 = (q[2] - q[0]).cross(q[1] - q[0]).normalized(); if n.dot(q[0] + q[1] + q[2]) < 0: n = -n
				var o := [0, 1, 2] if (q[2] - q[0]).cross(q[1] - q[0]).dot(n) > 0 else [0, 2, 1]
				for j in o: st.set_normal(n); st.set_uv(Vector2(q[j].x, q[j].y)); st.add_vertex(q[j])
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mat; mi.layers = 2; return mi
	func aim_at() -> Vector3: return core.global_position
	func stand() -> Vector3: return global_position + ([Vector3(4.2, 0, 1.4), Vector3(-4.6, 0, 0.6), Vector3(0, 0, 2.9)][k] as Vector3) + Vector3.UP * 0.3
	func usable() -> bool: return not on and not done and G.main.act is Abyss and G.main.act.st == "search"
	func label() -> String: return "ПРОБУДИТЬ ЗАМОК" if k < 2 or G.main.act.done >= 2 else "ЗАМОК СПИТ — СНАЧАЛА ДВА НИЖНИХ"
	func use() -> void:
		if k == 2 and G.main.act.done < 2: Sfx.at("empty", global_position); return
		on = true; G.main.act.wake(self)
	func sleep() -> void: on = false; prog = 0.0
	func finish() -> void: on = false; done = true; prog = 1.0; ray.visible = true; Fx.flash(global_position + Vector3.UP * 1.6, Color(0.4, 0.85, 1), 10, 24, 0.7); for i in 4: Fx.ring(global_position + Vector3.UP * (0.3 + i * 0.5), 4.0 + i * 2.5, Color(0.18, 0.42, 0.52, 0.7), 0.6 + i * 0.12, 0.15, 0.06)
	func _process(dt: float) -> void:
		var q: Vector3 = G.player.global_position - global_position if G.player else Vector3.ONE * 99.0; near = Vector2(q.x, q.z).length() < R and absf(q.y) < 6.0; t += dt * (1.0 + prog * 5.0); core.position.y = 1.55 + sin(t * 0.9) * 0.07 + prog * 0.25; core.rotation.y = t * 0.55
		for i in shards.size(): shards[i].position.x = 0.72 + prog * 0.45 + sin(t * 1.7 + i) * 0.04; shards[i].rotation.x = t * 0.8 + i
		var e := 0.35 + 0.15 * sin(t * 1.3) + prog * 5.5 + (1.2 if done else 0.0); mat.set_shader_parameter("emit", Vector3(0.12, 0.62, 1.0) * e); mat.set_shader_parameter("rim", Vector3(0.25, 0.8, 1.1) * (0.8 + prog * 2.0)); glow.light_energy = 0.7 + prog * 4.5
		ray.visible = on or done; if ray.visible: ray.scale = Vector3(0.35 + prog * 0.65, 1, 0.35 + prog * 0.65); ray.material_override.set_shader_parameter("col", Vector3(0.20, 0.62, 0.95) * (0.10 + prog * (0.55 if done else 0.75)) * (0.85 + 0.15 * sin(t * 4.0)))
		if on:
			pulse -= dt
			if pulse < 0: pulse = 1.0; Fx.ring(global_position + Vector3.DOWN * (0.25 if k < 2 else 0.3), R, Color(0.16, 0.42, 0.55, 0.30) if near else Color(0.75, 0.26, 0.12, 0.45), 0.95, 0.12, 0.035); Sfx.at("lock_hum", global_position, -3 + prog * 5.0, 0.0, 60)
			if randf() < dt * (3.0 + prog * 14.0): var a := randf() * TAU; Fx.arc(core.global_position, global_position + Vector3(cos(a) * 1.35, 1.2, sin(a) * 1.35), Color(0.45, 0.9, 1), 0.012 + prog * 0.02, 0.1, 0.3)
class SuitStand extends Node3D: # ниша с костюмом «Панцирь»
	var fig: Node3D; var glow: OmniLight3D; var t := 0.0; var gone := false; var zone := "Z0"; var W := 1.0; var base := 0.0 # W: 1 — стойка у восточной стены, −1 — у западной
	func _ready() -> void:
		add_to_group("use"); fig = Rig.from_glb("suit", global_position); add_child(fig); fig.position = Vector3(0, -1.12, 0); fig.rotation.y = PI / 2 * W; if fig.ap: fig.ap.speed_scale = 0.0
		glow = OmniLight3D.new(); glow.light_color = Color(0.55, 0.82, 1.0); glow.omni_range = 2.6; glow.light_cull_mask = 10; glow.position = Vector3(-0.75 * W, 0.75, 0.35); add_child(glow)
	func usable() -> bool: return not gone and not G.player.suited and not G.in_cut
	func label() -> String: return "НАДЕТЬ КОСТЮМ «ПАНЦИРЬ»"
	func use() -> void: G.main.suit_up(self)
	func take() -> void: gone = true; if is_instance_valid(fig): fig.queue_free()
	func _process(dt: float) -> void: t += dt; visible = G.level.cur == zone and not (G.in_cut and G.main.mode == "load"); glow.light_energy = (0.55 + 0.35 * sin(t * 2.6)) if not gone else maxf(0.0, glow.light_energy - dt)
class Charger extends Node3D:
	var left := 60.0; var tick := 0.0
	func _ready() -> void: add_to_group("use")
	func usable() -> bool: return left > 0
	func label() -> String: return "ЗАРЯДИТЬ КОСТЮМ (%d)" % left
	func use() -> void: hold(0.2)
	func hold(dt: float) -> void:
		tick -= dt
		if tick <= 0 and left > 0 and G.player.armor < 100: tick = 0.08; if G.player.armor >= 99: G.player.suit("k_full")
		if tick == 0.08: left -= 1; G.player.armor = minf(100, G.player.armor + 1); Sfx.ui("charge", -10)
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
	var c := CPUParticles3D.new(); c.amount = 26; c.lifetime = 1.4; c.preprocess = 1.5; c.direction = d; c.spread = 9; c.initial_velocity_min = 2.0; c.initial_velocity_max = 3.2; c.gravity = Vector3(0, 0.9, 0); c.damping_min = 1.2; c.damping_max = 1.6; c.scale_amount_min = 0.5; c.scale_amount_max = 1.0; var cv := Curve.new(); cv.max_value = 4; cv.add_point(Vector2(0, 0.2)); cv.add_point(Vector2(1, 2.4)); c.scale_amount_curve = cv; c.angle_max = 360
	var g := Gradient.new(); g.colors = PackedColorArray([Color(0.7, 0.75, 0.78, 0.22), Color(0.7, 0.75, 0.78, 0)]); c.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2(0.6, 0.6); var m := Fx.add_mat.duplicate(); m.albedo_texture = Fx.smoke_tex; m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX; q.material = Fx.hold(m); c.mesh = q; c.position = p; par.add_child(c)
static func corpse(par: Node3D, e: Dictionary, p: Vector3) -> void:
	var n := Rig.human(e.kind, p); n.position = p; n.rotation.y = deg_to_rad(e.rot); par.add_child(n); Rig.lay(n); n.add_to_group("after")
static func tankbody(par: Node3D, p: Vector3, k: int) -> void:
	var n := Rig.creature(["mite", "hound", "spitter"][k], p); n.position = p + Vector3(0, 0.75, 0); n.scale = Vector3.ONE * [0.8, 0.5, 0.42][k]; n.rotation = Vector3(0.6, -PI / 2, 0.3); par.add_child(n)
