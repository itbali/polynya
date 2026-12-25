class_name Enemy extends CharacterBody3D
# Общий ИИ врагов. Виды: mite, carrier, hound, spitter, soldier, drone.
const D := {
	"mite": {"hp": 16, "spd": 4.4, "r": 0.22, "h": 0.44, "dmg": 8, "turn": 9.0},
	"carrier": {"hp": 75, "spd": 1.5, "r": 0.34, "h": 1.75, "dmg": 16, "turn": 3.5},
	"hound": {"hp": 55, "spd": 6.4, "r": 0.42, "h": 1.0, "dmg": 18, "turn": 7.0},
	"spitter": {"hp": 95, "spd": 2.8, "r": 0.5, "h": 1.4, "dmg": 13, "turn": 4.0},
	"soldier": {"hp": 75, "spd": 4.2, "r": 0.34, "h": 1.8, "dmg": 4, "turn": 8.0},
	"drone": {"hp": 45, "spd": 5.0, "r": 0.4, "h": 0.5, "dmg": 7, "turn": 6.0}}
var kind := ""; var d := {}; var hp := 10.0; var dead := false; var alert := false; var rig: Rig.R; var target: Node3D
var st := "chase"; var stt := 0.0; var cd := 1.0; var path := PackedVector3Array(); var pi := 0; var pt := 0.0; var los := false; var los_t := 0.0; var lost := 0.0; var strafe := 1.0; var burst := 0; var vy := 0.0; var stag := 0.0; var idle_snd := 2.0; var home := Vector3.ZERO; var kb := Vector3.ZERO; var col: CollisionShape3D; var head_hit := false; var stuck := 0.0; var goal := Vector3.ZERO; var gren_cd := 9.0
static func make(k: String) -> Enemy:
	var e := Enemy.new(); e.kind = k; e.d = D[k]; e.hp = e.d.hp * [0.75, 1.0, 1.3][G.diff]; return e
func _ready() -> void:
	add_to_group("enemy"); add_to_group("hurt"); set_meta("surf", "flesh" if kind != "drone" else "metal"); set_meta("h", d.h * 0.55); collision_layer = 4; collision_mask = 1 | 4 | 8; col = CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = d.r; s.height = maxf(d.h, d.r * 2.0); col.shape = s; col.position.y = s.height / 2 if kind != "drone" else 0.0; add_child(col)
	rig = Rig.creature(kind, global_position); add_child(rig); target = G.player; home = global_position; cd = randf_range(0.4, 1.4); strafe = 1.0 if randf() < 0.5 else -1.0; pt = randf() * 0.3; goal = global_position; floor_snap_length = 0.3
func eye() -> Vector3: return global_position + Vector3.UP * (d.h * 0.85 if kind != "drone" else 0.0)
func tgt() -> Vector3: return target.global_position + Vector3.UP * 1.1
func see() -> bool:
	var q := PhysicsRayQueryParameters3D.create(eye(), target.global_position + Vector3.UP * 1.4, 1); return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead: return
	hp -= a; alert = true; rig.hit(); kb += Vector3(dir.x, 0, dir.z) * minf(a * 0.05, 5.0) * (1.0 if kind != "spitter" else 0.4)
	if src == "blast" and hp <= 0: kb = dir * 9.0; vy = 5.0
	if a >= 14 or randf() < 0.15: if st != "leap" and stag <= 0 and randf() < (0.65 if kind != "carrier" else 0.35): stag = 0.28; st = "chase"; stt = 0; if kind != "drone": rig.play("pain", 1.0, true)
	if kind != "drone": Sfx.at(kind + "_pain", global_position, -3)
	if hp <= 0: die(src)
	elif G.hud: G.hud.hitmark(false)
func die(src: String) -> void:
	dead = true; G.stats.kills += 1; remove_from_group("hurt"); collision_layer = 0; collision_mask = 1; Sfx.at(kind + "_die", global_position, 2); if G.hud: G.hud.hitmark(true)
	if kind == "drone": Fx.explode(global_position, 25, 2.6); queue_free()
	else:
		rig.dead_t = 0.0; rig.play("death", 1.0, true); Fx.blood(global_position + Vector3.UP * d.h * 0.5, Vector3.UP, kind != "soldier", 1.6)
		if kind == "carrier" and src != "blast" and src != "head" and randf() < 0.55:
			get_tree().create_timer(0.7).timeout.connect(func(): if is_inside_tree(): var m = G.level.spawn_at("mite", global_position + Vector3.UP * 1.1); m.leap_now())
		if kind == "soldier" and randf() < 0.6: G.main.drop(["ammo_pistol", "ammo_shotgun", "grenade"][randi() % 3], global_position)
		elif randf() < 0.12: G.main.drop("medkit", global_position)
	G.main.enemy_died(self); set_meta("dt", 0.0)
func leap_now() -> void:
	if kind != "mite" or target == null: return
	st = "leap"; stt = 0; var v := tgt() - global_position; var h := Vector3(v.x, 0, v.z); velocity = h.normalized() * clampf(h.length() * 1.7, 4.0, 8.5); vy = 5.2 + v.y; rig.play("leap", 1.0, true); Sfx.at("mite_leap", global_position)
func face(p: Vector3, dt: float, k := 1.0) -> void:
	var v := p - global_position
	if Vector2(v.x, v.z).length() > 0.05: rotation.y = lerp_angle(rotation.y, atan2(-v.x, -v.z), clampf(dt * d.turn * k, 0, 1))
func nav_dir(to: Vector3, dt: float) -> Vector3:
	pt -= dt
	if pt <= 0:
		pt = randf_range(0.25, 0.45); path = NavigationServer3D.map_get_path(G.level.nav_map, global_position, to, true); pi = 1
	while pi < path.size() and Vector2(path[pi].x - global_position.x, path[pi].z - global_position.z).length() < 0.45: pi += 1
	var g := path[pi] if pi < path.size() else to
	var v := g - global_position; v.y = 0; return v.normalized() if v.length() > 0.1 else Vector3.ZERO
func attack_melee(rng: float) -> void:
	if target and global_position.distance_to(target.global_position) < rng and see(): target.hurt(d.dmg * G.dmg_mul(), eye(), (target.global_position - global_position).normalized(), kind); Sfx.at("flesh_hit", target.global_position)
func _physics_process(dt: float) -> void:
	if dead:
		var tt: float = get_meta("dt") + dt; set_meta("dt", tt); vy -= 20 * dt; velocity = Vector3(kb.x, vy, kb.z); kb = kb.lerp(Vector3.ZERO, dt * 5); move_and_slide(); if is_on_floor(): vy = 0
		if tt > 14.0: rig.set_all("dissolve", clampf((tt - 14.0) / 1.5, 0, 1))
		if tt > 15.6: queue_free()
		return
	if target == null or G.in_cut or not alert: return
	stt += dt; cd -= dt; gren_cd -= dt; stag -= dt; los_t -= dt; idle_snd -= dt; kb = kb.lerp(Vector3.ZERO, dt * 7)
	if los_t <= 0: los_t = randf_range(0.12, 0.22); los = see()
	lost = 0.0 if los else lost + dt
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
		"drone": ai_drone(dt, dist); return
	if st == "leap": 
		vy -= 16 * dt; velocity.y = vy; move_and_slide(); rig.spd = 0
		if stt > 0.1 and dist < 1.25: target.hurt(d.dmg * G.dmg_mul(), eye(), velocity.normalized(), kind); Sfx.at("flesh_hit", global_position); st = "chase"; stt = 0; cd = 1.5; velocity = -velocity * 0.4; vy = 2
		elif stt > 0.2 and is_on_floor(): st = "chase"; cd = randf_range(1.0, 2.0); vy = 0
		return
	if not is_on_floor(): vy -= 20 * dt
	else: vy = -0.5
	for o in get_tree().get_nodes_in_group("enemy"):
		if o != self and not o.dead: var v: Vector3 = global_position - o.global_position; v.y = 0; var l := v.length(); if l < 1.1 and l > 0.01: mv += v / l * (1.1 - l) * 0.9
	var hv := mv * sp; velocity.x = lerpf(velocity.x, hv.x, dt * 9) ; velocity.z = lerpf(velocity.z, hv.z, dt * 9); velocity += kb * dt * 12.0; velocity.y = vy
	if is_on_floor() and Vector2(velocity.x, velocity.z).length() > 0.2:
		var nx := global_position + Vector3(velocity.x, 0, velocity.z).normalized() * 0.7
		if get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(nx + Vector3.UP * 0.4, nx + Vector3.DOWN * 2.6, 1)).is_empty(): velocity.x = 0; velocity.z = 0; kb = Vector3.ZERO
	var p0 := global_position; move_and_slide()
	rig.spd = Vector2(velocity.x, velocity.z).length()
	if stag <= 0 and st == "chase" or st == "strafe": rig.play("run" if rig.spd > d.spd * 0.55 and kind != "carrier" else ("walk" if rig.spd > 0.25 else "idle"), clampf(rig.spd / maxf(d.spd * (0.5 if rig.spd <= d.spd * 0.55 else 1.0), 0.1), 0.6, 1.6))
	if mv.length() > 0.5 and global_position.distance_to(p0) < 0.004:
		stuck += dt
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
			if dist < 5.2 and see(): target.hurt(d.dmg * (1.15 - dist / 7.0) * G.dmg_mul(), eye(), (target.global_position - global_position).normalized(), kind)
		return Vector3.ZERO
	if dist < 3.6 and cd <= 0 and los: st = "charge"; stt = 0; rig.play("attack", 1.0, true); Sfx.at("hound_charge", global_position, 2); return Vector3.ZERO
	if cd > 0.3 and dist < 6.5 and los:
		face(target.global_position, dt); var a := (global_position - target.global_position); a.y = 0; a = a.normalized().rotated(Vector3.UP, strafe * 0.7) * 5.0; return nav_dir(target.global_position + a, dt) * 0.8
	var v := nav_dir(target.global_position, dt); face(global_position + v if not los else target.global_position, dt); return v
func ai_spitter(dt: float, dist: float) -> Vector3:
	face(target.global_position, dt)
	if st == "spit":
		if stt > 0.42 and burst > 0:
			burst -= 1; stt = 0.42 - 0.22; var o := eye() - global_basis.z * 0.7; var v: Vector3 = tgt() + target.velocity * dist * 0.03 - o; G.main.acid(o, v.normalized() * 15.0 + Vector3.UP * (dist * 0.32) + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.5), randf_range(-1, 1)) * 0.7, d.dmg * G.dmg_mul()); Sfx.at("spit", global_position, 2)
		if burst == 0 and stt > 0.6: st = "chase"; cd = randf_range(1.6, 2.8); stt = 0
		return Vector3.ZERO
	if dist < 1.9 and cd < 1.0: st = "chase"; cd = 1.6; rig.play("attack", 1.0, true); attack_melee(2.2)
	if los and cd <= 0 and dist < 24: st = "spit"; stt = 0; burst = 3; rig.play("spit", 1.0, true); return Vector3.ZERO
	if los and dist < 13: return global_basis.x * strafe * 0.7 + (global_basis.z * 0.6 if dist < 5 else Vector3.ZERO)
	return nav_dir(target.global_position, dt)
func ai_soldier(dt: float, dist: float) -> Vector3:
	face(target.global_position if los or lost < 1.5 else global_position + nav_dir(target.global_position, dt), dt)
	if gren_cd < 0 and dist > 7 and dist < 20 and lost < 4: gren_cd = randf_range(12, 20); rig.play("throw", 1.0, true); Sfx.at("soldier_grenade", global_position, 3); var o := eye() + Vector3.UP * 0.2; var v := target.global_position - o; var h := Vector3(v.x, 0, v.z); var t := 1.15; get_tree().create_timer(0.45).timeout.connect(func(): if is_instance_valid(self) and not dead: G.main.throw_grenade(o - global_basis.z * 0.5, h / t + Vector3.UP * (v.y / t + 10.0 * t * 0.92), 2.2, false)); return Vector3.ZERO
	if los and dist < 32:
		if burst > 0 and stt > 0.09:
			stt = 0; burst -= 1; var o := eye() - global_basis.z * 0.65 - Vector3.UP * 0.22; var sprd := 0.028 + 0.03 * clampf(target.velocity.length() / 6.0, 0, 1) + (0.03 if has_meta("fresh") else 0.0); var dir := (tgt() + Vector3.UP * 0.2 - o).normalized() + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * sprd
			Fx.flash(o, Color(1, 0.75, 0.4), 2.2, 6, 0.05); Fx.parts(o, dir, {"n": 1, "life": 0.05, "v0": 0.1, "v1": 0.2, "size": 0.45, "g": 0.0}); Sfx.at("rifle", global_position, 2, 0.05, 60); rig.play("shoot", 1.0)
			var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + dir * 60, 1 | 2)); var e: Vector3 = r.position if r else o + dir * 60; Fx.tracer(o, e, Color(1, 0.7, 0.35, 0.8), 0.012, 0.06)
			if r:
				if r.collider == target: target.hurt(d.dmg * G.dmg_mul(), o, dir, kind)
				elif r.collider.has_method("hurt"): r.collider.hurt(d.dmg, r.position, dir, "bullet")
				else: Fx.impact(r.position, r.normal, r.collider.get_meta("surf", "concrete"))
			if burst == 0: cd = randf_range(0.7, 1.6); strafe = 1.0 if randf() < 0.5 else -1.0; goal = Vector3.ZERO; remove_meta("fresh") if has_meta("fresh") else null
			return global_basis.x * strafe * 0.25
		if cd <= 0 and burst <= 0: burst = randi_range(4, 7); stt = 0; 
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
	if st == "aim":
		if stt > 0.7 and burst > 0: burst -= 1; stt = 0.55; var o := global_position - global_basis.z * 0.45 - Vector3.UP * 0.1; G.main.bolt(o, (tgt() - o).normalized() * 19.0 + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.7, d.dmg * G.dmg_mul()); Sfx.at("drone_shot", global_position, 0)
		if burst == 0: st = "chase"; cd = randf_range(1.5, 2.8)
	elif los and cd <= 0 and dist < 26: st = "aim"; stt = 0; burst = 3; Sfx.at("drone_aim", global_position, -2)
