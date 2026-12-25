class_name Hud extends CanvasLayer
# Интерфейс: пост-обработка, показатели костюма, прицел, субтитры, меню.
signal start_pressed
signal resume_pressed
signal restart_pressed
const AMB := Color(1.0, 0.72, 0.28); const ICE := Color(0.62, 0.86, 1.0)
var post: ColorRect; var pm: ShaderMaterial; var ui: Control; var root: Control; var f_num: Font; var f_txt: Font; var f_ttl: Font; var on := false
var hit_t := 0.0; var hit_k := false; var dmg_dirs: Array = []; var picks: Array = []; var use_s := ""; var use_h := 0.0; var bar_t := 0.0; var bar_k := ""; var tip_s := ""; var tip_t := 0.0; var obj_s := ""; var obj_t := 0.0; var save_t := 0.0; var boss: Node; var boss_a := 0.0; var sub_n := ""; var sub_s := ""; var sub_t := 0.0; var load_v := 0.0; var is_dead := false; var dead_t := 0.0; var letter := 0.0; var letter_w := 0.0; var fade := 1.0; var fade_w := 0.0; var fade_k := 1.0; var flash := 0.0; var eyes := 0.0; var title_a := 0.0; var title_w := 0.0; var title_s := ""; var title_s2 := ""; var pan_menu: Control; var pan_pause: Control; var pan_end: Control; var spread := 0.0; var hp_v := 100.0; var ar_v := 0.0; var skip_a := 0.0
func fnt(n: String) -> Font: return load("res://fonts/%s.ttf" % n)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; layer = 5; f_num = fnt("Oswald"); f_txt = fnt("Exo2"); f_ttl = fnt("Jura")
	var pl := CanvasLayer.new(); pl.layer = 1; add_child(pl); post = ColorRect.new(); post.set_anchors_preset(Control.PRESET_FULL_RECT); post.mouse_filter = Control.MOUSE_FILTER_IGNORE; pm = ShaderMaterial.new(); pm.shader = load("res://shaders/post.gdshader"); post.material = pm; pl.add_child(post)
	root = Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); ui = Control.new(); ui.set_anchors_preset(Control.PRESET_FULL_RECT); ui.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(ui); ui.draw.connect(paint)
	pan_menu = panel_menu(); pan_pause = panel_pause(); pan_end = panel_end()
func btn(t: String, cb: Callable, par: Control, big := false) -> Button:
	var b := Button.new(); b.text = t; b.add_theme_font_override("font", f_ttl); b.add_theme_font_size_override("font_size", 30 if big else 22); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.focus_mode = Control.FOCUS_NONE
	for s in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new(); sb.bg_color = Color(0.5, 0.75, 1, {"normal": 0.0, "hover": 0.10, "pressed": 0.2}[s]); sb.border_width_left = 3; sb.border_color = Color(1, 0.72, 0.28, {"normal": 0.0, "hover": 1.0, "pressed": 1.0}[s]); sb.content_margin_left = 18; sb.content_margin_right = 26; sb.content_margin_top = 7; sb.content_margin_bottom = 7; b.add_theme_stylebox_override(s, sb)
	b.add_theme_color_override("font_color", Color(0.82, 0.9, 0.96)); b.add_theme_color_override("font_hover_color", Color(1, 0.95, 0.85)); b.pressed.connect(func(): Sfx.ui("ui", -6); cb.call()); b.mouse_entered.connect(func(): Sfx.ui("ui_h", -16)); par.add_child(b); return b
func lab(t: String, s: int, c: Color, par: Control, f: Font = null) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_override("font", f if f else f_txt); l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", c); par.add_child(l); return l
func base(dark: float) -> Control:
	var c := ColorRect.new(); c.color = Color(0.01, 0.02, 0.035, dark); c.set_anchors_preset(Control.PRESET_FULL_RECT); c.visible = false; root.add_child(c); return c
func col(par: Control, x: float, y: float) -> VBoxContainer: var v := VBoxContainer.new(); v.anchor_left = 0; v.anchor_top = y; v.anchor_bottom = y; v.offset_left = x; v.add_theme_constant_override("separation", 6); par.add_child(v); return v
func slider(par: Control, t: String, a: float, b: float, v: float, cb: Callable) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); par.add_child(h); var l := lab(t, 18, Color(0.7, 0.8, 0.88), h); l.custom_minimum_size.x = 190; var s := HSlider.new(); s.min_value = a; s.max_value = b; s.step = 0.05; s.value = v; s.custom_minimum_size = Vector2(230, 24); s.focus_mode = Control.FOCUS_NONE; s.value_changed.connect(func(x): cb.call(x); G.save_cfg()); h.add_child(s)
func choice(par: Control, t: String, names: Array, v: int, cb: Callable) -> void:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); par.add_child(h); var l := lab(t, 18, Color(0.7, 0.8, 0.88), h); l.custom_minimum_size.x = 190; var b: Button; var st := [v]; b = btn(names[v], func(): st[0] = (st[0] + 1) % names.size(); b.text = names[st[0]]; cb.call(st[0]); G.save_cfg(), h); b.add_theme_font_size_override("font_size", 18)
func settings(v: Control) -> void:
	choice(v, "Сложность", ["Лёгкая", "Обычная", "Тяжёлая"], G.diff, func(x): G.diff = x); choice(v, "Качество", ["Низкое", "Среднее", "Высокое"], G.quality, func(x): G.quality = x); slider(v, "Мышь", 0.2, 3.0, G.sens, func(x): G.sens = x); slider(v, "Громкость", 0.0, 1.0, G.vol, func(x): G.vol = x)
func panel_menu() -> Control:
	var c := base(0.0); var v := col(c, 110, 0.24); lab("ПОЛЫНЬЯ", 104, Color(0.93, 0.97, 1), v, f_ttl); lab("Полярная станция. Одна смена. Одна дверь, которую нельзя было открывать.", 20, Color(0.66, 0.8, 0.9), v); var s := Control.new(); s.custom_minimum_size.y = 26; v.add_child(s); btn("НАЧАТЬ", func(): start_pressed.emit(), v, true); var s2 := Control.new(); s2.custom_minimum_size.y = 14; v.add_child(s2); settings(v)
	var h := Label.new(); h.text = "WASD — движение     мышь — обзор и стрельба     1–6 — оружие     E — действие     R — перезарядка     G — граната     F — фонарик"; h.add_theme_font_override("font", f_txt); h.add_theme_font_size_override("font_size", 16); h.add_theme_color_override("font_color", Color(0.55, 0.68, 0.78)); h.anchor_top = 1; h.anchor_bottom = 1; h.offset_left = 114; h.offset_top = -56; c.add_child(h); return c
func panel_pause() -> Control: var c := base(0.72); var v := col(c, 110, 0.26); lab("ПАУЗА", 64, Color(0.93, 0.97, 1), v, f_ttl); btn("ПРОДОЛЖИТЬ", func(): resume_pressed.emit(), v, true); btn("НАЧАТЬ ЗАНОВО", func(): restart_pressed.emit(), v); settings(v); return c
func panel_end() -> Control: var c := base(0.0); return c
func menu(s: bool) -> void: pan_menu.visible = s; if s: fade_w = 0.0; fade_k = 0.8
func pause(s: bool) -> void: pan_pause.visible = s
func loading(v: float) -> void: load_v = v
func show_boss(b: Node) -> void: boss = b
func hud_on(s: bool) -> void: on = s; if s: letter_w = 0.0; fade_w = 0.0; fade_k = 1.5
func finale() -> void:
	pan_end.visible = true; for k in pan_end.get_children(): k.queue_free()
	pan_end.color = Color(0, 0.01, 0.02, 0.55); var v := col(pan_end, 110, 0.2); lab("ПОЛЫНЬЯ", 84, Color(0.93, 0.97, 1), v, f_ttl); lab("Портал закрыт. Пока закрыт.", 22, AMB, v); var s := G.stats; var acc: float = 100.0 * s.hits / maxf(1, s.shots); lab("\nВремя            %d:%02d\nУничтожено       %d\nСмертей          %d\nПопаданий на выстрел  %.1f\n" % [int(s.time) / 60, int(s.time) % 60, s.kills, s.deaths, acc / 100.0], 22, Color(0.75, 0.86, 0.94), v); btn("ИГРАТЬ СНОВА", func(): restart_pressed.emit(), v, true)
func hitmark(k: bool) -> void: hit_t = 1.0; hit_k = k; if k: Sfx.ui("kill", -10) 
func pick(t: String) -> void: picks.push_front([t, 3.0]); if picks.size() > 5: picks.pop_back()
func tip(t: String) -> void: tip_s = t; tip_t = 7.0
func use_label(t: String) -> void: use_s = t
func objective(t: String) -> void: if t != "" and t != obj_s: obj_s = t; obj_t = 7.0
func saved() -> void: save_t = 3.0
func damage_from(p: Vector3) -> void: dmg_dirs.append([p, 1.2]); if dmg_dirs.size() > 6: dmg_dirs.pop_front()
func weapon_bar(k: String) -> void: bar_k = k; bar_t = 2.2
func sub(n: String, t: String, d: float) -> void: sub_n = n; sub_s = t; sub_t = d
func title(a: String, b := "") -> void: title_s = a; title_s2 = b; title_w = 1.0 if a != "" else 0.0
func dead(s: bool) -> void: is_dead = s; dead_t = 0; fade_w = 0.0; fade_k = 1.2; if not s: fade = 1.0
func _process(dt: float) -> void:
	hit_t = maxf(0, hit_t - dt * 5); tip_t -= dt; obj_t -= dt; save_t -= dt; bar_t -= dt; sub_t -= dt; letter = move_toward(letter, letter_w, dt * 1.6); fade = move_toward(fade, fade_w, dt * fade_k); flash = lerpf(flash, 0, clampf(dt * 2.2, 0, 1)); title_a = move_toward(title_a, title_w, dt * 0.8); use_h = move_toward(use_h, 1.0 if use_s != "" else 0.0, dt * 8); boss_a = move_toward(boss_a, 1.0 if boss else 0.0, dt)
	for p in picks: p[1] -= dt
	picks = picks.filter(func(p): return p[1] > 0)
	for d in dmg_dirs: d[1] -= dt
	dmg_dirs = dmg_dirs.filter(func(d): return d[1] > 0)
	if is_dead: dead_t += dt; if dead_t > 1.6: fade_w = 1.0
	var pl: Node = G.player
	if pl: hp_v = lerpf(hp_v, pl.hp, clampf(dt * 10, 0, 1)); ar_v = lerpf(ar_v, pl.armor, clampf(dt * 10, 0, 1)); pm.set_shader_parameter("hurt", clampf(pl.hurt_t * 0.8, 0, 1) if not G.in_cut else 0.0); pm.set_shader_parameter("low", clampf(1.0 - pl.hp / 32.0, 0, 1) if on else 0.0); spread = lerpf(spread, clampf(Vector2(pl.velocity.x, pl.velocity.z).length() * 0.8, 0, 6) + pl.recr * 18.0, clampf(dt * 14, 0, 1))
	pm.set_shader_parameter("letter", letter); pm.set_shader_parameter("fade", fade); pm.set_shader_parameter("flash", flash); pm.set_shader_parameter("eyes", eyes); ui.queue_redraw()
func txt(f: Font, p: Vector2, s: String, z: int, c: Color, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	ui.draw_string(f, p + Vector2(1.5, 1.5), s, al, w, z, Color(0, 0, 0, c.a * 0.7)); ui.draw_string(f, p, s, al, w, z, c)
func panel(r: Rect2, a := 0.42) -> void: ui.draw_rect(r, Color(0.02, 0.04, 0.06, a)); ui.draw_rect(Rect2(r.position, Vector2(3, r.size.y)), Color(AMB.r, AMB.g, AMB.b, 0.8))
func icon_cross(c: Vector2, s: float, k: Color) -> void: ui.draw_rect(Rect2(c - Vector2(s, s / 3), Vector2(s * 2, s * 0.667)), k); ui.draw_rect(Rect2(c - Vector2(s / 3, s), Vector2(s * 0.667, s * 2)), k)
func paint() -> void:
	var S := ui.size; var C := S / 2
	if load_v >= 0: ui.draw_rect(Rect2(Vector2.ZERO, S), Color(0.008, 0.014, 0.022)); txt(f_ttl, Vector2(0, C.y - 10), "ПОЛЫНЬЯ", 78, Color(0.9, 0.96, 1), HORIZONTAL_ALIGNMENT_CENTER, S.x); ui.draw_rect(Rect2(C.x - 180, C.y + 40, 360, 3), Color(1, 1, 1, 0.12)); ui.draw_rect(Rect2(C.x - 180, C.y + 40, 360 * load_v, 3), AMB); txt(f_txt, Vector2(0, C.y + 74), "Прогреваю станцию…", 17, Color(0.6, 0.72, 0.82), HORIZONTAL_ALIGNMENT_CENTER, S.x); return
	if title_a > 0: var a := title_a; txt(f_ttl, Vector2(0, S.y * 0.46), title_s, 92, Color(0.94, 0.98, 1, a), HORIZONTAL_ALIGNMENT_CENTER, S.x); txt(f_txt, Vector2(0, S.y * 0.46 + 46), title_s2, 21, Color(0.75, 0.86, 0.95, a), HORIZONTAL_ALIGNMENT_CENTER, S.x)
	if sub_t > 0 and sub_s != "": draw_sub(S)
	if G.in_cut and not G.paused and skip_a > 0: txt(f_txt, Vector2(S.x - 330, S.y - 26), "Пробел — пропустить сцену", 15, Color(1, 1, 1, 0.45), HORIZONTAL_ALIGNMENT_RIGHT, 300)
	if not on or G.player == null: return
	var pl: Player = G.player
	if is_dead: txt(f_ttl, Vector2(0, C.y), "СИГНАЛ КОСТЮМА ПОТЕРЯН", 46, Color(1, 0.35, 0.25, clampf(dead_t, 0, 1)), HORIZONTAL_ALIGNMENT_CENTER, S.x); return
	# прицел
	var k := Color(0.9, 0.97, 1, 0.85); var g := 5.0 + spread; if pl.cur == "shotgun": ui.draw_arc(C, 17 + spread, 0, TAU, 40, Color(k.r, k.g, k.b, 0.55), 1.5, true); ui.draw_circle(C, 1.5, k)
	elif pl.cur == "arcgun":
		ui.draw_arc(C, 11 + spread, -0.7, 0.7, 12, k, 1.8, true)
		ui.draw_arc(C, 11 + spread, PI - 0.7, PI + 0.7, 12, k, 1.8, true)
		ui.draw_circle(C, 1.5, k)
		if pl.charge > 0:
			ui.draw_arc(C, 20, -PI / 2, -PI / 2 + TAU * minf(1, pl.charge / 1.2), 40, ICE, 3, true)
	elif pl.cur in ["crowbar", "grenade", "mine", ""]: ui.draw_circle(C, 2.0, k)
	else: for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]: ui.draw_line(C + d * g, C + d * (g + 7), k, 1.8, true)
	if hit_t > 0: var hc := Color(1, 0.25, 0.15, hit_t) if hit_k else Color(1, 1, 1, hit_t); for d in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: ui.draw_line(C + d * 8, C + d * (15 if not hit_k else 19), hc, 2.2, true)
	for d in dmg_dirs:
		var v: Vector3 = pl.global_basis.inverse() * (d[0] - pl.global_position); var an := atan2(v.x, -v.z) - PI / 2; ui.draw_arc(C, 120, an - 0.28, an + 0.28, 16, Color(1, 0.2, 0.1, d[1] * 0.7), 7, true)
	# костюм
	var y := S.y - 86; var low := pl.hp < 30; var hc := Color(1, 0.3, 0.2) if low else AMB; panel(Rect2(40, y, 330, 52)); icon_cross(Vector2(66, y + 26), 11, hc); txt(f_num, Vector2(88, y + 38), str(ceili(pl.hp)), 34, hc); bar(Rect2(146, y + 23, 74, 7), hp_v / 100.0, hc); shield_ic(Vector2(246, y + 26), ICE); txt(f_num, Vector2(264, y + 38), str(ceili(pl.armor)), 34, ICE); bar(Rect2(312, y + 23, 46, 7), ar_v / 100.0, ICE)
	if pl.flash.visible: txt(f_txt, Vector2(44, y - 10), "ФОНАРИК", 13, Color(1, 1, 1, 0.5))
	# боезапас
	if pl.cur != "" and pl.cur != "crowbar":
		var a1 := ""; var a2 := ""; if pl.mag.has(pl.cur): a1 = str(pl.mag[pl.cur]); a2 = str(pl.ammo[pl.cur])
		else: a1 = str(pl.ammo[pl.cur])
		panel(Rect2(S.x - 250, y, 210, 52)); txt(f_num, Vector2(S.x - 240, y + 39), a1, 38, Color(1, 0.35, 0.2) if a1 == "0" else AMB, HORIZONTAL_ALIGNMENT_RIGHT, 80); if a2 != "": txt(f_num, Vector2(S.x - 148, y + 38), "/ " + a2, 24, Color(AMB.r, AMB.g, AMB.b, 0.65))
		if pl.reloading > 0: txt(f_txt, Vector2(S.x - 250, y - 10), "ПЕРЕЗАРЯДКА", 13, Color(1, 1, 1, 0.6), HORIZONTAL_ALIGNMENT_RIGHT, 208)
	if pl.have.has("grenade") and pl.ammo.grenade > 0 and pl.cur != "grenade": txt(f_txt, Vector2(S.x - 250, y + 74), "G  граната × %d" % pl.ammo.grenade, 14, Color(1, 1, 1, 0.55), HORIZONTAL_ALIGNMENT_RIGHT, 208)
	if bar_t > 0:
		var ord: Array = pl.order(); var by := 34.0 if boss == null else 104.0; var x := C.x - ord.size() * 74; var a := clampf(bar_t * 2, 0, 1)
		for w in ord:
			var se: bool = w == bar_k
			ui.draw_rect(Rect2(x, by, 142, 40), Color(0.02, 0.04, 0.06, 0.55 * a))
			if se:
				ui.draw_rect(Rect2(x, by + 37, 142, 3), Color(AMB.r, AMB.g, AMB.b, a))
			txt(f_txt, Vector2(x + 10, by + 26), "%d  %s" % [Player.W[w].slot, Player.W[w].name], 17, Color(1, 0.9, 0.75, a) if se else Color(0.7, 0.8, 0.88, a * 0.7)); x += 148
	var py := S.y * 0.6
	for p in picks: txt(f_txt, Vector2(S.x - 440, py), p[0], 18, Color(1, 0.9, 0.7, clampf(p[1], 0, 1)), HORIZONTAL_ALIGNMENT_RIGHT, 400); py += 26
	if use_h > 0.05: var s := use_s; if s != "": var w := f_txt.get_string_size(s, 0, -1, 18).x + 62; panel(Rect2(C.x - w / 2, C.y + 62, w, 36), 0.55 * use_h); txt(f_num, Vector2(C.x - w / 2 + 16, C.y + 88), "E", 22, AMB); txt(f_txt, Vector2(C.x - w / 2 + 44, C.y + 87), s, 18, Color(0.95, 0.98, 1, use_h))
	if tip_t > 0: txt(f_txt, Vector2(0, S.y * 0.62), tip_s, 19, Color(0.9, 0.96, 1, clampf(tip_t, 0, 1)), HORIZONTAL_ALIGNMENT_CENTER, S.x)
	if obj_t > 0: var a := clampf(obj_t, 0, 1); panel(Rect2(40, 40, f_txt.get_string_size(obj_s, 0, -1, 19).x + 36, 38), 0.42 * a); txt(f_txt, Vector2(58, 66), obj_s, 19, Color(0.92, 0.97, 1, a))
	if save_t > 0: txt(f_txt, Vector2(58, 104), "Контрольная точка", 15, Color(ICE.r, ICE.g, ICE.b, clampf(save_t, 0, 1)))
	if boss_a > 0 and boss: var bw := minf(720, S.x * 0.6); var r := Rect2(C.x - bw / 2, 58, bw, 9); txt(f_ttl, Vector2(0, 46), "ПРИВРАТНИК", 24, Color(0.9, 0.95, 1, boss_a), HORIZONTAL_ALIGNMENT_CENTER, S.x); ui.draw_rect(r.grow(2), Color(0, 0, 0, 0.55)); ui.draw_rect(Rect2(r.position, Vector2(bw * clampf(boss.hp / boss.hp_max, 0, 1), 9)), Color(1, 0.3, 0.2) if boss.shield <= 0 else Color(0.35, 0.6, 0.85)); if boss.shield > 0: txt(f_txt, Vector2(0, 88), "ЩИТ АКТИВЕН — РАЗРЯДИТЕ КАТУШКУ", 14, Color(ICE.r, ICE.g, ICE.b, 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.005)), HORIZONTAL_ALIGNMENT_CENTER, S.x)
func bar(r: Rect2, v: float, c: Color) -> void: ui.draw_rect(r, Color(1, 1, 1, 0.12)); ui.draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(v, 0, 1), r.size.y)), c)
func shield_ic(c: Vector2, k: Color) -> void: ui.draw_colored_polygon(PackedVector2Array([c + Vector2(-9, -9), c + Vector2(0, -13), c + Vector2(9, -9), c + Vector2(8, 3), c + Vector2(0, 12), c + Vector2(-8, 3)]), k)
func draw_sub(S: Vector2) -> void:
	var a := clampf(sub_t * 3, 0, 1); var words := sub_s.split(" "); var lines: Array = [""]; var mw := minf(900, S.x * 0.7)
	for w in words:
		var c: String = (lines[-1] + " " + w).strip_edges()
		if f_txt.get_string_size(c, 0, -1, 22).x > mw:
			lines.append(w)
		else: lines[-1] = c
	var y := S.y * (0.92 if letter < 0.5 else 0.945) - 118 * (0.0 if letter > 0.5 else 1.0) - lines.size() * 28 + 28
	if sub_n != "": txt(f_txt, Vector2(0, y - 28), sub_n, 15, Color(AMB.r, AMB.g, AMB.b, a), HORIZONTAL_ALIGNMENT_CENTER, S.x)
	for l in lines: txt(f_txt, Vector2(0, y), l, 22, Color(0.96, 0.98, 1, a), HORIZONTAL_ALIGNMENT_CENTER, S.x); y += 28
