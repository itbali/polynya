class_name Enemy extends CharacterBody3D
# Общий ИИ врагов. Виды: mite, carrier, hound, spitter, soldier, drone.
const D := {
	"mite": {"hp": 16, "spd": 4.4, "r": 0.22, "h": 0.44, "dmg": 8, "turn": 9.0},
	"carrier": {"hp": 75, "spd": 1.5, "r": 0.34, "h": 1.75, "dmg": 16, "turn": 3.5},
	"hound": {"hp": 55, "spd": 6.4, "r": 0.42, "h": 1.0, "dmg": 18, "turn": 7.0},
	"spitter": {"hp": 95, "spd": 2.8, "r": 0.5, "h": 1.4, "dmg": 13, "turn": 4.0},
	"soldier": {"hp": 75, "spd": 4.2, "r": 0.34, "h": 1.8, "dmg": 4, "turn": 8.0},
	"drone": {"hp": 45, "spd": 5.0, "r": 0.4, "h": 0.5, "dmg": 7, "turn": 6.0},
	"heavy": {"hp": 230, "spd": 1.9, "r": 0.46, "h": 1.95, "dmg": 5, "turn": 2.0}, # тяжёлый: идёт за щитом, слабое место — спина
	"skat": {"hp": 62, "spd": 7.2, "r": 0.62, "h": 0.7, "dmg": 15, "turn": 3.6}} # хищник той стороны: кружит, плюёт огнём, пикирует
var skin := ""; var kind := ""; var d := {}; var hp := 10.0; var dead := false; var alert := false; var rig: Rig.R; var target: Node3D
var st := "chase"; var stt := 0.0; var cd := 1.0; var path := PackedVector3Array(); var pi := 0; var pt := 0.0; var los := false; var los_t := 0.0; var lost := 0.0; var strafe := 1.0; var burst := 0; var vy := 0.0; var tight := 0.0; var stag := 0.0; var idle_snd := 2.0; var home := Vector3.ZERO; var kb := Vector3.ZERO; var col: CollisionShape3D; var head_hit := false; var stuck := 0.0; var goal := Vector3.ZERO; var gren_cd := 9.0; var yaw0 := 0.0
var fly: bool:
	get: return kind == "drone" or kind == "skat"
static func make(k: String) -> Enemy:
	var e := Enemy.new(); e.kind = k; e.d = D[k]; e.hp = e.d.hp * [0.75, 1.0, 1.3][G.diff]; return e
func _ready() -> void:
	add_to_group("enemy"); add_to_group("hurt"); set_meta("surf", "flesh" if kind != "drone" else "metal"); set_meta("h", d.h * 0.55); collision_layer = 4; collision_mask = 1 | 4 | 8 | 16; col = CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = d.r; s.height = maxf(d.h, d.r * 2.0); col.shape = s; col.position.y = s.height / 2 if not fly else 0.0; add_child(col)
	rig = Rig.creature(skin if skin != "" else kind, global_position); add_child(rig); if kind != "drone": add_blob({"mite": 0.9, "carrier": 1.9, "hound": 2.0, "spitter": 1.6, "soldier": 1.3, "heavy": 1.7, "skat": 2.6, "boss": 6.0}.get(kind, 1.3))
	if kind == "heavy": arm_shield()
	target = G.player; home = global_position; cd = randf_range(0.4, 1.4); strafe = 1.0 if randf() < 0.5 else -1.0; pt = randf() * 0.3; goal = global_position; floor_snap_length = 0.3
var blob: MeshInstance3D
func add_blob(s: float) -> void:
	blob = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s; q.orientation = PlaneMesh.FACE_Y; blob.mesh = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = Fx.soft; m.albedo_color = Color(0, 0, 0, 0.85); blob.material_override = Fx.hold(m); blob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; blob.top_level = true; blob.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(blob)
var dkl := false; var dk_t := randf() * 0.2
func _process(dt: float) -> void:
	dk_t -= dt
	if dk_t <= 0 and rig: dk_t = 0.2; var k: bool = G.level.dark_at(global_position + Vector3.UP * 0.6) > 0.5; if k != dkl: dkl = k; G.level.relayer(rig, k)
	if blob == null: return
	var p := get_global_transform_interpolated().origin if not dead else center(); var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.4, p + Vector3.DOWN * 5.0, 1)); blob.visible = not r.is_empty() and rig.visible and not has_meta("fd")
	if r:
		var n: Vector3 = r.normal; blob.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, n)) if n.y > -0.9 else Basis.IDENTITY, r.position + n * 0.025); blob.material_override.albedo_color.a = 0.85 * clampf(1.0 - (p.y - r.position.y) / 4.0, 0.0, 1.0)
# Солдаты и твари воюют и между собой; дроны и плевуны заняты только игроком.
var tt := 0.0; var grudge := 0.0
func man() -> bool: return kind in ["soldier", "heavy"]
func rival(o: Enemy) -> bool: return not o.dead and o.alert and o.man() != man() and not o.kind in ["drone", "spitter", "skat"]
func retarget(dt: float) -> void:
	tt -= dt; grudge -= dt
	if tt > 0 and is_instance_valid(target) and not (target is Enemy and target.dead): return
	tt = randf_range(0.4, 0.8); var best: Node3D = G.player
	if grudge <= 0 and not kind in ["drone", "spitter", "skat"]:
		var bd: float = G.player.global_position.distance_to(global_position)
		for o in get_tree().get_nodes_in_group("enemy"):
			if o != self and rival(o): var q: float = o.global_position.distance_to(global_position) * 1.15; if q < 15.0 and q < bd: bd = q; best = o
	if best != target: target = best; los_t = 0; lost = 0.0; pt = 0
func eye() -> Vector3: return global_position + Vector3.UP * (d.h * 0.85 if not fly else 0.0)
func tgt() -> Vector3: return target.global_position + Vector3.UP * (target.d.h * 0.5 if target is Enemy else 1.1)
func see() -> bool:
	var q := PhysicsRayQueryParameters3D.create(eye(), target.global_position + Vector3.UP * (target.d.h * 0.7 if target is Enemy else 1.4), 1); return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead: return
	var quiet := calm and not alert and src == "melee"
	if calm and not alert: a *= 6.0 if src == "melee" else 2.0 # не ждал: ключом со спины валится сразу
	if kind == "heavy" and src != "acid": a *= 1.7 if dir.dot(-global_basis.z) > 0.25 else 0.75 # спереди броня, сзади ранец
	var mine := not D.has(src) # попал игрок, а не другой обитатель станции
	if mine: grudge = 6.0; tt = 0.0
	if src == "acid" and kind == "spitter": a *= 0.25 # своей кислотой его почти не взять
	lh = {"p": p, "d": dir.normalized() if dir.length() > 0.01 else Vector3.FORWARD, "a": a}
	if kind != "drone" and rig.skel and not src in ["blast", "arc", "acid"]: if not has_meta("bl"): set_meta("bl", 1); rig.set_all("blood", Vector3(0.20, 0.24, 0.02) if not man() else Vector3(0.24, 0.008, 0.006))
	if kind != "drone" and rig.skel and not src in ["blast", "arc", "acid"]: rig.wound(p, lh.d, {"mite": 0.024, "spitter": 0.060}.get(kind, 0.042) * (1.0 if src != "melee" else 1.9))
	hp -= a; alert = true; rig.hit(); kb += Vector3(dir.x, 0, dir.z) * minf(a * 0.05, 5.0) * (1.0 if not kind in ["spitter", "heavy"] else 0.25)
	if src == "blast" and hp <= 0: kb = dir * 9.0; vy = 5.0
	if kind != "heavy" and (a >= 14 or randf() < 0.15): if st != "leap" and stag <= 0 and randf() < (0.65 if kind != "carrier" else 0.35): stag = 0.28; st = "chase"; stt = 0; if kind != "drone": rig.play("pain", 1.0, true)
	if kind != "drone": Sfx.at(kind + "_pain", global_position, -3)
	if hp <= 0: die(src)
	elif mine and G.hud: G.hud.hitmark(false)
	if calm and not quiet: raise_alarm()
var lh := {"p": Vector3.ZERO, "d": Vector3.FORWARD, "a": 10.0}; var rag: Rag; var green := true
func by_player(src: String) -> bool: return not D.has(src)
func die(src: String) -> void:
	dead = true; if not D.has(src): G.stats.kills += 1
	green = not man(); rig.set_all("blood", Vector3(0.20, 0.24, 0.02) if green else Vector3(0.24, 0.008, 0.006)); rig.set_meta("blood", Vector3(0.20, 0.24, 0.02) if green else Vector3(0.24, 0.008, 0.006))
	remove_from_group("hurt"); remove_from_group("enemy"); add_to_group("corpse"); collision_layer = 0; collision_mask = 1; Sfx.at(kind + "_die", global_position, 2); if G.hud and not D.has(src): G.hud.hitmark(true)
	set_meta("dt", 0.0); rig.set_all("rim", Vector3.ZERO)
	var near: bool = by_player(src) and G.player.global_position.distance_to(global_position) < 5.5; var sg: bool = by_player(src) and src in ["bullet", "head"] and G.player.cur == "shotgun"
	if lh.p == Vector3.ZERO: lh.p = global_position + Vector3.UP * d.h * 0.6; lh.d = -(-global_basis.z)
	if torch: torch.queue_free(); torch = null
	if shield and is_instance_valid(shield): shield.drop(lh.d)
	if kind == "drone": crash(src)
	elif kind == "skat": plummet(src)
	elif kind == "mite": squash(src, sg and near)
	else: fall(src, sg, near)
	if G.player.stripped: pass # оружие «Полюса» заперто на перчатку хозяина
	elif kind == "soldier" and G.main.act and not G.player.have.has("rifle") and not G.flags.has("rifle_drop"): G.flags.rifle_drop = true; G.main.drop("rifle", global_position) # первая «Граб» — с убитого солдата
	elif kind == "heavy": G.main.drop("ammo_rifle" if G.player.have.has("rifle") else "ammo_shotgun", global_position); G.main.drop("battery", global_position)
	elif kind == "soldier" and randf() < 0.6: G.main.drop(["ammo_pistol", "ammo_shotgun", "grenade"][randi() % 3] if not G.player.have.has("rifle") or randf() < 0.45 else "ammo_rifle", global_position)
	elif kind != "drone" and randf() < 0.12: G.main.drop("medkit", global_position)
	if kind == "soldier": for o in get_tree().get_nodes_in_group("enemy"): if o != self and o.kind == "soldier" and not o.dead and o.alert: Sfx.bark("down", o.global_position); break
	G.main.enemy_died(self); Rag.sweep.call_deferred()
func fall(src: String, sg: bool, near: bool) -> void: # тело падает по физике: куда толкнуло и чем
	var c: Vector3 = global_position + Vector3.UP * d.h * 0.55; var dir: Vector3 = lh.d; var blastk := src == "blast"
	if rig.skel == null or not Rag.can(rig): rig.dead_t = 0.0; rig.play("death", 1.0, true); Fx.blood(c, Vector3.UP, green, 1.6); return
	rag = Rag.make(rig, Vector3(velocity.x, minf(velocity.y, 0.0), velocity.z) * 0.8); rag.green = green; col.set_deferred("disabled", true); for m in rig.find_children("*", "MeshInstance3D", true, false): m.extra_cull_margin = 14.0
	if man(): drop_gun(dir)
	match src:
		"arc":
			rag.spasm = 1.3; rag.bleed = false; Sfx.at("arc", c, 0); rig.create_tween().tween_method(func(v: float): rig.set_all("char_k", v), 0.0, 1.0, 2.2); smoke(4.0)
		"acid": # тело оплывает и дымит
			rag.bleed = false; rag.push(lh.p, (dir + Vector3.UP * 0.2).normalized() * 80.0); Sfx.at("acid_hit", c, 2, 0.15); rig.create_tween().tween_method(func(v: float): rig.set_all("char_k", v), 0.0, 0.85, 2.6)
			for i in 14: get_tree().create_timer(i * 0.22, false).timeout.connect(func(): if is_instance_valid(rag) and not is_queued_for_deletion(): Fx.parts(rag.center() + Vector3(randf_range(-0.25, 0.25), 0.08, randf_range(-0.25, 0.25)), Vector3.UP, {"n": 2, "life": 1.4, "v0": 0.2, "v1": 0.8, "g": 0.6, "damp": 0.6, "spread": 25.0, "size": 0.32, "smoke": true, "sc": [0.5, 2.0], "gc": [Color(0.42, 0.60, 0.12, 0.42), Color(0.35, 0.45, 0.12, 0)]}))
			get_tree().create_timer(3.4, false).timeout.connect(fade)
		"blast":
			rag.blast(c - dir * 1.4, clampf(lh.a * 0.075, 3.5, 9.0)); rig.set_all("char_k", 0.32)
			if green: Fx.gore(c, dir, true, 7, 6.0); for n in limbs(2): rag.cut(n, dir * randf_range(3, 7) + Vector3(randf_range(-2, 2), randf_range(3, 6), randf_range(-2, 2)))
		_:
			var f := 105.0 if src != "melee" else 190.0
			if sg: f = lerpf(430.0, 170.0, clampf(G.player.global_position.distance_to(c) / 14.0, 0, 1))
			if kind == "spitter": f *= 1.5
			rag.push(lh.p, (dir + Vector3.UP * (0.12 if src != "melee" else 0.3)).normalized() * f); Fx.splat(lh.p, dir, green, 1.0 if not sg else 1.5)
			if src == "head": Fx.gore(lh.p, dir, green, 3 if man() else 6, 3.0); rag.push(lh.p, dir * 60.0)
			if sg and near and green: Fx.gore(lh.p, dir, true, 6, 5.0); for n in limbs(1): rag.cut(n, dir * randf_range(3, 6) + Vector3(randf_range(-2, 2), randf_range(1.5, 4), randf_range(-2, 2)))
	Fx.blood(lh.p, -dir, green, 1.6)
	if kind == "spitter": pop_belly()
	if kind == "hound": crack()
	if kind == "carrier" and not src in ["blast", "head", "arc"] and randf() < 0.55: get_tree().create_timer(1.1, false).timeout.connect(hatch)
func limbs(n: int) -> Array:
	var L: Array = {"carrier": ["uarm_R", "uarm_L", "farm_R", "shin_L"], "hound": ["fR_a", "fL_a", "bR_b", "bL_a"], "spitter": ["uarm_R", "uarm_L", "farm_L"]}.get(kind, []).duplicate(); L.shuffle(); return L.slice(0, randi_range(1, n) if n > 1 else 1)
func smoke(t: float) -> void:
	for i in int(t * 5.0): get_tree().create_timer(i * 0.2, false).timeout.connect(func():
		if is_instance_valid(rag) and not is_queued_for_deletion(): Fx.parts(rag.center() + Vector3(randf_range(-0.2, 0.2), 0.05, randf_range(-0.2, 0.2)), Vector3.UP, {"n": 2, "life": 1.6, "v0": 0.2, "v1": 0.7, "g": 0.5, "damp": 0.6, "spread": 25.0, "size": 0.3, "smoke": true, "sc": [0.5, 2.0], "gc": [Color(0.09, 0.085, 0.08, 0.45), Color(0.14, 0.14, 0.14, 0)]}))
func pop_belly() -> void: # брюхо плевуна лопается: кислота достаёт тех, кто рядом
	var i := rig.skel.find_bone("belly"); var p := rig.skel.global_transform * rig.skel.get_bone_global_pose(i).origin; var tw := rig.create_tween(); tw.tween_method(func(v: float): rig.skel.set_bone_pose_scale(i, Vector3.ONE * v), 1.0, 1.28, 0.12); tw.tween_method(func(v: float): rig.skel.set_bone_pose_scale(i, Vector3(0.75 + v * 0.25, v, 0.55 + v * 0.45)), 1.0, 0.34, 0.22); rig.create_tween().tween_method(func(v: float): rig.set_all("emit_e", v), 3.0, 0.15, 1.2)
	get_tree().create_timer(0.12, false).timeout.connect(func():
		Sfx.at("acid_hit", p, 5, 0.1); Sfx.at("flesh_hit", p, 4); Fx.flash(p, Color(0.5, 1, 0.2), 4, 6, 0.3); Fx.parts(p, -global_basis.z + Vector3.UP * 0.5, {"n": 46, "life": 0.9, "v0": 1.5, "v1": 7.5, "spread": 70.0, "size": 0.15, "r": 0.25, "gc": [Color(0.55, 1.5, 0.15, 1), Color(0.25, 0.7, 0.05, 0)]}); Fx.parts(p, Vector3.UP, {"n": 12, "life": 1.5, "v0": 0.3, "v1": 1.8, "spread": 90.0, "g": 0.3, "damp": 1.4, "size": 1.0, "smoke": true, "sc": [0.5, 1.9], "gc": [Color(0.45, 0.62, 0.12, 0.45), Color(0.4, 0.5, 0.1, 0)]})
		Fx.gore(p, -global_basis.z, true, 5, 3.0); var q := Fx.pool(p, true, 1.9); if q: q.mesh.material.albedo_color = Color(0.10, 0.27, 0.018)
		for o in get_tree().get_nodes_in_group("enemy"): if not o.dead and o.global_position.distance_to(global_position) < 2.6: o.hurt(18.0, o.global_position + Vector3.UP * 0.6, (o.global_position - global_position).normalized(), "acid"))
func crack() -> void: # кристаллы гончей отдают остаток заряда и гаснут
	var tw := rig.create_tween(); tw.tween_method(func(v: float): rig.set_all("emit_e", 7.0 if fmod(v * 13.0, 1.0) > 0.45 else 0.6), 0.0, 1.0, 0.7); tw.tween_method(func(v: float): rig.set_all("emit_e", v), 3.0, 0.12, 0.8)
	for i in 5: get_tree().create_timer(i * 0.13, false).timeout.connect(func():
		if is_instance_valid(rag): var c := rag.center() + Vector3.UP * 0.15; Fx.arc(c, c + Vector3(randf_range(-1, 1), randf_range(-0.2, 0.9), randf_range(-1, 1)) * 1.3, Color(0.35, 0.9, 1), 0.016, 0.08, 0.3); Fx.flash(c, Color(0.35, 0.85, 1), 2.4, 5, 0.08); if i % 2 == 0: Sfx.at("spark", c, -2, 0.2))
	for i in 9: Fx.shard(global_position + Vector3(randf_range(-0.3, 0.3), 0.95, randf_range(-0.3, 0.3)), Vector3(randf_range(-2.5, 2.5), randf_range(1.5, 4.5), randf_range(-2.5, 2.5)) + lh.d * 1.5, randf_range(0.06, 0.15))
func drop_gun(dir: Vector3) -> void: var b := Rag.gun_off(rig, velocity * 0.6 + dir * 1.6); if b: set_meta("gun", b) # автомат отлетает отдельно
var body: RigidBody3D
func solo(sh: Shape3D, off: Vector3, m: float) -> RigidBody3D: # всё существо одним телом (клещ, дрон)
	body = RigidBody3D.new(); body.mass = m; body.collision_layer = 0; body.collision_mask = 1 | 8; body.angular_damp = 0.8; var cs := CollisionShape3D.new(); cs.shape = sh; body.add_child(cs); col.set_deferred("disabled", true); Fx.root.add_child(body); tree_exiting.connect(body.queue_free); body.global_transform = rig.global_transform * Transform3D(Basis.IDENTITY, off); rig.reparent(body); body.reset_physics_interpolation(); Rag.live.append(body); body.set_meta("owner", self); return body
func squash(src: String, close: bool) -> void:
	var c := global_position + Vector3.UP * 0.18; var dir: Vector3 = lh.d; Fx.blood(c, -dir, true, 1.6); Fx.splat(c + Vector3.UP * 0.1, dir, true, 0.7)
	if (src == "blast" or close or lh.a > 60.0) and rig.skel: # разнесло на куски
		Fx.gore(c, dir, true, 9, 5.0); Sfx.at("flesh_hit", c, 3); var L := ["legR0_a", "legL0_a", "legR1_a", "legL2_a", "legR2_a", "legL1_a"]; L.shuffle()
		for i in 3: Rag.limb(rig, L[i], dir * randf_range(1.5, 4.5) + Vector3(randf_range(-2, 2), randf_range(2, 4.5), randf_range(-2, 2)))
		Fx.pool(c, true, 0.7); rig.visible = false; blob.visible = false; get_tree().create_timer(0.1).timeout.connect(queue_free); return
	var bx := BoxShape3D.new(); bx.size = Vector3(0.34, 0.2, 0.42); solo(bx, Vector3(0, 0.17, 0), 6.0); body.angular_damp = 1.4; body.linear_velocity = Vector3(velocity.x, maxf(velocity.y, 0.0) * 0.3, velocity.z) * 0.6 + dir * clampf(lh.a * 0.16, 1.5, 5.0) + Vector3.UP * randf_range(2.2, 3.4); body.angular_velocity = Vector3.UP.cross(dir).normalized() * randf_range(7, 13) + Vector3(0, randf_range(-3, 3), 0)
	if src == "arc": rig.create_tween().tween_method(func(v: float): rig.set_all("char_k", v), 0.0, 1.0, 1.2)
	if rig.ap and rig.skel: rig.ap.pause(); curl()
	else: rig.dead_t = 0.0
	get_tree().create_timer(1.6, false).timeout.connect(func(): if is_instance_valid(body): Fx.pool(body.global_position, true, 0.45))
func curl() -> void: # лапы поджимаются
	var A: Animation = rig.ap.get_animation("death"); var k := rig.skel; var tr := []
	for i in A.get_track_count():
		if A.track_get_type(i) != Animation.TYPE_ROTATION_3D: continue
		var n := String(A.track_get_path(i).get_concatenated_subnames()); if not n.begins_with("leg") and n != "fang": continue
		var j := k.find_bone(n); if j >= 0: tr.append([j, k.get_bone_pose_rotation(j), A.rotation_track_interpolate(i, A.length)])
	var tw := rig.create_tween(); tw.tween_method(func(v: float):
		for q in tr: k.set_bone_pose_rotation(q[0], q[1].slerp(q[2], clampf(v + 0.05 * sin(v * 40.0 + q[0]) * (1.0 - v), 0, 1)))
	, 0.0, 1.0, 1.1).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
func crash(src: String) -> void: # дрон теряет винт, кружит, падает и взрывается
	var c := global_position; if src == "blast" or lh.a > 60.0: wreck(c); return
	Fx.flash(c, Color(1, 0.6, 0.3), 4, 6, 0.15); Fx.parts(c, lh.d, {"n": 26, "life": 0.6, "v0": 2.0, "v1": 8.0, "spread": 70.0, "size": 0.05, "stretch": 3.5}); var sp := SphereShape3D.new(); sp.radius = 0.24; solo(sp, Vector3.ZERO, 14.0)
	body.gravity_scale = 0.32; body.linear_velocity = velocity * 0.7 + lh.d * 2.0 + Vector3.UP * 1.2; body.angular_velocity = Vector3(randf_range(-2, 2), [-1.0, 1.0].pick_random() * randf_range(9, 13), randf_range(-3, 3)); body.angular_damp = 0.0; var side: String = ["L", "R"].pick_random()
	if rig.skel: Rag.hide_limb(rig.skel, "rot_" + side); Fx.arc(c, c + Vector3(randf_range(-1, 1), 0.6, randf_range(-1, 1)), Color(1, 0.7, 0.4), 0.012, 0.1, 0.2)
	set_meta("boom", randf_range(1.5, 2.3)); Sfx.at("drone_pain", c, 4)
func plummet(src: String) -> void: # скат валится с высоты, складывая крылья
	var c := global_position; var dir: Vector3 = lh.d; Fx.blood(lh.p, -dir, true, 1.6); Fx.splat(lh.p, dir, true, 1.2); Fx.flash(c, Color(1, 0.6, 0.25), 4, 7, 0.2); var bx := BoxShape3D.new(); bx.size = Vector3(1.5, 0.34, 1.7); solo(bx, Vector3.ZERO, 40.0); body.angular_damp = 0.7; body.linear_velocity = velocity * 0.6 + dir * clampf(lh.a * 0.08, 1.0, 5.0) + Vector3.UP * 0.8; body.angular_velocity = Vector3(randf_range(-2.4, 2.4), randf_range(-1.5, 1.5), randf_range(-2.4, 2.4))
	if src == "arc": rig.create_tween().tween_method(func(v: float): rig.set_all("char_k", v), 0.0, 1.0, 1.2)
	if src == "blast": Fx.gore(c, dir, true, 9, 5.0)
	rig.create_tween().tween_method(func(v: float): rig.set_all("emit_e", v), 3.0, 0.08, 1.6); if rig.ap: rig.ap.play("death", 0.15)
	body.contact_monitor = true; body.max_contacts_reported = 1; body.body_entered.connect(func(_b): if not has_meta("hitg"): set_meta("hitg", 1); Sfx.at("thump", body.global_position, 3); Fx.parts(body.global_position, Vector3.UP, {"n": 14, "life": 1.2, "v0": 0.8, "v1": 3.0, "spread": 80.0, "size": 0.9, "smoke": true, "sc": [0.5, 1.8], "gc": [Color(0.42, 0.36, 0.46, 0.4), Color(0.42, 0.36, 0.46, 0)]}); Fx.pool(body.global_position, true, 1.1))
func wreck(p: Vector3) -> void:
	Fx.explode(p, 25, 2.6); var m: Material = Rig.m(Color(0.10, 0.105, 0.11), 0.45, 0.7, p)
	for i in 11: var a := Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)); Fx.chunk(p + a * 0.15, a * randf_range(3, 7) + Vector3.UP * 2.0, Vector3(randf_range(0.04, 0.16), randf_range(0.01, 0.03), randf_range(0.05, 0.2)), m)
	if rig.skel: for n in ["duct_R", "duct_L"]: Rag.limb(rig, n, Vector3(randf_range(-4, 4), randf_range(3, 6), randf_range(-4, 4)), false)
	queue_free()
func fade() -> void: # тело убирают, чтобы не копились
	if has_meta("fd"): return
	set_meta("fd", 1); if has_meta("gun") and is_instance_valid(get_meta("gun")): get_meta("gun").queue_free()
	var tw := create_tween(); tw.tween_method(func(v: float): rig.set_all("dissolve", v); if has_meta("hat"): get_meta("hat").set_all("dissolve", v), 0.01, 1.0, 1.3); tw.tween_callback(queue_free)
func center() -> Vector3: return rag.center() if is_instance_valid(rag) and not rag.done else (body.global_position if is_instance_valid(body) else rest_c)
var rest_c := Vector3.ZERO; var vt := 0.0
func dead_tick(dt: float) -> void:
	var tt: float = get_meta("dt") + dt; set_meta("dt", tt)
	if is_instance_valid(rag):
		if not rag.done: rest_c = rag.center()
	elif is_instance_valid(body):
		rest_c = body.global_position
		if kind == "drone":
			body.angular_velocity.y *= 1.0 + dt * 0.4; if int(tt * 16) != int((tt - dt) * 16): Fx.parts(rest_c, Vector3.UP, {"n": 1, "life": 1.3, "v0": 0.1, "v1": 0.5, "g": 0.7, "size": 0.42, "smoke": true, "sc": [0.5, 2.2], "gc": [Color(0.07, 0.07, 0.07, 0.7), Color(0.15, 0.15, 0.15, 0)]})
			if randf() < dt * 14.0: Fx.parts(rest_c, Vector3(randf_range(-1, 1), 0.4, randf_range(-1, 1)), {"n": 7, "life": 0.4, "v0": 1.5, "v1": 5.0, "size": 0.045, "stretch": 3.0}); Fx.flash(rest_c, Color(1, 0.65, 0.3), 2.0, 4, 0.06)
			if tt > get_meta("boom", 2.0): wreck(rest_c)
	else: vy -= 20 * G.grav * dt; velocity = Vector3(kb.x, vy, kb.z); kb = kb.lerp(Vector3.ZERO, dt * 5); move_and_slide(); rest_c = global_position; if is_on_floor(): vy = 0
	vt -= dt; if vt < 0.0 and not has_meta("fd"): # тела в закрытых залах не рисуются
		vt = 0.4; var z: String = G.level.zone_of(rest_c); rig.visible = G.level.zones[z].root.visible or G.player.global_position.distance_to(rest_c) < 9.0
func hatch() -> void: # клещ покидает убитого носителя
	if not is_inside_tree(): return
	if has_meta("hat"): get_meta("hat").visible = false
	var h := rig.skel.find_bone("head") if rig.skel else -1; var p := rig.skel.global_transform * rig.skel.get_bone_global_pose(h).origin if h >= 0 else global_position + Vector3.UP
	Fx.gore(p, Vector3.UP, true, 3, 2.0); var m = G.level.spawn_at("mite", p + Vector3.UP * 0.25); m.leap_now()
func leap_now() -> void:
	if kind != "mite" or target == null: return
	st = "leap"; stt = 0; var v := tgt() - global_position; var h := Vector3(v.x, 0, v.z); var gk := sqrt(G.grav); velocity = h.normalized() * clampf(h.length() * 1.7, 4.0, 8.5) * gk; vy = (5.2 + clampf(v.y, -4.0, 2.4)) * gk; rig.play("leap", 1.0, true); Sfx.at("mite_leap", global_position)
func face(p: Vector3, dt: float, k := 1.0) -> void:
	var v := p - global_position
	if Vector2(v.x, v.z).length() > 0.05: rotation.y = lerp_angle(rotation.y, atan2(-v.x, -v.z), clampf(dt * d.turn * k, 0, 1))
func nav_dir(to: Vector3, dt: float) -> Vector3:
	pt -= dt; tight -= dt; var cut := 0.45 if tight <= 0.0 else 0.10 # упёрся в косяк — дальше точно по линии пути, без срезания углов
	if pt <= 0:
		pt = randf_range(0.25, 0.45); path = NavigationServer3D.map_get_path(G.level.nav_map, global_position, to, true); pi = 1 if tight <= 0.0 else 0
	while pi < path.size() and Vector2(path[pi].x - global_position.x, path[pi].z - global_position.z).length() < cut: pi += 1
	for j in range(pi, mini(pi + 5, path.size() - 1) if tight <= 0.0 else pi): # уже стоит на одном из следующих отрезков — не возвращаться к его началу
		var c := Geometry3D.get_closest_point_to_segment(global_position, path[j], path[j + 1]); if absf(c.y - global_position.y) < 0.7 and Vector2(c.x - global_position.x, c.z - global_position.z).length() < 0.32: pi = j + 1
	var g := path[pi] if pi < path.size() else to
	var v := g - global_position; v.y = 0; return v.normalized() if v.length() > 0.1 else Vector3.ZERO
var anc := Vector3.INF; var anc_t := 0.0
func reroute() -> void: # застрял и никому не виден: выходит из другого логова поблизости
	if calm or target == null or kind in ["heavy", "drone", "skat"] or G.level.seen(global_position, d.h): return
	var P: Vector3 = target.global_position; var L: Array = G.level.dens.values().filter(func(q): return q.zone == G.level.cur and q.via != "sky" and not q.has("node") and q.p.distance_to(P) > 6.0 and q.p.distance_to(P) < 40.0 and q.p.distance_to(global_position) > 3.0 and not G.level.seen(q.p, d.h))
	if L.size(): L.sort_custom(func(a, b): return a.p.distance_to(P) < b.p.distance_to(P)); global_position = L[randi() % mini(3, L.size())].p + Vector3.UP * 0.05; pt = 0.0; vy = 0.0; velocity = Vector3.ZERO; if G.main.auto: print("REROUTE ", kind, " ", global_position)
func dmg_to() -> float: return d.dmg * (G.dmg_mul() if target == G.player else 1.3)
func attack_melee(rng: float) -> void:
	if target and global_position.distance_to(target.global_position) < rng and see(): target.hurt(dmg_to(), eye(), (target.global_position - global_position).normalized(), kind); Sfx.at("flesh_hit", target.global_position)
func _physics_process(dt: float) -> void:
	if dead: dead_tick(dt); return
	if G.in_cut or not alert:
		if calm and not G.in_cut: patrol(dt)
		return
	if calm and lost > 9.0 and target == G.player: stand_down()
	if torch: torch_tick(dt)
	retarget(dt)
	stt += dt; cd -= dt; gren_cd -= dt; stag -= dt; los_t -= dt; idle_snd -= dt; kb = kb.lerp(Vector3.ZERO, dt * 7)
	if los_t <= 0: los_t = randf_range(0.12, 0.22); los = see()
	lost = 0.0 if los else lost + dt
	if los or anc.distance_to(global_position) > 1.2: anc = global_position; anc_t = 0.0
	else: anc_t += dt
	if anc_t > 14.0: anc_t = 0.0; reroute()
	if idle_snd < 0: idle_snd = randf_range(3, 8); Sfx.at(kind + "_idle", global_position, -5)
	var to := target.global_position - global_position; var dist := to.length(); var mv := Vector3.ZERO; var sp: float = d.spd
	if stag > 0: sp = 0
	if G.player.dead: sp *= 0.3
	match kind:
		"mite": mv = ai_mite(dt, dist, to)
		"carrier": mv = ai_carrier(dt, dist)
		"hound": mv = ai_hound(dt, dist)
		"spitter": mv = ai_spitter(dt, dist)
		"soldier": mv = ai_soldier(dt, dist)
		"heavy": mv = ai_heavy(dt, dist)
		"drone": ai_drone(dt, dist); return
		"skat": ai_skat(dt, dist); return
	if st == "leap": 
		vy -= 16 * G.grav * dt; velocity.y = vy; move_and_slide(); rig.spd = 0
		if stt > 0.1 and dist < 1.25: target.hurt(dmg_to(), eye(), velocity.normalized(), kind); Sfx.at("flesh_hit", global_position); st = "chase"; stt = 0; cd = 1.5; velocity = -velocity * 0.4; vy = 2
		elif stt > 0.2 and is_on_floor(): st = "chase"; cd = randf_range(1.0, 2.0); vy = 0
		return
	if not is_on_floor(): vy -= 20 * G.grav * dt
	else: vy = -0.5
	for o in get_tree().get_nodes_in_group("enemy"):
		if o != self and not o.dead: var v: Vector3 = global_position - o.global_position; v.y = 0; var l := v.length(); if l < 1.1 and l > 0.01: mv += v / l * (1.1 - l) * 0.9
	if target == G.player and dist < 0.8: var o := Vector3(-to.x, 0, -to.z); mv += (o.normalized() if o.length() > 0.04 else global_basis.z) * 0.9 # не стоять внутри игрока
	var hv := mv * sp; velocity.x = lerpf(velocity.x, hv.x, dt * 9) ; velocity.z = lerpf(velocity.z, hv.z, dt * 9); velocity += kb * dt * 12.0; velocity.y = vy
	if is_on_floor() and Vector2(velocity.x, velocity.z).length() > 0.2:
		var nx := global_position + Vector3(velocity.x, 0, velocity.z).normalized() * 0.7
		if get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(nx + Vector3.UP * 0.4, nx + Vector3.DOWN * 2.6, 1)).is_empty(): velocity.x = 0; velocity.z = 0; kb = Vector3.ZERO
	var p0 := global_position; move_and_slide()
	rig.spd = Vector2(velocity.x, velocity.z).length()
	rig.stroll(velocity, dt, wrapf(rotation.y - yaw0, -PI, PI) / dt, get_floor_normal() if is_on_floor() else Vector3.UP, stag <= 0 and st == "chase" or st == "strafe"); yaw0 = rotation.y
	if mv.length() > 0.5 and global_position.distance_to(p0) < 0.004:
		stuck += dt
		if stuck > 0.25 and tight <= 0.0: tight = 1.6; pt = 0.0
		if stuck > 1.2:
			stuck = 0
			strafe = -strafe
			pt = 0
			vy = 4.0
	else: stuck = 0
func ai_mite(dt: float, dist: float, to: Vector3) -> Vector3:
	if dist < 5.0 and dist > 1.0 and cd <= 0 and los and is_on_floor(): leap_now(); return Vector3.ZERO
	if dist < 1.0 and cd <= 0: attack_melee(1.4); rig.play("attack", 1.0, true); cd = 1.1
	face(target.global_position, dt); var v := nav_dir(target.global_position, dt); var side := v.cross(Vector3.UP) * sin(Time.get_ticks_msec() * 0.006 + get_instance_id() % 10) * 0.8; return (v + side).normalized() * (1.0 if dist > 1.2 else 0.0)
func ai_carrier(dt: float, dist: float) -> Vector3:
	if st == "swing":
		face(target.global_position, dt); if stt > 0.5 and not has_meta("sw"): set_meta("sw", 1); attack_melee(2.1)
		if stt > 1.1: st = "chase"; stt = 0; remove_meta("sw"); cd = 0.5
		return -global_basis.z * (1.2 if stt < 0.5 else 0.0)
	if dist < 1.8 and cd <= 0 and los: st = "swing"; stt = 0; rig.play("attack", 1.0, true); Sfx.at("carrier_attack", global_position); return Vector3.ZERO
	face(global_position + nav_dir(target.global_position, dt) if dist > 2.0 else target.global_position, dt); return nav_dir(target.global_position, dt) * (1.7 if dist < 6 and los else 1.0) if dist > 1.3 else Vector3.ZERO
func ai_hound(dt: float, dist: float) -> Vector3:
	if st == "charge":
		face(target.global_position, dt); rig.set_all("rim", Vector3(0.2, 1.2, 1.6) * stt * 1.4)
		if stt > 0.95:
			st = "chase"; stt = 0; cd = randf_range(2.2, 3.4); rig.set_all("rim", Vector3.ZERO); Fx.ring(global_position + Vector3.UP * 0.5, 5.2, Color(0.35, 0.85, 1.0, 0.9), 0.4, 0.6); Fx.flash(global_position + Vector3.UP, Color(0.4, 0.8, 1), 5, 8, 0.25); Sfx.at("hound_blast", global_position, 4); G.shake(0.5, global_position)
			if dist < 5.2 and see(): target.hurt(dmg_to() * (1.15 - dist / 7.0), eye(), (target.global_position - global_position).normalized(), kind)
		return Vector3.ZERO
	if dist < 3.6 and cd <= 0 and los: st = "charge"; stt = 0; rig.play("attack", 1.0, true); Sfx.at("hound_charge", global_position, 2); return Vector3.ZERO
	if cd > 0.3 and dist < 6.5 and los:
		face(target.global_position, dt); var a := (global_position - target.global_position); a.y = 0; a = a.normalized().rotated(Vector3.UP, strafe * 0.7) * 5.0; return nav_dir(target.global_position + a, dt) * 0.8
	var v := nav_dir(target.global_position, dt); face(global_position + v if not los else target.global_position, dt); return v
func ai_spitter(dt: float, dist: float) -> Vector3:
	face(target.global_position, dt)
	if st == "spit":
		if stt > 0.42 and burst > 0:
			burst -= 1; stt = 0.42 - 0.22; var o := eye() - global_basis.z * 0.7; var v: Vector3 = tgt() + target.velocity * dist * 0.03 - o; G.main.acid(o, v.normalized() * 15.0 + Vector3.UP * (dist * 0.32 * G.grav) + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.5), randf_range(-1, 1)) * 0.7, d.dmg * G.dmg_mul()); Sfx.at("spit", global_position, 2)
		if burst == 0 and stt > 0.6: st = "chase"; cd = randf_range(1.6, 2.8); stt = 0
		return Vector3.ZERO
	if dist < 1.9 and cd < 1.0: st = "chase"; cd = 1.6; rig.play("attack", 1.0, true); attack_melee(2.2)
	if los and cd <= 0 and dist < 24: st = "spit"; stt = 0; burst = 3; rig.play("spit", 1.0, true); return Vector3.ZERO
	if los and dist < 13: return global_basis.x * strafe * 0.7 + (global_basis.z * 0.6 if dist < 5 else Vector3.ZERO)
	return nav_dir(target.global_position, dt)
func fire_q(o: Vector3, dir: Vector3) -> PhysicsRayQueryParameters3D: # по своим пули не попадают
	var q := PhysicsRayQueryParameters3D.create(o, o + dir * 60, 1 | 2 | 4); var ex := [get_rid()]
	for x in get_tree().get_nodes_in_group("enemy"): if x.man(): ex.append(x.get_rid())
	q.exclude = ex; return q
func shooters() -> int: # сколько солдат сейчас ведёт огонь: остальные в это время меняют позицию
	var n := 0
	for o in get_tree().get_nodes_in_group("enemy"): if o != self and o.kind == "soldier" and not o.dead and o.burst > 0 and o.target == G.player: n += 1
	return n
func ai_soldier(dt: float, dist: float) -> Vector3:
	if los and not has_meta("seen"): set_meta("seen", 1); Sfx.bark("contact", global_position)
	if lost > 5.0 and has_meta("seen"): remove_meta("seen"); Sfx.bark("lost", global_position)
	face(target.global_position if los or lost < 1.5 else global_position + nav_dir(target.global_position, dt), dt)
	if gren_cd < 0 and dist > 7 and dist < 20 and lost < 4: gren_cd = randf_range(12, 20); rig.play("throw", 1.0, true); Sfx.at("soldier_grenade", global_position, 3); Sfx.bark("gren", global_position); var o := eye() + Vector3.UP * 0.2; var v := target.global_position - o; var h := Vector3(v.x, 0, v.z); var t := 1.15; get_tree().create_timer(0.45).timeout.connect(func(): if is_instance_valid(self) and not dead: G.main.throw_grenade(o - global_basis.z * 0.5, h / t + Vector3.UP * (v.y / t + 10.0 * t * 0.92), 2.2, false)); return Vector3.ZERO
	if los and dist < 32:
		if burst > 0 and stt > 0.09:
			stt = 0; burst -= 1; var o := eye() - global_basis.z * 0.65 - Vector3.UP * 0.22; var sprd := 0.031 + 0.034 * clampf(target.velocity.length() / 6.0, 0, 1) + (0.03 if has_meta("fresh") else 0.0); if G.main.act is Surface: sprd *= 1.3 + G.main.act.storm # метель мешает и им
			var dir := (tgt() + Vector3.UP * 0.2 - o).normalized() + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * sprd
			Fx.flash(o, Color(1, 0.75, 0.4), 2.2, 6, 0.05); Fx.parts(o, dir, {"n": 1, "life": 0.05, "v0": 0.1, "v1": 0.2, "size": 0.45, "g": 0.0}); Sfx.at("rifle", global_position, 2, 0.05, 60); rig.play("shoot", 1.0)
			var r := get_world_3d().direct_space_state.intersect_ray(fire_q(o, dir)); var e: Vector3 = r.position if r else o + dir * 60; Fx.tracer(o, e, Color(1, 0.7, 0.35, 0.8), 0.012, 0.06)
			if r:
				if r.collider == G.player: G.player.hurt(d.dmg * G.dmg_mul(), o, dir, kind)
				elif r.collider is Enemy: r.collider.hurt(d.dmg * 0.9, r.position, dir, kind); Fx.blood(r.position, r.normal, true, 0.7)
				elif r.collider.has_method("hurt"): r.collider.hurt(d.dmg, r.position, dir, kind)
				else: Fx.impact(r.position, r.normal, r.collider.get_meta("surf", "concrete"))
			if burst == 0: cd = randf_range(0.8, 1.7); strafe = 1.0 if randf() < 0.5 else -1.0; goal = Vector3.ZERO; remove_meta("fresh") if has_meta("fresh") else null
			return global_basis.x * strafe * 0.25
		if cd <= 0 and burst <= 0:
			if target != G.player or shooters() < [1, 2, 3][G.diff]: burst = randi_range(4, 7); stt = -0.35 * minf(absf(rig.ry), 1.0) # сначала развернуться к цели
			else:
				cd = randf_range(0.25, 0.6)
				if randf() < 0.25: Sfx.bark("flank", global_position)
	if burst > 0 and los: return global_basis.x * strafe * 0.25
	if not los: burst = 0; return nav_dir(target.global_position, dt)
	st = "strafe"
	if goal == Vector3.ZERO or global_position.distance_to(goal) < 0.8 or stt > 3.0:
		stt = 0; var a := global_position - target.global_position; a.y = 0; var rr := clampf(dist, 7, 14); goal = NavigationServer3D.map_get_closest_point(G.level.nav_map, target.global_position + a.normalized().rotated(Vector3.UP, strafe * randf_range(0.3, 0.8)) * rr)
	return nav_dir(goal, dt)
func ai_drone(dt: float, dist: float) -> void:
	face(target.global_position, dt); var a := global_position - target.global_position; a.y = 0; var want := target.global_position + a.normalized().rotated(Vector3.UP, strafe * 0.5) * 6.5 + Vector3.UP * (2.9 + sin(Time.get_ticks_msec() * 0.0013 + get_instance_id() % 7) * 0.7)
	var v := (want - global_position); velocity = velocity.lerp(v.limit_length(1.0) * d.spd * (0.35 if st == "aim" else 1.0) + kb, dt * 2.6); if move_and_slide(): strafe = -strafe if randf() < 0.1 else strafe; velocity.y += dt * 6.0
	rig.rotation.z = lerpf(rig.rotation.z, -velocity.dot(global_basis.x) * 0.06, dt * 4); rig.rotation.x = lerpf(rig.rotation.x, velocity.dot(global_basis.z) * 0.05, dt * 4)
	rig.play("idle")
	if st == "aim":
		if stt > 0.7 and burst > 0: burst -= 1; stt = 0.55; rig.play("attack", 1.0, true); var o := global_position - global_basis.z * 0.45 - Vector3.UP * 0.1; G.main.bolt(o, (tgt() - o).normalized() * 19.0 + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.7, d.dmg * G.dmg_mul()); Sfx.at("drone_shot", global_position, 0)
		if burst == 0: st = "chase"; cd = randf_range(1.5, 2.8)
	elif los and cd <= 0 and dist < 26: st = "aim"; stt = 0; burst = 3; Sfx.at("drone_aim", global_position, -2)
func ai_skat(dt: float, dist: float) -> void: # круги над жертвой, два плевка огнём или пике сквозь неё
	var g: Vector3 = target.global_position; var a := global_position - g; a.y = 0.0; var want := g + a.normalized().rotated(Vector3.UP, strafe * 0.62) * 9.5 + Vector3.UP * (5.0 + sin(Time.get_ticks_msec() * 0.0011 + get_instance_id() % 9) * 1.3); var look := velocity
	match st:
		"wind": # замирает и разгорается: пора уходить с линии
			velocity = velocity.lerp((global_position - g).normalized() * 1.6 + Vector3.UP * 0.8, dt * 4.0); look = g - global_position; rig.set_all("emit_e", 3.0 + stt * 9.0)
			if stt > 0.75: st = "dive"; stt = 0; goal = (g + Vector3.UP * 1.0 + target.velocity * 0.28 - global_position).normalized(); Sfx.at("skat_dive", global_position, 4); rig.play("attack", 1.0, true); remove_meta("bit") if has_meta("bit") else null
		"dive":
			velocity = velocity.lerp(goal * 17.0, dt * 9.0); look = velocity
			if dist < 2.1 and not has_meta("bit"): set_meta("bit", 1); target.hurt(dmg_to(), global_position, (goal + Vector3.UP * 0.3).normalized(), kind); Sfx.at("flesh_hit", g)
			var low := not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, global_position + goal * 1.9 + Vector3.DOWN * 0.7, 1)).is_empty()
			if stt > 1.25 or low: st = "chase"; stt = 0; cd = randf_range(2.4, 4.0); rig.set_all("emit_e", 3.0); strafe = -strafe if randf() < 0.5 else strafe; velocity = Vector3(velocity.x * 0.7, absf(velocity.y) * 0.45 + 2.5, velocity.z * 0.7)
		"spit":
			velocity = velocity.lerp(Vector3.UP * sin(stt * 6.0) * 0.5, dt * 3.0); look = g - global_position
			if stt > 0.42 and burst > 0: burst -= 1; stt = 0.10; var o := global_position - global_basis.z * 0.9 - Vector3.UP * 0.25; G.main.ember(o, (tgt() + target.velocity * dist * 0.045 - o).normalized() * 15.0, d.dmg * 0.8); Sfx.at("skat_shot", global_position, 2)
			if burst == 0 and stt > 0.35: st = "chase"; stt = 0; cd = randf_range(1.8, 3.2)
		_:
			velocity = velocity.lerp((want - global_position).limit_length(1.0) * d.spd * (0.4 if stag > 0 else 1.0) + kb, dt * 1.9)
			if los and cd <= 0 and dist < 27:
				stt = 0; st = "wind" if dist < 17 and randf() < 0.5 else "spit"; Sfx.at("skat_aim", global_position, 3 if st == "wind" else -1)
				if st == "spit": burst = 2; rig.play("spit", 1.0, true)
	if move_and_slide(): strafe = -strafe if randf() < 0.08 else strafe; velocity.y += dt * 9.0
	if Vector2(look.x, look.z).length() > 0.4: rotation.y = lerp_angle(rotation.y, atan2(-look.x, -look.z), clampf(dt * d.turn * (2.0 if st in ["wind", "dive", "spit"] else 1.0), 0, 1))
	rig.rotation.z = lerpf(rig.rotation.z, clampf(-velocity.dot(global_basis.x) * 0.085, -0.75, 0.75), dt * 3.5); rig.rotation.x = lerpf(rig.rotation.x, clampf(velocity.y * 0.07, -0.9, 0.7), dt * 4.0)
	if st != "dive": rig.play("idle", 0.8 + velocity.length() * 0.06)

# ---- тяжёлый: щит спереди, пулемёт сбоку, удар щитом вблизи. После длинной очереди перезаряжается и открывается
var shield: Shield; var bash_cd := 2.0
func arm_shield() -> void: shield = Shield.new(); shield.own = self; add_child(shield); add_collision_exception_with(shield)
func shielded() -> bool: return shield != null and is_instance_valid(shield) and not shield.gone
func ai_heavy(dt: float, dist: float) -> Vector3:
	bash_cd -= dt
	if los and not has_meta("seen"): set_meta("seen", 1); Sfx.bark("contact", global_position)
	match st:
		"bash":
			face(target.global_position, dt, 1.5)
			if stt > 0.40 and not has_meta("sw"):
				set_meta("sw", 1); Sfx.at("heavy_bash", global_position, 4); G.shake(0.35, global_position)
				if dist < 3.0 and see(): var v := (target.global_position - global_position).normalized(); target.hurt(26.0 * (G.dmg_mul() if target == G.player else 2.0), eye(), v, kind); if target == G.player: target.velocity += Vector3(v.x, 0.35, v.z) * 8.0
			if stt > 1.5: st = "chase"; stt = 0; remove_meta("sw"); bash_cd = 2.6
			return -global_basis.z * (2.2 if stt < 0.42 else 0.0)
		"open": # перезаряжает: щит в стороне
			face(target.global_position, dt, 0.35); if stt > (2.1 if shielded() else 1.3): st = "chase"; stt = 0; cd = randf_range(0.5, 1.0)
			return Vector3.ZERO
		"fire":
			face(target.global_position, dt, 0.8)
			if stt > 0.1:
				stt = 0; burst -= 1; heavy_shot()
				if burst <= 0: st = "open"; stt = 0; rig.play("reload", 1.0, true); Sfx.at("reload_rifle", global_position, 2, 0.05, 40)
			return Vector3.ZERO if dist < 5.0 else -global_basis.z * 0.35
	face(target.global_position if los else global_position + nav_dir(target.global_position, dt), dt)
	if dist < 2.5 and los and bash_cd <= 0: st = "bash"; stt = 0; rig.play("bash" if shielded() else "attack", 1.0, true); Sfx.at("shield_2", global_position, 2); return Vector3.ZERO
	var aim := (target.global_position - global_position); aim.y = 0
	if los and cd <= 0 and dist < 21 and aim.normalized().dot(-global_basis.z) > 0.93: st = "fire"; burst = randi_range(14, 20); stt = -0.45; rig.play("shoot", 0.0001, true); Sfx.at("heavy_step", global_position, 3); return Vector3.ZERO
	var g := int(Time.get_ticks_msec() * 0.0016 + get_instance_id() % 5); if g != int(get_meta("hs", 0)) and velocity.length() > 0.8: set_meta("hs", g); Sfx.at("heavy_step", global_position, 0, 0.08, 40)
	return nav_dir(target.global_position, dt) * (1.45 if dist > 14 or not los else 1.0) if dist > 3.2 or not los else Vector3.ZERO # издалека не поливает, а подходит быстрее
func heavy_shot() -> void:
	var b := global_basis; var o := global_position + Vector3.UP * 1.22 + b.x * 0.34 - b.z * 0.95; var dir := (tgt() + Vector3.UP * 0.1 - o).normalized() + Vector3(randf_range(-1, 1), randf_range(-0.7, 0.7), randf_range(-1, 1)) * (0.042 + 0.03 * clampf(target.velocity.length() / 6.0, 0, 1))
	if dir.dot(-b.z) < 0.75: return
	Fx.flash(o, Color(1, 0.72, 0.36), 3.0, 7, 0.05); Fx.parts(o, dir, {"n": 1, "life": 0.05, "v0": 0.1, "v1": 0.2, "size": 0.6, "g": 0.0}); Sfx.at("rifle", global_position, 4, 0.05, 70); rig.play("shoot", 1.0); var q := fire_q(o, dir); q.collision_mask = 1 | 2 | 4; var r := get_world_3d().direct_space_state.intersect_ray(q); var e: Vector3 = r.position if r else o + dir * 60; Fx.tracer(o, e, Color(1, 0.7, 0.35, 0.8), 0.014, 0.06)
	if r:
		if r.collider == G.player: G.player.hurt(d.dmg * G.dmg_mul(), o, dir, kind)
		elif r.collider.has_method("hurt"): r.collider.hurt(d.dmg * 0.9, r.position, dir, kind)
		else: Fx.impact(r.position, r.normal, r.collider.get_meta("surf", "concrete"))
class Shield extends AnimatableBody3D: # пули гаснут, кислота разъедает, взрыв вышибает из рук
	var own: Enemy; var hp := 170.0; var gone := false; var vis: Node3D; var hot := 0.0
	func _ready() -> void:
		sync_to_physics = false; collision_layer = 8; collision_mask = 0; set_meta("surf", "metal"); set_meta("h", 0.9); add_to_group("hurt"); var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.94, 1.56, 0.08); cs.shape = b; cs.position = Vector3(0, -0.13, -0.10); add_child(cs); vis = Ent.model("shield", own.global_position); add_child(vis)
	func _physics_process(dt: float) -> void:
		var sk := own.rig.skel # щит держит левая рука: повторяем кость shield
		if sk: var i := sk.find_bone("shield"); if i >= 0: var T := sk.get_bone_global_pose(i) * sk.get_bone_global_rest(i).affine_inverse(); global_transform = sk.global_transform * T * Transform3D(Basis.IDENTITY, sk.get_bone_global_rest(i).origin)
		hot = maxf(0.0, hot - dt * 0.5); if hot > 0.0: for m in vis.get_meta("mats"): m.set_shader_parameter("emit", Vector3(0.25, 0.9, 0.08) * hot)
	func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
		if gone or Enemy.D.has(src): return
		own.alert = true; own.grudge = 6.0
		match src:
			"acid": hp -= a * 2.6; hot = 1.0; Fx.parts(p, -dir, {"n": 10, "life": 1.0, "v0": 0.3, "v1": 1.4, "g": 0.5, "spread": 50.0, "size": 0.3, "smoke": true, "sc": [0.4, 1.8], "gc": [Color(0.5, 0.8, 0.15, 0.4), Color(0.4, 0.5, 0.1, 0)]})
			"blast": hp -= a * 0.9; own.stag = 0.5; own.st = "open"; own.stt = 0.0; own.burst = 0
			"melee": hp -= a * 0.2; Sfx.at("clang", p, 0)
			"arc": hp -= a * 0.4; own.hurt(a * 0.45, own.global_position + Vector3.UP, dir, "arc")
			_: hp -= a * 0.10
		if not src in ["acid", "arc"]: Sfx.at("shield", p, -1, 0.12, 40); Fx.parts(p, -dir, {"n": 7, "life": 0.35, "v0": 2.0, "v1": 7.0, "spread": 40.0, "size": 0.04, "stretch": 4.0})
		if hp <= 0: G.hud.hitmark(true); drop(dir)
	func drop(dir: Vector3) -> void:
		if gone: return
		gone = true; remove_from_group("hurt"); collision_layer = 0; var rb := RigidBody3D.new(); rb.mass = 30; rb.collision_layer = 0; rb.collision_mask = 1; var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(0.94, 1.56, 0.08); cs.shape = b; cs.position = Vector3(0, -0.13, -0.10); rb.add_child(cs); G.level.add_child(rb); rb.global_transform = global_transform; vis.reparent(rb, true); rb.linear_velocity = dir * 2.4 + Vector3.UP * 1.6; rb.angular_velocity = Vector3(randf_range(-2, 2), randf_range(-2, 2), randf_range(-1, 1)); Sfx.at("clang", global_position, 5, 0.1, 60)
		rb.get_tree().create_timer(12.0, false).timeout.connect(func(): if is_instance_valid(rb): rb.queue_free())
		if own and not own.dead: own.st = "open"; own.stt = 0.0; own.rig.play("pain", 1.0, true); Sfx.at("heavy_pain", global_position, 2)
		queue_free()
# ---- часовой: обходит трюм, смотрит и слушает. sus 0…1 — насколько насторожен
var calm := false; var route: Array = []; var ri := 0; var wait_t := 0.0; var sus := 0.0; var inv := Vector3.INF; var torch: SpotLight3D; var cone: MeshInstance3D; var look_y := 0.0; var sees := false; var body_t := 0.0; var bark0 := 0.0
static var glow_v := 0.0; static var glow_t := -1.0
static func lit() -> float: # насколько освещён игрок: лампы, свой фонарик, темнота
	var now := Time.get_ticks_msec() * 0.001
	if now - glow_t > 0.2: glow_t = now; var P: Player = G.player; var p := P.global_position + Vector3.UP * lerpf(1.1, 0.6, P.crouch); glow_v = maxf(G.level.glow_at(p) * (1.0 - 0.85 * G.level.dark_at(p)), 0.75 if P.flash.visible else 0.0)
	return glow_v
func post(e: Dictionary) -> void:
	calm = true; alert = false; for q in e.route: route.append(Vector3(q[0], q[1], q[2]))
	torch = SpotLight3D.new(); torch.light_color = Color(1.0, 0.90, 0.72); torch.light_energy = 3.4; torch.spot_range = 13.0; torch.spot_angle = 24.0; torch.spot_angle_attenuation = 1.4; torch.spot_attenuation = 1.1; torch.light_cull_mask = 1 | 2 | 4 | 8 | 16; torch.position = Vector3(0.12, 1.42, -0.42); torch.rotation.x = -0.10; add_child(torch); cone = Abyss.beam(Vector3(0.05, 1.7, 6.0), Vector3(1.0, 0.88, 0.66) * 0.16, 1.9, 0.05, Vector2(0.01, 0.9)); torch.add_child(cone); cone.position = Vector3(0, 0, -3.0); cone.rotation.x = PI / 2
func torch_tick(_dt: float) -> void:
	var a := torch.global_position; var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a - torch.global_basis.z * 13.0, 1)); torch.spot_range = clampf((a.distance_to(r.position) if r else 13.0) + 1.2, 2.5, 13.0) # без теней луч не должен выходить за стену
func patrol(dt: float) -> void:
	torch_tick(dt); var P: Player = G.player; los_t -= dt; stt += dt; body_t -= dt; bark0 -= dt; var e := eye(); var hd := P.global_position + Vector3.UP * lerpf(1.45, 0.75, P.crouch); var to := hd - e; var dist := to.length(); var fw := (-global_basis.z).rotated(Vector3.UP, look_y); var ct := Vector3(to.x, 0, to.z).normalized().dot(fw)
	if los_t <= 0: los_t = 0.1; sees = dist < 26.0 and ct > 0.30 and not P.dead and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(e, hd, 1)).is_empty()
	var gain := 0.0
	if sees:
		var beam := smoothstep(0.90, 0.97, ct) * clampf(1.5 - dist / 12.0, 0, 1); var l := maxf(lit(), beam); gain = lerpf(0.10, 1.9, l) * (1.0 if ct > 0.72 else 0.45) * clampf(1.45 - dist / 17.0, 0.12, 1.4) * lerpf(1.0, 0.6, P.crouch); if dist < 2.4: gain = maxf(gain, 1.6)
		inv = P.global_position
	var gs := Vector2(P.velocity.x, P.velocity.z).length(); var ear := 0.0 if gs < 0.8 or P.crouch > 0.5 else (9.5 if gs > 6.4 else 4.6)
	if dist < ear and absf(to.y) < 3.2: gain = maxf(gain, 0.55 * (1.0 - dist / ear) + 0.22); inv = P.global_position
	sus = clampf(sus + (gain * [0.7, 1.0, 1.35][G.diff] if gain > 0.03 else -0.14) * dt, 0.0, 1.0); G.hud.watch(self, sus)
	if body_t <= 0:
		body_t = 0.5
		for c in get_tree().get_nodes_in_group("corpse"): if c is Enemy and c.man() and not c.has_meta("found") and c.center().distance_to(e) < 11.0 and (c.center() - e).normalized().dot(fw) > 0.4 and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(e, c.center() + Vector3.UP * 0.3, 1)).is_empty(): c.set_meta("found", 1); sus = maxf(sus, 0.75); inv = c.center(); Sfx.bark("down", global_position)
	if sus >= 1.0 and (sees or dist < 5.0): raise_alarm(); return
	var goal2: Vector3 = route[ri] if route.size() else home; var sp := 1.35; var hunt := sus > 0.45 and inv != Vector3.INF
	if hunt: goal2 = inv; sp = 1.7; if bark0 <= 0: bark0 = 9.0; Sfx.bark("what", global_position)
	var v := goal2 - global_position; v.y = 0; var mv := Vector3.ZERO
	if v.length() < (1.3 if hunt else 0.5):
		wait_t += dt; look_y = sin(wait_t * 1.5) * 0.9 # пришёл и осматривается
		if wait_t > (4.2 if hunt else 2.6): wait_t = 0.0; look_y = 0.0; inv = Vector3.INF if hunt else inv; sus = minf(sus, 0.3); ri = ri if hunt else (ri + 1) % maxi(1, route.size())
	else: wait_t = 0.0; look_y = lerpf(look_y, sin(stt * 0.9) * 0.35, dt * 2.0); mv = nav_dir(goal2, dt); face(global_position + mv, dt, 0.45)
	if sees and sus > 0.22: face(hd, dt, 0.4); mv *= 0.0 if sus < 0.45 else 1.0; look_y = lerpf(look_y, 0.0, dt * 4.0)
	torch.rotation.y = look_y; if not is_on_floor(): vy -= 20 * dt
	else: vy = -0.5
	velocity = Vector3(lerpf(velocity.x, mv.x * sp, dt * 7), vy, lerpf(velocity.z, mv.z * sp, dt * 7)); move_and_slide(); rig.spd = Vector2(velocity.x, velocity.z).length(); rig.stroll(velocity, dt, wrapf(rotation.y - yaw0, -PI, PI) / dt, get_floor_normal() if is_on_floor() else Vector3.UP, true); yaw0 = rotation.y
	var ph := int(stt * rig.spd * 0.62); if ph != int(get_meta("ph", 0)): set_meta("ph", ph); Sfx.at("step_metal", global_position, -5, 0.1, 22)
func hear(p: Vector3, loud: bool) -> void: # выстрел или взрыв рядом
	if dead or alert or not calm: return
	inv = p; sus = maxf(sus, 0.8); if loud: raise_alarm()
func raise_alarm() -> void:
	for o in get_tree().get_nodes_in_group("enemy"):
		if not o.calm or o.dead or (o != self and o.global_position.distance_to(global_position) >= 30.0): continue
		if not o.alert: o.lost = 0.0; o.cd = randf_range(0.5, 1.2)
		o.alert = true; o.sus = 1.0; G.hud.watch(o, 0.0)
	Sfx.bark("contact", global_position); if G.main.act and G.main.act.has_method("alarm"): G.main.act.alarm(self)
func stand_down() -> void: # потерял из виду: возвращается на маршрут
	alert = false; sus = 0.4; inv = target.global_position if target else Vector3.INF; wait_t = 0.0; burst = 0; st = "chase"; path = PackedVector3Array(); pt = 0.0; Sfx.bark("calm", global_position)
