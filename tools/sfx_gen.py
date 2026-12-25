"""Stable Audio 3 → work/sfx/raw/<звук>.wav с отбором без ушей: дубли с разными seed, оценка меткой SoundAnalysis (ожидаемые классы минус «музыка/гудок») и клиппингом.
python3 tools/sfx_gen.py [звук …]   — итоги в work/sfx/pick.json"""
import json,os,subprocess,sys,wave,array,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW=R+'/work/sfx/raw/'; TK=R+'/work/sfx/takes/'; os.makedirs(TK,exist_ok=True)
M=os.path.expanduser('~/Projects/YT/music-models/stable-audio-3/optimized/mlx'); CL=R+'/work/tools_swift/classify'
gun=['gunshot_gunfire','artillery_fire','firecracker','boom']; metal=['hammer','glass_clink','cutlery_silverware','cowbell','dishes_pots_pans','coin_dropping','thump_thud','bowling_impact','gong','door']
beast=['dog_growl','lion_roar','pig_oink','burp','snoring','breathing','frog_croak','elk_bugle','screaming']; step=['person_walking','person_running','person_shuffling','thump_thud','knock','crumpling_crinkling','tap']
elec=['fire_crackle','firecracker','electric_shaver','fly_buzz','bee_buzz','mosquito_buzz','thunder','crumpling_crinkling','fireworks']; boom=['boom','artillery_fire','gunshot_gunfire','thunder','eruption','fireworks','thunderstorm','thump_thud','door_slam']
J={
'pistol_1':('a single pistol gunshot in a concrete room, echo, then silence',2,gun),'pistol_2':('one loud 9mm handgun shot indoors, sharp crack, then silence',2,gun),'pistol_3':('single pistol shot in a bunker corridor, punchy, slap echo, then silence',2,gun),
'shotgun':('a single loud shotgun blast in a big metal hall, deep boom, long echo',3,gun),'pump':('pump action shotgun racked once, two metallic clacks, close up, then silence',2,['ratchet_and_pawl','gunshot_gunfire','camera','typewriter','drawer_open_close','hammer','door']),
'reload_pistol':('pistol magazine removed and inserted, slide racked, metallic clicks, close up',2,['ratchet_and_pawl','camera','typewriter','drawer_open_close','click','hammer','door','typing','gunshot_gunfire']),
'arc_1':('short electric arc discharge, crackling high voltage spark, then silence',2,elec),'arc_2':('tesla coil zap, buzzing crackling electricity burst, then silence',2,elec),'arc_3':('sharp electrical short circuit spark crackle, then silence',2,elec),
'orb':('a deep whoosh with crackling electricity flying away, then silence',2,elec+['whoosh_swoosh_swish','boom']),'orb_hit':('electric explosion, deep boom and crackling sparks',3,boom+elec),
'explode':('hand grenade explosion inside a concrete hall, huge bass boom, debris falling',4,boom),'blast_far':('distant heavy explosion rumbling through a building, low boom, dust falling',5,boom),
'swing_1':('single fast whoosh of a stick through air, then silence',2,['whoosh_swoosh_swish']),'swing_2':('quick heavy whoosh swing, then silence',2,['whoosh_swoosh_swish']),'swing_3':('one short aggressive swish through air, then silence',2,['whoosh_swoosh_swish']),
'clang_1':('metal crowbar hits a steel pipe once, ringing clang, then silence',2,metal),'clang_2':('hammer hits a thick metal plate once, clank, then silence',2,metal),'clang_3':('metal bar strikes concrete once, sharp clink, then silence',2,metal),
'flesh_hit_1':('a hard punch into a body, wet thud, then silence',2,['slap_smack','thump_thud','liquid_squishing','crushing']),'flesh_hit_2':('heavy blow to raw meat, wet smack, then silence',2,['slap_smack','thump_thud','liquid_squishing','crushing']),'flesh_hit_3':('squelchy wet impact, splat, then silence',2,['slap_smack','thump_thud','liquid_squishing','crushing','liquid_splashing']),
'rifle_1':('one automatic rifle gunshot in a warehouse, dry crack, then silence',2,gun),'rifle_2':('single military rifle shot indoors, punchy, short echo, then silence',2,gun),'rifle_3':('single assault rifle gunshot in a concrete hall, then silence',2,gun),
'glass_break':('a big glass window shatters, shards fall on the floor',3,['glass_breaking','glass_clink']),'wood_break':('wooden crate smashed into pieces, planks cracking',2,['wood_cracking','crushing','chopping_wood']),
'mite_idle':('small insect creature chittering and clicking, close',2,['insect','cricket_chirp','rattle_instrument','snake_rattle','bird_vocalization','squeak','typing']),'mite_leap':('small alien creature shrill screech, then silence',2,['screaming','bird_squawk','cat','squeak']),'mite_die':('small creature dying shriek and wet crunch, then silence',2,['screaming','bird_squawk','squeak','crushing','liquid_squishing']),
'carrier_idle':('zombie raspy breathing and low groan, gurgling throat',3,beast),'carrier_attack':('zombie aggressive snarl and roar, then silence',2,beast),'carrier_die':('zombie long dying groan, gurgling exhale, then body falls',3,beast),
'hound_idle':('large beast low menacing growl',2,beast),'hound_charge':('monstrous dog howl rising in pitch',2,['dog_howl','coyote_howl','elk_bugle','screaming','lion_roar']),'hound_blast':('sonic boom shockwave, deep concussive blast with distorted roar',3,boom+['lion_roar']),'hound_die':('large beast dying howl fading out',3,['dog_howl','coyote_howl','elk_bugle','screaming','lion_roar','dog_growl','dog_whimper']),
'spitter_idle':('huge toad croaking, bubbling wet throat',2,beast+['frog','gargling']),'spit':('monster spits a wet blob, splat, then silence',2,['liquid_splashing','liquid_squishing','cough','burp','whoosh_swoosh_swish','slap_smack']),'acid_hit':('acid splash sizzling on metal, hiss',2,['frying_food','liquid_splashing','snake_hiss','liquid_spraying','fire_crackle']),'spitter_die':('large wet monster dying, gurgling groan and splat',3,beast+['gargling','liquid_squishing']),
'soldier_die':('man dying groan muffled by a mask, then body falls on concrete',2,['yell','shout','screaming','sigh','gasp','cough','thump_thud','breathing']),'soldier_pain_1':('short male grunt of pain, muffled, then silence',2,['yell','shout','gasp','cough','sigh','battle_cry']),'soldier_pain_2':('man grunts in pain once, then silence',2,['yell','shout','gasp','cough','sigh','battle_cry']),'soldier_pain_3':('man short pained yell, muffled by helmet, then silence',2,['yell','shout','gasp','cough','sigh','battle_cry']),
'drone_idle':('small quadcopter drone hovering, propellers whirring steadily',4,['mechanical_fan','helicopter','mosquito_buzz','bee_buzz','fly_buzz','engine','hair_dryer','electric_shaver','aircraft']),'drone_shot':('short laser zap shot, then silence',2,elec+['whoosh_swoosh_swish','gunshot_gunfire']),'drone_die':('small machine explodes, electric fizz and metal parts falling',3,boom+elec+metal),
'boss_roar':('gigantic monster roar, deep bellow in a huge cave',5,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming','thunder']),'boss_pain':('gigantic monster roars in pain, deep, big hall echo',3,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming']),'boss_die':('colossal monster long dying roar fading into low rumble',7,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming','thunder']),'boss_emerge':('deep rumble, thunder and crackling electric storm, low monstrous bellow',6,['lion_roar','thunder','thunderstorm','boom','whale_vocalization','eruption']),
'boss_shot':('deep heavy whoosh with dark rumble, then silence',2,['whoosh_swoosh_swish','boom','thunder']),'boss_slam':('colossal impact on a steel floor, massive metal boom, shaking hall',3,boom+metal),'shield_hit':('glassy electric ripple impact, then silence',2,['glass_clink','wind_chime','chime','singing_bowl','bell','glass_breaking']+elec),
'amb_boiler':('old coal boiler house interior ambience, deep furnace rumble, burning fire, hissing steam pipes, steady',12,['engine','fire','fire_crackle','steam_hiss','boiling','mechanical_fan','thunder','rail_transport']),'amb_shelter':('quiet underground bunker room tone, ventilation hum, distant water drips, faint electrical buzz, steady',12,['mechanical_fan','air_conditioner','liquid_dripping','rain','wind','hair_dryer']),
'wheel_turn':('rusty iron valve wheel turned with effort, metal squeaking and creaking, then a pipe groans',3,['squeak','door','train_wheels_squealing','ratchet_and_pawl','door_sliding','saw']),'rocket':('single small rocket launched, sharp ignition whoosh flying away, then silence',3,['whoosh_swoosh_swish','fireworks','firecracker','artillery_fire','aircraft','boom']),
'shield_up':('energy force field powering up, rising electric hum with deep bass, then a steady shimmer',3,elec+['boom','electric_shaver','engine']),'drone_alert':('electronic warning chirp of a small military robot, two rising synthetic beeps, then silence',2,['beep','alarm_clock','smoke_detector','click','telephone','bird_chirp_tweet']),
'portal_surge':('roaring electric storm vortex, deep bass swell, crackling lightning',5,['thunder','thunderstorm','boom','wind']+elec),
'blast_door':('huge steel vault door grinding open, hydraulic motor, heavy metal clunk',4,['door','door_sliding','engine','power_windows','train_wheels_squealing','door_slam','rail_transport']),'door_open':('industrial sliding metal door opens with pneumatic hiss, then clunk',2,['door_sliding','door','whoosh_swoosh_swish','power_windows','train','drawer_open_close']),
'turbine_start':('large industrial water pump motor starting, deep mechanical hum getting faster',6,['engine_starting','engine','aircraft','vacuum_cleaner','airplane','engine_accelerating_revving','power_tool','hair_dryer']),'coil':('massive high voltage discharge, electric buzz and crack',3,elec+boom),'switch':('heavy industrial lever switch thrown, metal clunk, then silence',2,['door','ratchet_and_pawl','hammer','click','door_slam','drawer_open_close','knock']),
**{'step_concrete_%d'%i:('one single heavy boot footstep on concrete floor, then silence',2,step) for i in(1,2,3)},**{'step_metal_%d'%i:('one single boot footstep on a metal catwalk, then silence',2,step+['door','hammer']) for i in(1,2,3)},
**{'step_snow_%d'%i:('one single boot footstep crunching in snow, then silence',2,step+['crushing']) for i in(1,2,3)},**{'step_tile_%d'%i:('one single boot footstep on hard tile floor, then silence',2,step) for i in(1,2,3)},
'player_hurt_1':('man grunts in pain, close, then silence',2,['yell','shout','gasp','cough','sigh']),'player_hurt_2':('short pained male exhale, close, then silence',2,['yell','shout','gasp','cough','sigh','breathing']),'player_hurt_3':('man gets hit, short oof grunt, then silence',2,['yell','shout','gasp','cough','sigh']),
'medkit':('zipper opened and bandage unrolled, cloth foley',2,['zipper','tearing','crumpling_crinkling','scissors']),'mine_place':('metal device placed on the floor, magnetic clunk and click, then silence',2,metal+['click','door','drawer_open_close']),
'amb_base':('ventilation fan noise in a concrete basement, steady low air hum',20,['mechanical_fan','air_conditioner','engine','train','subway_metro']),'amb_hall':('large factory hall background noise, machines running far away, air handling',20,['mechanical_fan','air_conditioner','engine','train','subway_metro']),'amb_cave':('vast ice cave, low wind moan, slow water drips with echo',30,['wind','liquid_dripping','water','wind_noise_microphone']),'amb_wind':('arctic blizzard wind howling, gusts of snow',30,['wind','wind_noise_microphone','thunderstorm']),
# главы «По ту сторону» и «Поверхность»
'skat_idle':('strange flying alien creature, airy clicking purr and soft whistle, close',2,beast+['bird_vocalization','whale_vocalization','insect','bird_squawk','owl_hoot','whoosh_swoosh_swish']),
'skat_aim':('flying alien beast rising screech before attack, tense',2,['screaming','bird_squawk','elk_bugle','bird_vocalization','lion_roar','squeak','whale_vocalization']),
'skat_dive':('fast heavy whoosh of huge wings passing by very close, air rush',2,['whoosh_swoosh_swish','bird_flapping','screaming','bird_squawk','wind']),
'skat_shot':('creature spits a burning fireball, short fiery whoosh, then silence',2,['whoosh_swoosh_swish','fire_crackle','fireworks','boom','fire','firecracker']),
'skat_pain_1':('alien bird creature short pained shriek, then silence',2,['screaming','bird_squawk','bird_vocalization','squeak','dog_yip','elk_bugle']),'skat_pain_2':('flying monster hurt, short raspy squawk, then silence',2,['screaming','bird_squawk','bird_vocalization','squeak','dog_yip','elk_bugle']),
'skat_die':('large flying creature long falling death shriek fading, then heavy thud',3,['screaming','bird_squawk','bird_vocalization','elk_bugle','lion_roar','thump_thud','whale_vocalization']),
'whale':('deep mournful blue whale song echoing in a gigantic cave, slow, enormous',8,['whale_vocalization','elk_bugle','foghorn','lion_roar','owl_hoot','cow_moo']),
'splash':('huge ocean wave crashes on rocks, heavy water splash and spray, close',3,['liquid_splashing','water','waterfall','ocean','sea_waves','rain','underwater_bubbling','liquid_pouring']),
'amb_beyond':('vast alien cavern under an ocean, low deep drone, distant water dripping, slow wind through giant bones',24,['wind','cave','water','thunder','ocean','underwater_bubbling','wind_noise_microphone','liquid_dripping','rain']),
'loop_heli':('large military transport helicopter flying close overhead, steady rotor chop and turbine',8,['helicopter','aircraft','engine','mechanical_fan']),
'loop_engine':('heavy tracked snow vehicle diesel engine idling and rumbling, close, steady',8,['engine','engine_idling','tractor','bus','motorcycle','train','lawn_mower','aircraft','rail_transport']),
'mg_1':('single heavy machine gun shot outdoors, hard punchy crack, short tail, then silence',2,gun),'mg_2':('one fifty caliber gunshot outdoors, deep punch, then silence',2,gun),'mg_3':('one machine gun shot outdoors, punchy, distant echo, then silence',2,gun),
'groan':('old ship hull metal creaking and groaning under stress, then heavy metal crash',4,['door','squeak','metal','train_wheels_squealing','rail_transport','crushing','boom','thunder','thump_thud','door_slam']),
# оружие и главы 4–6
**{'rifle_far_%d'%i:('one high powered sniper rifle gunshot outdoors, very loud sharp crack and long rolling echo, then silence',3,gun+['thunder']) for i in(1,2)},
'reload_rifle':('assault rifle magazine removed, new magazine clicked in, charging handle pulled, metallic, close up',3,['ratchet_and_pawl','camera','typewriter','drawer_open_close','click','hammer','door','typing','gunshot_gunfire']),
'zev_big':('large slimy creature vomits a heavy wet blob, deep wet belch and splat, then silence',2,['liquid_splashing','liquid_squishing','cough','burp','whoosh_swoosh_swish','slap_smack']),
'zev_1':('small alien creature spits a wet blob, quick wet pop and whoosh, then silence',2,['liquid_splashing','liquid_squishing','cough','burp','whoosh_swoosh_swish','slap_smack']),'zev_2':('slimy squirt, wet pop, quick whoosh, then silence',2,['liquid_splashing','liquid_squishing','cough','burp','whoosh_swoosh_swish','slap_smack']),
'zev_dry':('small creature weak wet gurgle and choke, close',2,beast+['gargling','cough','liquid_squishing']),
'amb_ship':('inside a big ship hull, deep diesel engine hum through steel walls, slow metal creaks, water sloshing outside',24,['engine','ship','boat_water_vehicle','air_conditioner','mechanical_fan','train','subway_metro','underwater_bubbling','water']),
'amb_sea':('stormy arctic sea wind and waves hitting a ship hull, ice floes knocking, night',24,['wind','ocean','sea_waves','water','wind_noise_microphone','rain','boat_water_vehicle']),
'amb_engine':('huge ship diesel engine room, loud pistons running steadily, machinery',20,['engine','train','engine_idling','tractor','rail_transport','mechanical_fan','ship']),
'horn':('huge ship fog horn, one long deep blast at sea, echo',6,['foghorn','air_horn','train_horn','ship','boat_water_vehicle']),
**{'heavy_step_%d'%i:('one single very heavy armored boot step on a steel deck, metal clank, then silence',2,step+['door','hammer','boom']) for i in(1,2,3)},
**{'shield_%d'%i:('bullet ricochets off a thick steel plate, sharp metal ping, then silence',2,metal+['gunshot_gunfire','bell','wind_chime']) for i in(1,2,3)},
'heavy_bash':('heavy steel shield slams into a body, metal thud and grunt, then silence',2,metal+boom),
'steam':('high pressure steam burst from a broken pipe, long hiss',3,['steam','frying_food','hiss','wind','water','fire','rain','waterfall','liquid_spraying']),
'cage_open':('heavy rusty iron cage door unlocks and swings open, creak and clang',3,['door','squeak','metal','door_slam','drawer_open_close']+metal),
'flood':('sea water rushing into a ship compartment, roaring flow',8,['water','waterfall','liquid_splashing','stream_burbling','ocean','rain','liquid_pouring','water_tap_faucet']),
'tent_slam_1':('giant wet tentacle slams onto a steel deck, enormous thud and splash, then silence',3,boom+['liquid_splashing','slap_smack','water']),'tent_slam_2':('colossal wet flesh impact on a metal deck, deep boom, water spray, then silence',3,boom+['liquid_splashing','slap_smack','water']),
'kraken_roar':('gigantic sea monster roar from under water, deep bellow with bubbling, enormous',5,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming','thunder','cow_moo']),
'kraken_pain':('gigantic sea monster shrieks in pain, deep and wet',3,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming','cow_moo']),
'kraken_die':('gigantic sea monster long dying bellow sinking under water, bubbles',6,['lion_roar','elk_bugle','whale_vocalization','dog_growl','screaming','cow_moo','underwater_bubbling','water']),
'ice_crack':('thick sea ice cracks loudly, sharp booming crack running across a frozen lake',3,['wood_cracking','thunder','boom','firecracker','crushing','gunshot_gunfire','glass_breaking','fireworks']),
'swim_1':('a man wades through deep water, one splash',2,['liquid_splashing','water','swimming','liquid_pouring']),'swim_2':('one arm stroke splash in water, close',2,['liquid_splashing','water','swimming','liquid_pouring']),
'amb_town':('empty northern town at night, wind between concrete buildings, distant metal banging, deep low ocean rumble in the sky',24,['wind','wind_noise_microphone','thunder','ocean','rain','traffic_noise']),
'amb_flip':('vast open ocean at night, slow swell between ice floes, water lapping, light wind',24,['ocean','sea_waves','water','wind','boat_water_vehicle','liquid_splashing','underwater_bubbling']),
'flip':('huge reversed whoosh rising with deep sub bass drop, air pressure sucks in and slams, cinematic',4,['whoosh_swoosh_swish','boom','thunder','wind','thunderstorm','aircraft']),
'rubble':('concrete wall of a building collapses, bricks and debris falling, dust',4,['crushing','boom','thunder','glass_breaking','wood_cracking','eruption','thump_thud']),
'amb_keeper':('gigantic empty stone hall, low resonant drone, crystals ringing very far away, slow deep heartbeat',24,['wind','cave','gong','singing_bowl','thunder','bell','heart_sounds_heartbeat','wind_chime']),
'crystal_1':('large crystal grows quickly, glassy crackling and ringing, then silence',2,['glass_clink','wind_chime','glass_breaking','chime','ice','bell']),'crystal_2':('ice crystals crackling and freezing fast, glassy, then silence',2,['glass_clink','wind_chime','glass_breaking','chime','ice','bell']),
}
BAD=['siren','police_siren','emergency_vehicle','sheep_bleat','music','keyboard_musical','synthesizer','air_horn','truck','electric_piano','harpsichord','trumpet','trombone','speech','cat_meow','singing']
def clip(p):
    w=wave.open(p); a=array.array('h' if w.getsampwidth()==2 else 'i',w.readframes(w.getnframes())); m=32700 if w.getsampwidth()==2 else 2**31*0.998; return sum(1 for v in a[::3] if abs(v)>=m)*3/max(1,len(a))
def classify(ps):
    o={}
    for l in subprocess.run([CL,*ps],capture_output=True,text=True).stdout.splitlines():
        if '|' in l: a,b=l.split('|'); o[a.strip()]={x.rsplit(' ',1)[0].strip():float(x.rsplit(' ',1)[1]) for x in b.split(',') if x.strip()}
    return o
PK=R+'/work/sfx/pick.json'; pick=json.load(open(PK)) if os.path.exists(PK) else {}
for k in (sys.argv[1:] or list(J)):
    if k in pick and not sys.argv[1:]: continue
    pr,s,exp=J[k]; best=None; base=0 if k not in pick or not sys.argv[1:] else pick[k].get('n',0)
    for rnd in range(3):
        ps=[]
        for t in range(2 if s<15 else 1):
            sd=101+base+rnd*2+t+(hash(k[-1])%7 if k[-1].isdigit() else 0)*0+(int(k[-1])*50 if k[-1].isdigit() else 0); p=f'{TK}{k}.{sd}.wav'
            if not os.path.exists(p): subprocess.run([M+'/.venv/bin/python','scripts/sa3_mlx.py','--prompt',pr,'--dit','sm-sfx','--decoder','same-s','--seconds',str(s),'--seed',str(sd),'--out',p],cwd=M,capture_output=True)
            if os.path.exists(p): ps.append(p)
        c=classify(ps)
        for p in ps:
            d=c.get(os.path.basename(p),{}); e=max([d.get(x,0) for x in exp]+[0]); b=max([d.get(x,0) for x in BAD]+[0]); cl=clip(p); sc=e-.6*b-min(1,cl*200)
            if best is None or sc>best[0]: best=(sc,p,d,cl)
        if best and best[0]>.55: break
    sc,p,d,cl=best; shutil.copy(p,RAW+k+'.wav'); pick[k]=dict(score=round(sc,2),take=os.path.basename(p),top=d,clip=round(cl,5),n=base+rnd*2+2); json.dump(pick,open(PK,'w'),ensure_ascii=False,indent=0)
    print(k,round(sc,2),dict(list(d.items())[:3]),'clip',round(cl,4),flush=True)
print('ALLDONE')
