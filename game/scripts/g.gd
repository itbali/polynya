extends Node
# Глобальное состояние, настройки, сообщения.
signal radio(id)
signal objective(text)
signal event(id)
var player: Node3D
var level: Node3D
var hud: CanvasLayer
var main: Node
var cam: Camera3D
var in_cut := false
var paused := false
var sens := 1.0
var vol := 0.8
var quality := 2
var diff := 1
var args := {}
var stats := {"kills":0,"shots":0,"hits":0,"deaths":0,"time":0.0,"secrets":0}
var flags := {}
var grav := 1.0 # доля обычной тяжести: по ту сторону прыжок втрое выше
func set_grav(k: float) -> void:
	if is_equal_approx(k, grav): return
	grav = k; var w := get_tree().root.find_world_3d(); if w: PhysicsServer3D.area_set_param(w.space, PhysicsServer3D.AREA_PARAM_GRAVITY, 20.0 * k)
const L_STATIC := 1
const L_DYN := 2
func _init() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("="); args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	if OS.has_feature("web"):
		var q = JavaScriptBridge.eval("location.search.slice(1)")
		if q:
			for a in str(q).split("&"):
				var kv := a.split("="); args[kv[0]] = kv[1] if kv.size() > 1 else "1"
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if args.has("mute"): AudioServer.set_bus_mute(0, true)
	load_cfg()
func load_cfg() -> void:
	var c := ConfigFile.new()
	if c.load("user://cfg.ini") == OK:
		sens = c.get_value("o", "sens", 1.0); vol = c.get_value("o", "vol", 0.8); quality = c.get_value("o", "quality", 2); diff = c.get_value("o", "diff", 1)
	apply_cfg()
func save_cfg() -> void:
	var c := ConfigFile.new(); c.set_value("o", "sens", sens); c.set_value("o", "vol", vol); c.set_value("o", "quality", quality); c.set_value("o", "diff", diff); c.save("user://cfg.ini"); apply_cfg()
func apply_cfg() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(vol, 0.0001)) - 3.5)
	var vp := get_viewport()
	if vp: vp.scaling_3d_scale = [0.67, 0.85, 1.0][quality]; vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][quality]
func js(expr: String) -> void:
	if OS.has_feature("web"): JavaScriptBridge.eval(expr)
func state(k: String, v) -> void: js("window.GS=window.GS||{};window.GS['%s']=%s;" % [k, JSON.stringify(v)])
func dmg_mul() -> float: return [0.45, 0.8, 1.3][diff]
func do_radio(id: String) -> void: radio.emit(id)
func say_objective(t: String) -> void: objective.emit(t)
func fire(id: String) -> void:
	flags[id] = true; event.emit(id)
func shake(a: float, at = null) -> void:
	if player and player.has_method("shake"):
		var k := 1.0
		if at != null: k = clampf(1.0 - player.global_position.distance_to(at) / 28.0, 0.0, 1.0)
		player.shake(a * k)
