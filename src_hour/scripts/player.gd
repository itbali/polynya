class_name Player extends CharacterBody3D
# Игрок: движение, костюм, оружие.
const W := {
	"crowbar": {"slot": 1, "name": "Монтировка", "rate": 0.42, "dmg": 22, "mag": 0},
	"pistol": {"slot": 2, "name": "ПСС-9", "rate": 0.16, "dmg": 13, "mag": 15, "rel": 1.35, "spr": 0.008, "max": 150},
	"shotgun": {"slot": 3, "name": "Кедр", "rate": 0.85, "dmg": 9, "mag": 6, "rel": 0.55, "spr": 0.055, "max": 48},
	"arcgun": {"slot": 4, "name": "Ольха", "rate": 0.07, "dmg": 5, "mag": 0, "max": 120},
	"grenade": {"slot": 5, "name": "Граната", "rate": 0.9, "dmg": 120, "mag": 0, "max": 9},
	"mine": {"slot": 6, "name": "Мина", "rate": 0.8, "dmg": 150, "mag": 0, "max": 6}}
var hp := 100.0; var armor := 25.0; var dead := false; var god := false
var have := {}; var ammo := {"pistol": 0, "shotgun": 0, "arcgun": 0, "grenade": 0, "mine": 0}; var mag := {"pistol": 0, "shotgun": 0}
var cur := ""; var cd := 0.0; var reloading := 0.0; var pump := 0.0; var want := ""; var sw := 0.0; var last := ""
var cam: Camera3D; var head: Node3D; var vm: Node3D; var guns := {}; var flash: SpotLight3D; var col: CollisionShape3D; var cap: CapsuleShape3D
var yaw := 0.0; var pitch := 0.0; var trauma := 0.0; var bob := 0.0; var kick := Vector3.ZERO; var kickp := 0.0; var sway := Vector2.ZERO; var crouch := 0.0; var step_d := 0.0; var fall := 0.0; var landk := 0.0; var recz := 0.0; var recr := 0.0; var hurt_t := 0.0; var beam_t := 0.0; var use_t: Node; var charge := 0.0; var swing := 0.0; var swing_s := 1.0; var tilt := 0.0; var air := 0.0; var auto := {}; var step_off := 0.0
func _ready() -> void:
	add_to_group("hurt"); set_meta("h", 1.0); set_meta("surf", "flesh"); collision_layer = 2; collision_mask = 1 | 4 | 8; cap = CapsuleShape3D.new(); cap.radius = 0.34; cap.height = 1.78; col = CollisionShape3D.new(); col.shape = cap; col.position.y = 0.89; add_child(col); floor_snap_length = 0.35; floor_max_angle = deg_to_rad(50)
	head = Node3D.new(); head.top_level = true; head.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(head); head.global_position = global_position + Vector3.UP * eye_h; cam = Camera3D.new(); cam.fov = 78; cam.near = 0.04; cam.far = 320; head.add_child(cam); G.cam = cam; vm = Node3D.new(); cam.add_child(vm)
	flash = SpotLight3D.new(); flash.light_energy = 7.0; flash.spot_range = 26; flash.spot_angle = 27; flash.spot_angle_attenuation = 0.7; flash.spot_attenuation = 0.9; flash.light_color = Color(0.95, 0.97, 1.0); flash.shadow_enabled = true; flash.shadow_bias = 0.04; flash.visible = false; flash.position = Vector3(0.18, -0.12, 0.05); cam.add_child(flash)
	for k in W: var n := Ent.model("vm_" + k, global_position); n.visible = false; vm.add_child(n); guns[k] = n; for mi in n.find_children("*", "MeshInstance3D", true, false): mi.cast_shadow = 0
func axis(a: Key, b: Key) -> float: return float(Input.is_physical_key_pressed(b)) - float(Input.is_physical_key_pressed(a))
func _unhandled_input(ev: InputEvent) -> void:
	if G.in_cut or dead or G.paused: return
	if ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s: float = 0.0021 * G.sens; var r: Vector2 = ev.screen_relative
		if r.length() > 700: return
		yaw -= r.x * s; pitch = clampf(pitch - r.y * s, -1.5, 1.5); sway += r * 0.00035
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP: cycle(-1)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: cycle(1)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6:
				for k in W: if W[k].slot == ev.physical_keycode - KEY_0: select(k)
			KEY_Q: if last != "": select(last)
			KEY_R: reload()
			KEY_F: flash.visible = not flash.visible; Sfx.ui("flashlight", -4)
			KEY_E: if use_t and use_t.usable(): use_t.use()
			KEY_G: if ammo.grenade > 0 and cd <= 0: throw_g()
func shake(a: float) -> void: trauma = minf(1.6, trauma + a)
func give(k: String) -> bool:
	if k == "medkit":
		if hp >= 100: return false
		hp = minf(100, hp + 35); Sfx.ui("medkit"); G.hud.pick("Аптечка  +35"); return true
	if k == "battery":
		if armor >= 100: return false
		armor = minf(100, armor + 25); Sfx.ui("battery"); G.hud.pick("Заряд костюма  +25"); return true
	if Ent.AMMO.has(k):
		var a: Array = Ent.AMMO[k]; var mx: int = W[a[0]].max
		if ammo[a[0]] >= mx: return false
		ammo[a[0]] = mini(mx, ammo[a[0]] + a[1]); Sfx.ui("ammo"); G.hud.pick("%s  +%d" % [a[2], a[1]])
		if a[0] in ["grenade", "mine"] and not have.has(a[0]): have[a[0]] = true
		return true
	if have.has(k): 
		if ammo.has(k): ammo[k] += W[k].mag
		return true
	have[k] = true; if k == "pistol": mag.pistol = 15; ammo.pistol += 15
	elif k == "shotgun": mag.shotgun = 6; ammo.shotgun += 6
	elif k == "arcgun": ammo.arcgun += 60
	Sfx.ui("weapon"); G.hud.pick(Ent.WEP[k]); G.hud.tip({"crowbar": "ЛКМ — удар. Разбейте доски на двери", "pistol": "ЛКМ — выстрел,  R — перезарядка,  F — фонарик", "shotgun": "ЛКМ — выстрел,  ПКМ — дуплет", "arcgun": "ЛКМ — цепная молния,  ПКМ — накопить шаровой разряд"}[k]); select(k); G.fire("got_" + k); return true
func order() -> Array:
	var a := []
	for k in W:
		if have.has(k) and (not k in ["grenade", "mine"] or ammo[k] > 0):
			a.append(k)
	return a
func cycle(s: int) -> void:
	var a := order()
	if a.size() > 1: select(a[posmod(a.find(want if want != "" else cur) + s, a.size())])
func select(k: String) -> void:
	if not have.has(k) or k == cur and want == "" or (k in ["grenade", "mine"] and ammo[k] <= 0): return
	want = k; sw = 0.2; reloading = 0; charge = 0; Sfx.ui("switch", -8); G.hud.weapon_bar(k)
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead or god or G.in_cut or G.flags.has("won"): return
	if armor > 0 and src != "fall": var ab := minf(armor, a * 0.6); armor -= ab; a -= ab * 0.85
	hp -= a; hurt_t = 1.0; shake(clampf(a * 0.022, 0.1, 0.6)); velocity += Vector3(dir.x, 0, dir.z) * minf(a * 0.12, 4.0); tilt = clampf(dir.dot(global_basis.x) * a * 0.012, -0.2, 0.2); G.hud.damage_from(p); Sfx.ui("player_hurt", -2)
	if hp <= 0: die()
func die() -> void: dead = true; hp = 0; G.stats.deaths += 1; Sfx.ui("player_die"); G.main.player_died()
func revive(p: Vector3, r: float) -> void:
	dead = false
	hp = 100
	armor = maxf(armor, 30)
	global_position = p
	velocity = Vector3.ZERO
	yaw = r
	pitch = 0
	cam.rotation = Vector3.ZERO
	eye_h = 1.62
	for a in ["pistol", "shotgun", "arcgun"]:
		if have.has(a):
			ammo[a] = maxi(ammo[a], {"pistol": 45, "shotgun": 14, "arcgun": 50}[a])
	reset_physics_interpolation()
func _physics_process(dt: float) -> void:
	if G.in_cut or G.paused: return
	if dead: velocity.x *= 0.9; velocity.z *= 0.9; velocity.y -= 20 * dt; move_and_slide(); return
	rotation.y = yaw; var wish := basis * Vector3(axis(KEY_A, KEY_D), 0, axis(KEY_W, KEY_S)); if auto.has("move"): wish = auto.move
	if wish.length() > 1: wish = wish.normalized()
	var cr := Input.is_physical_key_pressed(KEY_C) or Input.is_physical_key_pressed(KEY_CTRL)
	if not cr and crouch > 0.5 and test_move(global_transform, Vector3.UP * 0.7): cr = true
	crouch = move_toward(crouch, 1.0 if cr else 0.0, dt * 6); cap.height = lerpf(1.78, 1.05, crouch); col.position.y = cap.height / 2
	var sp := 5.6; if Input.is_physical_key_pressed(KEY_SHIFT) and axis(KEY_W, KEY_S) < 0: sp = 7.8
	if cr: sp = 2.6
	if auto.has("speed"): sp = auto.speed
	var hv := Vector3(velocity.x, 0, velocity.z)
	if is_on_floor():
		hv = hv.lerp(wish * sp, clampf(dt * (12.0 if wish.length() > 0.1 else 10.0), 0, 1))
		if fall < -7.0:
			landk = clampf(-fall * 0.012, 0, 0.22)
			Sfx.ui("land", -4)
			if fall < -15.5:
				hurt((-fall - 15.5) * 9.0, global_position, Vector3.UP, "fall")
		elif fall < -3.0: landk = 0.04
		fall = 0; velocity.y = -0.1; air = 0
		if Input.is_physical_key_pressed(KEY_SPACE) or auto.has("jump"): velocity.y = 7.2; Sfx.ui("jump", -10); auto.erase("jump"); air = 1
	else: hv += wish * dt * 14.0; hv = hv.limit_length(maxf(sp, hv.length() - dt * 2)); velocity.y -= 20 * dt; fall = velocity.y; air += dt
	velocity.x = hv.x; velocity.z = hv.z; step_up(hv, dt); move_and_slide()
	for i in get_slide_collision_count(): var c := get_slide_collision(i); if c.get_collider() is RigidBody3D and not c.get_collider().freeze: c.get_collider().apply_central_impulse(-c.get_normal() * 1.5)
	var gs := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and gs > 0.6:
		step_d += gs * dt; if step_d > (2.15 if sp > 6 else 1.75): step_d = 0; var q := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.3, global_position + Vector3.DOWN * 0.5, 1)); var sf: String = q.collider.get_meta("surf", "concrete") if q else "concrete"; Sfx.ui("step_" + (sf if sf in ["metal", "snow", "tile"] else "concrete"), -15 if cr else -9, 0.1)
func step_up(hv: Vector3, dt: float) -> void:
	if not is_on_floor() or hv.length() < 0.4: return
	var m := hv * dt * 1.5; if not test_move(global_transform, m): return
	var up := global_transform; if test_move(up, Vector3.UP * 0.42): return
	up.origin.y += 0.42; if test_move(up, hv.normalized() * 0.22): return
	up.origin += hv.normalized() * 0.22; var c := KinematicCollision3D.new()
	if test_move(up, Vector3.DOWN * 0.46, c) and c.get_normal().y > 0.7: var dy := up.origin.y + c.get_travel().y - global_position.y; if dy > 0.03 and dy < 0.44: global_position.y += dy + 0.01; step_off -= dy
var eye_h := 1.62
func put_head() -> void: head.global_position = get_global_transform_interpolated().origin + Vector3.UP * eye_h; head.global_rotation = Vector3(0, yaw, 0)
func _process(dt: float) -> void:
	if G.paused: return
	trauma = maxf(0, trauma - dt * 1.7); hurt_t = maxf(0, hurt_t - dt * 1.8); landk = lerpf(landk, 0, dt * 9); kickp = lerpf(kickp, 0, dt * 9); tilt = lerpf(tilt, 0, dt * 5); recz = lerpf(recz, 0, dt * 12); recr = lerpf(recr, 0, dt * 10); sway = sway.lerp(Vector2.ZERO, dt * 8).limit_length(0.09); step_off = lerpf(step_off, 0, dt * 12)
	if G.in_cut: vm.visible = false; return
	vm.visible = true
	if dead: eye_h = lerpf(eye_h, 0.3, dt * 4); put_head(); cam.rotation.z = lerpf(cam.rotation.z, 0.7, dt * 3); vm.visible = false; return
	var gs := Vector2(velocity.x, velocity.z).length() if is_on_floor() else 0.0; bob += dt * gs * 1.75; var t := Time.get_ticks_msec() * 0.001; var ba := clampf(gs / 6.0, 0, 1.2)
	eye_h = lerpf(1.62, 0.92, crouch) + sin(bob * 2.0) * 0.028 * ba - landk + step_off; put_head(); var sh := trauma * trauma
	cam.rotation = Vector3(pitch + kickp + sh * 0.05 * sin(t * 47.0), sh * 0.05 * sin(t * 41.0 + 2.0), sh * 0.06 * sin(t * 53.0 + 1.0) + tilt + cos(bob) * 0.004 * ba - velocity.dot(global_basis.x) * 0.0022); cam.fov = lerpf(cam.fov, 78.0 + (6.0 if gs > 6.6 else 0.0), dt * 6)
	weapons(dt, t, ba); find_use(dt)
func find_use(dt: float) -> void:
	use_t = null; var bd := 0.86; var f := -cam.global_basis.z
	for n in get_tree().get_nodes_in_group("use"):
		var v: Vector3 = n.global_position - cam.global_position
		if v.length() < 2.4 and n.usable() and v.normalized().dot(f) > bd: use_t = n; bd = v.normalized().dot(f)
	G.hud.use_label(use_t.label() if use_t else "")
	if use_t and use_t.has_method("hold") and Input.is_physical_key_pressed(KEY_E): use_t.hold(dt)
func trig(b: MouseButton) -> bool: return (Input.is_mouse_button_pressed(b) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) or auto.has("f%d" % b)
func ray(dir: Vector3, dist := 90.0, mask := 1 | 4 | 8) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(cam.global_position, cam.global_position + dir * dist, mask); q.exclude = [get_rid()]; return get_world_3d().direct_space_state.intersect_ray(q)
func muzzle() -> Vector3: var n: Node3D = guns.get(cur); var m = n.find_child("muzzle", true, false) if n else null; return m.global_position if m else cam.global_position - cam.global_basis.z * 0.7 + cam.global_basis.x * 0.16 - cam.global_basis.y * 0.12
func hitscan(dir: Vector3, dmg: float, tr := true) -> bool:
	var r := ray(dir); var e: Vector3 = r.position if r else cam.global_position + dir * 90.0; if tr: Fx.tracer(muzzle(), e, Color(1, 0.85, 0.5, 0.55), 0.009, 0.05)
	if r.is_empty(): return false
	var c: Object = r.collider
	if c.has_method("hurt"):
		var src := "bullet"
		if c is Enemy and c.kind in ["soldier", "carrier"] and r.position.y > c.global_position.y + 1.45: dmg *= 2.2; src = "head"
		elif c is Enemy and c.kind != "drone" and r.position.y > c.global_position.y + c.d.h * 0.8: dmg *= 1.4
		c.hurt(dmg, r.position, dir, src); if c is Enemy or c is Boss: Fx.blood(r.position, r.normal, not (c is Enemy and c.kind == "soldier"), 0.8) if c.get_meta("surf") == "flesh" else Fx.impact(r.position, r.normal, "metal"); G.stats.hits += 1; return true
		Fx.impact(r.position, r.normal, c.get_meta("surf", "metal"), c if c is Node3D else null); return true
	Fx.impact(r.position, r.normal, c.get_meta("surf", "concrete"), c.get_parent() if c is AnimatableBody3D else null); return false
func rnd_dir(s: float) -> Vector3: var b := cam.global_basis; var a := randf() * TAU; var r := sqrt(randf()) * s; return (-b.z + b.x * cos(a) * r + b.y * sin(a) * r).normalized()
func recoil(p: float, z: float, r: float) -> void: kickp += p; recz += z; recr += r; pitch = minf(1.5, pitch + p * 0.25); yaw += randf_range(-1, 1) * p * 0.2
func mflash(col := Color(1, 0.75, 0.4), s := 0.34) -> void: var m := muzzle(); Fx.flash(m, col, 3.2, 9, 0.06); var c := Fx.parts(m, -cam.global_basis.z, {"n": 2, "life": 0.045, "v0": 0.1, "v1": 0.3, "g": 0.0, "size": s, "gc": [Color(col.r * 1.6, col.g * 1.6, col.b * 1.6, 1), Color(col.r, col.g, col.b, 0.4)]}); Fx.parts(m, -cam.global_basis.z, {"n": 3, "life": 0.7, "v0": 0.4, "v1": 1.4, "g": 0.6, "damp": 1.0, "size": 0.22, "smoke": true, "sc": [0.4, 1.6], "gc": [Color(0.6, 0.6, 0.6, 0.16), Color(0.6, 0.6, 0.6, 0)]})
func reload() -> void:
	if reloading > 0 or not cur in ["pistol", "shotgun"] or mag[cur] >= W[cur].mag or ammo[cur] <= 0 or want != "": return
	reloading = W[cur].rel; Sfx.ui("reload_" + cur, -3)
func throw_g() -> void: ammo.grenade -= 1; cd = 0.9; G.main.throw_grenade(cam.global_position - cam.global_basis.z * 0.5, -cam.global_basis.z * 14.0 + Vector3.UP * 3.2 + velocity * 0.4, 2.2, true); Sfx.ui("throw", -3); recz += 0.12
func weapons(dt: float, t: float, ba: float) -> void:
	cd -= dt; pump = maxf(0, pump - dt); swing = maxf(0, swing - dt * 3.0)
	if want != "":
		sw -= dt
		if sw <= 0:
			if cur != "": guns[cur].visible = false; last = cur
			cur = want; want = ""; guns[cur].visible = true; sw = 0.0; cd = 0.18; recz = 0.0; recr = -0.6
	if cur == "": return
	if cur in ["grenade", "mine"] and ammo[cur] <= 0 and want == "" and cd <= 0: var o := order(); if o.size(): select(o[mini(2, o.size() - 1)])
	var L := trig(MOUSE_BUTTON_LEFT); var R := trig(MOUSE_BUTTON_RIGHT); var w: Dictionary = W[cur]
	if reloading > 0:
		reloading -= dt
		if reloading <= 0:
			if cur == "pistol": var n := mini(w.mag - mag.pistol, ammo.pistol); mag.pistol += n; ammo.pistol -= n
			elif cur == "shotgun":
				mag.shotgun += 1
				ammo.shotgun -= 1
				if mag.shotgun < 6 and ammo.shotgun > 0 and not L:
					reloading = w.rel
					Sfx.ui("reload_shotgun", -3)
				else: Sfx.ui("pump", -2); pump = 0.35
	elif cd <= 0 and want == "":
		match cur:
			"crowbar":
				if L: cd = w.rate; swing = 1.0; swing_s = -swing_s; Sfx.ui("swing", -4); get_tree().create_timer(0.12).timeout.connect(melee)
			"pistol":
				if L or R:
					if mag.pistol <= 0: cd = 0.3; Sfx.ui("empty"); reload()
					else: cd = w.rate if L else 0.1; mag.pistol -= 1; G.stats.shots += 1; hitscan(rnd_dir(w.spr if L else 0.035), w.dmg); mflash(); recoil(0.018, 0.06, 0.22); Sfx.ui("pistol", -1)
			"shotgun":
				if L or R:
					var n := 2 if R and mag.shotgun >= 2 else 1
					if mag.shotgun <= 0: cd = 0.3; Sfx.ui("empty"); reload()
					else:
						cd = w.rate * (1.0 if n == 1 else 1.45)
						mag.shotgun -= n
						G.stats.shots += 1
						for i in 9 * n:
							hitscan(rnd_dir(w.spr * (1.0 if n == 1 else 1.5)), w.dmg, i % 3 == 0)
						mflash(Color(1, 0.7, 0.35), 0.6); recoil(0.06 * n, 0.16, 0.35); shake(0.22 * n); Sfx.ui("shotgun", 1); get_tree().create_timer(0.38).timeout.connect(func(): pump = 0.35; Sfx.ui("pump", -5))
			"arcgun":
				if R and ammo.arcgun >= 12:
					charge = minf(1.2, charge + dt)
					if int(t * 14) % 2 == 0:
						Fx.flash(muzzle(), Color(0.4, 0.8, 1), charge * 2.0, 5, 0.05)
				elif charge > 0:
					if charge > 0.5: ammo.arcgun -= 12; cd = 0.6; G.main.orb(muzzle(), -cam.global_basis.z * 15.0, 60.0 + charge * 60.0); recoil(0.05, 0.2, 0.3); Sfx.ui("orb", 0)
					charge = 0
				elif L:
					if ammo.arcgun <= 0: cd = 0.3; Sfx.ui("empty")
					else: cd = w.rate; ammo.arcgun -= 1 if Engine.get_physics_frames() % 2 == 0 else 0; zap(w.dmg)
			"grenade": if L: throw_g()
			"mine": if L: place_mine()
	pose(dt, t, ba)
func melee() -> void:
	if dead: return
	var r := ray(-cam.global_basis.z, 2.1)
	if r.is_empty():
		for a in [-0.25, 0.25]: r = ray((-cam.global_basis.z).rotated(Vector3.UP, a), 1.9); if r and r.collider is Enemy: break
	if r:
		var c: Object = r.collider
		shake(0.12)
		if c.has_method("hurt"):
			c.hurt(W.crowbar.dmg, r.position, -cam.global_basis.z, "melee")
			if c.get_meta("surf", "") == "flesh":
				Fx.blood(r.position, r.normal, true, 0.8)
				Sfx.at("flesh_hit", r.position, 2)
			else: Fx.impact(r.position, r.normal, c.get_meta("surf", "metal"))
		else: Fx.impact(r.position, r.normal, c.get_meta("surf", "concrete")); Sfx.at("clang", r.position, -2)
func zap(dmg: float) -> void:
	var r := ray(rnd_dir(0.012), 17.0); var e: Vector3 = r.position if r else cam.global_position - cam.global_basis.z * 17.0; Fx.arc(muzzle(), e, Color(0.4, 0.8, 1.0), 0.022, 0.08, 0.22); Fx.flash(e, Color(0.4, 0.8, 1), 1.6, 5, 0.07); recoil(0.002, 0.012, 0.0); if int(Time.get_ticks_msec() / 90) % 2 == 0: Sfx.ui("arc", -7, 0.15)
	if r:
		if r.collider.has_method("hurt"):
			r.collider.hurt(dmg, r.position, -cam.global_basis.z, "arc"); var n := 0
			for en in get_tree().get_nodes_in_group("enemy"):
				if en != r.collider and not en.dead and n < 2 and en.global_position.distance_to(r.position) < 5.0: n += 1; Fx.arc(e, en.global_position + Vector3.UP * en.get_meta("h"), Color(0.4, 0.8, 1), 0.014, 0.08, 0.3); en.hurt(dmg * 0.6, en.global_position, -cam.global_basis.z, "arc")
		elif randf() < 0.3: Fx.impact(r.position, r.normal, "metal")
func place_mine() -> void:
	var r := ray(-cam.global_basis.z, 2.6, 1); if r.is_empty(): cd = 0.3; return
	ammo.mine -= 1; cd = 0.8; G.main.place_mine(r.position, r.normal); Sfx.ui("mine_place"); recz += 0.1
func pose(dt: float, t: float, ba: float) -> void:
	var n: Node3D = guns[cur]; var base: Vector3 = {"crowbar": Vector3(0.30, -0.30, -0.52), "pistol": Vector3(0.20, -0.19, -0.46), "shotgun": Vector3(0.19, -0.21, -0.42), "arcgun": Vector3(0.22, -0.24, -0.46), "grenade": Vector3(0.24, -0.24, -0.45), "mine": Vector3(0.18, -0.26, -0.48)}[cur]
	var p := base + Vector3(cos(bob) * 0.012 * ba, -absf(sin(bob)) * 0.014 * ba + sin(t * 1.6) * 0.0025, 0) + Vector3(-sway.x, sway.y, 0) * 0.55; var rot := Vector3(-sway.y * 0.9, -sway.x * 0.9, cos(bob) * 0.012 * ba)
	p.z += recz; rot.x += recr * 0.45; p.y += recz * 0.12 - landk * 0.35
	if want != "": var k := 1.0 - sw / 0.2; p.y -= k * 0.35; rot.x -= k * 0.8
	if reloading > 0 and cur == "pistol": var k := sin(clampf(1.0 - reloading / W.pistol.rel, 0, 1) * PI); p.y -= k * 0.10; rot.x += k * 0.55; rot.z += k * 0.5
	elif reloading > 0 and cur == "shotgun": var k := absf(sin(reloading / W.shotgun.rel * PI)); p.y -= 0.03 + k * 0.02; rot.x += 0.25; rot.z += 0.55 + k * 0.08
	if cur == "crowbar": var s := sin(swing * PI) if swing > 0 else 0.0; var f := smoothstep(1.0, 0.55, swing) * s; rot += Vector3(-1.5 * f, 0.9 * f * swing_s, 0.5 * f * swing_s); p += Vector3(-0.16 * f, 0.06 * f, -0.2 * f)
	if charge > 0: p += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.004 * charge; p.z += charge * 0.05
	if air > 0.05: rot.x -= clampf(velocity.y * 0.008, -0.08, 0.08)
	var pz: Node3D = n.find_child("pump", true, false); if pz: pz.position.z = pz.get_meta("z0", pz.position.z) + sin(clampf(pump / 0.35, 0, 1) * PI) * 0.09; if not pz.has_meta("z0"): pz.set_meta("z0", pz.position.z)
	n.position = p; n.rotation = rot
