class_name Flip extends Node
# Переворот мира. Геометрия стоит на месте, пока игрок не перелетел нейтральную плоскость y = N; тогда всё, кроме игрока, поворачивается
# на 180° вокруг горизонтальной оси X, лежащей в этой плоскости. Картинка в этот миг не меняется: камера получает крен π и плавно его теряет.
static var on := false # мир сейчас перевёрнут
static var N := 21.0; static var cz := 0.0; static var live := false # live — глава с переворотом
const REACH := 12.0 # на таком расстоянии от плоскости тяжесть уже полная
var roll := 0.0; var cool := 0.0; var count := 0
signal flipped(up: bool)
static func F(p: Vector3) -> Vector3: return Vector3(p.x, 2.0 * N - p.y, 2.0 * cz - p.z) # точка мира <-> точка главы
static func W(p: Vector3) -> Vector3: return F(p) if on else p # из координат главы в мировые (и обратно: отображение само себе обратное)
static func D(d: Vector3) -> Vector3: return Vector3(d.x, -d.y, -d.z) if on else d
static func WT(t: Transform3D) -> Transform3D: return X() * t if on else t
static func X() -> Transform3D: return Transform3D(Basis(Vector3(1, 0, 0), Vector3(0, -1, 0), Vector3(0, 0, -1)), Vector3(0, 2.0 * N, 2.0 * cz))
static func side(p: Vector3) -> int: return 1 if W(p).y > N else 0 # на какой стороне живёт точка: 0 — город, 1 — океан
static func grav(y: float) -> float: return clampf(pow(absf(N - y) / REACH, 1.25), 0.03, 1.0) # y — мировая высота; игрок всегда ниже плоскости
static func open(n: float, z: float) -> void: N = n; cz = z; on = false; live = true; RenderingServer.global_shader_parameter_set("flp", Vector4(0, 2.0 * n, 2.0 * z, 0)); G.level.transform = Transform3D.IDENTITY
static func shut() -> void:
	live = false; on = false; RenderingServer.global_shader_parameter_set("flp", Vector4.ZERO); if G.level: G.level.transform = Transform3D.IDENTITY
func _physics_process(_dt: float) -> void:
	if not live or G.paused: return
	var p := G.player; if p == null: return
	if G.in_cut or p.dead: G.grav = 1.0 if p.dead else G.grav; return
	G.grav = grav(p.global_position.y + 0.9)
	if p.global_position.y + 1.62 > N and p.velocity.y > 0.0 and cool <= 0.0: turn()
func _process(dt: float) -> void:
	cool = maxf(0.0, cool - dt)
	if roll != 0.0: roll = move_toward(roll, 0.0, dt * (0.9 + absf(sin(roll)) * 3.4)); G.player.flip_roll = roll
func turn(quiet := false) -> void: # перевернуть мир вокруг игрока
	var p := G.player; var x := X(); var eye: Vector3 = p.global_position + Vector3.UP * p.eye_h; on = not on; count += 1; cool = 0.5
	RenderingServer.global_shader_parameter_set("flp", Vector4(1.0 if on else 0.0, 2.0 * N, 2.0 * cz, 0))
	G.level.transform = x if on else Transform3D.IDENTITY; G.level.reset_physics_interpolation()
	for c in G.level.get_children(): if c is RigidBody3D: c.freeze = true
	for s in G.main.shots: s.v = Vector3(s.v.x, -s.v.y, -s.v.z)
	for s in G.main.pools: s.p = F(s.p)
	for s in G.main.mines: s.p = F(s.p)
	G.main.safe_p = p.global_position; G.main.safe_t = 1.0
	for c in G.main.get_children(): # пятна, гильзы, тела и прочее, что лежит не в уровне
		if not c is Node3D or c == G.level or c == p or c == G.main.cut or c is NavigationRegion3D or c.is_in_group("noflip"): continue
		if c is RigidBody3D: c.freeze = true
		c.global_transform = x * c.global_transform; c.reset_physics_interpolation()
	if not quiet: # глаза остаются в той же точке, ноги уходят на другую сторону
		p.global_position = F(eye) - Vector3.UP * p.eye_h; p.velocity = Vector3(p.velocity.x, -p.velocity.y, -p.velocity.z); p.yaw = wrapf(PI - p.yaw, -PI, PI); p.pitch = -p.pitch; p.rotation.y = p.yaw; p.fall = 0.0; p.reset_physics_interpolation(); roll = PI * (1.0 if randf() < 0.5 else -1.0) if absf(roll) < 0.01 else roll; p.flip_roll = roll
		Sfx.ui("flip", -4, 0.04); G.hud.flash = 0.10; G.player.shake(0.25)
	for e in get_tree().get_nodes_in_group("enemy"): mind(e)
	G.main.nav_side(on); G.level.update_vis(p.global_position, true); flipped.emit(on)
static func mind(e: Node) -> void: # существа другой стороны замирают: игрок для них на потолке
	if e is Node3D and not e.has_meta("both"): e.process_mode = Node.PROCESS_MODE_INHERIT if side(e.global_position) == int(on) else Node.PROCESS_MODE_DISABLED
