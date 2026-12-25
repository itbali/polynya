extends Node
# Проба переворота: одинаковые кадры до и после поворота мира должны совпасть (кроме неба). --act=ZS --fliptest=1 --out=папка
func _ready() -> void:
	var od: String = G.args.get("out", "/tmp"); var pl := G.player; G.main.mode = "snap"; G.in_cut = false; pl.set_physics_process(false); pl.god = true; pl.cam.current = true; G.main.hud.hud_on(false); var f := Flip.new(); G.main.add_child(f); f.set_process(false); f.set_physics_process(false); Flip.open(14.0, 0.0); G.main.dust.emitting = false
	var V := [[Vector3(800, 1.0, 20), 0.0, -0.05], [Vector3(792, 1.0, 30), 0.9, 0.05], [Vector3(806, 6.0, 12), 2.4, -0.3]]; var i := 0
	for v in V:
		for k in 2:
			if k == 0: pl.global_position = v[0]; pl.yaw = v[1]; pl.pitch = v[2]; pl.rotation.y = pl.yaw; pl.velocity = Vector3.ZERO; pl.flip_roll = 0.0
			else: f.turn(); pl.flip_roll = PI
			pl.reset_physics_interpolation(); G.level.update_vis(pl.global_position, true); for q in 20: await get_tree().process_frame
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/fl_%d_%s.jpg" % [od, i, "ab"[k]], 0.92)
		f.turn(true); i += 1
	get_tree().quit()
