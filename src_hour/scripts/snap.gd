extends Node
# Съёмка контрольных кадров: snap=<json>, out=<папка>
func _ready() -> void:
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(G.args.snap)); var pl: Player = G.player; var od: String = G.args.get("out", "/tmp"); G.main.mode = "snap"; G.in_cut = false; pl.set_physics_process(false); pl.god = true; pl.collision_layer = 0; pl.cam.current = true
	for s in L:
		pl.global_position = Vector3(s.p[0], s.p[1], s.p[2]); pl.yaw = deg_to_rad(s.get("yaw", 0.0)); pl.rotation.y = pl.yaw; pl.pitch = deg_to_rad(s.get("pitch", 0.0)); pl.reset_physics_interpolation(); G.level.cur = "Z0" if s.p[0] < 200 else "ZX"; G.level.update_vis(pl.global_position, true)
		if s.has("force"): G.level.force_vis = s.force; G.level.update_vis(pl.global_position, true)
		if s.has("give"):
			if s.give in ["grenade", "mine"]: pl.ammo[s.give] = 3; pl.have[s.give] = true
			else: pl.give(s.give)
			pl.select(s.give); pl._process(0.3); pl._process(0.1)
		if s.has("spawn"):
			for e in s.spawn: var en = G.level.spawn_at(e[0], Vector3(e[1], e[2], e[3])); en.rotation.y = deg_to_rad(e[4]); en.alert = false
		pl.flash.visible = s.get("flash", false); G.main.hud.hud_on(s.get("hud", false))
		for i in int(s.get("f", 14)): await get_tree().process_frame
		if s.has("fire"): pl.auto["f1"] = true; await get_tree().create_timer(s.fire).timeout
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); im.save_png("%s/%s.png" % [od, s.n]); pl.auto.erase("f1")
	get_tree().quit()
