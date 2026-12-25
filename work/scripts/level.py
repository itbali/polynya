"""Описание уровня: все зоны. Координаты Blender (Z вверх), метры."""
import math,random
from mathutils import Vector,Matrix,noise
from kit import *; from furn import *; from rooms import *; import houses as hs
WARM=(1,.82,.6); WHITE=(1,.93,.82); COOL=(.72,.9,1); RED=(1,.15,.07); BLUE=(.2,.55,1); GREEN=(.3,1,.55)
FZ=-9.0 # пол нижнего уровня
def crates(Z,x,y,z,n=3,r=1.2):
    for i in range(n): Z.prop(Z.rng.choice(['wooden_crate_01','wooden_crate_02','wooden_military_crate','cardboard_box_01','plastic_crate_02']),x+Z.rng.uniform(-r,r),y+Z.rng.uniform(-r,r),z,Z.rng.uniform(0,360))
def z0():
    Z=Zone('Z0'); x0,y0,x1,y1=-5,0,5,8; h=3.2
    Z.room(x0,y0,x1,y1,0,h,'metlah','paint_green','ceiling',ops={'n':[(-.9,.9,0,2.3)]},split=1.6,wl2='plaster'); Z.trim(x0,y0,x1,y1,0,.12,.03,'black',{'n':[(-1.1,1.1)]}); Z.trim(x0,y0,x1,y1,1.58,.04,.012,'steel_grey',{'n':[(-1.1,1.1)]},0)
    for i in range(7): locker(Z,-4.72,1.1+i*.44,0,-90 if False else 90,open_=i in(2,5),mat='steel_green' if i<4 else 'steel_blue')
    for i in range(6): locker(Z,1.2+i*.44,.28,0,180,open_=i==1,mat='steel_blue')
    bench(Z,-3.2,2.6,0,90,2.6); bench(Z,2.6,1.6,0,0,1.8)
    # стойка костюма «Панцирь»
    Z.box(3.7,3.0,0,4.98,4.6,.18,'steel_dark',.03,col=True); Z.box(4.6,3.0,.18,4.98,4.6,2.6,'steel_dark',.03,col=True); Z.box(3.9,3.1,2.45,4.98,4.5,2.7,'steel_yellow',.03)
    for yy in (3.12,4.42): Z.box(4.5,yy,.3,4.62,yy+.06,2.3,'em_blue',.01)
    Z.pipe([(4.8,3.3,2.6),(4.8,3.3,3.2)],.05,'steel_plain'); Z.pipe([(4.8,4.3,2.6),(4.8,4.3,3.2)],.05,'rust'); Z.light(4.2,3.8,2.3,BLUE,14,.6,.6,rng=4)
    Z.prop('metal_office_desk',2.9,7.35,0,180); Z.prop('classic_laptop',2.6,7.3,.79,170,.7,None); Z.prop('office_notepads',3.3,7.3,.79,0,.8,None); Z.prop('SchoolChair_01',2.8,6.3,0,200); Z.prop('desk_lamp_arm_01',3.6,7.5,.79,200,.8,None)
    Z.prop('metal_tool_chest',-2.2,7.65,0,0); Z.prop('metal_toolbox',-3.0,7.6,0,15); Z.prop('steel_frame_shelves_02',-4.6,6.6,0,90); Z.prop('plastic_crate_02',-4.6,6.6,1.0,90,.9,None); Z.prop('plastic_jerrycan',-4.6,6.75,.12,40,1,None); Z.prop('korean_fire_extinguisher_01',1.5,7.78,0,0); Z.prop('metal_trash_can',-4.2,.5,0,0,.6)
    Z.prop('wall_clock',-2.6,7.95,2.45,0,1.3,None); Z.prop('fire_alarm',1.3,7.98,1.5,0,1.3,None); Z.prop('old_gas_mask',-3.0,2.6,.46,30,.9,None,tilt=(90,0)); Z.prop('cardboard_box_01',4.4,6.0,0,20); Z.prop('cardboard_box_01',4.35,5.95,.34,55,.9,None)
    Z.tube_light(-2.2,4,h,'x',mat='em_white',power=70); Z.tube_light(2.2,4,h,'x',mat='em_white',power=60,blink=1); Z.tube_light(2.2,1.2,h,'x',off=True)
    Z.pipe([(x0+.25,y0,2.9),(x0+.25,y1,2.9)],.09,'steel_red'); Z.pipe([(x0+.5,y0,2.95),(x0+.5,y1,2.95)],.06,'steel_plain'); tray(Z,0,0,0,8,2.85,.4,6,h); vent(Z,'y',y0,-1.8,2.3,1.0,.5,1); vent(Z,'x',x1,6.6,2.3,.8,.5,-1)
    Z.decal('poster1',(4.99,1.8,1.75),(-1,0,0),.7,1.0); Z.decal('poster2',(-1.7,7.99,1.75),(0,-1,0),.7,1.0); Z.decal('map1',(3.1,7.985,1.98),(0,-1,0),1.42,1.42); Z.decal('sign_z0',(0,7.98,2.62),(0,-1,0),1.3,.3); Z.decal('grime1',(-4.99,5.5,1.4),(1,0,0),2.4,2.6); Z.decal('leak1',(2.2,.01,2.2),(0,1,0),1.2,2.0); Z.decal('blood_pool',(-.4,3.2,0),(0,0,1),1.5,1.5,1.0); Z.decal('grime_floor',(1,4,0),(0,0,1),5,5)
    Z.ent('start',-1.2,3.0,.02,0); Z.ent('pickup',-3.0,7.35,.35,0,kind='crowbar'); Z.ent('pickup',2.2,7.35,.82,0,kind='battery'); Z.ent('pickup',-4.6,6.6,1.5,0,kind='medkit')
    Z.ent('door',0,8.3,0,0,id='d0',w=1.8,h=2.3,style='slide',lock='barricade'); Z.ent('barricade',0,7.85,0,0,id='b0',w=1.9,h=2.3)
    Z.ent('crate',4.45,0.65,0,4)
    return Z
def z1():
    Z=Zone('Z1'); h=3.0; w=1.6
    # участок A
    Z.floor(-w,8.6,w,29.2,0,'metlah'); Z.floor(-w,8.6,w,29.2,h,'ceiling',up=False); Z.floor(w,26,13.4,29.2,0,'metlah'); Z.floor(w,26,13.4,29.2,h,'ceiling',up=False)
    K=dict(split=1.5,mat2='plaster')
    Z.wall('x',-w,8.6,29.2,0,h,'paint_green',(),1,**K); Z.wall('x',w,8.6,26,0,h,'paint_green',[(16,18.4,0,h),(23.5,24.7,0,2.2)],-1,**K); Z.wall('y',8.6,-w,w,0,h,'paint_green',[(-.9,.9,0,2.3)],1,**K); Z.wall('y',29.2,-w,13.4,0,h,'paint_green',(),-1,**K); Z.wall('y',26,w,13.4,0,h,'paint_green',[(3.6,4.8,0,2.2),(6,8.4,.9,2.3)],1,**K); Z.wall('x',13.4,26,29.2,0,h,'paint_green',[(26.6,28.6,0,2.4)],-1,**K)
    Z.frame('y',8,8.6,-.9,.9,0,2.3,'steel_grey'); Z.frame('x',13.4,14,26.6,28.6,0,2.4,'steel_yellow')
    # ниша с аварийным щитом
    Z.room(1.6,16,3.2,18.4,0,h,'conc_dirty','conc_wall','ceiling',ops={'w':[(16,18.4,0,h)]}); Z.prop('utility_box_02',2.9,16.8,0,-90); Z.prop('utility_box_01',2.9,17.7,0,-90); Z.prop('power_box_01',3.0,18.0,1.7,-90,1,None)
    # дежурная: тёмная комната за окном, выходы в оба участка коридора
    side(Z,'y',26,1,1.9,9.8,5.1,0,h,[(3.6,4.8,0,2.2),(6,8.4,.9,2.3)],'lino','plaster','ceiling',split=1.5,wl2='plaster_white',mat='steel_grey',extra={'w':[(23.5,24.7,0,2.2)]}); Z.frame('x',1.6,1.9,23.5,24.7,0,2.2,'steel_grey',.09,.04)
    Z.ent('glass',7.2,25.85,1.6,0,w=2.36,h=1.36,nonav=1); hs.leaf(Z,T(1.75,24.7,0,-90),(0,0,1.2,2.2),0,115,'steel_blue')
    Z.prop('metal_office_desk',6.9,24.9,0,0); Z.prop('classic_laptop',6.5,24.95,.79,10,.7,None); Z.prop('desk_lamp_arm_01',7.6,25.0,.79,30,.8,None); Z.prop('SchoolChair_01',7.0,23.7,0,160); Z.prop('steel_frame_shelves_02',9.4,22.4,0,-90); Z.prop('cardboard_box_01',9.4,22.4,1.02,80,1,None); Z.prop('metal_office_desk',4.6,21.1,0,180); Z.prop('retro_multimeter',4.4,21.1,.79,20,1,None); Z.prop('utility_box_01',2.2,21.2,0,90); Z.prop('trashbag',9.3,24.9,0,30); Z.prop('metal_trash_can',5.6,21.0,0,0,.7)
    for i in range(4): locker(Z,6.6+i*.44,20.88,0,180,open_=i==2,mat='steel_green')
    Z.decal('blood_drag',(5.6,23.0,0),(0,0,1),1.2,3.0,.8); Z.decal('grime_floor',(6,23,0),(0,0,1),6,4); Z.ent('corpse',5.4,21.9,0,140,kind='guard'); Z.ent('pickup',4.8,21.1,.82,0,kind='ammo_pistol'); Z.ent('pickup',9.3,22.0,1.05,0,kind='medkit'); Z.ent('pickup',2.5,22.2,.05,0,kind='grenade'); Z.den('r1a',8.9,21.6,.02); Z.den('r1b',2.7,21.9,.02)
    # трубы
    for (dx,zz,r,m) in ((-1.35,2.72,.12,'steel_red'),(-1.05,2.8,.07,'steel_plain'),(-1.42,2.4,.06,'steel_yellow')): Z.pipe([(dx,8.6,zz),(dx,28.9+dx*.1,zz),(13.4,28.9+dx*.1,zz)],r,m,12,2.4)
    tray(Z,.9,8.6,.9,26.6,2.62,.4,7,h); tray(Z,1.6,26.5,13.4,26.5,2.62,.4,7,h)
    for y in (11,15.6,20.2,24.8): Z.tube_light(0,y,h,'y',power=48 if y!=15.6 else 30,blink={15.6:2,24.8:1}.get(y,0),off=y==20.2)
    for x in (4,8.6,12): Z.tube_light(x,27.6,h,'x',power=46,blink=1 if x==8.6 else 0,mat='em_white')
    for (y,s_) in ((12.2,'sign_r1'),(21.5,'sign_r2')): fake_door(Z,'x',-1.6,y,0,1,sign=s_,mat='steel_blue')
    fake_door(Z,'x',1.6,13.4,0,-1,sign='sign_r3',mat='steel_blue'); fake_door(Z,'y',29.2,4.4,0,-1,sign='sign_r4',mat='steel_grey')
    for y in (10,14.4,18.8,23.2): 
        for sx in (-1,1): Z.box(sx*1.6-.0,y-.12,0,sx*1.6-sx*.07,y+.12,h,'steel_grey',.01) if not(sx>0 and 15.8<y<18.6) else None
    Z.trim(-w,8.6,w,29.2,0,.12,.03,'black',{'s':[(-1.1,1.1)],'e':[(15.9,18.5),(23.4,24.8),(26,29.2)]}); Z.trim(w,26,13.4,29.2,0,.12,.03,'black',{'w':[(26,29.2)],'e':[(26.4,28.8)],'s':[(3.5,4.9)]})
    # обрушение потолка
    for i in range(9): M=Matrix.Translation((-.4+Z.rng.uniform(-.9,.9),20.4+Z.rng.uniform(-1,1),.12+Z.rng.random()*.2))@Matrix.Rotation(Z.rng.random()*6,4,Vector((Z.rng.random(),Z.rng.random(),1))); s=Z.rng.uniform(.12,.34); Z.box(-s,-s*.8,-.05,s,s*.8,.06,'conc_wall',.01,M=M)
    M=Matrix.Translation((-.7,20.6,1.35))@Matrix.Rotation(1.05,4,'X')@Matrix.Rotation(.2,4,'Y'); Z.box(-.55,-1.5,-.03,.55,1.4,.03,'ceiling',.006,M=M); Z.col(-1.5,19.6,0,-.2,21.6,.5,'concrete')
    Z.box(-1.2,19.4,h-.015,.8,21.8,h-.005,'black',skip='t'); [Z.cable((-.9+i*.25,20.4+i*.1,h),(-.8+i*.3,20.8-i*.1,1.5+i*.12),.05,.012) for i in range(5)]
    for x,y,r in ((-1.3,25.4,0),(12.6,26.35,90)): Z.prop('korean_fire_extinguisher_01',x,y,0,r)
    Z.prop('metal_trash_can',1.25,10.4,0,90,.7); Z.prop('wheelchair_01',10.2,28.6,0,150); Z.prop('cardboard_box_01',1.2,25.4,0,10); Z.prop('WetFloorSign_01',-.6,17.2,0,30); Z.prop('security_camera_01',-1.45,26.3,2.5,40,1.1,None); Z.prop('caged_hanging_light',2.4,17.2,h,90,.6,None)
    Z.decal('sign_arrow_lab',(-1.59,17,1.9),(1,0,0),1.4,.35); Z.decal('sign_z1',(11.5,29.19,2.0),(0,-1,0),1.4,.35); Z.decal('poster3',(1.59,20.6,1.75),(-1,0,0),.7,1.0); Z.decal('poster4',(9.8,29.19,1.65),(0,-1,0),.7,1.0)
    for (c,n,a,b,t) in (((-1.59,24,1.2),(1,0,0),2.6,2.4,'grime1'),((1.59,11,1.2),(-1,0,0),2.2,2.4,'grime1'),((5,29.19,1.6),(0,-1,0),1.4,2.4,'leak1'),((1.59,22.2,1.7),(-1,0,0),1.2,2.4,'leak1'),((-1.59,14.5,1.0),(1,0,0),1.6,1.6,'blood_wall')): Z.decal(t,c,n,a,b)
    Z.decal('blood_drag',(-.3,15,0),(0,0,1),1.3,3.6); Z.decal('blood_pool',(9.6,27.6,0),(0,0,1),1.7,1.7); Z.decal('grime_floor',(0,12,0),(0,0,1),3.1,6); Z.decal('grime_floor',(7,27.6,0),(0,0,1),7,3.1)
    Z.ent('corpse',-1.0,13.9,0,60,kind='sci'); Z.ent('corpse',9.7,28.2,0,200,kind='guard'); Z.ent('pickup',9.1,27.7,.03,0,kind='pistol'); Z.ent('pickup',2.6,17.3,.05,0,kind='medkit'); Z.ent('pickup',10.2,27.0,.03,0,kind='ammo_pistol')
    duct(Z,'v1a',1.6,19.4,.3,-1,0,.8,.6,.3); Z.den('v1b',-.3,20.7,2.5,via='drop'); Z.ent('spawn',1.2,19.4,.4,90,kind='mite',trig='t1a',dens=['v1a']); Z.ent('spawn',-.6,23.2,0,180,kind='mite',trig='t1a',dens=['v1b']); Z.ent('spawn',2.7,21.9,0,-90,kind='carrier',trig='t1b',dens=['r1b','r1a'])
    Z.ent('trigger',0,16.6,1,0,id='t1a',s=[3.2,1.2,3]); Z.ent('trigger',0,24.6,1,0,id='t1b',s=[3.2,1.2,3]); Z.ent('sparks',-.8,20.8,1.6,0); Z.ent('steam',-1.35,18.2,2.7,0,dir=[.4,0,-1]); Z.ent('door',13.7,27.6,0,90,id='d1',w=2.0,h=2.4,style='slide',lock='',fire='t2a')
    Z.ent('msg',0,10.2,1,0,id='m1',s=[3.2,1,3],radio='r_corridor')
    Z.ent('crate',-1.1,27.0,0,-5); Z.ent('crate',5.9,28.75,0,7)
    return Z
def z2():
    Z=Zone('Z2'); x0,y0,x1,y1=14,18,34,34; h=4.2
    Z.room(x0,y0,x1,y1,0,h,'tile_floor','tile_white','ceiling',ops={'w':[(26.6,28.6,0,2.4)],'n':[(29,31,0,2.4)],'s':[(30.4,31.6,0,2.2)],'e':[(31.6,32.8,0,2.2)]},split=2.4,wl2='plaster_white'); Z.trim(x0,y0,x1,y1,0,.1,.03,'black',{'w':[(26.4,28.8)],'n':[(28.8,31.2)],'s':[(30.3,31.7)],'e':[(31.5,32.9)]}); Z.trim(x0,y0,x1,y1,2.38,.06,.02,'steel_blue',{'w':[(26.4,28.8)],'n':[(28.8,31.2)]},0)
    for x in (17.33,20.67,24,27.33,30.67): Z.box(x-.09,y0,h-.35,x+.09,y1,h,'steel_grey',.015)
    for y in (22,30): Z.box(x0,y-.09,h-.28,x1,y+.09,h-.05,'steel_grey',.015)
    for x in (15.7,19,25.7,29,32.3):
        for y in (20,26,32): Z.tube_light(x,y,h,'y',mat='em_cool',color=COOL,power=62,blink=2 if (x,y)in((19,26),(29,20)) else 0,off=(x,y)in((25.7,32),(15.7,20)),drop=.45)
    # камера содержания 21..27 × 22.5..28.5
    a,b,c,d=21,22.6,27,28.6; Z.box(a-.1,b-.1,0,c+.1,d+.1,.22,'steel_dark',.03,col=True); Z.box(a-.1,b-.1,3.0,c+.1,d+.1,3.3,'steel_dark',.03); 
    for x in (a,24,c):
        for y in (b,25.6,d):
            if (x,y)!=(24,25.6): Z.box(x-.08,y-.08,.2,x+.08,y+.08,3.05,'steel_yellow',.012,col=True)
    for (p,q) in (((a,b),(24,b)),((24,b),(c,b)),((c,b),(c,25.6)),((c,25.6),(c,d)),((c,d),(24,d)),((24,d),(a,d)),((a,25.6),(a,b))):
        Z.ent('glass',(p[0]+q[0])/2,(p[1]+q[1])/2,1.62,0 if p[1]==q[1] else 90,w=2.84,h=2.78)
    Z.cyl((24,25.6,.22),(24,25.6,.7),1.25,'steel_dark',32); Z.cyl((24,25.6,.7),(24,25.6,.78),1.1,'chrome',32); Z.cyl((24,25.6,2.5),(24,25.6,3.1),.9,'steel_dark',24,r1=1.2); Z.col(22.9,24.5,.22,25.1,26.7,.78,'metal'); growth(Z,24,25.6,.78,(0,0,1),.8,16); Z.light(24,25.6,1.6,(.25,.9,1),40,.8,.8,rng=6)
    for k in range(4): an=k*math.pi/2+.78; Z.pipe([(24+math.cos(an)*1.2,25.6+math.sin(an)*1.2,2.9),(24+math.cos(an)*1.2,25.6+math.sin(an)*1.2,3.7),(24+math.cos(an)*1.2,25.6+math.sin(an)*1.2,4.2)],.06,'steel_plain')
    # лабораторные столы
    for (x,y,r) in ((17.2,18.45,180),(20.2,18.45,180),(23.6,18.45,180),(17.4,33.55,0),(20.4,33.55,0),(23.4,33.55,0)): lab_bench(Z,x,y,0,r)
    for (x,y) in ((17.6,22.2),(17.6,30.6)): lab_bench(Z,x,y,0,90,2.6,1.0,False)
    for (n,x,y,z,r,s) in (('industrial_microscope',17.5,21.6,.91,60,1),('vintage_microscope',17.4,22.9,.91,200,1),('chemistry_set',20.2,18.45,.91,180,1),('industrial_microscope',23.4,33.5,.91,10,1),('bunsen_burner',17.9,18.5,.91,0,1),('chemistry_set',17.4,33.5,.91,0,1),('classic_laptop',17.6,30.2,.91,80,.7),('clipboard',17.5,31.2,.92,40,1),('retro_multimeter',20.9,33.5,.91,190,1),('clipboard',23.2,18.5,.92,170,1),('office_notepads',17.7,22.3,.915,85,.5)): Z.prop(n,x,y,z,r,s,None)
    for i,y in enumerate((19.6,21.4,23.2,25.0)): tank(Z,33.2,y,0,.55,2.7,'liq_green' if i!=1 else 'liq_dead'); 
    Z.ent('tankbody',33.2,19.6,.6,0,k=0); Z.ent('tankbody',33.2,23.2,.6,0,k=1); Z.ent('tankbody',33.2,25.0,.6,0,k=2)
    for y in (19.6,23.2,25.0): Z.light(32.4,y,1.4,GREEN,10,.4,1.4,(0,-90,0),rng=4)
    for i in range(5): rack(Z,14.42,19.0+i*.68,0,90)
    console(Z,27.6,20.0,0,180,2.4); console(Z,33.4,29.6,0,-90,3.0); Z.prop('SchoolChair_01',27.8,21.0,0,20); Z.prop('metal_stool_01',18.8,30.4,0,0); Z.prop('metal_stool_01',18.9,21.8,0,0); Z.prop('industrial_storage_cart',29.6,24.2,0,75); Z.prop('trashbag',15,33.2,0,0); Z.prop('trashbag',15.6,33.4,0,80); Z.prop('utility_box_01',27.72,33.7,0,0); Z.prop('medical_box',14.1,30.6,1.6,90,1,None,tilt=(90,0)); Z.prop('Television_01',28.4,18.4,2.6,180,1.2,None); Z.prop('security_camera_02',14.2,25.4,3.2,90,1.2,None); Z.prop('korean_fire_extinguisher_01',28.4,33.8,0,0)
    M=T(20.6,30.9,.43,35)@Matrix.Rotation(1.46,4,'X'); Z.box(-.95,-.4,-.025,.95,.4,.025,'plaster_white',.008,M=M); Z.box(-.97,-.42,-.018,.97,.42,.018,'black',.006,M=M); Z.box(-.88,-.33,-.09,.88,.33,-.03,'steel_grey',.006,M=M)
    for kx in(-.86,.86):
        for ky in(-.31,.31): Z.box(kx-.022,ky-.022,-.74,kx+.022,ky+.022,-.05,'chrome',.006,M=M); Z.box(kx-.026,ky-.026,-.76,kx+.026,ky+.026,-.73,'rubber',.004,M=M)
        Z.box(kx-.015,-.31,-.55,kx+.015,.31,-.52,'chrome',.004,M=M)
    Z.box(24.58,33.93,.92,27.38,34.0,.98,'steel_grey',.01); Z.box(24.58,33.93,2.62,27.38,34.0,2.68,'steel_grey',.01); Z.box(24.58,33.93,.92,24.64,34.0,2.68,'steel_grey',.01); Z.box(27.32,33.93,.92,27.38,34.0,2.68,'steel_grey',.01); Z.box(24.98,33.86,.90,26.98,34.0,.925,'steel_grey',.006); Z.decal('board1',(25.98,33.985,1.8),(0,-1,0),2.70,1.66); Z.prop('SchoolChair_01',21.9,31.6,.25,130,1,None,tilt=(95,0))
    tray(Z,x0,29.3,x1,29.3,3.55,.4,7,h); tray(Z,21.2,y0,21.2,y1,3.62,.4,6,h); Z.pipe([(x0,18.5,3.7),(31.8,18.5,3.7),(31.8,34,3.7)],.14,'steel_plain'); Z.pipe([(x0,18.9,3.85),(31.4,18.9,3.85),(31.4,34,3.85)],.08,'steel_yellow')
    duct(Z,'v2a',25.6,18,2.75,0,1,1.0,.65); duct(Z,'v2b',14,23.4,2.75,1,0,1.0,.65); Z.decal('sign_r5',(31.0,18.02,2.5),(0,1,0),.7,.22)
    side(Z,'y',18,1,27.2,33.8,5.2,0,3.0,[(30.4,31.6,0,2.2)],'tile_floor','tile_white','steel_grey',mat='steel_grey'); hs.leaf(Z,T(30.4,17.7,0),(0,0,1.2,2.2),0,-112,'chrome')
    for (x,y,q) in ((28.0,14.6,90),(28.0,16.4,90),(30.6,12.95,0)): Z.prop('steel_frame_shelves_03',x,y,0,q)
    for (x,y,zz,q,m) in ((28.0,14.4,1.02,10,'plastic_crate_01'),(28.0,16.6,.42,80,'plastic_crate_02'),(30.4,12.95,1.02,4,'industrial_pastic_container'),(31.0,12.95,1.72,90,'cardboard_box_01'),(28.0,15.0,1.72,30,'medical_box')): Z.prop(m,x,y,zz,q,1,None)
    tank(Z,33.1,16.6,0,.5,2.4,'liq_dead'); tank(Z,33.1,15.1,0,.5,2.4,'liq_dead'); Z.box(29.7,14.3,0,31.9,15.0,.86,'chrome',.03,col=True); Z.prop('trashbag',32.8,13.0,0,10); Z.ent('corpse',30.9,14.65,.88,90,kind='sci'); growth(Z,33.6,13.6,0,(-.8,.3,.7),.8,12); Z.decal('blood_drag',(31.0,16.4,0),(0,0,1),1.2,3.0,.6)
    Z.ent('pickup',29.9,13.0,1.05,0,kind='medkit'); Z.ent('pickup',28.0,16.2,1.05,0,kind='ammo_pistol'); Z.ent('pickup',30.3,16.5,.05,0,kind='grenade'); Z.den('k2a',29.0,13.4,.02); Z.den('k2b',29.2,16.7,.02); Z.ent('trigger',30.6,22.0,1,0,id='t2k',s=[4.4,2.4,3]); Z.ent('spawn',29.0,13.4,.02,0,kind='mite',trig='t2k',dens=['k2a','k2b']); Z.ent('spawn',32.4,13.6,.02,0,kind='mite',trig='t2k',dens=['k2b','k2a'])
    side(Z,'x',34,-1,30.6,33.8,2.6,0,2.6,[(31.6,32.8,0,2.2)],mat='steel_grey'); shut(Z,'c2',34,32.2,0,-1,0); Z.den('c2',35.8,31.4,.02,via='door'); Z.prop('steel_frame_shelves_03',36.5,32.4,0,90,.9); Z.ent('pickup',36.3,31.2,.05,0,kind='ammo_pistol')
    Z.decal('sign_z2',(16.2,33.99,2.9),(0,-1,0),2.0,.5); Z.decal('sign_cryo',(24,28.72,3.15),(0,1,0),1.6,.25); Z.decal('sign_bio',(21.0,22.48,.9),(0,-1,0),.5,.5,off=.09); Z.decal('poster5',(14.01,31.8,1.7),(1,0,0),.7,1.0); Z.decal('hazard_floor',(24,21.9,0),(0,0,1),6.4,.35); Z.decal('hazard_floor',(24,29.3,0),(0,0,1),6.4,.35); Z.decal('hazard_floor',(20.3,25.6,0),(0,0,1),6.4,.35,math.pi/2); Z.decal('hazard_floor',(27.7,25.6,0),(0,0,1),6.4,.35,math.pi/2)
    for (p,s_) in (((18.8,26.2),2),((29.4,28.5),1.8),((30.2,21.0),1.5)): Z.decal('blood_pool',(*p,0),(0,0,1),s_,s_,p[0]); 
    Z.decal('blood_wall',(33.99,27.4,1.3),(-1,0,0),1.8,1.8); Z.decal('grime_floor',(17,29,0),(0,0,1),6,8); Z.decal('grime_floor',(30,22,0),(0,0,1),7,7); Z.decal('leak1',(28.4,33.99,3.0),(0,-1,0),1.2,2.4)
    Z.ent('spawn',19.8,20.6,0,20,kind='carrier',trig='t2a'); Z.ent('spawn',29.6,27.2,0,90,kind='carrier',trig='t2a'); Z.ent('spawn',22.6,31.2,0,120,kind='carrier',trig='t2a'); Z.ent('spawn',25.6,18.8,2.6,0,kind='mite',trig='t2b',dens=['v2a']); Z.ent('spawn',14.8,23.4,2.6,0,kind='mite',trig='t2b',dens=['v2b']); Z.ent('spawn',28.9,24.6,0,0,kind='mite',trig='t2b',dens=['v2a','v2b']); Z.ent('spawn',32,31.8,0,0,kind='spitter',trig='t2c',dens=['c2'])
    Z.ent('trigger',27.8,25.6,1,0,id='t2b',s=[2.0,15,3]); Z.ent('corpse',30.1,21.2,0,120,kind='sci'); Z.ent('corpse',18.9,26.4,0,-30,kind='sci'); Z.ent('pickup',30.6,20.7,.03,0,kind='ammo_pistol'); Z.ent('pickup',23.6,18.4,.95,0,kind='medkit'); Z.ent('pickup',17.5,30.9,.95,0,kind='battery'); Z.ent('pickup',14.8,33.4,.05,0,kind='ammo_pistol')
    Z.ent('button',32.93,29.6,1.05,-90,id='sw_lab',label='СНЯТЬ БЛОКИРОВКУ',opens='d2',trig='t2c'); Z.ent('door',30,34.3,0,0,id='d2',w=2.0,h=2.4,style='slide',lock='sw_lab'); Z.ent('msg',15.4,27.6,1,0,id='m2',s=[1.4,3,3],radio='r_lab')
    Z.ent('crate',27.6,33.0,0,5); Z.ent('crate',14.6,22.5,0,-3); Z.ent('glass',21,27.1,1.62,90,w=2.84,h=2.78,nonav=1); Z.ent('npc',22,27.1,.22,90)
    Z.ent('tape',17.72,29.72,0.915,80,id='log1')
    return Z
def z3():
    Z=Zone('Z3'); 
    Z.frame('y',34,34.6,29,31,0,2.4,'steel_yellow')
    # лестничный ствол 28.2..31.8 × 34.6..45  z 0→-4
    Z.floor(28.2,34.6,31.8,36.2,0,'checker'); Z.wall('y',34.6,28.2,31.8,-4,3,'conc_layers',[(29,31,0,2.4)],1); Z.wall('x',28.2,34.6,45.4,-4,3,'conc_layers',(),1); Z.wall('x',31.8,34.6,45.4,-4,3,'conc_layers',(),-1); Z.wall('y',45.4,28.2,31.8,-4,3,'conc_layers',[(28.7,31.3,-4,-1.4)],-1); Z.floor(28.2,34.6,31.8,45.4,3,'conc_layers',up=False); Z.floor(28.2,36.2,31.8,45.4,-4,'conc_dirty')
    Z.box(28.2,36.1,-4,31.8,36.2,0,'conc_layers'); Z.stairs(28.9,36.2,31.1,43.2,0,-4,22,'checker','y')
    for (y,zz) in ((35.6,2.4),(40,1.6)): Z.box(28.24,y-.25,zz,28.36,y+.25,zz+.16,'em_red',.02); Z.light(28.55,y,zz+.05,RED,60,.5,.3,(0,-90,0),rng=9)
    Z.pipe([(31.5,34.6,1.9),(31.5,45.4,1.9)],.13,'rust'); Z.pipe([(31.5,34.6,1.5),(31.5,45.4,1.5)],.09,'steel_yellow'); Z.pipe([(28.5,41,3),(28.5,41,-4)],.16,'steel_red'); Z.decal('sign_z3',(30,45.38,-.9),(0,-1,0),1.6,.4); Z.decal('grime1',(28.21,38,0),(1,0,0),3,5); Z.decal('leak1',(31.79,42.5,-1),(-1,0,0),1.6,4)
    Z.tube_light(30,35.4,3,'x',mat='em_cool',color=COOL,power=46,rng=8); Z.tube_light(30,44.3,-.55,'x',mat='em_warm',color=WARM,power=40,rng=7); Z.box(28.2,44.2,-.55,31.8,44.4,-.5,'steel_dark',.01); Z.tube_light(30,40.2,3,'x',mat='em_white',color=WHITE,power=60,blink=2,rng=10)
    # тоннель 28.7..31.3 × 45.4..55.4, z -4..-1.4 + ниша
    Z.floor(28.7,45.4,31.3,55.4,-4,'conc_dirty'); Z.floor(28.7,45.4,31.3,55.4,-1.4,'conc_layers',up=False); Z.wall('x',28.7,45.4,55.4,-4,-1.4,'conc_layers',[(48.5,51,-4,-1.4)],1); Z.wall('x',31.3,45.4,55.4,-4,-1.4,'conc_layers',(),-1); 
    Z.wall('y',55.4,28.7,31.3,-4,-1.4,'conc_layers',[(29,31,-4,-1.6)],-1); Z.frame('y',55.4,56,29,31,-4,-1.6,'steel_yellow')
    Z.room(21.2,48.5,28.7,51,-4,-1.4,'conc_dirty','conc_layers','conc_layers',ops={'e':[(48.5,51,-4,-1.4)]}); Z.rooms.append((21.2,48.5,-4.5,28.7,51,-1.4)); Z.dark(21.2,48.5,-4.2,28.9,51,-1.42,(.1,.3,.1,.1)); Z.dark(28.7,45.4,-4.2,31.3,55.4,-1.42,(.1,.1,3.2,1.6),.95); Z.prop('steel_frame_shelves_03',25.6,50.72,-4,0,.95); Z.prop('barrel_03',23.6,50.6,-4,0); Z.prop('barrel_03',22.9,50.5,-4,40); Z.prop('Barrel_01',26.9,48.9,-4,0); Z.pipe([(21.3,48.7,-1.8),(28.6,48.7,-1.8)],.14,'rust'); Z.pipe([(21.5,48.6,-4),(21.5,48.6,-1.4)],.1,'steel_red'); growth(Z,21.4,49.6,-3.9,(1,0,.6),.7,12); Z.den('n3',22.3,49.5,-3.98); Z.den('n3b',24.0,49.2,-3.98); Z.prop('industrial_caged_sconce',28.1,48.53,-2.0,0,.55,None); Z.box(27.2,49.5,-1.5,27.6,49.7,-1.42,'steel_dark',.02)
    for (dx,zz,r,m) in ((31.05,-1.75,.16,'steel_red'),(31.1,-2.2,.11,'rust'),(31.12,-2.55,.07,'steel_plain'),(31.05,-3.7,.2,'steel_dark')): Z.pipe([(dx,45.4,zz),(dx,55.4,zz)],r,m,14,2.0)
    tray(Z,29.05,45.4,29.05,55.4,-1.75,.4,8,-1.4)
    for y in (47,53.6): Z.box(29.8,y-.2,-1.5,30.2,y+.2,-1.42,'em_red',.02); Z.light(30,y,-1.55,RED,36,.4,.4,rng=8)
    for y in (46.4,52,54.8): Z.box(28.7,y-.1,-4,28.85,y+.1,-1.4,'steel_dark',.012); Z.box(31.15,y-.1,-4,31.3,y+.1,-1.4,'steel_dark',.012); Z.box(28.7,y-.1,-1.55,31.3,y+.1,-1.4,'steel_dark',.012)
    Z.decal('water',(30,50,-4),(0,0,1),2.5,7.5); Z.decal('growth',(28.71,53.2,-2.8),(1,0,0),1.8,2.0); growth(Z,28.75,53.4,-3.9,(1,0,.6),.5,9); growth(Z,31.2,48.2,-3.95,(-1,0,.7),.45,8); Z.light(29.0,53.4,-3.4,(.25,.85,1),9,.4,.4,rng=4)
    Z.ent('steam',31.05,47.8,-1.9,0,dir=[-1,0,-.5]); Z.ent('steam',31.05,52.4,-2.2,0,dir=[-1,0,-.2]); Z.ent('trigger',30,44.6,-3,0,id='t3a',s=[2.6,1,2.4]); Z.den('t3e',30,54.6,-3.98); Z.ent('spawn',30,53.8,-4,180,kind='hound',trig='t3a',dens=['t3e','n3']); Z.ent('spawn',24.0,49.2,-4,90,kind='mite',trig='t3a',dens=['n3b','n3']); Z.ent('spawn',22.3,49.5,-4,90,kind='mite',trig='t3a',dens=['n3','n3b'])
    Z.ent('pickup',25.3,50.7,-3.2,0,kind='medkit'); Z.ent('pickup',25.9,50.7,-3.2,0,kind='ammo_pistol'); Z.ent('pickup',22.4,50.0,-3.95,0,kind='grenade'); Z.ent('door',30,55.7,-4,0,id='d3',w=2.0,h=2.4,style='slide',lock='',fire='t4in'); Z.ent('msg',30,43.8,-3,0,id='m3',s=[2.6,1,2.4],radio='r_tunnel')
    Z.ent('crate',31.15,44.3,-4,3)
    return Z
def z4():
    Z=Zone('Z4'); x0,y0,x1,y1=16,56,46,80; z0,z1_=FZ,3.0
    Z.floor(x0,y0,x1,y1,z0,'conc_dark'); Z.floor(x0,y0,x1,y1,z1_,'corrug',up=False)
    Z.wall('y',y0,x0,x1,z0,z1_,'conc_wall',[(29,31,-4,-1.6)],1,3.0,'factory'); E4=[(60.9,62.1,z0,z0+2.2),(63.0,65.2,z0+1.0,z0+2.2),(66.1,67.3,z0,z0+2.2)]; Z.wall('y',y1,x0,x1,z0,z1_,'conc_wall',[(26.4,27.6,z0,z0+2.2)],-1,3.0,'factory'); Z.wall('x',x0,y0,y1,z0,z1_,'conc_wall',[(72,76,z0,-5.6),(69.9,71.1,z0,z0+2.2)],1,3.0,'factory'); Z.wall('x',x1,y0,y1,z0,z1_,'conc_wall',E4,-1,3.0,'factory')
    side(Z,'x',46,-1,60.2,68.0,6.2,z0,3.0,E4,'rubber','plaster','ceiling',k=.55,split=1.5,wl2='plaster_white')
    for i in range(4): rack(Z,52.1,61.2+i*.72,z0,-90)
    console(Z,47.0,64.1,z0,90,2.2); Z.prop('SchoolChair_01',47.9,64.0,z0,-70); Z.prop('utility_box_02',50.6,67.7,z0,0); Z.prop('utility_box_01',49.4,67.7,z0,0); Z.prop('metal_office_desk',50.0,60.7,z0,180); Z.prop('retro_multimeter',49.7,60.7,z0+.79,20,1,None); Z.prop('wooden_military_crate',50.9,64.9,z0,85); Z.prop('wooden_military_crate',50.8,64.9,z0+.47,95); Z.prop('steel_frame_shelves_03',51.9,66.6,z0,90); Z.box(48.7,63.9,z0+2.86,49.3,64.3,z0+2.94,'em_warm',.01); Z.light(49,64.1,z0+2.7,WARM,75,.6,.4,rng=8); tray(Z,46.4,65.8,52.4,65.8,z0+2.6,.35,6,z0+3.0)
    Z.ent('pickup',49.8,60.8,z0+.82,0,kind='medkit'); Z.ent('pickup',50.8,64.9,z0+.97,0,kind='ammo_shotgun'); Z.ent('pickup',51.8,66.3,z0+1.05,0,kind='mine'); Z.den('s4a',47.4,60.75,z0+.02); Z.den('s4b',47.4,67.55,z0+.02); Z.ent('corpse',48.8,66.4,z0,30,kind='sci')
    side(Z,'y',80,-1,25.2,29.0,2.8,z0,2.6,[(26.4,27.6,z0,z0+2.2)]); shut(Z,'c4n',27.0,80,z0,0,-1,mat='steel_green'); Z.den('c4n',28.0,82.2,z0+.02,via='door'); Z.prop('steel_frame_shelves_03',25.7,82.0,z0,90,.9); Z.ent('pickup',26.4,82.4,z0+.05,0,kind='ammo_shotgun')
    side(Z,'x',16,1,69.3,71.6,1.5,z0,2.5,[(69.9,71.1,z0,z0+2.2)]); shut(Z,'c4w',16,70.5,z0,1,0,mat='steel_green'); Z.den('c4w',14.9,70.5,z0+.02,via='door')
    duct(Z,'v4a',33,80,-3.6,0,-1,1.6,1.2,.7,'steel_plain',True); duct(Z,'v4b',38.4,56,-1.6,0,1,1.6,1.2,.7,'steel_plain',True)
    # колонны и фермы
    for x in (16.35,23.6,31,38.4,45.65):
        for y in (56.35,79.65): Z.box(x-.35,y-.35,z0,x+.35,y+.35,z1_-1,'steel_grey',.03,col=True); Z.box(x-.5,y-.5,z0,x+.5,y+.5,z0+.5,'conc_dirty',.03)
        Z.box(x-.12,y0,z1_-.5,x+.12,y1,z1_-.36,'steel_grey',.01); Z.box(x-.12,y0,z1_-1.6,x+.12,y1,z1_-1.46,'steel_grey',.01)
        n=12
        for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; p,q=(z1_-.45,z1_-1.52) if i%2 else (z1_-1.52,z1_-.45); Z.cyl((x,a,p),(x,b,q),.05,'steel_grey',6,caps=False)
    for y in (57.2,78.8): Z.box(x0,y-.18,z1_-2.7,x1,y+.18,z1_-2.3,'steel_yellow',.02)
    [Z.box(16.3,y,z1_-1.25,45.7,y+.28,z1_-.75,'steel_yellow',.02) for y in (66.9,69.1)]; [Z.box(x,66.7,z1_-1.45,x+.7,69.6,z1_-1.2,'steel_dark',.02) for x in (16.4,44.9)]; Z.box(29.6,66.8,z1_-1.75,31.0,69.5,z1_-1.3,'steel_blue',.03); Z.cyl(30.3,68.15,z1_-2.4,.34,.75,'steel_grey') if False else Z.box(29.9,67.7,z1_-2.45,30.7,68.6,z1_-1.75,'steel_dark',.04); [Z.box(x,68.13,z1_-5.4,x+.03,68.16,z1_-2.4,'cable') for x in (30.22,30.36)]; Z.box(30.12,67.98,z1_-5.8,30.48,68.32,z1_-5.4,'steel_yellow',.04); Z.box(30.26,68.02,z1_-6.15,30.34,68.28,z1_-5.8,'steel_dark',.02)
    # окна-фонари сверху
    for x in (20,27.3,34.7,42):
        Z.box(x-1.3,63,z1_-.06,x+1.3,73,z1_-.02,'em_cool',skip='t'); 
        for k in range(6): Z.box(x-1.35,63+k*2-.06,z1_-.14,x+1.35,63+k*2+.06,z1_-.05,'steel_dark',.01)
        Z.light(x,68,z1_-.2,(.62,.82,1),900,2.4,9.5,rng=20)
    for (x,y) in ((19,60),(31,61.4),(43,62),(20,77),(33,77.5)): Z.cyl((x,y,z1_-1.5),(x,y,-1.0),.02,'steel_plain',6,caps=False); Z.cyl((x,y,-1.0),(x,y,-1.45),.12,'steel_green',20,r1=.42); Z.cyl((x,y,-1.5),(x,y,-1.42),.2,'em_warm',16); Z.light(x,y,-1.6,WARM,900,.4,.4,kind='spot',angle=118,rng=12)
    # галереи z=-4
    g=-4
    def deck(a,b,c,d): Z.floor(a,b,c,d,g,'grate',seg=2,thick=.12); Z.floor(a,b,c,d,g-.12,'steel_dark',up=False,col=False,seg=2); Z.box(a,b,g-.22,c,b+.08,g-.0,'steel_yellow',.01); Z.box(a,d-.08,g-.22,c,d,g-.0,'steel_yellow',.01); Z.box(a,b,g-.22,a+.08,d,g,'steel_yellow',.01); Z.box(c-.08,b,g-.22,c,d,g,'steel_yellow',.01)
    deck(16,56,46,58.6); deck(43.2,58.6,46,68.4)
    Z.railing([(16.1,58.5),(43.2,58.5),(43.2,68.3)],g); Z.railing([(45.9,68.35),(45.6,68.35)],g)
    for x in (19,24,29,34,39): Z.box(x-.07,58.3,z0,x+.07,58.44,g-.1,'steel_grey',.01,col=True)
    for y in (60,64,68): Z.box(43.25,y-.07,z0,43.39,y+.07,g-.1,'steel_grey',.01,col=True)
    Z.stairs(43.7,68.4,45.5,77.4,g,z0,28,'checker','y')
    for (x,a) in ((21.5,0),(29.5,1),(37.5,0)): turbine(Z,x,68.6,z0)
    for i,x in enumerate((21.5,29.5,37.5)):
        console(Z,x,62.4,z0,180,1.5,mat='steel_green'); Z.ent('button',x,62.92,z0+1.12,180,id='pump%d'%(i+1),label='ЗАПУСТИТЬ НАСОС %d'%(i+1),group='pumps'); Z.decal('num%d'%(i+1),(x,63.14,z0+.36),(0,-1,0),.5,.5,off=.05); Z.light(x,61.6,z0+2.4,WARM,30,.5,.5,rng=6); Z.ent('gauge',x,68.6,z0,0,id='pump%d'%(i+1))
    # стены: щиты, трубы
    for x in (18,19.4,40.6,42): Z.prop('utility_box_02',x,79.7,z0,0)
    for i in range(6): Z.pipe([(16.3+i*.0,60+i*1.4,z0),(16.3,60+i*1.4,-3.2+.3*i),(16.3,79.5,-3.2+.3*i)],.1+.02*(i%3),['steel_red','steel_plain','steel_yellow','rust','steel_blue','steel_plain'][i],12,3)
    for i in range(3): Z.pipe([(24+i*6,79.6,z0),(24+i*6,79.6,-1),(24+i*6,79.6,3)],.3,'steel_plain',18,2.2)
    for (x,y) in ((32.2,56.05),(36.4,56.05),(24,56.05)): 
        Z.cyl((x,56.0,-6.6),(x,56.14,-6.6),.95,'steel_dark',28); Z.ent('fan',x,56.2,-6.6,0,r=.85)
    tray(Z,16,59.4,43,59.4,-4.55,.45,9,-4.1); tray(Z,45.6,58.6,45.6,68,-4.6,.4,7,-4.1)
    crates(Z,41,75,z0,5,1.6); crates(Z,18.6,58.2,z0,4,1.0); Z.prop('old_military_compressor',26,75.6-3.4,z0,0); Z.prop('portable_generator',33.6,59.4,z0,30); Z.prop('portable_welding_cart',33.4,76.4,z0,200); Z.prop('tool_cart',25.4,60.6,z0,10); Z.prop('hand_truck',42.4,60.0,z0,140); Z.prop('ladder_sectioned_01',16.3,69,z0,90,1.4,None); Z.prop('industrial_storage_cart',34,73,z0,20); Z.prop('drill_press_01',18.0,58.0,z0,0,1.2); Z.prop('concrete_road_barrier_02',18.6,71,z0,90); Z.prop('concrete_road_barrier_02',19.2,77.2,z0,60); Z.prop('trashbag',45.4,59.4,z0,0)
    for (x,y) in ((25.6,66),(25.2,66.8),(33.4,70.6),(41.6,66.4),(41.2,67.2)): Z.ent('barrel',x,y,z0,0)
    Z.decal('sign_z4',(31,79.98,-2.4),(0,-1,0),5,1.25); Z.decal('sign_exit5',(16.02,74,-5.0),(1,0,0),2.6,.5); Z.decal('hazard_floor',(17.0,74,z0),(0,0,1),4,.4,math.pi/2)
    for (x,y,s_) in ((25.5,64,5),(33.5,66,6),(41,73,6),(20,74,5)): Z.decal('oil',(x,y,z0),(0,0,1),s_,s_,x); 
    Z.decal('leak1',(27.5,79.99,-1),(0,-1,0),3,7); Z.decal('leak1',(45.99,72,-2),(-1,0,0),3,8); Z.decal('growth',(38,79.98,-6),(0,-1,0),4,4.5); growth(Z,38,79.7,z0,(0,-1,.7),1.3,18); growth(Z,45.6,79.2,z0,(-1,-.6,.8),1.2,14); Z.light(38,78.4,z0+1.2,(.25,.85,1),40,1,1,rng=7)
    Z.ent('corpse',34.4,57.1,g,100,kind='guard'); Z.ent('pickup',35.2,57.4,g+.05,0,kind='shotgun'); Z.ent('pickup',36,56.9,g+.05,0,kind='ammo_shotgun'); Z.ent('pickup',44.6,59.4,g+.05,0,kind='medkit'); Z.ent('pickup',18.4,57.2,g+.05,0,kind='battery'); Z.ent('pickup',19.4,56.8,g+.05,0,kind='grenade'); Z.ent('pickup',42.6,78.6,z0+.05,0,kind='ammo_shotgun'); Z.ent('pickup',17.4,60.4,z0+.05,0,kind='medkit'); Z.ent('pickup',33.6,74.4,z0+.05,0,kind='ammo_shotgun'); Z.ent('pickup',25.4,76.6,z0+.05,0,kind='ammo_pistol')
    Z.ent('msg',30,57.2,-3,0,id='m4',s=[4,2,2.6],radio='r_hall'); Z.ent('trigger',44.6,75,-7,0,id='t4a',s=[2.6,3,4])
    Z.ent('spawn',33.4,63.5,z0,180,kind='carrier',trig='t4in'); Z.ent('spawn',25.4,72,z0,180,kind='carrier',trig='t4in')
    for (k,x,y,t,d) in (('hound',28,82.2,'t4a','c4n c4w'),('hound',51.6,60.8,'t4a','s4a s4b'),('spitter',51.2,67.2,'t4a','s4b c4n'),('hound',14.9,70.5,'pump1','c4w s4a'),('spitter',28,82.2,'pump1','c4n s4b s4a'),('mite',14.9,70.5,'pump2','c4w v4b'),('carrier',28,82.2,'pump2','c4n s4b'),('carrier',51.6,60.8,'pump2','s4a s4b c4n'),('hound',28,82.2,'pump3','c4n s4a'),('mite',14.9,70.5,'pump3','c4w c4n'),('mite',51.6,60.8,'pump3','s4a s4b'),('drone',33,79,'pumps_all','v4a'),('drone',38.4,57,'pumps_all','v4b')): Z.ent('spawn',x,y,z0,0,kind=k,trig=t,dens=d.split())
    Z.frame('x',14,16,72,76,z0,-5.6,'steel_yellow',.3,.12); Z.ent('door',15,74,z0,90,id='d4',w=4.0,h=3.4,style='blast',lock='pumps',fire='t5a')
    Z.ent('crate',16.55,58.0,-4,4); Z.ent('crate',32.1,79.4,-9,-5); Z.ent('crate',45.4,60.25,-9,6); Z.ent('crate',18.9,69.6,-9,8)
    Z.ent('tape',33.3,57.7,-4,-70,id='log2')
    return Z
def z5():
    Z=Zone('Z5'); x0,y0,x1,y1=-10,62,14,84; z0=FZ; z1_=-1.6
    Z.floor(x0,y0,x1,y1,z0,'conc_dark'); Z.floor(x0,y0,x1,y1,z1_,'corrug',up=False); ops={'e':[(72,76,z0,-5.6)],'n':[(-6,-2,z0,-5.2)]}
    E5=[(78.9,80.1,z0,z0+2.2),(80.9,82.9,z0+1.0,z0+2.2)]; Z.wall('x',x0,y0,y1,z0,z1_,'conc_wall',E5,1,2.4,'redsheet'); Z.wall('x',x1,y0,y1,z0,z1_,'conc_wall',ops['e'],-1,2.4,'redsheet'); Z.wall('y',y0,x0,x1,z0,z1_,'conc_wall',[(6.0,7.2,z0,z0+2.2)],1,2.4,'redsheet'); Z.wall('y',y1,x0,x1,z0,z1_,'conc_wall',ops['n'],-1,2.4,'redsheet')
    for y in (62.2,67.6,73,78.4,83.8):
        for x in (-9.8,13.8): 
            if not(x>0 and 71.6<y<76.4): Z.box(x-.2,y-.2,z0,x+.2,y+.2,z1_,'steel_grey',.02,col=True)
        Z.box(x0,y-.15,z1_-.6,x1,y+.15,z1_-.45,'steel_grey',.01); Z.box(x0,y-.05,z1_-.45,x1,y+.05,z1_-.1,'steel_grey',.0)
    for x in (-6,2,10):
        for y in (65,70.4,75.8,81): Z.tube_light(x,y,z1_-.6,'x',L=1.6,mat='em_white',color=WHITE,power=130,blink=1 if (x,y)==(2,75.8) else 0,off=(x,y)in((10,65),(-6,70.4)),drop=.4,rng=11)
    container(Z,9.6,66.0,z0,0,'container_g'); container(Z,9.4,66.1,z0+2.56,4,'container_r'); container(Z,1.6,69.6,z0,90,'container_b'); can(Z,-6.4,65.2,z0,0,'container_r','k5a'); can(Z,8.0,80.6,z0,180,'container_b','k5b')
    side(Z,'x',-10,1,77.2,83.6,5.6,z0,3.0,E5,'lino','plaster','ceiling',k=.6,split=1.5,wl2='plaster_white'); console(Z,-11.1,81.9,z0,-90,1.9); Z.prop('SchoolChair_01',-12.0,81.8,z0,100); Z.prop('metal_office_desk',-15.4,79.4,z0,90); Z.prop('classic_laptop',-15.4,79.2,z0+.79,80,.7,None); Z.prop('steel_frame_shelves_02',-13.4,83.2,z0,0); Z.prop('wooden_military_crate',-12.6,79.2,z0,20); Z.prop('trashbag',-15.4,83.0,z0,0); Z.box(-13.4,80.2,z0+2.86,-12.8,80.6,z0+2.94,'em_warm',.01); Z.light(-13.1,80.4,z0+2.7,WARM,62,.6,.4,rng=8)
    for i in range(4): locker(Z,-14.9+i*.44,77.48,z0,180,open_=i==1,mat='steel_blue')
    Z.ent('pickup',-15.3,79.7,z0+.82,0,kind='medkit'); Z.ent('pickup',-12.6,79.2,z0+.5,0,kind='ammo_shotgun'); Z.ent('pickup',-13.2,83.2,z0+.45,0,kind='grenade'); Z.den('r5',-15.0,82.0,z0+.02); Z.den('r5b',-14.3,78.7,z0+.02); Z.ent('pickup',-8.8,65.6,z0+.18,0,kind='ammo_shotgun'); Z.ent('pickup',10.4,80.2,z0+.18,0,kind='medkit')
    side(Z,'y',62,1,5.2,8.4,2.8,z0,2.6,[(6.0,7.2,z0,z0+2.2)]); shut(Z,'c5s',6.6,62,z0,0,1,mat='steel_red'); Z.den('c5s',7.6,59.8,z0+.02,via='door'); duct(Z,'v5a',8.0,84,-4.9,0,-1,1.5,1.1,.65,'steel_plain',True); container(Z,-7.6,74.6,z0,90,'container_g'); container(Z,-7.6,74.5,z0+2.56,92,'container_b')
    for (x,y,r) in ((-1.2,63.0,0),(4.4,63.0,0),(13.2,68.9,90),(13.2,79.0,90),(3.6,83.2,0),(.6,83.2,0)): Z.prop('steel_frame_shelves_03',x,y,z0,r,1.15); 
    for (x,y) in ((-1.4,63),(4.2,63),(13.2,68.6),(3.4,83.2),(.4,83.2)):
        for k in range(3): Z.prop(Z.rng.choice(['cardboard_box_01','plastic_crate_02','plastic_crate_01','industrial_pastic_container']),x+Z.rng.uniform(-.8,.8)*(x<13),y+Z.rng.uniform(-.8,.8)*(x>13),z0+Z.rng.choice([.38,1.05,1.75]),Z.rng.choice([0,90,10,85]),1,None)
    for (x,y,n) in ((-2.2,72,4),(4.6,75.6,5),(-2.4,79.2,4),(11.6,71.2,2),(-3.4,66.4,3)): crates(Z,x,y,z0,n,.9)
    for (x,y,r) in ((5.2,72.4,20),(-3.0,75.4,80),(1.4,78.8,0),(-4.6,70,100)): Z.prop('concrete_road_barrier_02',x,y,z0,r)
    Z.prop('hand_truck',12.4,77.2,z0,40); Z.prop('old_military_crate',6.6,76.6,z0,15); Z.prop('old_military_crate',6.5,76.6,z0+.31,20); Z.prop('wooden_military_crate',-1,81.8,z0,95); Z.prop('wooden_military_crate',-1.1,81.8,z0+.47,88); Z.prop('flood_lights',-8.6,83.2,z0,130,.9); Z.light(-7.8,82.4,z0+1.6,(1,.9,.75),160,.6,.4,(-70,0,-140),rng=12); Z.prop('portable_generator',-9.2,70.4,z0,0); Z.prop('propane_tank',12.9,82.6,z0,0); Z.prop('propane_tank',12.5,82.9,z0,0); Z.prop('exterior_aircon_unit',-9.7,69,z0+4.6,90,1,None); Z.prop('security_camera_02',13.7,71.4,-4.4,-90,1.4,None); Z.prop('modular_airduct_rectangular_01',2,73,z1_-1.4,0,1.5,None)
    for (x,y) in ((3.6,72.0),(-.6,76.6),(-1.2,77.0),(10.6,77.6),(-4.6,68.2),(6.4,69.4)): Z.ent('barrel',x,y,z0,0)
    Z.pipe([(-9.6,62,-3.4),(-9.6,84,-3.4)],.2,'steel_red',16); Z.pipe([(-9.5,62,-3.0),(-9.5,84,-3.0)],.1,'steel_plain'); tray(Z,-10,83.5,14,83.5,-3.0,.45,8)
    Z.decal('sign_z5',(2.5,83.98,-3.6),(0,-1,0),4.4,1.1); Z.decal('hazard_floor',(-4,83.2,z0),(0,0,1),4.4,.4); Z.decal('hazard_floor',(13.2,74,z0),(0,0,1),4,.4,math.pi/2); Z.decal('sign_cold',(-7.2,83.98,-6.6),(0,-1,0),.8,.8); Z.decal('poster6',(-9.99,64.6,-7.2),(1,0,0),.8,1.15)
    for (x,y,s_) in ((0,75,7),(8,73,6),(-4,81,5),(-3,68,6)): Z.decal('oil',(x,y,z0),(0,0,1),s_,s_,x); 
    for (x,s_) in ((-8,1),(8,2)): Z.decal('leak1',(x,61.99+.02,-4),(0,1,0),2,5)
    Z.ent('msg',12.6,74,z0+1,0,id='m5',s=[1.4,4,3],radio='r_ware');
    for (x,y) in ((-1.6,73.4),(5.6,77.2),(2.8,64.6)): Z.ent('spawn',x,y,z0,-90,kind='soldier',trig='t5a')
    for d in ('r5 r5b','r5b k5a r5','c5s k5b'): Z.ent('spawn',-15,82,z0,-90,kind='soldier',trig='t5b',dens=d.split())
    Z.ent('spawn',8,83,-4.4,0,kind='drone',trig='t5b',dens=['v5a']); Z.ent('trigger',-1.0,73,z0+1,0,id='t5b',s=[2.0,22,3])
    Z.ent('pickup',13.0,71.4,z0+.05,0,kind='medkit'); Z.ent('pickup',12.4,70.8,z0+.05,0,kind='ammo_shotgun'); Z.ent('pickup',12.8,77.6,z0+.05,0,kind='mine'); Z.ent('pickup',12.2,78.0,z0+.05,0,kind='grenade'); Z.ent('pickup',-9.0,63.8,z0+.05,0,kind='battery'); Z.ent('pickup',-1.0,81.8,z0+.96,0,kind='ammo_shotgun'); Z.ent('pickup',-9.0,80.6,z0+.05,0,kind='medkit'); Z.ent('pickup',6.5,76.6,z0+.64,0,kind='mine'); Z.ent('pickup',4.2,63.4,z0+.05,0,kind='ammo_pistol')
    Z.frame('y',84,86,-6,-2,z0,-5.2,'steel_yellow',.3,.12); Z.ent('door',-4,85,z0,0,id='d5',w=4.0,h=3.8,style='blast',lock='clear_soldier'); 
    # твари, с которыми группа «Полюс» дерётся к приходу игрока
    Z.ent('spawn',-5.7,77.4,-9,-60,kind='hound',trig='t5a',war=1); Z.ent('spawn',0.0,63.9,-9,-90,kind='mite',trig='t5a',war=1); Z.ent('spawn',-2.4,67.6,-9,-90,kind='mite',trig='t5a',war=1); Z.ent('spawn',2.2,74.6,-9,0,kind='mite',trig='t5a',war=1)
    Z.ent('spawn',-9.3,68.2,-9,-90,kind='hound',trig='t5a',war=1); Z.ent('spawn',4.0,70.0,-9,0,kind='mite',trig='t5a',war=1)
    Z.ent('crate',-9.35,72.1,-9,-4); Z.ent('crate',5.95,66.05,-9,12); Z.ent('crate',-3.65,62.45,-9,3); Z.ent('crate',14.15,75.55,-9,-5)
    return Z
def drill(Z,x,y,z):
    """буровая колонна: основание с болтами, трубы с муфтами, гидроцилиндры, шланги, двигатель"""
    P=lambda a,r,h:(x+math.cos(a)*r,y+math.sin(a)*r,z+h)
    Z.cyl((x,y,z),(x,y,z+.16),.95,'hazard',28); Z.cyl((x,y,z+.16),(x,y,z+.42),.78,'steel_grey',28); Z.cyl((x,y,z+.42),(x,y,z+.55),.52,'steel_yellow',24)
    for i in range(12): a=i*math.pi/6; Z.cyl(P(a,.67,.42),P(a,.67,.49),.045,'chrome',6)
    Z.cyl((x,y,z+.5),(x,y,z+4.6),.24,'steel_grey',20)
    for i in range(5): h=.75+i*.88; Z.cyl((x,y,z+h),(x,y,z+h+.16),.33,'steel_red' if i%2 else 'steel_yellow',20); [Z.cyl(P(k*math.pi/4,.31,h+.08),P(k*math.pi/4,.36,h+.08),.022,'chrome',6) for k in range(8)]
    for a in (.5,2.6,4.7): Z.cyl(P(a,.58,.42),P(a,.58,2.4),.085,'steel_yellow',14); Z.cyl(P(a,.58,2.4),P(a,.52,4.55),.045,'chrome',12); Z.cyl(P(a,.58,2.34),P(a,.58,2.46),.11,'steel_dark',14)
    Z.cyl((x,y,z+4.5),(x,y,z+4.68),.70,'steel_grey',24); Z.cyl((x,y,z+4.68),(x,y,z+5.9),.50,'steel_red',22); Z.cyl((x,y,z+5.9),(x,y,z+6.1),.56,'steel_grey',22); [Z.box(x-.02+math.cos(a)*.5-.02,y+math.sin(a)*.5-.02,z+4.75,x+.02+math.cos(a)*.5+.02,y+math.sin(a)*.5+.02,z+5.85,'steel_dark',.005) for a in [k*math.pi/8 for k in range(16)]]
    for (a,b) in ((3.6,1.2),(3.9,1.6),(4.2,1.35)): Z.cable(P(a,.5,5.3),(x+math.cos(a)*b,y+math.sin(a)*b,z+.03),.55,.035,'rubber' if False else 'cable',12)
    Z.box(x-.28,y-.86,z+1.15,x+.28,y-.62,z+1.75,'steel_blue',.02); Z.box(x-.2,y-.875,z+1.45,x+.06,y-.858,z+1.66,'scr_2'); [Z.cyl((x+.15,y-.872,z+1.26+k*.13),(x+.15,y-.885,z+1.26+k*.13),.03,m,10) for k,m in enumerate(('em_green','em_red','em_warm'))]; Z.cyl((x,y-.7,z),(x,y-.7,z+1.15),.04,'steel_dark',10)
    Z.light(x-.9,y-1.0,z+3.6,WARM,120,.3,.3,(35,0,-40),rng=6); Z.box(x-1.0,y-1.12,z+3.62,x-.8,y-.98,z+3.74,'steel_dark',.02); Z.box(x-.98,y-1.1,z+3.60,x-.82,y-1.0,z+3.62,'em_warm'); Z.cyl((x-.9,y-1.05,z+3.7),(x-.3,y-.4,z+3.7),.025,'steel_dark',8)
def z6():
    Z=Zone('Z6'); z0=FZ; rng=Z.rng
    # пещера: деформированная труба вдоль y 86..127, грани с уступами и гребнями
    NY,na=124,168; ys=[86+i*(41/NY) for i in range(NY+1)]; cx=-4
    def prof(y,a):
        t=(y-86)/41; end=min(1,min(t,1-t)*9+.18); rx=(15.5+2.5*math.sin(y*.21))*end+3.2*(1-end); ru=(12.5+1.5*math.sin(y*.3))*end+4.6*(1-end); rd=(17+2*math.sin(y*.17+1))*end+.6*(1-end)
        c,s_=math.cos(a),math.sin(a); r=ru if s_>0 else rd; p=Vector((cx+c*rx,y,z0+s_*r)); n=Vector((c,0,s_)); q=p*.16; d=noise.fractal(q,.8,2.1,5)*1.9+abs(noise.noise(p*.09+Vector((7,1,3))))*2.2
        rid=1-abs(noise.noise(Vector((p.x*.34,p.y*.34,p.z*.5))))*2; d+=max(0,rid)**3*1.1+noise.fractal(p*.62,.8,2.2,4)*.55   # гребни и мелкая рябь скалы
        w=(p.z+.5*noise.noise(p*.3)*3)/2.1; f=w-math.floor(w); f=f/.72 if f<.72 else 1-(f-.72)/.28; f=f*f*(3-2*f); d+=(.5-f)*.5*(1-abs(s_))   # слоистые полки
        return p-n*d*end*1.1
    P=[[prof(y,2*math.pi*k/na) for k in range(na)] for y in ys]
    for i in range(NY):
        for k in range(na):
            a,b,c,d=P[i][k],P[i+1][k],P[i+1][(k+1)%na],P[i][(k+1)%na]; cc=(a+b+c+d)/4; m='ice' if noise.noise(cc*.11+Vector((3,9,1)))+noise.noise(cc*.5)*.35>.02 else 'rock'
            a,b,c,d=d,c,b,a; n=(b-a).cross(c-a)
            if n.z>abs(n.x)*1.2+abs(n.y)*.8 and n.z>0: m='snow'
            Z.face([a,b,c,d],m,uv=None,smooth=True)
    Z.trimesh.append('cave')
    # торцы
    for (y,sg,op) in ((86,1,(-6,-2,z0,-5.2)),(127,-1,(-5.2,-2.8,z0,z0+2.6))): Z.wall('y',y,-12,4,z0-3,z0+9,'conc_layers',[op],sg)
    can(Z,-8.0,125.65,z0,0,'container_r','c7w',4.0); can(Z,.05,125.65,z0,180,'container_g','c7e',4.0); Z.ent('pickup',1.3,126.1,z0+.18,0,kind='cells'); Z.ent('pickup',-9.4,125.2,z0+.18,0,kind='medkit'); duct(Z,'v6a',-4,86,z0+4.3,0,1,1.7,1.2,.7,'steel_plain',True); duct(Z,'v6b',-4,127,z0+3.4,0,-1,1.7,1.2,.7,'steel_plain',True)
    # площадки и мост
    Z.box(-10,86,z0-1.6,2,91.4,z0,'conc_dirty',.05,col=True); Z.box(-10,121.6,z0-1.6,2,127,z0,'conc_dirty',.05,col=True)
    def span(y0,y1,x0=-5.3,x1=-2.7,rails=True):
        Z.floor(x0,y0,x1,y1,z0,'grate',seg=1.6,thick=.14); Z.floor(x0,y0,x1,y1,z0-.14,'steel_dark',up=False,col=False)
        for x in (x0,x1-.14): Z.box(x,y0,z0-.42,x+.14,y1,z0-.0,'steel_yellow',.012)
        n=int((y1-y0)/1.6)
        for i in range(n+1): y=y0+(y1-y0)*i/n; Z.box(x0,y-.06,z0-.4,x1,y+.06,z0-.14,'steel_dark',.01)
        if rails: Z.railing([(x0+.05,y0),(x0+.05,y1)],z0); Z.railing([(x1-.05,y0),(x1-.05,y1)],z0)
        for x in (x0+.07,x1-.07):
            for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; Z.cyl((x,a,z0-.4),(x,b,z0-1.4),.04,'steel_dark',6,caps=False) if i%2==0 else Z.cyl((x,a,z0-1.4),(x,b,z0-.4),.04,'steel_dark',6,caps=False)
            Z.cyl((x,y0,z0-1.4),(x,y1,z0-1.4),.06,'steel_dark',8)
    span(91.4,102); span(110.4,121.6)
    # центральная платформа с буром
    Z.box(-10,102,z0-.35,2,110.4,z0,'steel_dark',.04,col=True); Z.floor(-9.9,102.1,1.9,110.3,z0+.004,'checker',seg=2,col=False); Z.railing([(-5.3,102.1),(-9.9,102.1),(-9.9,110.3),(-5.3,110.3)],z0); Z.railing([(-2.7,102.1),(1.9,102.1),(1.9,110.3),(-2.7,110.3)],z0)
    for (x,y) in ((-9.4,102.6),(1.4,102.6),(-9.4,109.8),(1.4,109.8)): Z.cyl((x,y,z0-.3),(x,y,z0-22),.28,'steel_dark',14); Z.cyl((x,y,z0),(x,y,z0+6.5),.16,'steel_yellow',10)
    for (a,b) in (((-9.4,102.6),(1.4,102.6)),((-9.4,109.8),(1.4,109.8)),((-9.4,102.6),(-9.4,109.8)),((1.4,102.6),(1.4,109.8))): Z.cyl((*a,z0+6.4),(*b,z0+6.4),.12,'steel_yellow',8)
    drill(Z,-.2,107.6,z0); Z.col(-1.0,106.8,z0,.6,108.4,z0+4.6,'metal'); console(Z,-8.6,106.2,z0,90,2.2); Z.prop('old_military_compressor',-6.6,106.2-3.4+2.2,z0,0); Z.prop('utility_box_02',.9,104.2,z0,-90); Z.prop('barrel_03',1.0,109.2,z0,0)
    for (x,y) in ((-6.8,103.6),(-2.2,109)): Z.cyl((x,y,z0+6.4),(x,y,z0+5.2),.02,'steel_plain',6,caps=False); Z.cyl((x,y,z0+5.2),(x,y,z0+4.8),.12,'steel_green',18,r1=.4); Z.cyl((x,y,z0+4.76),(x,y,z0+4.84),.2,'em_warm',14); Z.light(x,y,z0+4.7,WARM,700,.4,.4,kind='spot',angle=112,rng=10)
    for y in (88.5,122.9): Z.prop('flood_lights',-8.6,y,z0,-60 if y<100 else 200,.8); Z.light(-8,y,z0+2.0,(1,.88,.7),260,.5,.4,(75,0,-60 if y<100 else 200),rng=13)
    # лёд: сталактиты, кристаллы, сияние из пропасти
    for i in range(46):
        y=rng.uniform(88,125); a=rng.uniform(.35,2.8); p=prof(y,a); 
        if abs(p.x-cx)<3 and p.z<z0+5: continue
        L=rng.uniform(.8,3.6); Z.cyl(p+Vector((0,0,.5)),p-Vector((rng.uniform(-.1,.1),rng.uniform(-.1,.1),L)),L*.12,'icicle',7,r1=.01,caps=False,smooth=True)
    for i in range(16):
        y=rng.uniform(90,123); a=rng.choice([rng.uniform(-.6,.35),rng.uniform(2.8,3.7)]); p=prof(y,a); n=Vector((cx-p.x,0,z0-p.z)).normalized(); growth(Z,p.x,p.y,p.z,n,rng.uniform(1.0,2.4),12); 
        if i%2==0: Z.light(*(p+n*1.6),(.2,.8,1),130,1,1,rng=9)
    # свет: сияние из пропасти, холодные лучи из трещин свода, тёплые фонари вдоль моста
    for (x,y,w) in ((-13,95,900),(5,104,1100),(-13,109,1000),(4.5,117,900)): Z.light(x,y,z0-9.5,(.10,.62,1),w,4,6,(180,0,0),rng=20,dyn=False)
    for (x,y,w) in ((2.6,97,2600),(-10.4,113,2800),(-4,106,1800)): Z.light(x,y,z0+6.6,(.62,.86,1),w,1.6,1.6,(0,0,0),kind='spot',angle=62,rng=16)
    for (x,y) in ((-13.5,100),(5.5,111),(-12.5,120),(5,92)): Z.light(x,y,z0+1.5,(.35,.72,1),260,3,3,(0,90 if x>-4 else -90,0),rng=12)
    for y in (94.5,99,113.5,118.5):
        for sx in (-5.27,-2.73): Z.box(sx-.05,y-.05,z0+1.05,sx+.05,y+.05,z0+1.45,'steel_dark',.01); Z.box(sx-.07,y-.07,z0+1.45,sx+.07,y+.07,z0+1.62,'em_warm',.02)
        Z.light(-4,y,z0+1.75,WARM,60,2.4,.2,rng=6)
    # боковые ледяные карнизы
    for k,(x,y,w,d) in enumerate(((7.4,97,3.2,5),(-15,113,3.4,6))): Z.col(x-w,y-d,z0-1.6,x+w,y+d,z0+.6,'snow'); Z.rock((x,y,z0-1.6),(w*1.35,d*1.25,3.6),'rock','snow',z0+.62,k+1,40,20)
    for (x,y,rx,ry,rz) in ((6.3,99.4,1.3,1.9,2.1),(-14.2,114.6,1.3,2.0,2.2)): Z.rock((x,y,z0+.4),(rx,ry,rz),'rock','snow',None,int(y),24,14); Z.col(x-rx*.72,y-ry*.72,z0,x+rx*.72,y+ry*.72,z0+rz*.8,'concrete')
    Z.den('l6a',8.6,99.6,z0+.72); Z.den('l6b',-16.4,114.8,z0+.72)
    for k in range(18):
        y=rng.uniform(89,124); a=rng.choice([rng.uniform(-.75,-.2),rng.uniform(3.3,3.9)]); p=prof(y,a); s_=rng.uniform(.7,2.0); Z.rock(p,(s_*1.3,s_*1.5,s_),'ice' if k%3==0 else 'rock','snow',None,k+5,16,9)
    for (x,y,s_) in ((-9.3,86.6,.8),(1.4,90.8,.6),(-10.9,122.4,.9),(1.6,121.9,.5)): Z.rock((x,y,z0),(s_,s_,s_*.8),'ice','snow',None,x,16,9); Z.col(x-s_*.7,y-s_*.7,z0,x+s_*.7,y+s_*.7,z0+s_*.7,'snow')
    crates(Z,-8.4,89.6,z0,3,.8); crates(Z,.9,122.9,z0,2,.4); Z.prop('metal_jerrycan',-8.9,87.2,z0,0); Z.decal('sign_z6',(-9.0,86.02,-6.8),(0,1,0),1.6,.8)
    Z.ent('corpse',-7.4,108.6,z0,30,kind='sci'); Z.ent('pickup',-6.6,108.4,z0+.05,0,kind='arcgun'); Z.ent('pickup',-9.2,103.0,z0+.05,0,kind='medkit'); Z.ent('pickup',1.2,103.2,z0+.05,0,kind='cells'); Z.ent('pickup',-9.6,123.6,z0+.05,0,kind='battery'); Z.ent('pickup',.8,89.0,z0+.05,0,kind='ammo_shotgun'); Z.ent('pickup',1.0,122.8,z0+.05,0,kind='cells')
    Z.ent('msg',-4,88,z0+1,0,id='m6',s=[6,1.4,3],radio='r_cave'); Z.ent('trigger',-4,93,z0+1,0,id='t6a',s=[4,1.4,3]); Z.ent('trigger',-4,103,z0+1,0,id='t6b',s=[4,1.4,3]); Z.ent('trigger',-4,113,z0+1,0,id='t6c',s=[4,1.4,3])
    for (k,x,y,z,t,d) in (('drone',-4,87,z0+4,'t6a','v6a'),('drone',-4,126,z0+4,'t6a','v6b'),('hound',2,129.2,z0,'t6b','c7e'),('hound',-10,129.2,z0,'t6b','c7w'),('spitter',8.6,99.6,z0+.7,'t6b','l6a'),('spitter',-16.4,114.8,z0+.7,'t6c','l6b'),('spitter',2,129.2,z0,'t6c','c7e c7w'),('drone',-4,126,z0+4,'t6c','v6b v6a')): Z.ent('spawn',x,y,z,0,kind=k,trig=t,dens=d.split())
    Z.ent('kill',-4,106,z0-13,0,s=[60,60,4])
    Z.ent('crate',-5.45,85.85,-9,6); Z.ent('crate',1.9,87.15,-9,-7); Z.ent('crate',-6.9,122.4,-9,5)
    Z.ent('tape',-5.8,107.5,-9,60,id='log3')
    return Z
def charger_unit(Z,yc,z0):
    """станция зарядки костюма у восточной стены шлюза: шкаф, шильд, экраны, колбы, разъём со шлангом"""
    a,b=yc-.9,yc+.9; Z.box(-.40,a,z0,-.02,b,z0+2.2,'steel_blue',.02,col=True)
    for (u,v) in ((a,a+.11),(b-.11,b)): Z.box(-.50,u,z0,-.02,v,z0+2.26,'steel_yellow',.025)
    Z.box(-.47,a+.11,z0+1.93,-.02,b-.11,z0+2.22,'steel_dark',.02); Z.decal('sign_charger',(-.47,yc,z0+2.075),(-1,0,0),1.28,.24)
    Z.box(-.47,yc-.53,z0+1.10,-.38,yc+.53,z0+1.68,'black',.02); Z.box(-.50,yc-.56,z0+1.68,-.38,yc+.56,z0+1.73,'steel_grey',.012); Z.box(-.53,yc-.56,z0+1.05,-.38,yc+.56,z0+1.10,'steel_grey',.012)
    for (y0,k) in ((yc+.485,0),(yc-.025,3)): Z.face([(-.476,y0,z0+1.15),(-.476,y0-.46,z0+1.15),(-.476,y0-.46,z0+1.63),(-.476,y0,z0+1.63)],'scr_%d'%k,[(0,0),(1,0),(1,1),(0,1)])
    for y in (yc-.72,yc-.635,yc+.635,yc+.72):   # светящиеся колбы
        Z.cyl((-.455,y,z0+1.12),(-.455,y,z0+1.66),.017,'em_blue',12)
        for (u,v) in ((1.05,1.13),(1.65,1.73)): Z.cyl((-.455,y,z0+u),(-.455,y,z0+v),.030,'chrome',16)
        Z.box(-.445,y-.012,z0+1.06,-.39,y+.012,z0+1.72,'steel_dark',.004)
    # разъём и шланг
    Z.box(-.45,yc-.24,z0+.62,-.38,yc+.24,z0+.98,'steel_grey',.02); Z.cyl((-.44,yc,z0+.80),(-.50,yc,z0+.80),.125,'chrome',28); Z.cyl((-.49,yc,z0+.80),(-.56,yc,z0+.80),.085,'steel_yellow',24); Z.cyl((-.55,yc,z0+.80),(-.62,yc,z0+.80),.052,'black',20)
    for k in range(6): q=k*math.pi/3; Z.cyl((-.49,yc+math.cos(q)*.105,z0+.80+math.sin(q)*.105),(-.508,yc+math.cos(q)*.105,z0+.80+math.sin(q)*.105),.012,'steel_dark',8)
    P=[]
    for i in range(13): t=i/12; P.append((-.62-.10*math.sin(math.pi*min(1,t*1.15)) if t<.87 else -.62+(t-.87)*1.4,yc-.62*t,z0+.80-.50*math.sin(math.pi*t*.80)**.9))
    Z.tube(P,.024,'black',10); Z.cyl((-.38,yc-.62,P[-1][2]),(-.47,yc-.62,P[-1][2]),.045,'chrome',18)
    for i in range(6): Z.box(-.425,yc+.32,z0+.62+i*.062,-.38,yc+.74,z0+.652+i*.062,'steel_dark',.006)  # жалюзи
    for i in range(4): Z.box(-.425,yc-.74+i*.0,z0+.12+i*.08,-.38,yc+.74,z0+.16+i*.08,'steel_dark',.008)
def z7():
    Z=Zone('Z7'); x0,y0,x1,y1=-8,127.6,0,135; z0=FZ; h=z0+3.3
    Z.room(x0,y0,x1,y1,z0,h,'rubber','steel_dark','ceiling',ops={'s':[(-5.2,-2.8,z0,z0+2.6)],'n':[(-5.4,-2.6,z0,z0+2.8)]},split=1.2,wl2='steel_grey',seg=1.6); Z.trim(x0,y0,x1,y1,z0,.14,.04,'steel_yellow',{'s':[(-5.4,-2.6)],'n':[(-5.7,-2.3)]}); Z.frame('y',127,127.6,-5.2,-2.8,z0,z0+2.6,'steel_yellow'); Z.frame('y',135,136.2,-5.4,-2.6,z0,z0+2.8,'steel_yellow',.22,.1)
    for x in (x0+.05,-5.6,-2.4,x1-.05): Z.box(x-.08,y0,h-.25,x+.08,y1,h,'steel_yellow',.015)
    for i in range(6): locker(Z,-7.72,128.4+i*.44,z0,90,open_=i in(1,4),mat='steel_red')
    for y in (129.4,133.2): Z.tube_light(-4,y,h,'x',mat='em_cool',color=COOL,power=60)
    charger_unit(Z,131.5,z0); Z.light(-1.0,131.5,z0+1.4,BLUE,11,.8,.8,(0,-90,0),rng=5); Z.ent('charger',-.6,131.5,z0+1.1,-90)
    console(Z,-6.6,134.55,z0,0,2.0); Z.prop('wooden_military_crate',-1.2,128.4,z0,10); Z.prop('ammo_box',-1.2,128.3,z0+.46,40,1.4,None); Z.prop('metal_toolbox',-7.4,132.4,z0,90); Z.prop('old_gas_mask',-1.4,128.5,z0+.47,0,.9,None,tilt=(90,0)); Z.prop('security_camera_01',-.3,134.6,h-.5,220,1.1,None); tray(Z,-7.4,y0,-7.4,y1,h-.35,.35,6); Z.pipe([(-.4,y0,h-.3),(-.4,y1,h-.3)],.1,'steel_red')
    Z.box(-4.86,134.87,z0+3.03,-3.14,135,z0+3.29,'steel_dark',.01); Z.decal('sign_z7',(-4,134.87,z0+3.16),(0,-1,0),1.62,.249); Z.decal('hazard_floor',(-4,134.6,z0),(0,0,1),2.8,.35); Z.decal('grime_floor',(-4,131,z0),(0,0,1),6,6); Z.decal('growth',(-7.99,133.4,z0+1.2),(1,0,0),1.6,2.2)
    for (k,x,y,zz) in (('medkit',-7.5,133.4,.05),('medkit',-7.0,133.6,.05),('ammo_shotgun',-1.2,129.4,.05),('ammo_shotgun',-.8,129.6,.05),('cells',-1.6,133.8,.05),('cells',-1.1,134.0,.05),('grenade',-6.9,128.2,.05),('mine',-6.4,128.2,.05),('ammo_pistol',-5.8,128.1,.05),('battery',-1.3,130.0,.05)): Z.ent('pickup',x,y,z0+zz,0,kind=k)
    Z.ent('msg',-4,129,z0+1,0,id='m7',s=[4,1,3],radio='r_airlock'); Z.ent('checkpoint',-4,130.4,z0,0,id='c_boss'); Z.ent('door',-4,127.3,z0,0,id='d6',w=2.4,h=2.6,style='slide',lock=''); Z.ent('door',-4,135.6,z0,0,id='d7',w=2.8,h=2.8,style='blast',lock='')
    Z.ent('crate',-7.0,129.45,-9,4); Z.ent('crate',-0.6,134.1,-9,-6)
    Z.ent('tape',-1.5,132.55,-9,-60,id='log4')
    return Z
def z8():
    Z=Zone('Z8'); cx,cy=-4,156; R=20; z0=FZ; z1_=8; N=24; r=Z.rng
    def pt(a,rr,z): return Vector((cx+math.cos(a)*rr,cy+math.sin(a)*rr,z))
    A=[2*math.pi*(i+.5)/N for i in range(N+1)]
    # пол: кольца
    rings=[(0,4.5,'steel_dark'),(4.5,5.0,'hazard'),(5.0,10,'checker'),(10,10.4,'steel_yellow'),(10.4,R+.6,'rubber')]
    for (a,b,m) in rings:
        for i in range(N): P=[pt(A[i],a,z0),pt(A[i],b,z0),pt(A[i+1],b,z0),pt(A[i+1],a,z0)]; Z.face(P if a>0 else P[1:3]+[Vector((cx,cy,z0))],m)
    Z.col(cx-R-1,cy-R-1,z0-.5,cx+R+1,cy+R+1,z0,'metal')
    # стены-сегменты: вход с юга (угол -pi/2)
    ent=min(range(N),key=lambda i:abs(((A[i]+A[i+1])/2+math.pi/2+math.pi)%(2*math.pi)-math.pi))
    for i in range(N):
        a,b=A[i],A[i+1]; p,q=pt(a,R,0),pt(b,R,0); mid=(a+b)/2; nn=-Vector((math.cos(mid),math.sin(mid),0)); w=(q-p).length
        for (u,v,m) in ((z0,z0+1.4,'steel_dark'),(z0+1.4,z0+5.2,'steel_blue'),(z0+5.2,z0+6.0,'steel_yellow'),(z0+6.0,z0+12.4,'steel_dark'),(z0+12.4,z1_-1.5,'steel_blue')):
            if i==ent and u<z0+3.0:
                if v<=z0+3.0: 
                    for (s0,s1) in ((0,.5-1.4/w),(.5+1.4/w,1)): x,y=p.lerp(q,s0),p.lerp(q,s1); Z.face([Vector((x.x,x.y,u)),Vector((y.x,y.y,u)),Vector((y.x,y.y,v)),Vector((x.x,x.y,v))][::-1],m)
                else:
                    for (s0,s1) in ((0,.5-1.4/w),(.5+1.4/w,1)): x,y=p.lerp(q,s0),p.lerp(q,s1); Z.face([Vector((x.x,x.y,u)),Vector((y.x,y.y,u)),Vector((y.x,y.y,v)),Vector((x.x,x.y,v))][::-1],m)
                    x,y=p.lerp(q,.5-1.4/w),p.lerp(q,.5+1.4/w); Z.face([Vector((x.x,x.y,z0+2.8)),Vector((y.x,y.y,z0+2.8)),Vector((y.x,y.y,v)),Vector((x.x,x.y,v))][::-1],m)
                continue
            Z.face([Vector((p.x,p.y,u)),Vector((q.x,q.y,u)),Vector((q.x,q.y,v)),Vector((p.x,p.y,v))][::-1],m)
        M=Matrix.Translation(p.lerp(q,.5))@Matrix.Rotation(mid,4,'Z')
        if i!=ent: Z.col(0,-w/2,z0,.6,w/2,z1_,'metal',M)
        else: Z.col(0,-w/2,z0,.6,-1.4,z1_,'metal',M); Z.col(0,1.4,z0,.6,w/2,z1_,'metal',M); Z.col(0,-1.4,z0+2.8,.6,1.4,z1_,'metal',M)
        # рёбра
        M2=Matrix.Translation((p.x,p.y,0))@Matrix.Rotation(a,4,'Z'); Z.box(-.45,-.18,z0,.1,.18,z1_-1.4,'steel_grey',.03,M=M2)
        if i%2==0: Z.box(-.5,-.05,z0+2.2,-.44,.05,z0+4.6,'em_blue',.01,M=M2)
        # купол
        P=[pt(a,R,z1_-1.5),pt(b,R,z1_-1.5),pt(b,R*.62,z1_+2.4),pt(a,R*.62,z1_+2.4)]; Z.face(P[::-1],'corrug'); P=[pt(a,R*.62,z1_+2.4),pt(b,R*.62,z1_+2.4),pt(b,3.2,z1_+4),pt(a,3.2,z1_+4)]; Z.face(P[::-1],'steel_dark'); Z.face([pt(a,3.2,z1_+4),pt(b,3.2,z1_+4),Vector((cx,cy,z1_+4))][::-1],'black')
        Z.cyl(pt(a,R-.3,z1_-1.6),pt(a,R*.62,z1_+2.2),.14,'steel_yellow',8); Z.cyl(pt(a,R*.62,z1_+2.2),pt(a,3.2,z1_+3.8),.12,'steel_yellow',8); Z.cyl(pt(a,R*.62,z1_+2.2),pt(b,R*.62,z1_+2.2),.12,'steel_yellow',8)
        # верхняя галерея
        gz=z0+6.2
        if not(5<=i<=6 and False):
            P=[pt(a,R-2.2,gz),pt(b,R-2.2,gz),pt(b,R,gz),pt(a,R,gz)]; Z.face(P[::-1],'grate'); Z.face([Vector((v.x,v.y,gz-.15)) for v in P],'steel_dark'); Z.face([Vector((P[0].x,P[0].y,gz-.3)),Vector((P[1].x,P[1].y,gz-.3)),Vector((P[1].x,P[1].y,gz+.05)),Vector((P[0].x,P[0].y,gz+.05))][::-1],'steel_yellow')
            for hh in (.55,1.05): Z.cyl(pt(a,R-2.15,gz+hh),pt(b,R-2.15,gz+hh),.025,'steel_yellow',6)
            Z.cyl(pt(a,R-2.15,gz),pt(a,R-2.15,gz+1.05),.025,'steel_yellow',6,caps=False); Z.cyl(pt(a,R-.1,gz-1.4),pt(a,R-2.1,gz-.2),.06,'steel_grey',6)
    # подсветка стен: синие ленты, тёплые прожекторы с галереи вверх, холодные снизу
    for i in range(0,N,2): p=pt(A[i],R-1.0,z0+3.4); Z.light(p.x,p.y,p.z,(.25,.62,1),70,2.2,.3,(0,90,math.degrees(A[i])+180),rng=6)
    for i in range(1,N,3): m_=(A[i]+A[i+1])/2; p=pt(m_,R-1.9,z0+6.35); Z.light(p.x,p.y,p.z,(1,.72,.42),240,.5,.3,(0,-155,math.degrees(m_)),rng=8,dyn=False); Z.box(p.x-.16,p.y-.16,p.z-.14,p.x+.16,p.y+.16,p.z-.03,'em_warm',.03)
    # кольцо портала: вертикальное, у северной стены
    px,py,pz=cx,cy+11.5,z0+6.6; Rr=5.6
    Z.box(px-7,py-2.2,z0,px+7,py+2.4,z0+.5,'steel_dark',.06,col=True); Z.box(px-6,py-3.0,z0,px+6,py-2.2,z0+.25,'steel_dark',.04,col=True); Z.box(px-7.02,py-2.24,z0+.36,px+7.02,py-2.18,z0+.48,'hazard')
    n=48
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        sec=[(-.75,-.7),(-.75,.55),(-.35,.85),(.35,.85),(.75,.55),(.75,-.7),(.4,-.95),(-.4,-.95)]
        for j in range(len(sec)):
            (o0,r0),(o1,r1)=sec[j],sec[(j+1)%len(sec)]; g=lambda an,o,rr:Vector((px+math.cos(an)*(Rr+rr),py+o,pz+math.sin(an)*(Rr+rr))); m='steel_grey' if j not in(5,6,7) else 'steel_dark'
            Z.face([g(a,o0,r0),g(b,o0,r0),g(b,o1,r1),g(a,o1,r1)][::-1],m)
        if i%4==0:
            M=Matrix.Translation((px+math.cos(a)*Rr,py,pz+math.sin(a)*Rr))@Matrix.Rotation(-a,4,'Y'); Z.box(-1.05,-.95,-.32,1.1,.95,.32,'steel_yellow',.05,M=M); Z.box(-1.12,-.5,-.12,-1.04,.5,.12,'em_portal',.01,M=M); Z.box(-.5,-1.02,-.2,.6,-.94,.2,'steel_dark',.02,M=M); Z.pipe([M@Vector((1.05,.4,0)),M@Vector((1.7,.4,0)),M@Vector((1.7,2.6,0))],.1,'cable',8,0)
    for k in (-1,1): Z.box(px+k*6.9-.7,py-1.2,z0+.5,px+k*6.9+.7,py+1.2,z0+5.2,'steel_dark',.08,col=True); Z.box(px+k*6.9-.5,py-1.26,z0+1.2,px+k*6.9+.5,py-1.2,z0+4.4,'em_portal',.02); Z.pipe([(px+k*6.9,py+1.0,z0+5),(px+k*7.6,py+1.0,z0+8.5),(px+k*8.4,py+4.6,z0+11)],.3,'steel_plain',14,0)
    Z.cols.append({'c':[px,py,pz-Rr],'s':[7,1.6,1.6],'q':[1,0,0,0],'surf':'metal','nav':True}); Z.light(px,py-2,pz,(.25,.85,1),900,7,7,(90,0,0),rng=22)
    for i_,q in (('v8a',-45),('v8b',225),('v8c',15),('v8d',165)): q=math.radians(q); p=pt(q,R-.12,z0+.12); duct(Z,i_,p.x,p.y,p.z,-math.cos(q),-math.sin(q),1.6,1.2,.8,'steel_plain')
    # катушки-пилоны (4) — механика босса
    for i,(x,y) in enumerate(((-15,149),(7,149),(-15.5,161),(7.5,161))):
        Z.cyl((x,y,z0),(x,y,z0+.6),1.15,'steel_dark',24); Z.cyl((x,y,z0+.6),(x,y,z0+4.6),.34,'steel_dark',16)
        for k in range(9): Z.cyl((x,y,z0+1.0+k*.36),(x,y,z0+1.2+k*.36),.62-.018*k,'copper',24)
        Z.cyl((x,y,z0+4.6),(x,y,z0+4.9),.5,'chrome',20); Z.col(x-.9,y-.9,z0,x+.9,y+.9,z0+4.8,'metal'); Z.ent('coil',x,y,z0+5.3,0,id='coil%d'%(i+1)); d=Vector((cx-x,cy-y,0)).normalized(); bx=Vector((x,y,0))+d*1.55; rot=math.degrees(math.atan2(d.y,d.x))+90
        M=Matrix.Translation((bx.x,bx.y,z0))@Matrix.Rotation(math.radians(rot),4,'Z'); Z.box(-.3,-.2,0,.3,.25,1.05,'steel_yellow',.03,M=M,col=True); Z.ent('button',bx.x+d.x*.24,bx.y+d.y*.24,z0+.9,rot,id='coil%d'%(i+1),label='РАЗРЯД КАТУШКИ',group='coils')
        Z.decal('num%d'%(i+1),(bx.x+d.x*.2,bx.y+d.y*.2,z0+.45),(d.x,d.y,0),.36,.36,off=.012); Z.light(x+d.x*2.2,y+d.y*2.2,z0+4.2,WARM,45,.5,.5,rng=8)
    for (x,y,rr) in ((-12,143.2,20),(4,143.2,-20)): console(Z,x,y,z0,rr+180,2.6)
    for (x,y) in ((-19.5,155),(11.5,155),(-17,165.5),(9.2,165.6)): 
        for k in range(2): rack(Z,x+(k*.0),y+k*.7,z0,90 if x<cx else -90)
    for i in range(10): a=math.pi*(.05+.1*i)*2+.2; p=pt(a,R*.6,z1_+1.7); Z.cyl(p,p-Vector((0,0,.5)),.25,'steel_dark',14,r1=.45); Z.cyl(p-Vector((0,0,.55)),p-Vector((0,0,.5)),.36,'em_cool',14); Z.light(p.x,p.y,p.z-.7,COOL,2100,.6,.6,(0,0,0),kind='spot',angle=78,rng=20)
    for (a,rr) in ((2.0,17.5),(1.1,17),(.42,18),(2.70,18),(3.6,17.5),(5.82,17.5)): p=pt(a,rr,z0); growth(Z,p.x,p.y,z0,(-math.cos(a)*.4,-math.sin(a)*.4,1),1.4,14); Z.light(p.x-math.cos(a),p.y-math.sin(a),z0+1.3,(.2,.8,1),45,.8,.8,rng=6)
    for i in range(14): a=r.random()*6.28; q0=pt(a,R-3,z1_+1); q1=pt(a+r.uniform(-.8,.8),R*.4,z1_+2.5); Z.cable(q0,q1,r.uniform(.6,2.0),.05)
    for k in range(6): an=math.pi*.15+k*.12; Z.tube([Vector((px+(k-2.5)*1.1,py-2.4,z0+.05)).lerp(Vector((cx+(k-2.5)*3.2,cy-6,z0+.05)),t/14)+Vector((math.sin(t*.9+k)*.35,0,0)) for t in range(15)],.07,'cable',7)
    Z.decal('sign_z8',(cx,cy-R+.03+.0,z0+3.6),(0,1,0),3.0,.5,off=.25); Z.decal('blood_pool',(-7,146,z0),(0,0,1),1.8,1.8); Z.decal('scorch',(cx,cy+2,z0),(0,0,1),7,7); Z.decal('blood_drag',(-2,148,z0),(0,0,1),1.4,4,.7)
    Z.ent('corpse',-7.2,146.2,z0,20,kind='sci'); Z.ent('corpse',2.2,150.5,z0,200,kind='guard'); Z.ent('portal',px,py,pz,0,r=Rr-.75); Z.ent('boss',cx,cy+6,z0,180); Z.ent('trigger',cx,140.6,z0+1,0,id='t_boss',s=[8,2,3])
    for (k,x,y) in (('medkit',-19,150),('medkit',11,150),('ammo_shotgun',-18.5,159),('cells',10.6,159),('cells',-13,166),('ammo_shotgun',5.5,166),('battery',-9,141),('grenade',2,141),('ammo_pistol',12,157),('mine',-20,157)): Z.ent('pickup',x,y,z0+.05,0,kind=k,respawn=35)
    return Z
def zx():
    """экстерьер станции (катсцены): x=400"""
    Z=Zone('ZX'); r=Z.rng; ox,oy=400,0; n=70; S=150
    def H(x,y):
        d=math.hypot(x,y); q=Vector((x*.018,y*.018,3.3)); return noise.fractal(q,.9,2.1,5)*5*min(1,max(0,(d-22)/40))
    g=lambda i:(i/n-.5)*2; pos=lambda i:math.copysign(abs(g(i))**1.6*S,g(i))
    for i in range(n):
        for j in range(n):
            q=[(pos(i),pos(j)),(pos(i+1),pos(j)),(pos(i+1),pos(j+1)),(pos(i),pos(j+1))]
            if min(math.hypot(a,b) for a,b in q)<84: Z.face([Vector((ox+a,oy+b,H(a,b))) for a,b in q],'snow',smooth=True)
    # хребты вокруг: кольцо с гребневым шумом
    def ridge(x,y):
        f=.0125; w=1; h=0; a=1; tot=0; q=Vector((x+31.0,y-17.0,5.1)); wq=q*.02; q=q+Vector((noise.noise(wq),noise.noise(wq+Vector((9,3,1))),0))*26
        for o in range(7): v=(1-abs(noise.noise(q*f)*1.35)); v=max(0,v)**2.2*w; w=min(1,max(0,v*1.9)); h+=v*a; tot+=a; a*=.47; f*=2.13
        return h/tot
    na,nr=210,46; rad=lambda j:72+(j/nr)**1.35*160
    def HR(i,j):
        a=2*math.pi*(i%na)/na; d=rad(j); x,y=math.cos(a)*d,math.sin(a)*d; m=min(1,max(0,(d-80)/75)); m=m*m*(3-2*m); lo=.55+.45*noise.noise(Vector((math.cos(a)*1.4,math.sin(a)*1.4,2.7)))
        return Vector((ox+x,oy+y,H(x,y)*(1-m)-.5*(1-min(1,max(0,(d-74)/8)))+m*(6+92*lo*ridge(x,y))))
    G=[[HR(i,j) for j in range(nr+1)] for i in range(na)]
    for i in range(na):
        for j in range(nr): Z.face([G[i][j],G[i][j+1],G[(i+1)%na][j+1],G[(i+1)%na][j]],'rock',smooth=True)
    def bld(x,y,w,d,h,m,rot=0):
        M=T(ox+x,oy+y,0,rot); Z.box(-w/2,-d/2,-1,w/2,d/2,h,m,.08,M=M); Z.box(-w/2-.2,-d/2-.2,h,w/2+.2,d/2+.2,h+.35,'snow',.12,M=M); 
        for k in range(int(w/2.4)):
            u=-w/2+1.2+k*2.4; lit=r.random()<.55; Z.box(u-.5,-d/2-.05,h*.45,u+.5,-d/2-.0,h*.45+.9,'em_warm' if lit else 'black',.01,M=M); Z.box(u-.6,-d/2-.12,h*.45-.12,u+.6,-d/2-.02,h*.45-.02,'steel_grey',.01,M=M)
            if lit: p=M@Vector((u,-d/2-.6,h*.45+.4)); Z.light(p.x,p.y,p.z,WARM,60,.8,.8,(-80,0,rot),rng=6)
    bld(0,8,22,9,5,'corrug'); bld(-17,2,9,7,4,'redsheet',18); bld(18,3,10,8,6.5,'factory',-14); bld(4,20,12,8,9,'steel_grey')
    M=T(ox-3,oy+4,5.35); Z.cyl((ox-6,oy+8,5.3),(ox-6,oy+8,7.0),2.2,'steel_grey',24); 
    for i in range(6): 
        a0,a1=i*math.pi/12,(i+1)*math.pi/12; Z.cyl((ox-6,oy+8,7+2.6*math.sin(a0)),(ox-6,oy+8,7+2.6*math.sin(a1)),2.6*math.cos(a0),'snow',24,r1=max(.02,2.6*math.cos(a1)),caps=False)
    # вышка
    bx,by=ox+10,oy+10; 
    for lv in range(9):
        w0,w1=1.6-.15*lv,1.6-.15*(lv+1); za,zb=5+lv*2.6,5+(lv+1)*2.6; C=lambda w,z:[Vector((bx+a*w,by+b*w,z)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4): Z.cyl(C(w0,za)[k],C(w1,zb)[k],.07,'steel_red',6,caps=False); Z.cyl(C(w0,za)[k],C(w1,zb)[(k+1)%4],.04,'steel_red',5,caps=False); Z.cyl(C(w1,zb)[k],C(w1,zb)[(k+1)%4],.04,'steel_red',5,caps=False)
    Z.cyl((bx,by,28),(bx,by,33),.06,'steel_red',6); Z.box(bx-.16,by-.16,33,bx+.16,by+.16,33.35,'em_red',.04); Z.light(bx,by,33,RED,200,.4,.4,rng=20)
    for (x,y) in ((-8,-8),(7,-9),(-24,-6),(26,-6)): Z.cyl((ox+x,oy+y,-.5),(ox+x,oy+y,5.2),.08,'steel_dark',8); Z.cyl((ox+x,oy+y,5.2),(ox+x,oy+y-1.0,5.6),.05,'steel_dark',8); Z.box(ox+x-.3,oy+y-1.4,5.45,ox+x+.3,oy+y-.8,5.6,'steel_dark',.02); Z.box(ox+x-.24,oy+y-1.36,5.42,ox+x+.24,oy+y-.84,5.45,'em_warm'); Z.light(ox+x,oy+y-1.1,5.3,WARM,480,.4,.4,rng=14)
    Z.box(ox-2.4,oy+3.0,0,ox+2.4,oy+3.55,3.4,'steel_yellow',.06); Z.box(ox-2,oy+2.94,0,ox+2,oy+3.05,3.0,'shutter',.02); Z.decal('sign_main',(ox,oy+3.0,4.3),(0,-1,0),7,1.0,off=.55); container(Z,ox-13,oy-3,0,25,'container_r'); container(Z,ox+13,oy-4,0,-35,'container_b')
    for (x,y,s_) in ((-7,-4,1),(5,-5.5,1),(6.2,-5.0,1)): Z.prop('barrel_03',ox+x,oy+y,0,0)
    for i in range(12): a=r.random()*6.28; d=r.uniform(16,40); s_=r.uniform(.6,2.2); p=(ox+math.cos(a)*d,oy+math.sin(a)*d); Z.box(p[0]-s_,p[1]-s_*.8,-1,p[0]+s_,p[1]+s_*.8,H(p[0]-ox,p[1]-oy)+s_*.5,'ice',.4*s_) if False else Z.rock((p[0],p[1],H(p[0]-ox,p[1]-oy)),(s_*1.2,s_,s_*.8),'ice' if i%2 else 'rock','snow',None,i,18,10)
    for i in range(16): Z.cyl((ox-30+i*4,oy-14,-.5),(ox-30+i*4,oy-14,1.4),.05,'steel_red',6)
    Z.light(ox+40,oy-60,70,(.45,.62,1),60000,30,30,(40,0,30),rng=200,dyn=False); Z.light(ox-30,oy+80,60,(.2,.95,.6),36000,60,20,(-50,0,0),rng=200,dyn=False)
    return Z
ALL=dict(Z0=z0,Z1=z1,Z2=z2,Z3=z3,Z4=z4,Z5=z5,Z6=z6,Z7=z7,Z8=z8,ZX=__import__('ext').zx,ZS=__import__('ext').zs,Z9=__import__('abyss').z9,ZA=__import__('brig').za,ZB=__import__('brig').zb,ZC=__import__('brig').zc,ZD=__import__('brig').zd,ZE=__import__('brig').ze,ZT=lambda:__import__('town').zt(),ZU=lambda:__import__('town').zu(),ZV=lambda:__import__('town').zv(),ZO=lambda:__import__('town').zo(),ZG=lambda:__import__('keeper').zg(),ZI=lambda:__import__('keeper').zi(),ZH=lambda:__import__('keeper').zh())
