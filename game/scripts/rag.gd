class_name Rag extends Node3D
# Физическая смерть: на каждую крупную кость — тело, между ними — шарниры с пределами суставов. Поза берётся из текущего кадра анимации.
# [кость, родитель, радиус, масса, сустав, предел°, скручивание°]; сустав: b — шаровой, k — колено (гнётся назад), e — локоть (вперёд)
const HUM := [["hips", "", 0.13, 14, "", 0, 0], ["chest", "hips", 0.15, 18, "b", 26, 22], ["head", "chest", 0.105, 6, "b", 42, 45], ["uarm_R", "chest", 0.055, 3.4, "b", 78, 50], ["farm_R", "uarm_R", 0.045, 2.6, "e", 140, 0], ["uarm_L", "chest", 0.055, 3.4, "b", 78, 50], ["farm_L", "uarm_L", 0.045, 2.6, "e", 140, 0], ["thigh_R", "hips", 0.08, 8, "b", 58, 24], ["shin_R", "thigh_R", 0.06, 6, "k", 125, 0], ["thigh_L", "hips", 0.08, 8, "b", 58, 24], ["shin_L", "thigh_L", 0.06, 6, "k", 125, 0]]
const BIG := [["hips", "", 0.30, 30, "", 0, 0], ["chest", "hips", 0.36, 34, "b", 18, 14], ["head", "chest", 0.24, 10, "b", 24, 20], ["uarm_R", "chest", 0.11, 5, "b", 70, 40], ["farm_R", "uarm_R", 0.09, 4, "e", 130, 0], ["uarm_L", "chest", 0.11, 5, "b", 70, 40], ["farm_L", "uarm_L", 0.09, 4, "e", 130, 0], ["thigh_R", "hips", 0.15, 10, "b", 50, 20], ["shin_R", "thigh_R", 0.10, 7, "k", 110, 0], ["thigh_L", "hips", 0.15, 10, "b", 50, 20], ["shin_L", "thigh_L", 0.10, 7, "k", 110, 0]]
const DOG := [["hips", "", 0.17, 16, "", 0, 0], ["chest", "hips", 0.20, 20, "b", 26, 22], ["neck", "chest", 0.11, 4, "b", 34, 26], ["head", "neck", 0.15, 6, "b", 36, 30], ["tail1", "hips", 0.05, 1.6, "b", 40, 20], ["fR_a", "chest", 0.08, 3.4, "b", 62, 20], ["fR_b", "fR_a", 0.06, 2.8, "e", 120, 0], ["fL_a", "chest", 0.08, 3.4, "b", 62, 20], ["fL_b", "fL_a", 0.06, 2.8, "e", 120, 0], ["bR_a", "hips", 0.09, 4, "b", 55, 20], ["bR_b", "bR_a", 0.06, 3, "k", 125, 0], ["bL_a", "hips", 0.09, 4, "b", 55, 20], ["bL_b", "bL_a", 0.06, 3, "k", 125, 0]]
const KIT := {"carrier": HUM, "soldier": HUM, "heavy": HUM, "spitter": BIG, "hound": DOG}
const LEN := {"head": 0.18, "chest": 0.26, "neck": 0.14}
static var live: Array = [] # тела на полу: лишние убираются, когда игрок на них не смотрит
class Part:
	var b: RigidBody3D; var i := 0; var off := Transform3D.IDENTITY; var n := ""; var r := 0.1; var p0 := Vector3.ZERO
var rig: Rig.R; var sk: Skeleton3D; var P: Dictionary = {}; var order: Array = []; var t := 0.0; var still := 0.0; var done := false; var joints: Array = []; var spasm := 0.0; var bleed := true; var green := true; var pool: MeshInstance3D; var gone := {}
static func clear_live() -> void: # после прогрева и при переходе в финал
	for x in live: if is_instance_valid(x): x.queue_free()
	live.clear()
static func can(r: Rig.R) -> bool: return r.skel != null and KIT.has(base_kind(r))
static func base_kind(r: Rig.R) -> String: return "carrier" if r.kind == "misha" else r.kind
static func make(r: Rig.R, vel: Vector3) -> Rag:
	var g := Rag.new(); g.rig = r; g.sk = r.skel; r.add_child(g); g.top_level = true; g.global_transform = Transform3D.IDENTITY; g.build(vel); live.append(g); return g
func rest_len(n: String, i: int) -> float: # длина кости — до ближайшего продолжения вдоль неё
	var L := 0.0
	for c in sk.get_bone_children(i): var o := sk.get_bone_rest(c).origin; if o.y > L and absf(o.x) + absf(o.z) < o.y * 0.8: L = o.y
	return L if L > 0.03 else LEN.get(n, 0.16) * (1.0 if base_kind(rig) != "spitter" else 1.8)
func build(vel: Vector3) -> void:
	if rig.ap: rig.ap.pause()
	rig.bake(); var gs := sk.global_transform; var kit: Array = KIT[base_kind(rig)]; var now := {}
	for i in sk.get_bone_count(): now[i] = sk.get_bone_global_pose(i)
	for q in kit:
		var i := sk.find_bone(q[0]); if i < 0: continue
		var L := rest_len(q[0], i); var p := Part.new(); p.i = i; p.n = q[0]; p.r = q[2]; var b := RigidBody3D.new(); b.mass = q[3]; b.collision_layer = 0; b.collision_mask = 1 | 8; b.linear_damp = 0.12; b.angular_damp = 1.6; b.can_sleep = true; b.continuous_cd = true
		var pm := PhysicsMaterial.new(); pm.friction = 0.85; pm.bounce = 0.02; b.physics_material_override = pm; var cs := CollisionShape3D.new(); var c := CapsuleShape3D.new(); c.radius = q[2]; c.height = maxf(L + q[2] * 0.9, q[2] * 2.0); cs.shape = c; b.add_child(cs); p.off = Transform3D(Basis.IDENTITY, Vector3(0, L * 0.5, 0)); b.freeze = true
		add_child(b); b.global_transform = gs * sk.get_bone_global_rest(i) * p.off; p.b = b; P[q[0]] = p; order.append(p) # сначала поза покоя: от неё считаются пределы суставов
	for q in kit:
		if q[4] == "" or not P.has(q[0]) or not P.has(q[1]): continue
		var a: Part = P[q[1]]; var p: Part = P[q[0]]; var o := gs * sk.get_bone_global_rest(p.i); var j: Joint3D; var yb := o.basis.y.normalized(); var xr := gs.basis.x.normalized()
		if q[4] == "b":
			var c := ConeTwistJoint3D.new(); c.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, deg_to_rad(q[5])); c.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, deg_to_rad(q[6])); j = c; var z := yb.cross(xr).normalized() if absf(yb.dot(xr)) < 0.95 else yb.cross(gs.basis.z).normalized(); add_child(j); j.global_transform = Transform3D(Basis(yb, z.cross(yb).normalized(), z), o.origin)
		else:
			var h := HingeJoint3D.new(); h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true); var k: bool = q[4] == "k"; h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, deg_to_rad(-q[5] if not k else -4.0)); h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, deg_to_rad(4.0 if not k else float(q[5]))); j = h; var z := (xr - yb * xr.dot(yb)).normalized(); add_child(j); j.global_transform = Transform3D(Basis(yb, z.cross(yb).normalized(), z), o.origin)
		j.exclude_nodes_from_collision = true; j.node_a = j.get_path_to(a.b); j.node_b = j.get_path_to(p.b); joints.append(j)
	for p in order:
		p.b.global_transform = gs * now[p.i] * p.off; p.b.reset_physics_interpolation()
	for p in order: p.b.freeze = false; p.b.linear_velocity = vel; p.p0 = p.b.global_position
	set_process(true)
func near(p: Vector3) -> Part:
	var best: Part = null; var bd := 1e9
	for q in order:
		var y: Vector3 = q.b.global_basis.y * 0.12; var d: float = Geometry3D.get_closest_point_to_segment(p, q.b.global_position - y, q.b.global_position + y).distance_to(p) - q.r
		if d < bd: bd = d; best = q
	return best
func push(p: Vector3, imp: Vector3) -> void: # удар в точку: основная сила — ближайшей кости, остальное — корпусу
	var q := near(p); if q == null: return
	q.b.apply_impulse(imp * 0.55, p - q.b.global_position); var c: Part = P.get("chest", order[0]); c.b.apply_impulse(imp * 0.45, (p - c.b.global_position) * 0.4)
func blast(from: Vector3, f: float) -> void:
	limp = true
	for q in order: var v: Vector3 = q.b.global_position - from; v = (v.normalized() + Vector3.UP * 0.55).normalized(); q.b.linear_velocity += v * f * randf_range(0.8, 1.15); q.b.angular_velocity += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * f
var hold := false; var limp := false; var last_c := Vector3.ZERO
func center() -> Vector3:
	if not done and P.has("hips") and is_instance_valid(P.hips.b): last_c = P.hips.b.global_position
	return last_c
func _physics_process(dt: float) -> void:
	if done or G.paused: return
	t += dt; var m := 0.0; var tone := clampf(1.0 - t / 0.55, 0.0, 1.0) if spasm <= 0.0 and t < 0.7 and not limp else 0.0 # первые полсекунды мышцы ещё держат: тело оседает, а не рушится
	for q in order: q.b.angular_damp = 1.6 + 9.0 * tone; q.b.gravity_scale = 1.0 - 0.38 * tone
	var ds := get_world_3d().direct_space_state
	if kt != null and P.has("chest"): P.chest.b.global_transform = kt; P.chest.p0 = kt.origin
	for q in order: # тонкий пол не пропускает кость, даже если её продавило сквозь него
		var c: Vector3 = q.b.global_position; var h := ds.intersect_ray(PhysicsRayQueryParameters3D.create(q.p0, c, 1))
		if h: var n: Vector3 = h.normal; q.b.global_position = h.position + n * (q.r * 0.6); var v: Vector3 = q.b.linear_velocity; q.b.linear_velocity = (v - n * minf(v.dot(n), 0.0)) * 0.6; q.p0 = h.position + n * (q.r * 0.6)
		else: q.p0 = c
	if spasm > 0.0: # разряд: мышцы сводит, тело бьётся
		spasm -= dt
		for q in order: q.b.angular_velocity += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 5.0 * minf(spasm + 0.3, 1.0)
		if randf() < 0.45: var a: Part = order.pick_random(); var b: Part = order.pick_random(); Fx.arc(a.b.global_position, b.b.global_position, Color(0.4, 0.8, 1), 0.012, 0.07, 0.25)
	for q in order: m = maxf(m, q.b.linear_velocity.length()); if q.b.linear_velocity.length() > 22.0: q.b.linear_velocity = q.b.linear_velocity.limit_length(22.0)
	still = still + dt if m < 0.12 else 0.0
	if pool == null and bleed and t > 0.7 and m < 0.9: pool = Fx.pool(center(), green, 1.0 if base_kind(rig) != "spitter" else 1.5)
	if not hold and (still > 0.6 or t > 9.0) or center().y < -60: freeze()
func _process(_dt: float) -> void: if not done: pose()
func pose() -> void:
	var inv := sk.global_transform.affine_inverse()
	for q in order: if not gone.has(q.n): sk.set_bone_global_pose(q.i, inv * q.b.get_global_transform_interpolated() * q.off.affine_inverse())
var kt = null # куда тянут тело за грудь (рука босса); null — отпустили
func carry(q) -> void: # грудь держат, остальное висит по физике
	kt = q; if done or not P.has("chest"): return
	var b: RigidBody3D = P.chest.b; b.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; b.freeze = q != null
func freeze() -> void: # улеглось: поза остаётся в скелете, физика больше не нужна
	center(); pose(); done = true; for j in joints: j.queue_free()
	for q in order: q.b.queue_free()
	joints.clear(); set_physics_process(false); set_process(false)
static func gun_off(r: Rig.R, v: Vector3) -> RigidBody3D: # автомат падает отдельно от хозяина
	var g: MeshInstance3D = r.find_child("gun*", true, false) as MeshInstance3D; var i := r.skel.find_bone("gun"); if g == null or i < 0: return null
	var b := RigidBody3D.new(); b.mass = 3.4; b.collision_layer = 0; b.collision_mask = 1 | 8; b.angular_damp = 0.7; b.continuous_cd = true; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(0.09, 0.19, 0.72); cs.shape = bx; b.add_child(cs); var mi := MeshInstance3D.new(); mi.mesh = g.mesh; mi.layers = 2; for k in g.mesh.get_surface_count(): mi.set_surface_override_material(k, g.get_surface_override_material(k))
	Fx.root.add_child(b); b.add_child(mi); var T := r.skel.global_transform * r.skel.get_bone_global_pose(i); var R0 := r.skel.get_bone_global_rest(i); var W := T * R0.affine_inverse(); var o := R0.origin + Vector3(0, 0.03, -0.12); b.global_transform = Transform3D(W.basis.orthonormalized(), W * o); mi.transform = Transform3D(Basis.IDENTITY, -o)
	b.linear_velocity = v + Vector3(randf_range(-0.8, 0.8), 1.8, randf_range(-0.8, 0.8)); b.angular_velocity = Vector3(randf_range(-3, 3), randf_range(-3, 3), randf_range(-3, 3)); b.reset_physics_interpolation(); g.visible = false; live.append(b); b.get_tree().create_timer(0.55, false).timeout.connect(func(): if is_instance_valid(b): Sfx.at("clang", b.global_position, -8, 0.15))
	return b
# ---------- оторванные части
static func hide_limb(k: Skeleton3D, n: String) -> void: var i := k.find_bone(n); if i >= 0: k.set_bone_pose_scale(i, Vector3.ONE * 0.001)
static func limb(r: Rig.R, n: String, v: Vector3, green := true) -> void: # та же модель, у которой всё, кроме этой части, стянуто в точку сустава
	var k := r.skel; var i := k.find_bone(n); if i < 0: return
	var c := Rig.from_glb(r.kind, r.global_position); if c == null or c.skel == null: return
	if c.ap: c.ap.stop(); c.ap.active = false
	var J := k.get_bone_global_pose(i); var L := 0.0
	for q in k.get_bone_children(i): L = maxf(L, k.get_bone_rest(q).origin.length())
	L = maxf(L, 0.12); var b := RigidBody3D.new(); b.mass = 2.5; b.collision_layer = 0; b.collision_mask = 1 | 8; b.angular_damp = 1.2; b.linear_damp = 0.1; b.continuous_cd = true; var cs := CollisionShape3D.new(); var cp := CapsuleShape3D.new(); cp.radius = 0.045 if L < 0.35 else 0.07; cp.height = L * 1.5; cs.shape = cp; b.add_child(cs); Fx.root.add_child(b)
	var g := k.global_transform * J * Transform3D(Basis.IDENTITY, Vector3(0, L * 0.7, 0)); g.basis = g.basis.orthonormalized(); b.global_transform = g; b.add_child(c); c.global_transform = r.global_transform
	for q in k.get_bone_count(): c.skel.set_bone_pose_position(q, k.get_bone_pose_position(q)); c.skel.set_bone_pose_rotation(q, k.get_bone_pose_rotation(q))
	for q in c.skel.get_bone_count(): if c.skel.get_bone_parent(q) < 0: c.skel.set_bone_global_pose(q, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), J.origin))
	c.skel.set_bone_global_pose(i, J); c.add_wound(k.get_bone_global_rest(i).origin, 0.10 if r.kind != "mite" else 0.03); for m in c.mats: m.set_shader_parameter("blood", r.get_meta("blood", Vector3(0.3, 0.012, 0.008)))
	b.linear_velocity = v; b.angular_velocity = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 9.0; b.reset_physics_interpolation(); b.set_meta("rag_part", 1); live.append(b)
	Fx.parts(g.origin, v.normalized(), {"n": 10, "life": 0.7, "ex": 0.3, "v0": 0.5, "v1": 2.5, "size": 0.08, "tex": Fx.smoke_tex, "gc": [Color(0.5, 0.6, 0.08, 0.9) if green else Color(0.4, 0.02, 0.01, 0.9), Color(0.1, 0.1, 0.0, 0)]})
func cut(n: String, v: Vector3) -> void:
	if gone.has(n) or not P.has(n): return
	limb(rig, n, v, green); var i := sk.find_bone(n); rig.add_wound(sk.get_bone_global_rest(i).origin, 0.13)
	var kill := [n]; for q in KIT[base_kind(rig)]: if q[1] in kill: kill.append(q[0])
	for q in kill:
		gone[q] = true
		if P.has(q): var p: Part = P[q]; order.erase(p); for j in joints.duplicate(): if is_instance_valid(j) and (j.get_node_or_null(j.node_b) == p.b or j.get_node_or_null(j.node_a) == p.b): joints.erase(j); j.queue_free()
	for q in kill: if P.has(q): P[q].b.queue_free(); P.erase(q)
	hide_limb(sk, n)
static func sweep(limit := 9) -> void: # тел не больше limit: сначала уходят те, что не видны игроку
	live = live.filter(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion())
	var cam: Camera3D = G.cam if G.cam else null
	while live.size() > limit:
		var best = null
		for x in live:
			var p: Vector3 = x.center() if x is Rag else x.global_position
			if cam == null or not cam.is_position_in_frustum(p) or cam.global_position.distance_to(p) > 30.0: best = x; break
		if best == null: best = live[0]
		live.erase(best); var o: Node = best
		if best is Rag: o = best.rig.get_parent() if best.rig.get_parent() is Enemy else best.rig
		elif best.has_meta("owner") and is_instance_valid(best.get_meta("owner")): o = best.get_meta("owner")
		if o is Enemy: o.fade()
		else: o.queue_free()
