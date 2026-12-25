extends Node3D
# Сборка игры: загрузка, ход раунда, снаряды, контрольные точки.
const CP := {"Z1": [Vector3(0, 0, -10), 0.0], "Z2": [Vector3(15, 0, -27.6), -90.0], "Z3": [Vector3(30, 0, -35.6), 0.0], "Z4": [Vector3(30, -4, -57), 0.0], "Z5": [Vector3(13, -9, -74), 90.0], "Z6": [Vector3(-4, -9, -87), 0.0], "Z7": [Vector3(-4, -9, -129), 0.0], "Z8": [Vector3(-4, -9, -138), 0.0]}
const EXPO := {"Z0": 4.0, "Z1": 4.6, "Z2": 2.9, "Z3": 3.2, "Z4": 1.7, "Z5": 3.4, "Z6": 3.8, "Z7": 3.6, "Z8": 4.0, "Z9": 3.3, "ZS": 2.9, "ZX": 2.5, "ZA": 4.4, "ZB": 2.7, "ZC": 5.6, "ZD": 3.0, "ZE": 4.0, "ZT": 3.4, "ZU": 3.4, "ZV": 3.4, "ZO": 3.2, "ZG": 3.3, "ZI": 3.3, "ZH": 3.4}
const OBJ := {"Z0": "Выберитесь из технического поста", "Z1": "Найдите путь к лаборатории", "Z2": "Снимите блокировку с дальней двери", "Z3": "Спуститесь в машинный зал", "Z4": "Запустите три насоса, чтобы открыть склад", "Z5": "Пробейтесь через склад", "Z6": "Перейдите ледяной разлом", "Z7": "Подготовьтесь и войдите в портальный зал", "Z8": "Закройте портал", "Z9": "Зажгите замки той стороны", "ZS": "Дождитесь вертолёта"}
const AMB := {"Z9": "beyond", "ZS": "wind", "ZX": "wind", "Z6": "cave", "Z4": "hall", "Z8": "hall", "ZA": "ship", "ZB": "ship", "ZC": "engine", "ZD": "ship", "ZE": "sea", "ZT": "wind", "ZU": "base", "ZV": "base", "ZO": "sea", "ZG": "beyond", "ZI": "beyond", "ZH": "hall"}
# главы после портала: сценарий, где начинается, куда смотрит герой, имя на экране загрузки, вступление
const CH := {"Z9": ["start9", 0.0, "ПО ТУ СТОРОНУ", "arrive", "beyond"], "ZS": ["startx", 20.0, "ПОВЕРХНОСТЬ", "rise", "wind"], "ZA": ["startZA", -90.0, "ЛЕДОКОЛ", "brig", "ship"], "ZT": ["startt", -55.0, "ПОСЁЛОК", "yard", "wind"], "ZG": ["start6", 0.0, "ПРИВРАТНИК", "door6", "beyond"]}
const NEXT := {"Z9": "ZS", "ZS": "ZA", "ZA": "ZT", "ZT": "ZG"}; const OUT := {"Z9": "leave", "ZS": "outro", "ZA": "town", "ZT": "gates", "ZG": "end6"} # что дальше и чем кончается глава
func act_new(z: String) -> Node: return {"Z9": Abyss, "ZS": Surface, "ZA": Ship, "ZT": Town, "ZG": Keeper}[z].new()
const RADIO := {
	"r_suit": ["ВЕРА · ГРОМКАЯ СВЯЗЬ", "Лёша! Если слышишь меня, надевай костюм! Он в нише, у стены. Температура падает, без него ты замёрзнешь!"],
	"r_start": ["ВЕРА", "Лёша, ты живой? Датчики костюма ожили… Слушай меня: портал пробило, станция теряет тепло. Возьми монтировку и выбивай дверь."],
	"r_corridor": ["ВЕРА", "Осторожно, в коридоре что-то двигается. Это не наши. Пистолет должен быть у охраны, дальше по коридору."],
	"r_misha": ["ВЕРА", "Господи, Миша! Вот откуда берутся носители. Клещи садятся на голову. Лёша, не подпускай их близко!"],
	"r_lab": ["ВЕРА", "Лаборатория… Они держали образцы в капсулах. Капсулы пустые. Пульт блокировки у дальней стены."],
	"r_tunnel": ["ВЕРА", "Техническая лестница ведёт к машинному залу. Там крупные твари, они бьют волной — не стой на месте."],
	"r_hall": ["ВЕРА", "Без охлаждения портал не погасить. Запусти все три насоса, тогда откроется склад."],
	"r_pumps": ["ВЕРА", "Давление есть! Склад открыт. Лёш… на внешнем канале кто-то говорит. Это не спасатели."],
	"r_ware": ["НЕИЗВЕСТНЫЙ", "Группа «Полюс», приказ прежний: свидетелей не оставлять. Объект нужен целым."],
	"r_clear": ["ВЕРА", "Они пришли зачищать, а не спасать. Дальше разлом. Мост держится, но не задерживайся."],
	"r_cave": ["ВЕРА", "Под тобой двести метров воды и льда. Ищи разрядник «Ольха» — группа Седова пошла с ним к порталу и не вернулась."],
	"r_airlock": ["ВЕРА", "Это последний шлюз. Заряди костюм, собери всё. За дверью то, ради чего нас сюда прислали."],
	"r_boss": ["ВЕРА", "Его держит поле портала! Разряжай катушки — щит спадёт на несколько секунд. Бей, пока он открыт!"],
	"r_half": ["ВЕРА", "Работает! Он теряет связь с той стороной. Ещё катушку!"],
	"log1": ["ЗАПИСЬ · СЕДОВ, 14 ДЕКАБРЯ", "Журнал Седова, четырнадцатое декабря. Портал держится уже одиннадцать секунд. За ним океан, но без воды. И кристаллы растут нам навстречу."],
	"log2": ["ЗАПИСЬ · ГАВРИЛОВ, НОЧНАЯ СМЕНА", "Ночная смена, техник Гаврилов. Насосы греются, а давление падает. По трубам кто-то ходит. Доложил начальству, велели не выдумывать."],
	"log3": ["ЗАПИСЬ · РУДНЕВА, ГРУППА СЕДОВА", "Привал у разлома. «Ольха» работает. Если копить заряд, выходит шар, и он сметает всю стаю разом. Седов торопит. Говорит, портал нас ждёт."],
	"log4": ["ЗАПИСЬ · СЕДОВ, ПОСЛЕДНЯЯ", "Он не нападает. Он закрывает дверь с той стороны, а мы всё время её открываем. Если он выйдет к нам, значит, держать её больше некому."],
	"r_locks": ["ВЕРА", "Привратник держал дверь на трёх замках. Теперь они погасли, и весь этот океан летит к нам. Зажги их заново!"],
	"log5": ["ЗАПИСЬ · РУДНЕВА, ТА СТОРОНА", "Руднева. Мы прошли насквозь. Здесь дно, а вся вода висит наверху. Кристаллы откликаются на костюм: стоишь рядом, и они разгораются. Седов говорит, это не руины. Это замки."],
	"r_lock1": ["ВЕРА", "Есть! Портал у нас сжался на треть. Ещё два!"],
	"r_lock2": ["ВЕРА", "Второй! Последний сигнал идёт сверху, с каменных столбов. Прыгай, там всё легче!"],
	"r_lock3": ["ВЕРА", "Всё, дверь закрывается! Беги к кольцу! Лёша, бегом!"],
	"r_late": ["ВЕРА", "Тридцать секунд! Вода уже падает!"],
	"r_pole": ["НЕИЗВЕСТНЫЙ", "Он вышел из воды. Взять живым. Если не получится, хотя бы костюм."],
	"r_jam": ["ВЕРА", "Пилот меня не слышит! «Полюс» глушит связь, их антенна во дворе станции. Сломай её!"],
	"r_jam2": ["ВЕРА", "Связь есть! Теперь маяк. Включи его у мачты, иначе в этой метели тебя не найдут."],
	"r_beacon": ["ВЕРА", "Он видит маяк! Полторы минуты, Лёша. Продержись!"],
	"r_cat": ["ВЕРА", "Вездеход! Пулемёт на крыше! Бей по бочкам сзади, там топливо!"],
	"r_catdead": ["ВЕРА", "Горит! Вертолёт садится. Беги к нему, скорее!"],
	"r_brig": ["ВЕРА · ВНУТРЕННЯЯ СВЯЗЬ", "Лёша, слышишь? Это Вера. Я тоже на корабле, заперлась в рубке. Сейчас открою тебе камеру. Костюм унесли в лабораторию, на вторую палубу. Иди тихо: в трюме часовые."],
	"r_hold": ["ВЕРА", "У них фонари, но в тени тебя не видно. И не беги: по железу слышен каждый шаг."],
	"r_spotted": ["НЕИЗВЕСТНЫЙ", "Объект вышел из камеры. Найти. Живым."],
	"r_lab4": ["ВЕРА", "Лаборатория за этой дверью. Костюм на стойке у стены. И не трогай то, что шевелится."],
	"r_suit1": ["ВЕРА", "Сигнал костюма есть! На столе живая железа, они называют её «Зев». Бери. Другого оружия здесь нет."],
	"o_lab1": ["НЕИЗВЕСТНЫЙ", "Вот вы где. Не волнуйтесь, мы только посмотрим, на что вы способны вместе. Откройте клетки."],
	"o_lab2": ["НЕИЗВЕСТНЫЙ", "Любопытно. Группу в лабораторию. Костюм не повредить."],
	"r_suit2": ["ВЕРА", "Он ушёл и дверь не закрыл! Пульт оружейной у него в кабинете. Забери своё."],
	"r_engine": ["ВЕРА", "Подъёмник наверх за машинным отделением. Другой дороги ко мне нет."],
	"r_heavy": ["ВЕРА", "У этого щит! Заходи со спины. Или жги кислотой: щит её не держит."],
	"r_flood": ["ВЕРА", "Отсек пробит, а кабель лежит в воде. Не наступай! Рубильник на дальней стене, иди по трубам."],
	"r_lift": ["ВЕРА", "Ток ушёл! Теперь в воду можно. Подъёмник за дверью в углу."],
	"r_hit": ["ВЕРА", "Что-то ударило в борт! Лёша, это не льдина!"],
	"r_cabins": ["ВЕРА", "Это жилая палуба. Твари уже здесь, экипаж не успел. Трап в рубку в конце коридора."],
	"r_door": ["ВЕРА", "Они ломают мою дверь! Лёша, скорее!"],
	"r_bow": ["ВЕРА", "Выходи на бак. На кране висит сеть с кристаллами. Он пришёл за ней."],
	"r_boss4": ["ВЕРА", "Когда он бьёт по палубе, щупальце застревает! Стреляй в присоски!"],
	"r_head": ["ВЕРА", "Поднимается! Бей в пасть, там нет панциря!"],
	"r_crane": ["ВЕРА", "Он лёг на нос, корабль тонет! Сбрось на него груз! Пульт крана у левого борта!"],
	"r_krdead": ["ВЕРА", "Он отпускает… Лёша, он отпускает нас!"],
	"log_brig": ["ЗАПИСЬ · ЧАСОВОЙ «ПОЛЮСА»", "Третий день в море. В ящиках что-то звенит. Когда звенит громко, подо льдом отвечает. Старший велел не слушать и надеть наушники."],
	"log_lab": ["ЗАПИСЬ · ЛАБОРАНТ", "Железа плевальщика живёт отдельно от хозяина. Сожмёшь, и она стреляет. Через минуту снова полная. Назвали «Зев». Кормить не забывать."],
	"log_vera": ["ЗАПИСЬ · КАПИТАН «НАДЕЖДЫ»", "Груз принимает портовый посёлок. Сорок ящиков уже там. Вчера оттуда передали: у них в заливе пропал горизонт. Я решил, что ошибка связи."],
	"r5_sky": ["ВЕРА", "Они падают прямо из воды! Смотри вверх!"],
	"r5_school": ["ВЕРА", "Я внизу, в убежище под школой. Лестница за спортзалом. Осторожно, на первом этаже гнездо."],
	"r5_pole": ["НЕИЗВЕСТНЫЙ", "Ящики не вскрывать до прилёта борта. Жителей загнать внутрь. Свидетеля доставить ко мне."],
	"r5_storm": ["ВЕРА", "Лёша, «Полюс» у подъезда! Держи лестницу, пока Зина собирается!"],
	"r5_zdone": ["ВЕРА", "Зина у меня, живая и ругается! Теперь котельная: кирпичная, с трубой. Петрович там один."],
	"r5_heat": ["ВЕРА", "Пар видно со всего двора! К тебе идёт щитоносец, и с ним группа!"],
	"r5_roof": ["ВЕРА", "Остались двое на крыше третьего дома. Подъезд завален, лестница примёрзла. Поднимись на крышу второго, посмотрим оттуда."],
	"r5_up": ["ВЕРА", "Погоди… Датчики показывают: чем ты выше, тем меньше весишь. Если прыгнуть с будки на крыше, тебя притянет к воде."],
	"r6_start": ["ВЕРА", "Слышу тебя, но с эхом. Как будто ты говоришь из колодца."],
	"r6_same": ["ВЕРА", "Это же наша раздевалка. Твой шкафчик. Твоя кружка. Дверь помнит всё, что мы ей показали."],
	"r6_well": ["СЕДОВ", "Видишь свет в полу? Шагни в него и отпусти вес. Верх и низ здесь договариваются каждый раз заново."],
	"r6_flip": ["КОСТЮМ", "Вектор тяжести изменён. Рекомендация: не смотреть вниз. Где бы он ни находился."],
	"r6_veins": ["СЕДОВ", "Три жилы. Они держат меня, а я держу дверь. Оборви их, и мы поговорим как люди."],
	"r6_vein1": ["СЕДОВ", "Одна. Я снова чувствую левую руку. Лучше бы не чувствовал."],
	"r6_vein2": ["СЕДОВ", "Две. Слышишь гул? Это океан напирает. Быстрее, Лёша."],
	"r6_vein3": ["СЕДОВ", "Три. Теперь кристалл будет защищаться. Моими руками. Прости меня заранее."],
	"r6_lab": ["ВЕРА", "Лаборатория... Здесь Седов показал мне первый кристалл. Он улыбался. Я думала, от гордости."],
	"r6_weak": ["ВЕРА", "Ты пропадаешь! Ящики гаснут. Лёша, иди к двери!"],
	"r6_lost": ["ВЕРА", "Лёша... Я тебя почти не... Я здесь. Я никуда не уйду."],
	"r6_s1": ["СЕДОВ", "Это не я! Стреляй в грудь! В свет стреляй!"],
	"r6_s2": ["СЕДОВ", "Он сейчас перевернёт! Держись!"],
	"r6_s3": ["СЕДОВ", "Хорошо! Ещё! Он слабеет, и я вместе с ним."],
	"r5_flip": ["ВЕРА", "Лёша?! Ты стоишь на небе. Вниз головой! Я тебя вижу с крыльца."],
	"r5_ice": ["ВЕРА", "Там льдины. Иди по ним к айсбергу, он висит прямо над третьим домом."],
	"r5_berg": ["ВЕРА", "Забирайся на самый верх и прыгай! Крыша тебя поймает."],
	"r5_down": ["ВЕРА", "Есть! Ты на крыше третьего. Они прячутся за будкой."],
	"r5_ldone": ["ВЕРА", "Вижу их, спускаются! Живы, Лёша. Все живы."],
	"r5_heli2": ["ВЕРА", "По бокам ракетные блоки! Сбивай их, пока он не ударил по школе!"],
	"r5_pod": ["ВЕРА", "Один есть! Бей второй!"],
	"r5_shield": ["ВЕРА", "Он закрылся щитом снизу! Но винт открыт. Лёша, со стороны океана он как на ладони!"],
	"r5_rotor": ["ВЕРА", "Прыгай с крыши, как в прошлый раз! Бей по винту с той стороны!"],
	"r5_dead": ["ВЕРА", "Он падает… Нет. Он просто повис. Между двух небес."],
	"log_town": ["ЗАПИСЬ · УЧАСТКОВЫЙ", "Четверг. Гражданка Сомова сообщила, что бельё с её балкона улетело вверх. Принял, посмеялся. Вечером туда же улетел мой служебный уазик."],
	"log_kid": ["ЗАПИСЬ · УЧИТЕЛЬНИЦА", "Сочинение «Наш двор». Маша Ерёмина, второй «Б». «У нас во дворе есть море. Оно сверху. Я бросила снежок, и он не вернулся. А потом вернулся мокрый»."],
	"log_sub": ["ЗАПИСЬ · ЛОДКА «417»", "Всплыли по расписанию. В перископе крыши, антенны, бельё на верёвках. Приказал считать это берегом."],
	"r_out": ["ВЕРА", "Портал схлопывается. Лёша, беги… Лёша?"]}
var dim := 1.0; var env: Environment; var level: Node3D; var player: Player; var hud: Hud; var cut: Cut; var boss: Boss; var mode := "load"; var nav: NavigationRegion3D; var portal: MeshInstance3D; var portal_mat: ShaderMaterial; var portal_light: OmniLight3D; var portal_pow := 0.25; var portal_eye := 0.0; var eye := 0.0; var shots: Array = []; var mines: Array = []; var cp_z := ""; var boss_cp := false; var radio_q: Array = []; var radio_t := 0.0; var cap_t := 0.0; var fight := 0.0; var cur_z := ""; var act: Node; var auto: Node; var played := false
func _ready() -> void:
	G.main = self; process_mode = Node.PROCESS_MODE_ALWAYS; Engine.time_scale = float(G.args.get("ts", "1"))
	hud = Hud.new(); add_child(hud); G.hud = hud; cut = Cut.new(); add_child(cut)
	var we := WorldEnvironment.new(); env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 2.0; env.tonemap_white = 8.0; env.glow_enabled = true; env.glow_intensity = 0.55; env.glow_bloom = 0.04; env.glow_hdr_threshold = 1.0; env.glow_hdr_scale = 2.0; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; we.environment = env; add_child(we)
	G.radio.connect(radio); G.objective.connect(hud.objective); G.event.connect(on_event); hud.start_pressed.connect(begin); hud.resume_pressed.connect(resume); hud.restart_pressed.connect(func(): G.flags.clear(); G.level = null; G.player = null; G.stats = {"kills": 0, "shots": 0, "hits": 0, "deaths": 0, "time": 0.0, "secrets": 0}; get_tree().paused = false; G.paused = false; G.in_cut = false; G.args.erase("cp"); G.args.erase("cutin"); get_tree().reload_current_scene()); hud.chapter_pressed.connect(func(z): G.args["cp"] = z; G.args["cutin"] = "1"; begin())
	await get_tree().process_frame; await build(); if not G.args.has("nowarm"): await warm()
	hud.loading(-1.0); G.state("ready", true); pack_next(); update_state()
	if G.args.has("act"): await load_act(G.args.act)
	if G.args.has("colq"): add_child(load("res://scripts/colq.gd").new()); return
	if G.args.has("denchk"): add_child(load("res://scripts/denchk.gd").new()); return
	if G.args.has("brst"): start_play(); add_child(load("res://scripts/brst.gd").new()); return
	if G.args.has("navq"): add_child(load("res://scripts/navq.gd").new()); return
	if G.args.has("fliptest"): add_child(load("res://scripts/fliptest.gd").new()); return
	if G.args.has("snap"): add_child(load("res://scripts/snap.gd").new()); return
	if G.args.has("look"): add_child(load("res://scripts/look.gd").new()); return
	if G.args.has("auto") or G.args.has("cp") or G.args.has("play"): begin()
	else: mode = "menu"; hud.menu(true); cut.menu_cam(true); Sfx.music("menu", -9)
func build() -> void:
	Mats.boot(); Fx.setup(self); level = load("res://scripts/level.gd").new(); level.name = "Level"; G.level = level; add_child(level); level.process_mode = Node.PROCESS_MODE_PAUSABLE
	var i := 0
	for n in level.ZN:
		if not level.grp(n) in ["", "ZX"] and G.args.get("bakenav", "") != level.grp(n): continue
		hud.loading(0.05 + 0.75 * i / level.ZN.size()); i += 1; await get_tree().process_frame; level.load_zone(n)
	player = Player.new(); player.process_mode = Node.PROCESS_MODE_PAUSABLE; G.player = player; add_child(player); hud.loading(0.86); await get_tree().process_frame
	level.setup_ents(); stand = Ent.SuitStand.new(); stand.position = Vector3(4.30, 1.30, -3.80); level.add_child(stand); G.in_cut = true; hud.loading(0.92); await get_tree().process_frame
	nav = NavigationRegion3D.new(); add_child(nav); level.nav_map = get_world_3d().navigation_map; NavigationServer3D.map_set_cell_size(level.nav_map, 0.2); NavigationServer3D.map_set_cell_height(level.nav_map, 0.1); NavigationServer3D.map_set_merge_rasterizer_cell_scale(level.nav_map, 0.25)
	if ResourceLoader.exists("res://level/nav.res") and G.args.get("bakenav", "0") != "1": nav.navigation_mesh = load("res://level/nav.res")
	else:
		var nm := NavigationMesh.new(); nm.cell_size = 0.2; nm.cell_height = 0.1; nm.agent_radius = 0.4; nm.agent_height = 1.6; nm.agent_max_climb = 0.4; nm.agent_max_slope = 48; nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS; nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT; nm.geometry_source_group_name = "navsrc"; nm.region_min_size = 6; nm.vertices_per_polygon = 6; nm.filter_baking_aabb = AABB(Vector3(-30, -12, -180), Vector3(80, 14, 182))
		var sg := NavigationMeshSourceGeometryData3D.new(); NavigationServer3D.parse_source_geometry_data(nm, sg, level); NavigationServer3D.bake_from_source_geometry_data(nm, sg); nav.navigation_mesh = nm; print("NAV polys ", nm.get_polygon_count())
		if G.args.has("bakenav"): ResourceSaver.save(nm, "res://level/nav.res"); print("NAV SAVED"); get_tree().quit()
	if G.args.get("bakenav", "") in level.ACTS: nav_part(G.args.bakenav)
	make_dust(); player.global_position = level.start.origin; level.update_vis(player.global_position, true)
const NAVLINK := {"ZA": [[Vector3(1213.0, 0.2, -64.8), Vector3(1211.3, 0.2, -64.8)], [Vector3(1204.95, 8.2, -101.7), Vector3(1204.95, 8.2, -100.0)], [Vector3(1200.6, 8.2, -91.9), Vector3(1202.0, 8.2, -91.9)], [Vector3(1200.6, 8.2, -96.3), Vector3(1202.0, 8.2, -96.3)], [Vector3(1195.25, 8.2, -100.1), Vector3(1195.25, 8.2, -101.7)]], "ZT": [[Vector3(1664.7, -3.1, 14.2), Vector3(1663.2, -3.1, 14.2)]]} # узкие двери, которые сетка с запасом на плечи не пропускает
func nav_part(z: String) -> void: # сетка путей отдельной зоны: своя область на общей карте
	for q in NAVLINK.get(z, []): var k := NavigationLink3D.new(); add_child(k); k.set_global_start_position(q[0]); k.set_global_end_position(q[1])
	var p := "res://level/nav_%s.res" % z; var r := NavigationRegion3D.new()
	if G.args.get("bakenav", "") == z:
		var nm := NavigationMesh.new(); nm.cell_size = 0.2; nm.cell_height = 0.1; nm.agent_radius = 0.4; nm.agent_height = 1.6; nm.agent_max_climb = 0.4; nm.agent_max_slope = 46; nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS; nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_GROUPS_EXPLICIT; nm.geometry_source_group_name = "nav_" + z; nm.region_min_size = 6; nm.vertices_per_polygon = 6; nm.edge_max_error = 1.6; nm.filter_baking_aabb = {"Z9": AABB(Vector3(-447, -6, -58), Vector3(94, 22, 118)), "ZS": AABB(Vector3(752, -3, -32), Vector3(96, 7.4, 98)), "ZA": AABB(Vector3(1186, -2.4, -161), Vector3(30, 17, 163)), "ZT": AABB(Vector3(1645, -4.6, -70), Vector3(104, 24, 122)) if not G.args.has("back") else AABB(Vector3(1675, 11.6, -52), Vector3(72, 10, 78)), "ZG": AABB(Vector3(2166, -3.0, -254 if not G.args.has("back") else -8), Vector3(68, 14, 262))}[z]
		if z == "ZT": nm.cell_size = 0.1; nm.agent_radius = 0.38; nm.edge_max_error = 2.4; nm.region_min_size = 8 # узкие лестницы и квартиры: мелкая сетка
		if G.args.has("back"): Flip.open(float(G.args.get("fn", "21")), 0.0); level.transform = Flip.X(); level.force_update_transform(); p = "res://level/nav_%s_b.res" % z # океанская сторона: мир уже перевёрнут
		var sg := NavigationMeshSourceGeometryData3D.new(); NavigationServer3D.parse_source_geometry_data(nm, sg, self); NavigationServer3D.bake_from_source_geometry_data(nm, sg); nm.cell_size = 0.2; if z == "ZG": nav_floor(nm, 2.2)
		print("NAV ", z, " polys ", nm.get_polygon_count()); ResourceSaver.save(nm, p); print("NAV SAVED"); get_tree().quit()
	elif ResourceLoader.exists(p):
		r.navigation_mesh = load(p); add_child(r); navs = [r]; var pb := "res://level/nav_%s_b.res" % z
		if ResourceLoader.exists(pb): var rb := NavigationRegion3D.new(); rb.navigation_mesh = load(pb); rb.enabled = false; add_child(rb); navs.append(rb)
var navs: Array = []
func nav_side(up: bool) -> void: # после переворота работает сетка другой стороны
	for i in navs.size(): if is_instance_valid(navs[i]): navs[i].enabled = (i == 1) == up
var keep: Array = []
func warm() -> void:
	# прогрев под экраном загрузки: каждая зона, существо, оружие и эффект рисуются в тех сочетаниях света, что бывают в бою, — в игре ничего не компилируется
	hud.loading(0.93); await Sfx.preload_web(hud)
	var c := Camera3D.new(); c.far = 400; c.fov = 110; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(c); c.current = true
	var om := OmniLight3D.new(); om.omni_range = 70; om.light_energy = 0.4; add_child(om); var fl: SpotLight3D = player.flash.duplicate(); fl.position = Vector3.ZERO; fl.spot_range = 60; c.add_child(fl)
	for n in level.zones.keys():
		level.force_vis = [n]; level.cur = n
		for k in level.zones: level.zones[k].root.visible = k == n
		c.global_position = level.zones[n].c; om.global_position = c.global_position
		for r in 6: c.rotation.y = (r % 3) * TAU / 3.0; om.visible = r > 2; fl.visible = r > 2; await get_tree().process_frame
	var z8: Vector3 = Vector3(-4, -7.4, -146); level.force_vis = ["Z8"]; level.cur = "Z8"; c.fov = 75; c.global_position = z8; c.rotation = Vector3.ZERO; hud.loading(0.98)
	for k in level.zones: level.zones[k].root.visible = k == "Z8"
	var tmp: Array = []; var i := 0
	for k in ["boss", "observer", "guard", "sci", "misha", "suit", "soldier", "carrier", "spitter", "hound", "mite", "drone"]:
		var n := Rig.from_glb(k, z8)
		if n: add_child(n); n.global_position = z8 + Vector3((i % 6 - 2.5) * 1.2, -1.2, -5.0 - (i / 6) * 2.0); n.scale = Vector3.ONE * 0.4; tmp.append(n); keep.append_array(n.mats); keep.append(load("res://models/en_%s.glb" % k)); i += 1
	for k in player.guns: var g: Node3D = player.guns[k].duplicate(); g.visible = true; add_child(g); g.global_position = z8 + Vector3((tmp.size() % 6 - 2.5) * 0.35, 0.1, -1.2); tmp.append(g)
	var am := Ent.model("arm", z8); add_child(am); am.global_position = z8 + Vector3(0.6, -0.2, -1.2); tmp.append(am)
	var ms := MeshInstance3D.new(); var sp := SphereMesh.new(); ms.mesh = sp; var smt := ShaderMaterial.new(); smt.shader = load("res://shaders/shield.gdshader"); smt.set_shader_parameter("noise_tex", Mats.noise); ms.material_override = smt; add_child(ms); ms.global_position = z8 + Vector3(0, 0.6, -4); tmp.append(ms); keep.append(smt)
	for b in [ball(Color(0.45, 1.0, 0.15), 0.12, 2.0), ball(Color(1, 1, 1), 0.06)]: b.global_position = z8 + Vector3(0.5, 0, -3); tmp.append(b)
	var bl := MeshInstance3D.new(); var bq := QuadMesh.new(); bq.orientation = PlaneMesh.FACE_Y; bl.mesh = bq; var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; bm.albedo_texture = Fx.soft; bl.material_override = Fx.hold(bm); add_child(bl); bl.global_position = z8 + Vector3(0, -1.0, -3); tmp.append(bl)
	for s in 4: # без света, оба, только лампа, только фонарик
		om.visible = s in [1, 2]; fl.visible = s in [1, 3]; om.global_position = z8; var fp := z8 + Vector3(0, 0, -4)
		if s: Fx.flash(fp, Color(1, 0.6, 0.25), 6.0, 12.0, 0.3)
		tmp.append_array(warm_fx(fp))
		if s == 1: # тела: сборка костей, оторванная часть и упавший автомат тоже собираются один раз заранее
			for k in [["soldier", ""], ["hound", "armL_a"], ["carrier", ""], ["spitter", ""]]:
				var n := Rig.from_glb(k[0], z8 + Vector3(randf_range(-2, 2), 0.5, -6)); if n == null: continue
				add_child(n); n.global_position = z8 + Vector3(randf_range(-2, 2), 0.2, -6); n.play("idle"); await get_tree().process_frame
				if Rag.can(n): Rag.make(n, Vector3.UP); tmp.append(n)
				if k[0] == "soldier": Rag.gun_off(n, Vector3.ZERO)
				elif k[0] == "carrier": Rag.limb(n, "head", Vector3.UP, true)
		for r in 5: await get_tree().process_frame
	Rag.clear_live(); Fx.clear_fx()
	for n in tmp: if is_instance_valid(n): n.queue_free()
	level.force_vis = []; level.cur = "Z0"; om.queue_free(); c.queue_free(); level.update_vis(player.global_position, true)
func begin() -> void:
	if G.args.has("film"): film()
	if G.args.has("eye"): var ev: PackedFloat64Array = str(G.args.eye).split_floats(","); var ec := Camera3D.new(); ec.near = 0.05; ec.far = 400; ec.fov = float(G.args.get("fov", 70)); add_child(ec); ec.add_to_group("noflip"); ec.global_transform = Transform3D(Basis.IDENTITY, Vector3(ev[0], ev[1], ev[2])).looking_at(Vector3(ev[3], ev[4], ev[5])); get_tree().process_frame.connect(func(): if mode == "play" and not G.in_cut: ec.current = true) # неподвижная камера для проверки
	if G.args.has("spy"): add_child(load("res://scripts/spy.gd").new())
	hud.menu(false); cut.menu_cam(false); played = true; capture(); var cp: String = G.args.get("cp", "")
	if cp in level.ACTS: player.set_suit(true); loadout(cp); supply(); await begin_act(cp, not G.args.has("cutin"))
	elif cp != "" and (CP.has(cp) or cp == "Z0"):
		loadout(cp); if cp != "Z0": place(CP[cp][0], deg_to_rad(CP[cp][1]))
		else: place(level.start.origin, 0.0)
		start_play(); level.behind({"Z2": "t2a", "Z4": "t4in", "Z5": "t5a"}.get(cp, ""))
	elif G.args.has("nointro"): place(level.start.origin, 0.0); start_play()
	else:
		mode = "cut"; await cut.intro(); place(level.start.origin, 0.0); start_play()
	if G.args.get("cut", "") == "pre": boss_intro()
	elif G.args.get("cut", "") == "end": boss = Boss.new(); boss.position = G.flags.boss_pos; add_child(boss); boss_dead()
	if G.args.has("die"): get_tree().create_timer(float(G.args.die)).timeout.connect(func(): player.hurt(9999, player.global_position + Vector3.FORWARD, Vector3.BACK, "test"))
	if G.args.has("probe"): add_child(load("res://scripts/probe.gd").new())
	if G.args.has("auto"): auto = load("res://scripts/auto.gd").new(); add_child(auto)
func start_play() -> void:
	mode = "play"; G.in_cut = false; player.cam.current = true; hud.hud_on(true); level.update_vis(player.global_position, true); player.set_suit(G.args.has("cp"))
	if player.suited:
		if stand: stand.take()
	else: radio("r_suit"); hud.tip("WASD — движение,  мышь — обзор,  E — действие,  Shift — бег,  C — присесть")
	hud.objective(goal(level.zone_of(player.global_position)))
var stand: Ent.SuitStand; var puff := 1.0
func goal(z: String) -> String: return act.objective() if act else (OBJ.get(z, "") if player.suited else "Наденьте костюм «Панцирь»")
func suit_up(st: Ent.SuitStand) -> void:
	if mode != "play" or player.suited: return
	mode = "cut"; G.in_cut = true; await cut.suit_up(st); player.set_suit(true); G.in_cut = false; mode = "play"; player.cam.current = true; hud.hud_on(true); hud.hp_v = 0.0; hud.ar_v = 0.0; hud.objective(act.objective() if act else OBJ.Z0); G.fire("suit"); if act == null: radio("r_start")
func breath(dt: float) -> void: # пар изо рта, пока лицо открыто
	puff -= dt; if puff > 0.0: return
	puff = randf_range(2.6, 3.4); var b := player.cam.global_basis; Fx.parts(player.cam.global_position - b.z * 0.34 - b.y * 0.15, -b.z - b.y * 0.25, {"n": 7, "life": 1.5, "v0": 0.25, "v1": 0.6, "g": 0.12, "damp": 0.8, "spread": 14.0, "size": 0.16, "smoke": true, "sc": [0.4, 1.7], "gc": [Color(0.8, 0.88, 0.95, 0.10), Color(0.8, 0.88, 0.95, 0)]})
func loadout(z: String) -> void:
	var i: int = level.ZN.find(z); if i >= 1: player.give("crowbar")
	if i >= 2: player.give("pistol"); player.ammo.pistol = 75
	if i >= 4: player.give("grenade")
	if i >= 5: player.give("shotgun"); player.ammo.shotgun = 30
	if i >= 6: player.give("mine")
	if i >= 7: player.give("arcgun"); player.ammo.arcgun = 120
	player.armor = 60
	for j in range(1, i + 1): var d := "d%d" % (j - 1); if level.doors.has(d): level.doors[d].locked = false
	if i >= 1: for b in get_tree().get_nodes_in_group("hurt"): if b is Ent.Barricade: b.queue_free()
	if i >= 5: G.flags["pumps_all"] = true
func place(p: Vector3, r: float) -> void: player.global_position = p + Vector3.UP * 0.05; player.yaw = r; player.rotation.y = r; player.velocity = Vector3.ZERO; player.reset_physics_interpolation(); level.checkpoint = p; level.check_rot = r; level.update_vis(p, true)
func capture() -> void: if not G.args.has("auto") and not G.args.has("nolock"): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
var was_lk := false
func release() -> void: was_lk = false; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
func resume() -> void: hud.pause(false); G.paused = false; get_tree().paused = false; cap_t = 0.0; capture()
func pause() -> void:
	if G.paused or mode in ["menu", "load", "end"]: return
	G.paused = true; get_tree().paused = true; release(); hud.pause(true)
func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.physical_keycode == KEY_ESCAPE or ev.physical_keycode == KEY_P:
			if G.paused: resume()
			else: pause()
		elif G.in_cut and mode == "cut" and ev.physical_keycode in [KEY_SPACE, KEY_ENTER]: cut.skip = true
	elif ev is InputEventMouseButton and ev.pressed and mode in ["play", "cut"] and not G.paused and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: capture()
func _notification(w: int) -> void:
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and mode == "play" and not G.args.has("auto") and not G.args.has("nolock"): pause()
func film() -> void:
	var i := 0; var st := float(G.args.get("fi", "1.0"))
	while true:
		if G.args.has("nohud") and mode == "play": G.hud.visible = false
		await get_tree().create_timer(st, true, false, true).timeout
		if G.args.has("fev") and G.level.fly.is_empty() and Time.get_ticks_msec() * 0.001 - G.level.out_t > 1.3: continue # только моменты, когда враг выходит из-за двери
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/f%03d.jpg" % [G.args.film, i], 0.85); i += 1
		if i >= int(G.args.get("fn", "40")): get_tree().quit()
func _process(dt: float) -> void:
	if mode == "load": return
	env.tonemap_exposure = lerpf(env.tonemap_exposure, EXPO[level.cur] * dim, clampf(dt * (2.5 if mode != "snap" else 60.0), 0, 1))
	if mode == "play" and not G.paused and not G.args.has("auto") and not G.args.has("nolock"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: cap_t = 0.0; was_lk = true
		elif was_lk: was_lk = false; cap_t = 0.0; pause()  # Esc в браузере снимает захват раньше, чем приходит клавиша
		else:
			var a := int(cap_t / 0.4); cap_t += dt
			if int(cap_t / 0.4) > a: capture()  # Chrome ~1,3 с после Esc не отдаёт захват — повторяем
			if cap_t > 3.2: cap_t = 0.0; pause()
	if G.paused: return
	portal_fx(dt); var vc := get_viewport().get_camera_3d(); if vc: dust.global_position = vc.global_position + Vector3(0, 0.6, 0)
	if radio_t > 0: radio_t -= dt
	else: radio_id = ""
	if radio_t <= 0 and radio_q.size() and mode == "play": var r: Array = RADIO[radio_q[0]]; var id: String = radio_q.pop_front(); radio_id = id; var l := Sfx.say("v_" + id); radio_t = maxf(l + 0.6, 2.2 + r[1].length() * 0.052); hud.sub(r[0], r[1], radio_t)
	if mode != "play": return
	if not player.suited and not player.arms.scene: breath(dt)
	G.stats.time += dt; projectiles(dt); level.update_vis(player.global_position)
	var z: String = level.cur
	if z != cur_z: cur_z = z; enter(z)
	var n := 0; for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.alert and e.process_mode != PROCESS_MODE_DISABLED and e.global_position.distance_to(player.global_position) < 26: n += 1
	fight = 5.0 if n > 0 else fight - dt
	if G.flags.has("boss_live"): Sfx.music("boss", -7)
	elif G.flags.has("won"): pass
	elif act:
		act.tick(dt)
		if act: var am: Array = act.music(); Sfx.music(am[0], am[1])
	else: Sfx.music("combat" if fight > 0 else ("cold" if z in ["Z6", "Z7"] else "ambient"), -9 if fight > 0 else -12)
	if (G.flags.has("t5a") and G.flags.has("t5b") or G.flags.has("t5b")) and not G.flags.has("clear_soldier") and level.alive("soldier") + level.pending("soldier") == 0: level.trigger("clear_soldier"); radio("r_clear"); hud.objective("Склад зачищен. Выход открыт")
	if act and not player.dead: # страховка новых глав: тонкий рельеф не должен пропускать игрока вниз
		if player.is_on_floor(): safe_t -= dt; if safe_t < 0: safe_t = 0.5; safe_p = player.global_position
		if player.global_position.y < safe_p.y - 7.0 and level.cur == "Z9" and player.global_position.y < -6.0 or player.global_position.y < -9.0: print("ПРОВАЛ ", player.global_position, " → ", safe_p); player.global_position = safe_p + Vector3.UP * 0.4; player.velocity = Vector3.ZERO; player.reset_physics_interpolation()
		for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.global_position.y < -9.0: e.hurt(9999, e.global_position, Vector3.UP, "fall")
	if player.global_position.y < -21 and not player.dead: player.hurt(9999, player.global_position, Vector3.UP, "fall")
	st_t -= dt
	if st_t <= 0: st_t = 0.25; update_state()
var st_t := 0.0; var safe_t := 0.0; var safe_p := Vector3.ZERO
func update_state() -> void: G.state("mode", mode); G.state("zone", cur_z); G.state("hp", player.hp); G.state("kills", G.stats.kills); G.state("deaths", G.stats.deaths); G.state("pos", [snappedf(player.global_position.x, 0.1), snappedf(player.global_position.y, 0.1), snappedf(player.global_position.z, 0.1)]); G.state("alive", level.alive()); G.state("fps", Engine.get_frames_per_second()); G.state("weapon", player.cur); G.state("boss", boss.hp if boss else -1); G.state("flags", G.flags.keys()); G.state("look", [snappedf(player.yaw, 0.001), snappedf(player.pitch, 0.001)]); G.state("paused", G.paused)
func enter(z: String) -> void:
	dust_zone(z)
	if act == null: hud.objective(goal(z))
	var i: int = level.ZN.find(z); Sfx.ambience("amb_" + AMB.get(z, "base"), -16)
	if CP.has(z) and i > level.ZN.find(cp_z) and z != "Z8": cp_z = z; level.checkpoint = CP[z][0]; level.check_rot = deg_to_rad(CP[z][1]); hud.saved()
func on_event(id: String) -> void:
	if id == "t_boss" and not G.flags.has("boss_seen"): boss_intro()
	elif id.begins_with("use_coil"): use_coil(id.trim_prefix("use_"))
	elif id == "sw_lab": hud.objective("Блокировка снята. Идите к двери на север")
	elif id == "pumps_all": hud.objective("Все насосы работают. Склад открыт")
var radio_id := ""
func hush() -> void: radio_q.clear(); radio_t = 0.0; radio_id = ""; hud.sub("", "", 0) # катсцена начинается в тишине
func boss_intro() -> void:
	hush(); G.flags["boss_seen"] = true; mode = "cut"; G.in_cut = true; hud.hud_on(false); Sfx.music("", 0, 1.0); level.doors.d7.want = false; level.doors.d7.sealed = true; clear_shots()
	for e in get_tree().get_nodes_in_group("enemy"): e.queue_free()
	boss = Boss.new(); boss.position = G.flags.boss_pos; add_child(boss); boss.process_mode = Node.PROCESS_MODE_PAUSABLE; await cut.pre_boss(); G.in_cut = false; mode = "play"; player.cam.current = true; hud.hud_on(true); hud.show_boss(boss); G.flags["boss_live"] = true; boss.live = true; boss_cp = true; level.checkpoint = CP.Z8[0]; level.check_rot = 0.0; hud.objective("Разрядите катушку, чтобы снять щит Привратника"); radio("r_boss"); hud.saved()
func use_coil(id: String) -> void:
	if boss == null or not boss.live: return
	var p: Vector3 = G.flags[id + "_pos"]; Sfx.at("coil", p, 8, 0.02, 90); for i in 7: get_tree().create_timer(i * 0.07).timeout.connect(func(): Fx.arc(p, boss.core(), Color(0.5, 0.85, 1.0), 0.09, 0.16, 1.6); Fx.flash(p, Color(0.5, 0.85, 1.0), 6, 20, 0.12))
	boss.strip(); G.shake(0.5)
func boss_dead() -> void:
	hush(); G.flags["boss_done"] = true; G.flags.erase("boss_live"); mode = "cut"; G.in_cut = true; hud.show_boss(null); hud.hud_on(false); clear_shots(); Sfx.music("", 0, 2.0)
	for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: e.die("blast")
	await cut.ending(); boss.queue_free(); boss = null; begin_act("Z9") # портал больше никто не держит: героя утягивает на ту сторону
func begin_act(z: String, quick := false) -> void: # раунды после портального зала живут в своих сценариях: Abyss и Surface
	hush(); mode = "cut"; G.in_cut = true; hud.hud_on(false); clear_shots()
	for g in ["enemy", "corpse"]: for e in get_tree().get_nodes_in_group(g): if e is Enemy: e.queue_free()
	await load_act(z); cur_z = z; level.cur = z
	var h: Array = CH[z]; act = act_new(z); act.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(act); place(level.marks[h[0]], deg_to_rad(h[1])); player.pitch = 0.0; safe_p = player.global_position; dust_zone(z); Sfx.ambience("amb_" + h[4], -13)
	if act.has_method("ready_up"): act.ready_up()
	if not quick: await cut.call(h[3])
	G.in_cut = false; mode = "play"; player.cam.current = true; hud.hud_on(true); level.update_vis(player.global_position, true); act.start(); hud.objective(act.objective()); hud.saved()
const PACKS := [["acts.pck", "ZS"], ["act4.pck", "ZA"], ["act5.pck", "ZT"], ["act6.pck", "ZG"]] # пакеты глав по порядку и зона, по которой видно, что пакет на месте
const PACK := {"Z9": 0, "ZS": 0, "ZA": 1, "ZT": 2, "ZG": 3}
var packs_ok := 0
func pack_v(n: String) -> float: return float(JavaScriptBridge.eval("window.ACT_GET?ACT_GET('%s'):0" % n)) # доля скачанного; первый вызов начинает загрузку
func acts_ready(z: String) -> bool: # в браузере у каждой главы свой файл: он докачивается, пока идёт предыдущая
	while packs_ok <= PACK[z]:
		var q: Array = PACKS[packs_ok]; if ResourceLoader.exists("res://level/%s.glb" % q[1]): packs_ok += 1; continue
		if not OS.has_feature("web") or pack_v(q[0]) < 1.0: return false
		JavaScriptBridge.eval("ACT_COPY('%s')" % q[0]); if not ProjectSettings.load_resource_pack("/tmp/" + q[0]): push_error("пакет не открылся: " + q[0]); return false
		packs_ok += 1; Mats.noise = load("res://tex/noise.png"); Sfx.scan(); await Sfx.preload_web(hud)
	return true
func pack_next() -> void: # следующая глава качается заранее, но не раньше времени: память браузера не резиновая
	if OS.has_feature("web") and packs_ok < PACKS.size() and PACKS[packs_ok][1] in level.ACTS: pack_v(PACKS[packs_ok][0])
func load_act(z: String) -> void: # новая глава занимает место пройденной станции
	if level.zones.has(z): return
	hud.load_a = CH[z][2]; hud.load_b = "Загружаю главу…"; hud.loading(0.0); await get_tree().process_frame
	while not await acts_ready(z): var av := pack_v(PACKS[packs_ok][0]); hud.load_b = "Догружаю главу… %d %%" % int(av * 100); hud.loading(0.5 * av); await get_tree().create_timer(0.15).timeout
	hud.load_b = "Готовлю главу…"; hud.loading(0.52); await get_tree().process_frame; level.drop_zones(level.GROUP[z] + (["ZX"] if z in ["Z9", "ZS"] else []), z); keep.clear(); await get_tree().process_frame; await get_tree().process_frame
	for i in level.GROUP[z].size(): level.load_zone(level.GROUP[z][i]); hud.loading(0.55 + 0.22 * (i + 1) / level.GROUP[z].size()); await get_tree().process_frame
	level.cur = z; await get_tree().process_frame; level.setup_ents(); nav_part(z); for k in ["rifle", "zev", "wrench"]: player.mk_gun(k)
	hud.loading(0.82); await get_tree().process_frame; await warm_act(z); pack_next(); hud.loading(-1.0)
func warm_fx(fp: Vector3) -> Array: # по одному экземпляру каждого эффекта: вспышки, дым, искры, гильзы, пробоины, кровь
	var tmp: Array = []
	Fx.ring(fp, 2.0, Color(1, 0.7, 0.4, 0.5), 0.3); Fx.tracer(fp, fp + Vector3.RIGHT, Color(1, 0.8, 0.4), 0.02, 0.3); Fx.arc(fp, fp + Vector3.RIGHT * 2.0, Color(0.5, 0.9, 1), 0.05, 0.3, 0.9)
	Fx.parts(fp, Vector3.UP, {"n": 4, "life": 0.3, "size": 0.5, "tex": Fx.smoke_tex, "add": true, "gc": [Color(1, 0.9, 0.6, 1), Color(0.3, 0.05, 0.0, 0)]}); Fx.parts(fp, Vector3.UP, {"n": 4, "life": 0.3, "size": 0.5, "smoke": true, "gc": [Color(0.1, 0.1, 0.1, 0.7), Color(0.1, 0.1, 0.1, 0)]}); Fx.parts(fp, Vector3.UP, {"n": 4, "life": 0.3, "size": 0.07, "stretch": 4.0}); Fx.parts(fp, Vector3.UP, {"n": 4, "life": 0.3})
	tmp.append(Fx.decal(fp, Vector3.BACK, Fx.hole_tex, 0.3)); Fx.shard(fp, Vector3.ZERO, 0.2); Fx.casing(fp, Vector3.ZERO); Fx.casing(fp, Vector3.ZERO, true)
	for gn in [false, true]: tmp.append(Fx.decal(fp + Vector3.LEFT, Vector3.BACK, Mats.tex(Fx.POOLT[int(gn)]), 0.3)); tmp.append(Fx.decal(fp + Vector3.LEFT * 1.5, Vector3.BACK, Mats.tex(Fx.WALLT[int(gn)]), 0.3)); Fx.gore(fp, Vector3.UP, gn, 2, 1.0)
	return tmp
func warm_act(z: String) -> void: # шейдеры главы собираются под экраном загрузки, а не посреди боя
	var c := Camera3D.new(); c.far = 600; c.fov = 100; c.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(c); c.current = true; var p: Vector3 = level.marks[{"Z9": "start9", "ZS": "yard", "ZA": "midZE", "ZT": "yard", "ZG": "w1"}[z]] + Vector3.UP * 2.0; c.global_position = p; var tmp: Array = []; level.force_vis = level.GROUP[z].duplicate(); level.update_vis(p, true)
	var om := OmniLight3D.new(); om.omni_range = 60; om.light_energy = 0.3; om.light_cull_mask = 11; add_child(om); om.global_position = p; var fl: SpotLight3D = player.flash.duplicate(); fl.position = Vector3.ZERO; fl.spot_range = 60; fl.visible = true; c.add_child(fl); tmp.append(om)
	for k in {"Z9": ["skat", "observer", "suit"], "ZS": ["snowcat", "heli", "observer", "suit", "soldier", "hound", "mite", "carrier", "spitter", "drone"], "ZA": ["heli", "observer", "suit", "vera", "soldier", "heavy", "hound", "mite", "carrier", "spitter", "kraken"], "ZT": ["heli", "observer", "suit", "vera", "soldier", "heavy", "hound", "mite", "carrier", "spitter", "skat", "drone", "man5", "woman5", "uaz"], "ZG": ["sedov", "observer", "suit", "vera", "soldier", "heavy", "hound", "mite", "carrier", "spitter", "skat"]}[z]:
		var n := Rig.from_glb(k, p); if n: add_child(n); n.global_position = p + Vector3((tmp.size() % 5 - 2) * 2.0, -1.0, -9.0); n.scale = Vector3.ONE * 0.3; tmp.append(n)
	if z == "ZS":
		for k in ["jam_base", "jam_mast", "beacon", "cat_gun", "rotor_main", "barrel_ex"]: var n := Ent.model(k, p); add_child(n); n.global_position = p + Vector3(tmp.size() % 5 - 2, -1.0, -6.0); n.scale = Vector3.ONE * 0.3; tmp.append(n)
		var b := Surface.blizzard(40); add_child(b); b.global_position = p + Vector3(0, 0, -5); tmp.append(b); var sm := Surface.Smoke.new(p + Vector3(0, 0, -5)); add_child(sm); tmp.append(sm)
	for k in player.guns: var gv: Node3D = player.guns[k].duplicate(); gv.visible = true; add_child(gv); gv.global_position = p + Vector3((tmp.size() % 6 - 2.5) * 0.4, 0.2, -1.4); tmp.append(gv)
	if z == "ZA":
		var kt := Kraken.Tent.make(); for i in 3: var q := MeshInstance3D.new(); q.mesh = kt; q.material_override = Mats.dyn_mat(["kr_top", "kr_low", "kr_cup"][i]); add_child(q); q.global_position = p + Vector3(i * 2 - 2, -8, -12); tmp.append(q)
		var gm := ShaderMaterial.new(); gm.shader = load("res://shaders/gem.gdshader"); gm.set_shader_parameter("noise_tex", Mats.noise); var gq := Ent.Lock.gem(0.3, 1.6, gm); add_child(gq); gq.global_position = p + Vector3(0, 0, -5); tmp.append(gq); var sn := Surface.blizzard(40, "ZE"); add_child(sn); sn.global_position = p + Vector3(0, 0, -5); tmp.append(sn)
	if z in ["ZS", "ZA", "ZT", "ZG"]: # прожекторы и фары: эффектам нужны варианты «лампа и прожектор» и «только прожектор»
		var sl := SpotLight3D.new(); sl.spot_range = 60; sl.spot_angle = 70; sl.light_energy = 0.3; sl.light_cull_mask = 11; c.add_child(sl); var ff := Vector3(0, 0, -5.0)
		for q in [[Vector3(-2, 0.5, -6), 0.075], [Vector3(2, 0.5, -6), 0.3]]: var bm := Abyss.beam(Vector3(0.10, 1.5, 6.0), Vector3(1, 0.9, 0.72) * q[1], 1.8, 0.05, Vector2(0.01, 0.85)); add_child(bm); bm.global_position = p + q[0]; tmp.append(bm)
		tmp.append(ball(Color(1.0, 0.3, 0.15), 0.06, 4.0)); tmp[-1].global_position = p + Vector3(1, 0, -4); c.rotation.y = 0.0
		Sfx.quiet = true
		for i in 6:
			om.visible = i % 2 == 0; fl.visible = false; sl.visible = i != 1; if i < 4: tmp.append_array(warm_fx(p + ff)); Fx.explode(p + ff, 0, 1.0)
			await get_tree().process_frame; hud.loading(0.82 + 0.01 * i)
		sl.queue_free(); Sfx.quiet = false; player.trauma = 0.0
	if level.GROUP[z].size() > 1: # каждая зона главы — со своей лампой и фонариком
		for n in level.GROUP[z]: level.cur = n; c.global_position = level.zones[n].c; om.global_position = c.global_position; for i in 6: c.rotation.y = i * TAU / 3.0; om.visible = i % 2 == 0; fl.visible = i > 2; await get_tree().process_frame
		level.cur = z; c.global_position = p; om.global_position = p
	for i in 10: c.rotation.y = i * TAU / 5.0; om.visible = i > 4; fl.visible = i % 2 == 1; hud.loading(0.82 + 0.017 * i); await get_tree().process_frame
	level.force_vis = []; for n in tmp: n.queue_free()
	c.queue_free(); Fx.clear_fx()
func supply() -> void: player.hp = 100.0; player.armor = 80.0; player.ammo.pistol = 120; player.ammo.shotgun = 42; player.ammo.arcgun = 120; player.ammo.grenade = 5; player.ammo.mine = 3; player.ammo.rifle = 120 if player.have.has("rifle") else 0; player.ammo.zev = 16
func act_done(z: String) -> void:
	hush(); mode = "cut"; G.in_cut = true; hud.hud_on(false); clear_shots(); for e in get_tree().get_nodes_in_group("enemy"): e.queue_free()
	var a := act; act = null; hud.show_boss(null)
	if NEXT.get(z, "") in level.ACTS: await cut.call(OUT[z], a); a.queue_free(); player.hp = maxf(player.hp, 75.0); player.armor = maxf(player.armor, 50.0); G.args.erase("st"); begin_act(NEXT[z]); return
	await cut.call(OUT[z], a); if z != "ZG": a.queue_free() # под титрами мир остаётся перевёрнутым, глава уйдёт вместе со сценой
	G.flags["won"] = true; mode = "end"; print("ФИНАЛ"); release(); hud.end_line = {"ZT": "Дверь не закрыта. Её держат с той стороны.", "ZG": "Каждую ночь лёд отвечает три раза." if G.flags.get("end6", "") == "stay6" else "Море легло на место. Лёд ещё гудит."}.get(z, "Лёд отпустил корабль. Впереди посёлок."); hud.finale(); G.state("mode", "end"); G.state("won", true)
func scene(n: String) -> void: # катсцена посреди главы
	hush(); mode = "cut"; G.in_cut = true; hud.hud_on(false); clear_shots(); await cut.call(n); if act == null: return
	G.in_cut = false; mode = "play"; player.cam.current = true; hud.hud_on(true); level.update_vis(player.global_position, true)
func radio(id: String) -> void: if RADIO.has(id) and not G.flags.has("said_" + id): G.flags["said_" + id] = true; radio_q.append(id)
func player_died() -> void:
	hud.dead(true); await get_tree().create_timer(2.6, false).timeout; clear_shots(); player.revive(level.checkpoint + Vector3.UP * 0.05, level.check_rot); hud.dead(false); level.update_vis(player.global_position, true)
	for e in get_tree().get_nodes_in_group("enemy"):
		if not e.dead and e.has_meta("home") and e.global_position.distance_to(player.global_position) < 14: e.global_position = e.get_meta("home")
	if act: act.revived()
	if boss and boss.live: # новая попытка начинается без толпы прислужников
		boss.calm()
		for e in get_tree().get_nodes_in_group("enemy"): if not e.dead: Fx.ring(e.global_position + Vector3.UP * 0.2, 1.2, Color(0.4, 0.9, 1)); e.queue_free()
	player.cam.current = true
func enemy_died(_e) -> void: pass
func drop(kind: String, p: Vector3) -> void: # добыча ложится на землю, даже если враг погиб в прыжке
	var q := p + Vector3(randf_range(-0.4, 0.4), 0.0, randf_range(-0.4, 0.4)); var r := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.8, q + Vector3.DOWN * 9.0, 1)); if r: q = r.position
	var k := Ent.Pickup.new(); k.setup(kind, q + Vector3.UP * 0.05, 0); (self if Flip.on else level).call_deferred("add_child", k)
func clear_shots() -> void:
	for s in shots: if is_instance_valid(s.n): s.n.queue_free()
	shots.clear(); pools.clear()
func portal_at(p: Vector3, r: float, par: Node3D) -> void:
	portal = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * r * 2; pm.subdivide_width = 40; pm.subdivide_depth = 40; pm.orientation = PlaneMesh.FACE_Z; portal.mesh = pm; portal_mat = ShaderMaterial.new(); portal_mat.shader = load("res://shaders/portal.gdshader"); portal_mat.set_shader_parameter("noise_tex", Mats.noise); portal.material_override = portal_mat; portal.position = p; par.add_child(portal)
	portal_light = OmniLight3D.new(); portal_light.position = p + Vector3(0, 0, 3); portal_light.omni_range = 30; portal_light.light_color = Color(0.35, 0.75, 1.0); portal_light.light_energy = 1.0; portal_light.light_cull_mask = 11; portal_light.shadow_enabled = false; par.add_child(portal_light)
var pp := 0.0
var dust: CPUParticles3D
func make_dust() -> void:
	dust = CPUParticles3D.new(); dust.amount = 130; dust.lifetime = 7.0; dust.preprocess = 7.0; dust.local_coords = false; dust.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; dust.emission_box_extents = Vector3(7, 3, 7); dust.gravity = Vector3(0, -0.02, 0); dust.direction = Vector3(1, 0.2, 0.4); dust.spread = 180; dust.initial_velocity_min = 0.02; dust.initial_velocity_max = 0.16; dust.scale_amount_min = 0.4; dust.scale_amount_max = 1.3
	var g := Gradient.new(); g.offsets = PackedFloat32Array([0.0, 0.2, 0.8, 1.0]); g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]); dust.color_ramp = g; var q := QuadMesh.new(); q.size = Vector2.ONE * 0.022; var m: StandardMaterial3D = Fx.add_mat.duplicate(); m.albedo_color = Color(0.5, 0.6, 0.7, 0.16); m.proximity_fade_enabled = false; m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 0.3; m.distance_fade_max_distance = 1.2; q.material = m; dust.mesh = q; dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(dust); dust.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
func dust_zone(z: String) -> void:
	dust.emitting = not z in ["ZS", "ZE", "ZT", "ZO", "ZH"]; var sea := z == "Z9"; dust.emission_box_extents = Vector3(16, 9, 16) if sea else Vector3(7, 3, 7); dust.amount = 420 if sea else 130; dust.scale_amount_max = 2.2 if sea else 1.3
	if sea: dust.gravity = Vector3(0.02, -0.05, 0.03); dust.mesh.material.albedo_color = Color(0.95, 0.78, 0.62, 0.34); dust.mesh.size = Vector2.ONE * 0.034; return # морской снег
	var cold := z == "Z6"; dust.gravity = Vector3(0.1, -0.5, 0.05) if cold else Vector3(0, -0.02, 0); var m: StandardMaterial3D = dust.mesh.material; m.albedo_color = Color(0.7, 0.85, 1.0, 0.4) if cold else Color(0.5, 0.6, 0.7, 0.16); dust.mesh.size = Vector2.ONE * (0.035 if cold else 0.022)
func portal_fx(dt: float) -> void:
	pp = lerpf(pp, portal_pow, clampf(dt * 1.5, 0, 1)); portal_mat.set_shader_parameter("power", pp * (0.96 + 0.04 * sin(Time.get_ticks_msec() * 0.013))); eye = lerpf(eye, portal_eye, clampf(dt * 1.8, 0, 1)); portal_mat.set_shader_parameter("eye", eye); if is_instance_valid(portal_light): portal_light.light_energy = pp * (1.0 - 0.6 * eye) * (5.2 + 0.9 * sin(Time.get_ticks_msec() * 0.021))
# ---- снаряды ----
func ball(col: Color, s: float, hot := 3.0, halo := 0.7) -> Node3D:
	var n := Node3D.new(); add_child(n); var mi := MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = s; sm.height = s * 2; sm.radial_segments = 16; sm.rings = 8; mi.mesh = sm; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(col.r * hot, col.g * hot, col.b * hot); mi.material_override = Fx.hold(m); n.add_child(mi)
	var h := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s * 9; var hm: StandardMaterial3D = Fx.add_mat.duplicate(); hm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; hm.vertex_color_use_as_albedo = false; hm.albedo_color = Color(col.r, col.g, col.b, halo); q.material = Fx.hold(hm); h.mesh = q; n.add_child(h); return n
func shot(k: String, p: Vector3, v: Vector3, dmg: float, n: Node3D, o := {}) -> void: n.global_position = p; var s := {"k": k, "v": v, "dmg": dmg, "n": n, "t": 0.0, "g": 0.0, "mask": 1 | 2 | 8}; s.merge(o, true); shots.append(s)
func acid(p: Vector3, v: Vector3, dmg: float) -> void: shot("acid", p, v, dmg, ball(Color(0.45, 1.0, 0.15), 0.12, 2.0), {"g": 9.0 * G.grav})
func bolt(p: Vector3, v: Vector3, dmg: float) -> void: shot("bolt", p, v, dmg, ball(Color(1.0, 0.3, 0.15), 0.06, 4.0))
func void_orb(p: Vector3, v: Vector3, dmg: float) -> void: shot("void", p, v, dmg, ball(Color(0.55, 0.3, 1.0), 0.28, 3.0), {"home": 1.1})
func ember(p: Vector3, v: Vector3, dmg: float) -> void: shot("ember", p, v, dmg, ball(Color(1.0, 0.34, 0.07), 0.12, 1.15, 0.34))
func orb(p: Vector3, v: Vector3, dmg: float) -> void: shot("orb", p, v, dmg, ball(Color(0.35, 0.8, 1.0), 0.17, 4.0), {"mask": 1 | 4 | 8})
func spit(p: Vector3, v: Vector3, dmg: float, big: bool) -> void: # «Зев» игрока: шар по дуге, большой ком оставляет лужу
	shot("spit", p, v, dmg, ball(Color(0.45, 1.0, 0.15), 0.20 if big else 0.11, 2.0), {"g": 9.0 * G.grav, "mask": 1 | 4 | 8, "big": big})
var pools: Array = []
func pool_acid(p: Vector3, n: Vector3, dmg: float) -> void: # лужа: жжёт всех, кто в ней стоит, кроме хозяина
	var r := 2.3; var q := Fx.pool(p, true, r * 1.15); if q: q.mesh.material.albedo_color = Color(0.16, 0.42, 0.03)
	var l := OmniLight3D.new(); l.light_color = Color(0.45, 1.0, 0.2); l.light_energy = 1.6; l.omni_range = 5.0; l.light_specular = 0.2; add_child(l); l.global_position = p + n * 0.5; var tw := l.create_tween(); tw.tween_interval(4.6); tw.tween_property(l, "light_energy", 0.0, 1.4); tw.tween_callback(l.queue_free)
	pools.append({"p": p, "r": r, "t": 6.0, "k": 0.0, "dmg": dmg})
func pools_tick(dt: float) -> void:
	for s in pools.duplicate():
		s.t -= dt; s.k -= dt; if s.t <= 0: pools.erase(s); continue
		if s.k > 0: continue
		s.k = 0.35; var a := randf() * TAU; Fx.parts(s.p + Vector3(cos(a), 0.05, sin(a)) * s.r * sqrt(randf()) * 0.8, Vector3.UP, {"n": 3, "life": 0.9, "v0": 0.3, "v1": 1.2, "g": 0.4, "damp": 0.8, "spread": 25.0, "size": 0.34, "smoke": true, "sc": [0.4, 1.7], "gc": [Color(0.45, 0.75, 0.12, 0.35), Color(0.35, 0.5, 0.1, 0)]})
		for e in get_tree().get_nodes_in_group("hurt"):
			if e == player or not is_instance_valid(e): continue
			var c: Vector3 = e.global_position; if Vector2(c.x - s.p.x, c.z - s.p.z).length() < s.r + (1.2 if not e is Enemy else 0.2) and absf(c.y - s.p.y) < 1.6: e.hurt(s.dmg, c + Vector3.UP * 0.4, Vector3.UP * 0.1, "acid")
func throw_grenade(p: Vector3, v: Vector3, fuse: float, by_player: bool) -> void:
	var b := RigidBody3D.new(); b.collision_layer = 0; b.collision_mask = 1 | 8; b.mass = 0.5; b.continuous_cd = true; var cs := CollisionShape3D.new(); var sp := SphereShape3D.new(); sp.radius = 0.07; cs.shape = sp; b.add_child(cs); var pm := PhysicsMaterial.new(); pm.bounce = 0.35; pm.friction = 0.8; b.physics_material_override = pm; b.angular_damp = 2.0; add_child(b); b.global_position = p; b.linear_velocity = v; b.angular_velocity = Vector3(randf(), randf(), randf()) * 12; var m := Ent.model("pk_grenade", p); b.add_child(m); b.process_mode = Node.PROCESS_MODE_PAUSABLE
	get_tree().create_timer(fuse, false).timeout.connect(func(): if is_instance_valid(b): Fx.explode(b.global_position + Vector3.UP * 0.2, 130 if by_player else 38, 5.5, player if by_player else null); b.queue_free())
func place_mine(p: Vector3, nrm: Vector3) -> void:
	var m := Ent.model("pk_mine", p); add_child(m); m.global_position = p; if nrm.y < 0.95: m.quaternion = Quaternion(Vector3.UP, nrm)
	mines.append({"n": m, "t": 1.0, "p": p + nrm * 0.1})
func projectiles(dt: float) -> void:
	pools_tick(dt)
	var ss := get_world_3d().direct_space_state
	for s in shots.duplicate():
		if not is_instance_valid(s.n): shots.erase(s); continue
		s.t += dt; s.v.y -= s.g * dt; if s.has("home") and not player.dead: var want: Vector3 = (player.global_position + Vector3.UP * 1.2 - s.n.global_position).normalized() * s.v.length(); s.v = s.v.lerp(want, clampf(dt * s.home, 0, 1)).normalized() * s.v.length()
		var a: Vector3 = s.n.global_position; var b: Vector3 = a + s.v * dt; var q := PhysicsRayQueryParameters3D.create(a, b, s.mask); if s.k in ["orb", "spit"]: q.exclude = [player.get_rid()]
		var r := ss.intersect_ray(q)
		if s.k in ["bolt", "void", "acid", "ember"] and not player.dead and r.is_empty() and Geometry3D.get_closest_point_to_segment(player.global_position + Vector3.UP * 1.0, a, b).distance_to(player.global_position + Vector3.UP * 1.0) < (0.75 if s.k == "void" else 0.5): r = {"position": b, "normal": -s.v.normalized(), "collider": player}
		if r or s.t > 7.0:
			var p: Vector3 = r.position if r else b
			match s.k:
				"acid": Fx.parts(p, Vector3.UP, {"n": 16, "life": 0.6, "size": 0.12, "v0": 1.5, "v1": 5.0, "gc": [Color(0.5, 1.4, 0.15, 1), Color(0.2, 0.6, 0.05, 0)]}); Sfx.at("acid_hit", p); Fx.flash(p, Color(0.4, 1, 0.2), 2, 5, 0.2); splash(p, s.dmg, 1.7)
				"spit":
					if r and r.collider is Kraken.Seg: r.collider.hurt(s.dmg, p, s.v.normalized(), "acid"); player.shot_hit()
					Fx.parts(p, r.get("normal", Vector3.UP), {"n": 40 if s.big else 20, "life": 0.7, "size": 0.16 if s.big else 0.12, "v0": 1.5, "v1": 8.0 if s.big else 5.5, "spread": 70.0, "gc": [Color(0.5, 1.4, 0.15, 1), Color(0.2, 0.6, 0.05, 0)]}); Sfx.at("acid_hit", p, 5 if s.big else 2, 0.12); Fx.flash(p, Color(0.45, 1, 0.2), 5 if s.big else 3, 8 if s.big else 5, 0.25); G.shake(0.25 if s.big else 0.08, p); var R: float = 3.4 if s.big else 1.9
					for e in get_tree().get_nodes_in_group("hurt"):
						if e == player: continue
						var c: Vector3 = e.global_position + Vector3.UP * e.get_meta("h", 0.5); var d: float = 0.0 if r and r.collider == e else maxf(0.0, c.distance_to(p) - (0.0 if e is Enemy else 1.2)); if d < R: e.hurt(s.dmg * (1.0 - 0.65 * d / R), p if d == 0.0 else c, (c - p + s.v.normalized()).normalized(), "acid"); player.shot_hit()
					if s.big: pool_acid(p, r.get("normal", Vector3.UP), 9.0)
				"bolt": Fx.impact(p, r.get("normal", Vector3.UP), "metal"); if r and r.collider == player: player.hurt(s.dmg * G.dmg_mul(), a, s.v.normalized())
				"void": Fx.parts(p, Vector3.UP, {"n": 20, "life": 0.5, "size": 0.25, "v0": 1.0, "v1": 6.0, "g": 0.0, "gc": [Color(1.2, 0.7, 2, 1), Color(0.4, 0.1, 1, 0)]}); Fx.flash(p, Color(0.6, 0.3, 1), 5, 9, 0.25); Sfx.at("orb_hit", p); splash(p, s.dmg, 2.2)
				"ember": Fx.parts(p, Vector3.UP, {"n": 22, "life": 0.6, "size": 0.16, "v0": 1.0, "v1": 6.5, "spread": 80.0, "gc": [Color(2.0, 1.0, 0.3, 1), Color(1.0, 0.25, 0.05, 0)]}); Fx.flash(p, Color(1, 0.6, 0.25), 4, 8, 0.22); Sfx.at("orb_hit", p, -2); splash(p, s.dmg, 1.9)
				"orb":
					Fx.ring(p, 3.5, Color(0.4, 0.85, 1)); Fx.flash(p, Color(0.4, 0.85, 1), 8, 12, 0.35); Sfx.at("orb_hit", p, 4); G.shake(0.3, p)
					for e in get_tree().get_nodes_in_group("hurt"):
						if e == player: continue
						var c: Vector3 = e.global_position + Vector3.UP * e.get_meta("h", 0.5); var d := c.distance_to(p)
						if d < 4.5: Fx.arc(p, c, Color(0.45, 0.85, 1), 0.03, 0.15, 0.5); e.hurt(s.dmg * (1.0 - d / 7.0), c, (c - p).normalized(), "arc")
			s.n.queue_free(); shots.erase(s)
		else: s.n.global_position = b; if s.k in ["acid", "void", "ember", "spit"] and randf() < 0.5: Fx.parts(b, Vector3.UP, {"n": 1, "life": 0.4, "size": 0.18, "v0": 0.0, "v1": 0.4, "g": 0.0, "gc": [Color(0.4, 0.9, 0.1, 0.5), Color(0.2, 0.5, 0, 0)] if s.k in ["acid", "spit"] else ([Color(1.4, 0.7, 0.2, 0.6), Color(0.7, 0.15, 0.05, 0)] if s.k == "ember" else [Color(0.7, 0.4, 1.4, 0.6), Color(0.3, 0.1, 0.8, 0)])})
	for m in mines.duplicate():
		m.t -= dt
		if m.t < 0:
			for e in get_tree().get_nodes_in_group("enemy") + ([boss] if boss and boss.live else []) + ([act.cat] if act is Surface and is_instance_valid(act.cat) else []) + (get_tree().get_nodes_in_group("hurt").filter(func(q): return q is Kraken.Seg) if act is Ship else []): if (e is Boss or e is Kraken.Seg or not e.dead) and e.global_position.distance_to(m.p) < (2.0 if e is Enemy else 4.5): Fx.explode(m.p, 170, 6.0, player); m.n.queue_free(); mines.erase(m); break
func splash(p: Vector3, dmg: float, r: float) -> void:
	var d: float = (player.global_position + Vector3.UP).distance_to(p); if d < r: player.hurt(dmg * G.dmg_mul() * (1.0 - d / r * 0.5), p, (player.global_position - p).normalized())
func foes_near(r: float) -> int: # живые враги рядом с игроком: очередь отрядов ждёт, пока место освободится
	var n := 0; for e in get_tree().get_nodes_in_group("enemy"): if not e.dead and e.process_mode != PROCESS_MODE_DISABLED and e.global_position.distance_to(player.global_position) < r: n += 1
	return n
func nav_floor(nm: NavigationMesh, top: float) -> void: # крыши, на которые с пола не попасть, врагам не нужны: клещ, залетевший туда, не нашёл бы дороги вниз
	var v := nm.get_vertices(); var n := nm.get_polygon_count(); var by := {}; var own := range(n); var P := []; var low := {}
	var root := func(i: int) -> int:
		while own[i] != i: i = own[i]
		return i
	for i in n:
		P.append(nm.get_polygon(i))
		for k in P[i]: var a: int = root.call(i); var b: int = root.call(by.get(k, i)); own[a] = b; by[k] = i
	for i in n:
		var y := 0.0; for k in P[i]: y += v[k].y / P[i].size()
		if y < top: low[root.call(i)] = true
	nm.clear_polygons(); for i in n: if low.has(root.call(i)): nm.add_polygon(P[i])
