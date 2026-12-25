class_name Player extends CharacterBody3D
# Игрок: движение, костюм, оружие.
const W := {
	"crowbar": {"slot": 1, "name": "Монтировка", "rate": 0.42, "dmg": 22, "mag": 0},
	"pistol": {"slot": 2, "name": "ПСС-9", "rate": 0.16, "dmg": 13, "mag": 15, "rel": 1.35, "spr": 0.008, "max": 150},
	"shotgun": {"slot": 3, "name": "Кедр", "rate": 0.85, "dmg": 9, "mag": 6, "rel": 0.55, "spr": 0.055, "max": 48},
	"arcgun": {"slot": 4, "name": "Ольха", "rate": 0.07, "dmg": 5, "mag": 0, "max": 120},
	"grenade": {"slot": 5, "name": "Граната", "rate": 0.9, "dmg": 120, "mag": 0, "max": 9},
	"mine": {"slot": 6, "name": "Мина", "rate": 0.8, "dmg": 150, "mag": 0, "max": 6},
	"rifle": {"slot": 7, "name": "Граб", "rate": 0.115, "dmg": 15, "mag": 30, "rel": 2.0, "spr": 0.013, "max": 180},
	"zev": {"slot": 8, "name": "Зев", "rate": 0.44, "dmg": 34, "mag": 0, "max": 16},
	"wrench": {"slot": 1, "name": "Ключ", "rate": 0.46, "dmg": 24, "mag": 0}}
const MELEE := ["crowbar", "wrench"]; const LATE := ["rifle", "zev", "wrench"] # LATE: модели приезжают вместе с новыми главами
var hp := 100.0; var armor := 25.0; var suited := true; var nag := 0.0; var dead := false; var god := false
var have := {}; var ammo := {"pistol": 0, "shotgun": 0, "arcgun": 0, "grenade": 0, "mine": 0, "rifle": 0, "zev": 0}; var mag := {"pistol": 0, "shotgun": 0, "rifle": 0}; var stripped := false; var flip_roll := 0.0; var lamp := false; var wade := 0.0; var roll := 0.0; var zoom := 0.0; var regen := 0.0
var cur := ""; var cd := 0.0; var reloading := 0.0; var pump := 0.0; var want := ""; var sw := 0.0; var up := 0.0; var last := ""
var cam: Camera3D; var head: Node3D; var vm: Node3D; var arms: Arms; var guns := {}; var flash: Torch; var col: CollisionShape3D; var cap: CapsuleShape3D
var yaw := 0.0; var pitch := 0.0; var trauma := 0.0; var bob := 0.0; var kick := Vector3.ZERO; var kickp := 0.0; var sway := Vector2.ZERO; var crouch := 0.0; var step_d := 0.0; var fall := 0.0; var landk := 0.0; var recz := 0.0; var recr := 0.0; var hurt_t := 0.0; var beam_t := 0.0; var use_t: Node; var charge := 0.0; var swing := 0.0; var swing_s := 1.0; var tilt := 0.0; var air := 0.0; var auto := {}; var step_off := 0.0
func _ready() -> void:
	add_to_group("hurt"); set_meta("h", 1.0); set_meta("surf", "flesh"); collision_layer = 2; collision_mask = 1 | 4 | 8 | 16; cap = CapsuleShape3D.new(); cap.radius = 0.34; cap.height = 1.78; col = CollisionShape3D.new(); col.shape = cap; col.position.y = 0.89; add_child(col); floor_snap_length = 0.35; floor_max_angle = deg_to_rad(50)
	head = Node3D.new(); head.top_level = true; head.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(head); head.global_position = global_position + Vector3.UP * eye_h; cam = Camera3D.new(); cam.fov = 78; cam.near = 0.04; cam.far = 440; head.add_child(cam); G.cam = cam; vm = Node3D.new(); cam.add_child(vm)
	flash = Torch.new(); flash.position = Vector3(0.18, -0.12, 0.05); cam.add_child(flash)
	for k in W: if not k in LATE: mk_gun(k)
	arms = Arms.new(); vm.add_child(arms); vm_layer.call_deferred()
func mk_gun(k: String) -> void:
	if guns.has(k) or not ResourceLoader.exists("res://models/vm_%s.glb" % k): return
	var n := Ent.model("vm_" + k, global_position); n.visible = false; vm.add_child(n); guns[k] = n
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = 0; mi.layers = 16 if dkl else 8
		for i in mi.mesh.get_surface_count(): var q = mi.get_surface_override_material(i); if q is ShaderMaterial: q.set_shader_parameter("vm", 1.0)
func axis(a: Key, b: Key) -> float: return float(Input.is_physical_key_pressed(b)) - float(Input.is_physical_key_pressed(a))
func _unhandled_input(ev: InputEvent) -> void:
	if G.in_cut or dead or G.paused: return
	if ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s: float = 0.0021 * G.sens * lerpf(1.0, 0.30, zoom); var r: Vector2 = ev.screen_relative
		if r.length() > 700: return
		yaw -= r.x * s; pitch = clampf(pitch - r.y * s, -1.5, 1.5); sway += r * 0.00035
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP: cycle(-1)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: cycle(1)
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8:
				for k in W: if W[k].slot == ev.physical_keycode - KEY_0: select(k)
			KEY_Q: if last != "": select(last)
			KEY_R: reload()
			KEY_F: if suited or lamp: flash.visible = not flash.visible; Sfx.ui("flashlight", -4)
			KEY_E: if use_t and use_t.usable(): arms.gesture("press", 0.55); use_t.use()
			KEY_G: if ammo.grenade > 0 and cd <= 0: throw_g()
func shake(a: float) -> void: trauma = minf(1.6, trauma + a)
func set_suit(on: bool) -> void: suited = on; arms.suit_on(on); G.hud.suit = on; if not on: flash.visible = false
func give(k: String) -> bool:
	if not suited and not stripped: # без костюма наружу нельзя: сначала «Панцирь»
		if G.stats.time > nag: nag = G.stats.time + 5.0; G.hud.tip("Сначала наденьте костюм — он в нише у стены")
		return false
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
	mk_gun(k); if not guns.has(k): return false
	have[k] = true; if k == "pistol": mag.pistol = 15; ammo.pistol += 15
	elif k == "shotgun": mag.shotgun = 6; ammo.shotgun += 6
	elif k == "arcgun": ammo.arcgun += 60
	elif k == "rifle": mag.rifle = 30; ammo.rifle += 60
	elif k == "zev": ammo.zev = 16
	Sfx.ui("weapon"); G.hud.pick(Ent.WEP[k]); G.hud.tip({"crowbar": "ЛКМ — удар. Разбейте доски на двери", "pistol": "ЛКМ — выстрел,  R — перезарядка,  F — фонарик", "shotgun": "ЛКМ — выстрел,  ПКМ — дуплет", "arcgun": "ЛКМ — цепная молния,  ПКМ — накопить шаровой разряд", "rifle": "ЛКМ — очередь,  ПКМ — прицел: точный тяжёлый выстрел", "zev": "ЛКМ — едкий шар,  ПКМ — накопить большой ком.  Заряд отрастает сам", "wrench": "ЛКМ — удар. Со спины валит с одного раза"}[k]); select(k); G.fire("got_" + k); return true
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
	mk_gun(k); want = k; sw = 0.2; reloading = 0; charge = 0; Sfx.ui("switch", -8); G.hud.weapon_bar(k)
var hits_by := {}
func hurt(a: float, p: Vector3, dir: Vector3, src := "") -> void:
	if dead or god or G.in_cut or G.flags.has("won"): return
	if G.args.has("auto"): var st := get_stack(); var k: String = src + "@" + (st[1].source.get_file() + ":" + st[1].function if st.size() > 1 else ""); hits_by[k] = int(hits_by.get(k, 0)) + int(a)
	if armor > 0 and src != "fall": var ab := minf(armor, a * 0.6); armor -= ab; a -= ab * 0.85
	if armor > 0 and armor < 1: armor = 0
	if a > 2 and armor <= 0 and hp > 0 and src != "fall": suit("k_armor", 90.0)
	if hp >= 50 and hp - a < 50 and hp - a > 25: suit("k_med", 60.0)
	elif hp >= 25 and hp - a < 25 and hp - a > 0: suit("k_low", 40.0)
	elif src == "fall" and hp - a > 0: suit("k_fall", 60.0)
	hp -= a; hurt_t = 1.0; shake(clampf(a * 0.022, 0.1, 0.6)); velocity += Vector3(dir.x, 0, dir.z) * minf(a * 0.12, 4.0); tilt = clampf(dir.dot(global_basis.x) * a * 0.012, -0.2, 0.2); G.hud.damage_from(p); Sfx.ui("player_hurt", -2)
	if hp <= 0: die()
var suit_t := {}
func suit(id: String, cool := 45.0) -> void: # голос костюма: молчит, пока говорят люди
	if G.stats.time < suit_t.get(id, 0.0) or Sfx.voice.playing or Sfx.voice3.playing or G.main.radio_t > 0.2: return
	suit_t[id] = G.stats.time + cool; Sfx.say(id, -3.0)
func eject(big: bool) -> void:
	var b := cam.global_basis; Fx.casing(cam.global_position - b.z * 0.42 + b.x * 0.13 - b.y * 0.10, b.x * randf_range(1.6, 2.4) + b.y * randf_range(1.4, 2.2) + b.z * randf_range(-0.2, 0.6) + velocity * 0.7, big)
func die() -> void: dead = true; hp = 0; G.stats.deaths += 1; Sfx.ui("player_die"); G.main.player_died()
func revive(p: Vector3, r: float) -> void:
	dead = false
	hp = 100
	armor = maxf(armor, 50) if suited else 0.0
	global_position = p
	velocity = Vector3.ZERO
	yaw = r
	pitch = 0
	cam.rotation = Vector3.ZERO
	eye_h = 1.62
	for a in ["pistol", "shotgun", "arcgun", "rifle", "zev"]:
		if have.has(a) and not stripped:
			ammo[a] = maxi(ammo[a], {"pistol": 45, "shotgun": 14, "arcgun": 50, "rifle": 60, "zev": 16}[a])
	reset_physics_interpolation()
var hang := 0.0
func _physics_process(dt: float) -> void:
	if G.in_cut or G.paused: return
	if dead: velocity.x *= 0.9; velocity.z *= 0.9; velocity.y -= 20 * G.grav * dt; move_and_slide(); return
	rotation.y = yaw; var wish := basis * Vector3(axis(KEY_A, KEY_D), 0, axis(KEY_W, KEY_S)); if auto.has("move"): wish = auto.move
	if wish.length() > 1: wish = wish.normalized()
	var cr := Input.is_physical_key_pressed(KEY_C) or Input.is_physical_key_pressed(KEY_CTRL)
	if not cr and crouch > 0.5 and test_move(global_transform, Vector3.UP * 0.7): cr = true
	crouch = move_toward(crouch, 1.0 if cr else 0.0, dt * 6); cap.height = lerpf(1.78, 1.05, crouch); col.position.y = cap.height / 2
	var sp := 5.6; if Input.is_physical_key_pressed(KEY_SHIFT) and axis(KEY_W, KEY_S) < 0: sp = 7.8
	if cr: sp = 2.6
	elif zoom > 0.3: sp = 3.2
	if auto.has("speed"): sp = auto.speed
	if wade > 0.0: sp *= 0.55 # по пояс в воде
	var hv := Vector3(velocity.x, 0, velocity.z)
	if is_on_floor():
		hv = hv.lerp(wish * sp, clampf(dt * (12.0 if wish.length() > 0.1 else 10.0), 0, 1))
		if fall < -7.0:
			landk = clampf(-fall * 0.012, 0, 0.22)
			Sfx.ui("land", -4)
			if fall < -15.5 and G.grav > 0.9:
				hurt(minf((-fall - 15.5) * 9.0, 55.0 if Flip.live else 9999.0), global_position, Vector3.UP, "fall")
		elif fall < -3.0: landk = 0.04
		fall = 0; velocity.y = -0.1; air = 0
		if Input.is_physical_key_pressed(KEY_SPACE) or auto.has("jump"): velocity.y = 7.2 if wade <= 0.0 else 5.4; Sfx.ui("jump", -10); auto.erase("jump"); air = 1
	else:
		var h0 := hv.length(); hv += wish * dt * 14.0; hv = hv.limit_length(maxf(sp, (h0 if Flip.live else hv.length()) - dt * 2)); var ry := get_real_velocity().y; if velocity.y < -5.0 and ry > -0.5 and air > 0.1: velocity.y = -2.0 # зажат между камнями или на спине зверя: скорость не копится
		velocity.y -= 20 * G.grav * dt; fall = maxf(velocity.y, ry - 40.0 * G.grav * dt); air += dt
		hang = hang + dt if air > 0.4 and absf(ry) < 0.7 and velocity.y < -1.0 else maxf(0.0, hang - dt)
		if hang > 0.35: # висит, упираясь в крутую стену: отталкиваем, а если щель с двух сторон — даём прыгнуть
			var aw := Vector3.ZERO; for i in get_slide_collision_count(): aw += get_slide_collision(i).get_normal() * Vector3(1, 0, 1)
			if G.args.has("hangp") and hang < 0.35 + dt * 1.01: print("ВИСИТ ", G.level.cur, " ", global_position.snapped(Vector3.ONE * 0.1), " от стены ", aw.snapped(Vector3.ONE * 0.01), " vy ", snappedf(velocity.y, 0.1), " ry ", snappedf(ry, 0.01), " грав ", snappedf(G.grav, 0.01), " о ", get_slide_collision(0).get_collider() if get_slide_collision_count() else null)
			if aw.length() > 0.3: hv = aw.limit_length(1.0) * 3.4
			hang = minf(hang, 0.8)
			if Input.is_physical_key_pressed(KEY_SPACE) or auto.has("jump"): velocity.y = 5.6; auto.erase("jump"); hang = 0.0
	velocity.x = hv.x; velocity.z = hv.z; step_up(hv, dt); move_and_slide()
	for i in get_slide_collision_count(): var c := get_slide_collision(i); if c.get_collider() is RigidBody3D and not c.get_collider().freeze: c.get_collider().apply_central_impulse(-c.get_normal() * 1.5)
	var gs := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and gs > 0.6:
		step_d += gs * dt; if step_d > (2.15 if sp > 6 else 1.75): step_d = 0; var q := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.3, global_position + Vector3.DOWN * 0.5, 1)); var sf: String = q.collider.get_meta("surf", "concrete") if q else "concrete"; foot(sf, cr)
func foot(sf: String, cr: bool) -> void: # шаг: по воде — плеск
	if wade <= 0.0: Sfx.ui("step_" + (sf if sf in ["metal", "snow", "tile"] else "concrete"), -15 if cr else -9, 0.1); return
	Sfx.ui("swim_%d" % randi_range(1, 2) if Sfx.bank.has("swim_1") else "splash", -14, 0.2); Fx.parts(global_position + Vector3.UP * 0.9, Vector3.UP, {"n": 8, "life": 0.6, "v0": 0.6, "v1": 2.4, "spread": 55.0, "r": 0.4, "size": 0.05, "gc": [Color(0.5, 0.65, 0.7, 0.7), Color(0.4, 0.5, 0.6, 0)]})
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
	flash_tick(dt)
	if G.in_cut: vm.visible = arms.scene; return
	vm.visible = true
	if dead: eye_h = lerpf(eye_h, 0.3, dt * 4); put_head(); cam.rotation.z = lerpf(cam.rotation.z, 0.7, dt * 3); vm.visible = false; return
	var gs := Vector2(velocity.x, velocity.z).length() if is_on_floor() else 0.0; bob += dt * gs * 1.75; var t := Time.get_ticks_msec() * 0.001; var ba := clampf(gs / 6.0, 0, 1.2)
	eye_h = lerpf(1.62, 0.92, crouch) + sin(bob * 2.0) * 0.028 * ba - landk + step_off; put_head(); var sh := trauma * trauma
	cam.rotation = Vector3(pitch + kickp + sh * 0.05 * sin(t * 47.0), sh * 0.05 * sin(t * 41.0 + 2.0), sh * 0.06 * sin(t * 53.0 + 1.0) + tilt + roll + flip_roll + cos(bob) * 0.004 * ba - velocity.dot(global_basis.x) * 0.0022); zoom = move_toward(zoom, 1.0 if cur == "rifle" and want == "" and reloading <= 0 and trig(MOUSE_BUTTON_RIGHT) else 0.0, dt * 5.5); cam.fov = lerpf(cam.fov, 78.0 + (6.0 if gs > 6.6 else 0.0), minf(1.0, dt * 6)) if zoom <= 0.0 else lerpf(78.0, 24.0, smoothstep(0.0, 1.0, zoom)); vm.visible = zoom < 0.75; if zoom > 0.3: cam.rotation += Vector3(sin(t * 1.7), cos(t * 1.1), 0) * 0.0011
	weapons(dt, t, ba); find_use(dt)
func find_use(dt: float) -> void:
	use_t = null; var bd := 0.86; var f := -cam.global_basis.z
	for n in get_tree().get_nodes_in_group("use"):
		var v: Vector3 = (n.aim_at() if n.has_method("aim_at") else n.global_position) - cam.global_position
		if v.length() < (3.4 if n.has_method("aim_at") else 2.4) and n.usable() and v.normalized().dot(f) > bd: use_t = n; bd = v.normalized().dot(f)
	G.hud.use_label(use_t.label() if use_t else "")
	if use_t and use_t.has_method("hold") and Input.is_physical_key_pressed(KEY_E): use_t.hold(dt)
func trig(b: MouseButton) -> bool: return (Input.is_mouse_button_pressed(b) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) or auto.has("f%d" % b)
var dk := 0.0; var dkl := false
func vm_layer() -> void: for mi in vm.find_children("*", "MeshInstance3D", true, false): mi.layers = 16 if dkl else 8
var dk_t := 0.0; var dk_n := 0
func flash_tick(dt: float, c: Node3D = cam) -> void:
	dk = G.level.dark_at(c.global_position) if G.level else 0.0; RenderingServer.global_shader_parameter_set("dk_cam", dk)
	if (dk > 0.5) != dkl: dkl = dk > 0.5; vm_layer()
	if flash.visible: flash.tick(dt, c, [get_rid()]); dk_t = 0.0
	elif dk > 0.8 and c == cam and not G.in_cut and suited: # подсказка про фонарик, если в темноте стоят без света
		dk_t += dt
		if dk_t > 1.6 and dk_n < 4: dk_n += 1; dk_t = -25.0; G.hud.tip("Темно. Включите фонарик — F")
func ray(dir: Vector3, dist := 90.0, mask := 1 | 4 | 8) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(cam.global_position, cam.global_position + dir * dist, mask); q.exclude = [get_rid()]; return get_world_3d().direct_space_state.intersect_ray(q)
func muzzle() -> Vector3: var n: Node3D = guns.get(cur); var m = n.find_child("muzzle", true, false) if n else null; return m.global_position if m else cam.global_position - cam.global_basis.z * 0.7 + cam.global_basis.x * 0.16 - cam.global_basis.y * 0.12
func hitscan(dir: Vector3, dmg: float, tr := true) -> bool:
	var r := ray(dir); var e: Vector3 = r.position if r else cam.global_position + dir * 90.0; if tr: Fx.tracer(muzzle(), e, Color(1, 0.85, 0.5, 0.55), 0.009, 0.05)
	if r.is_empty(): return false
	var c: Object = r.collider
	if c.has_method("hurt"):
		var src := "bullet"
		if c is Enemy and c.kind in ["soldier", "carrier", "heavy"] and r.position.y > c.global_position.y + 1.45: dmg *= 2.2 if c.kind != "heavy" else 1.4; src = "head"
		elif c is Enemy and not c.fly and r.position.y > c.global_position.y + c.d.h * 0.8: dmg *= 1.4
		c.hurt(dmg, r.position, dir, src); if c is Enemy or c is Boss: Fx.blood(r.position, r.normal, not (c is Enemy and c.man()), 0.8) if c.get_meta("surf") == "flesh" else Fx.impact(r.position, r.normal, "metal"); shot_hit(); return true
		Fx.impact(r.position, r.normal, c.get_meta("surf", "metal"), c if c is Node3D else null); return true
	Fx.impact(r.position, r.normal, c.get_meta("surf", "concrete"), c if c is AnimatableBody3D else null); return false
var hit_shot := -1
func shot_hit() -> void: # один выстрел — не больше одного попадания, сколько бы дробин ни долетело
	if hit_shot != G.stats.shots: hit_shot = G.stats.shots; G.stats.hits += 1
func rnd_dir(s: float) -> Vector3: var b := cam.global_basis; var a := randf() * TAU; var r := sqrt(randf()) * s; return (-b.z + b.x * cos(a) * r + b.y * sin(a) * r).normalized()
func recoil(p: float, z: float, r: float) -> void: kickp += p; recz += z; recr += r; pitch = minf(1.5, pitch + p * 0.25); yaw += randf_range(-1, 1) * p * 0.2
func mflash(col := Color(1, 0.75, 0.4), s := 0.34) -> void: var m := muzzle(); Fx.flash(m, col, 3.2, 9, 0.06); var c := Fx.parts(m, -cam.global_basis.z, {"n": 2, "life": 0.045, "v0": 0.1, "v1": 0.3, "g": 0.0, "size": s, "gc": [Color(col.r * 1.6, col.g * 1.6, col.b * 1.6, 1), Color(col.r, col.g, col.b, 0.4)]}); Fx.parts(m, -cam.global_basis.z, {"n": 3, "life": 0.7, "v0": 0.4, "v1": 1.4, "g": 0.6, "damp": 1.0, "size": 0.22, "smoke": true, "sc": [0.4, 1.6], "gc": [Color(0.6, 0.6, 0.6, 0.16), Color(0.6, 0.6, 0.6, 0)]})
func reload() -> void:
	if reloading > 0 or not mag.has(cur) or mag[cur] >= W[cur].mag or ammo[cur] <= 0 or want != "": return
	reloading = W[cur].rel; Sfx.ui("reload_" + cur, -3)
func throw_g() -> void: ammo.grenade -= 1; cd = 0.9; G.main.throw_grenade(cam.global_position - cam.global_basis.z * 0.5, -cam.global_basis.z * 14.0 + Vector3.UP * 3.2 + velocity * 0.4, 2.2, true); Sfx.ui("throw", -3); arms.throw("grenade" if cur == "grenade" else "")
var shots0 := 0
func weapons(dt: float, t: float, ba: float) -> void:
	if G.stats.shots != shots0: shots0 = G.stats.shots; G.level.noise(global_position, 38.0 if cur != "zev" else 14.0, cur != "zev")
	if have.has("zev") and ammo.zev < W.zev.max: regen -= dt; if regen <= 0: regen = 0.5; ammo.zev += 1
	cd -= dt; up = maxf(0.0, up - dt / 0.22); pump = maxf(0, pump - dt); swing = maxf(0, swing - dt * 3.0)
	if want != "":
		sw -= dt
		if sw <= 0:
			if cur != "": guns[cur].visible = false; last = cur
			cur = want; want = ""; guns[cur].visible = true; sw = 0.0; up = 1.0; cd = 0.18; recz = 0.0; recr = -0.12
	if cur == "": arms.idle(dt); return
	if cur in ["grenade", "mine"] and ammo[cur] <= 0 and want == "" and cd <= 0: var o := order(); if o.size(): select(o[mini(2, o.size() - 1)])
	var L := trig(MOUSE_BUTTON_LEFT); var R := trig(MOUSE_BUTTON_RIGHT); var w: Dictionary = W[cur]
	if reloading > 0:
		reloading -= dt
		if reloading <= 0:
			if cur in ["pistol", "rifle"]: var n := mini(w.mag - mag[cur], ammo[cur]); mag[cur] += n; ammo[cur] -= n
			elif cur == "shotgun":
				mag.shotgun += 1
				ammo.shotgun -= 1
				if mag.shotgun < 6 and ammo.shotgun > 0 and not L:
					reloading = w.rel
					Sfx.ui("reload_shotgun", -3)
				else: Sfx.ui("pump", -2); pump = 0.35
	elif cd <= 0 and want == "":
		match cur:
			"crowbar", "wrench":
				if L: cd = w.rate; swing = 1.0; swing_s = -swing_s; Sfx.ui("swing", -4); get_tree().create_timer(0.12).timeout.connect(melee)
			"pistol":
				if L or R:
					if mag.pistol <= 0: cd = 0.3; Sfx.ui("empty"); reload()
					else: cd = w.rate if L else 0.1; mag.pistol -= 1; G.stats.shots += 1; hitscan(rnd_dir(w.spr if L else 0.035), w.dmg); arms.fire("pistol"); mflash(); recoil(0.018, 0.06, 0.22); eject(false); Sfx.ui("pistol", -1)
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
						arms.fire("shotgun"); mflash(Color(1, 0.7, 0.35), 0.6); recoil(0.06 * n, 0.16, 0.35); shake(0.22 * n); Sfx.ui("shotgun", 1); get_tree().create_timer(0.38).timeout.connect(func(): pump = 0.35; Sfx.ui("pump", -5); if not dead and cur == "shotgun": eject(true))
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
					else: arms.trg = 1.0; cd = w.rate; ammo.arcgun -= 1 if Engine.get_physics_frames() % 2 == 0 else 0; zap(w.dmg)
			"rifle":
				if L:
					if mag.rifle <= 0: cd = 0.3; Sfx.ui("empty"); reload()
					elif zoom > 0.8: cd = 0.36; mag.rifle -= 1; G.stats.shots += 1; hitscan(rnd_dir(0.0006), 46.0, false); recoil(0.030, 0.05, 0.1); shake(0.10); Sfx.ui("rifle_far", 1)
					else: cd = w.rate; mag.rifle -= 1; G.stats.shots += 1; hitscan(rnd_dir(w.spr * (1.0 + minf(recr, 0.6) * 1.4)), w.dmg); arms.fire("rifle"); mflash(Color(1, 0.78, 0.45), 0.42); recoil(0.0125, 0.035, 0.12); eject(false); Sfx.ui("rifle", -1)
			"zev":
				if R and ammo.zev >= 6:
					charge = minf(1.2, charge + dt); regen = 0.6
					if int(t * 12) % 2 == 0: Fx.flash(muzzle(), Color(0.5, 1, 0.2), charge * 1.8, 5, 0.05)
				elif charge > 0:
					if charge > 0.45: ammo.zev -= 6; cd = 0.7; regen = 1.3; G.stats.shots += 1; G.main.spit(muzzle(), -cam.global_basis.z * 17.0 + Vector3.UP * 1.6, 60.0 + charge * 45.0, true); recoil(0.06, 0.24, 0.35); shake(0.18); Sfx.ui("zev_big", 1)
					charge = 0
				elif L:
					if ammo.zev <= 0: cd = 0.35; Sfx.ui("zev_dry", -4)
					else: cd = w.rate; ammo.zev -= 1; regen = 1.1; G.stats.shots += 1; G.main.spit(muzzle(), -cam.global_basis.z * 23.0 + Vector3.UP * 1.3, w.dmg, false); arms.trg = 1.0; recoil(0.022, 0.13, 0.22); Sfx.ui("zev", -1)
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
			c.hurt(W[cur].dmg, r.position, -cam.global_basis.z, "melee")
			if c.get_meta("surf", "") == "flesh":
				Fx.blood(r.position, r.normal, true, 0.8)
				Sfx.at("flesh_hit", r.position, 2)
			elif not c is Ent.Barricade: Fx.impact(r.position, r.normal, c.get_meta("surf", "metal"), c if c is Node3D else null)
		else: Fx.impact(r.position, r.normal, c.get_meta("surf", "concrete"), c if c is AnimatableBody3D else null); Sfx.at("clang", r.position, -2)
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
	ammo.mine -= 1; cd = 0.8; G.main.place_mine(r.position, r.normal); Sfx.ui("mine_place"); arms.throw("mine")
func pose(dt: float, t: float, ba: float) -> void:
	var n: Node3D = guns[cur]; var base: Vector3 = {"crowbar": Vector3(0.30, -0.30, -0.52), "pistol": Vector3(0.20, -0.165, -0.40), "shotgun": Vector3(0.24, -0.19, -0.40), "arcgun": Vector3(0.29, -0.235, -0.36), "grenade": Vector3(0.24, -0.24, -0.45), "mine": Vector3(0.18, -0.26, -0.48), "rifle": Vector3(0.215, -0.205, -0.36), "zev": Vector3(0.27, -0.25, -0.42), "wrench": Vector3(0.30, -0.30, -0.52)}[cur]
	var p := base + Vector3(cos(bob) * 0.012 * ba, -absf(sin(bob)) * 0.014 * ba + sin(t * 1.6) * 0.0025, 0) + Vector3(-sway.x, sway.y, 0) * 0.55; var rot := Vector3(-sway.y * 0.9, -sway.x * 0.9, cos(bob) * 0.012 * ba)
	rot += {"arcgun": Vector3(0.05, 0.13, -0.06), "shotgun": Vector3(0.03, 0.10, -0.05), "pistol": Vector3(0.02, 0.07, -0.03), "rifle": Vector3(0.025, 0.085, -0.04), "zev": Vector3(0.04, 0.12, -0.05)}.get(cur, Vector3.ZERO)
	p.z += recz; rot.x += recr * 0.45; p.y += recz * 0.12 - landk * 0.35
	var low := up * up; if want != "": low = maxf(low, 1.0 - sw / 0.2)
	if low > 0.0: p.y -= low * 0.35; rot.x -= low * 0.8 # убрать вниз и поднять новое из-под кадра
	var gp := arms.gun_pose(cur, self); p += gp[0]; rot += gp[1]
	if zoom > 0.0: var zk := smoothstep(0.0, 1.0, zoom); p = p.lerp(Vector3(0.0, -0.098, -0.30), zk); rot = rot.lerp(Vector3.ZERO, zk)
	if cur in MELEE and swing > 0: # замах, удар, возврат — вокруг локтя, чтобы край рукава не выезжал в кадр
		var u := 1.0 - swing; var k := -0.28 * smoothstep(0.0, 0.14, u) if u < 0.14 else (lerpf(-0.28, 1.0, smoothstep(0.14, 0.38, u)) if u < 0.38 else 1.0 - smoothstep(0.38, 1.0, u)); var R := Vector3(-0.86 * k, (0.46 if swing_s > 0 else 0.24) * k, (0.40 if swing_s > 0 else -0.30) * k); var el := Vector3(0.05, -0.20, 0.30)
		rot += R; p += el - Basis.from_euler(R) * el + (Vector3(0.02, 0.21, -0.16) if swing_s > 0 else Vector3(-0.05, 0.13, -0.18)) * maxf(k, 0.0)
	if charge > 0: p += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.004 * charge; p.z += charge * 0.05
	if air > 0.05: rot.x -= clampf(velocity.y * 0.008, -0.08, 0.08)
	var pz: Node3D = n.find_child("pump", true, false); if pz: pz.position.z = pz.get_meta("z0", pz.position.z) + sin(clampf(pump / 0.35, 0, 1) * PI) * 0.09; if not pz.has_meta("z0"): pz.set_meta("z0", pz.position.z)
	n.position = p; n.rotation = rot; arms.drive(cur, n, self, dt)
