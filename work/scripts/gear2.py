"""blender -b --factory-startup -P work/scripts/gear2.py -- [имя…] — техника раунда «Поверхность»: глушилка, маяк, турель, винты"""
import sys,math; sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts')
import gearlib; from gearlib import *
P=lambda a,r,z:(math.cos(a)*r,math.sin(a)*r,z)
def jam_base():
    box((0,0,.20),(1.9,1.35,.16),'steel_green',bev=.03); [box((x,y,.07),(.16,.9,.14),'rubber',bev=.03) for x in(-.75,.75) for y in(0,)]
    for x,w,h in((-.52,.74,1.18),(.55,.62,.92)):
        box((x,.12,.28+h/2),(w,.82,h),'steel_green',bev=.025); box((x,-.297,.30+h/2),(w-.10,.02,h-.12),'steel_dark',bev=.004)
        for i in range(int(h/.16)-1): box((x,-.31,.42+i*.16),(w-.16,.014,.10),'gun_black',bev=.003); [box((x-w/2+.14+k*.055,-.319,.42+i*.16),(.022,.008,.022),'em_red' if (i+k)%3 else 'em_green',bev=0) for k in range(3)]
        [box((x+k*(w/2-.05),-.33,.28+h*.62),(.02,.06,.24),'gun_steel',bev=.005) for k in(-1,1)]
    cyl((0,.35,.28),(0,.35,.86),.11,'steel_dark',n=20); cyl((0,.35,.80),(0,.35,.90),.17,'gun_steel',n=20)
    for k in range(3): a=k*math.tau/3+.52; cyl(P(a,.22,.62),P(a,1.55,.03),.035,'steel_yellow',n=12); cyl(P(a,1.55,.0),P(a,1.55,.05),.16,'steel_dark',n=16)
    cable([(.5,-.32,.5),(.9,-.8,.05),(1.5,-1.0,.03),(2.1,-.7,.03)],.022,'cable'); cable([(-.4,.5,1.3),(-.2,.6,1.5),(0,.45,1.4),(0,.35,.95)],.02,'cable'); cable([(.5,.5,1.1),(.3,.7,1.3),(.05,.5,1.25),(0,.36,1.0)],.02,'cable')
def jam_mast():
    H=4.3; q=[P(k*math.tau/3+.52,.17,0) for k in range(3)]
    for k in range(3):
        a,b=q[k],q[(k+1)%3]; cyl(a,(a[0]*.8,a[1]*.8,H),.024,'steel_grey',n=10)
        for i in range(11): z0,z1=i*H/11,(i+1)*H/11; cyl((a[0],a[1],z0),(b[0],b[1],z1),.011,'steel_grey',n=6,bev=0)
    for k in range(3):
        a=k*math.tau/3; c=P(a,.40,3.55); box(c,(.12,.30,1.25),'plaster_white',rot=(0,0,a),bev=.03); cyl(P(a,.10,3.9),P(a,.36,3.9),.02,'steel_dark',n=8); cyl(P(a,.10,3.2),P(a,.36,3.2),.02,'steel_dark',n=8); cable([P(a,.38,2.93),P(a,.42,2.6),P(a,.2,2.3),P(a,.14,1.6),P(a,.13,.2)],.011,'cable')
    for i,z in enumerate((2.1,2.45)): cyl((0,-.1,z),(0,-1.15,z),.014,'steel_dark',n=8); [cyl((-.30+.03*j,-.25-j*.17,z),(.30-.03*j,-.25-j*.17,z),.007,'chrome',n=6,bev=0) for j in range(6)]
    cyl((0,0,H-.05),(0,0,H+.7),.022,'steel_grey',n=10); cyl((0,0,H+.7),(0,0,H+.83),.055,'em_red',n=14)
def beacon():
    box((0,0,.04),(.62,.62,.08),'steel_dark',bev=.012); cyl((0,0,.06),(0,0,.75),.055,'steel_grey',n=16); box((0,0,1.02),(.50,.30,.62),'steel_yellow',bev=.02); box((0,-.153,1.02),(.42,.012,.54),'hazard',bev=.003); box((0,-.163,1.05),(.30,.014,.36),'steel_dark',bev=.004)
    box((-.07,-.172,1.14),(.10,.01,.10),'em_red',bev=.002); [cyl((.06+k*.05,-.165,1.14),(.06+k*.05,-.185,1.14),.014,'chrome',n=12) for k in range(2)]; box((0,-.172,.93),(.20,.008,.05),'plaster_white',bev=0)
    cyl((0,0,1.32),(0,0,2.25),.036,'steel_grey',n=14); cyl((0,0,2.22),(0,0,2.30),.15,'steel_dark',n=24); [cyl(P(k*math.tau/6,.135,2.28),P(k*math.tau/6,.135,2.62),.009,'gun_steel',n=6,bev=0) for k in range(6)]; tor((0,0,2.45),.135,.008,'gun_steel',(0,0,0)); cyl((0,0,2.60),(0,0,2.66),.15,'steel_dark',r2=.05,n=24)
    cable([(.2,0,.80),(.35,.1,.4),(.5,.3,.05),(1.2,.7,.02),(1.9,1.5,.02)],.02,'cable')
def cat_gun():
    cyl((0,0,0),(0,0,.09),.46,'steel_dark',n=36,bev=.01); cyl((0,0,.09),(0,0,.15),.36,'gun_steel',n=36,bev=.01); cyl((0,0,.12),(0,0,.42),.07,'steel_dark',n=16); [box((s*.12,0,.42),(.035,.18,.26),'steel_dark',bev=.01) for s in(-1,1)]
    box((0,.05,.52),(.16,.62,.19),'gun_black',bev=.014); box((0,-.28,.50),(.11,.12,.13),'gun_steel',bev=.01); cyl((0,.34,.53),(0,1.28,.53),.024,'gun_steel',n=18); cyl((0,.36,.53),(0,.86,.53),.046,'gun_black',n=18); [cyl((0,.42+i*.06,.53),(0,.445+i*.06,.53),.05,'gun_steel',n=18,bev=0) for i in range(7)]; cyl((0,1.24,.53),(0,1.42,.53),.036,'gun_black',n=16,r2=.042)
    box((.20,.06,.50),(.18,.30,.24),'steel_green',bev=.012); cable([(.14,.05,.60),(.10,.05,.66),(.05,.05,.62)],.03,'copper')
    for s in(-1,1): box((s*.37,.30,.60),(.42,.03,.62),'steel_green',rot=(-.16,0,-s*.35),bev=.012)
    [cyl((s*.05,-.32,.50),(s*.07,-.46,.44),.018,'rubber',n=12) for s in(-1,1)]
def rotor_main():
    cyl((0,0,-.12),(0,0,.16),.26,'steel_dark',n=24)
    for i in range(5):
        a=i*math.tau/5; M=Matrix.Rotation(a,4,'Z')
        for k in range(6): # лопасть провисает к концу
            x0,x1=.3+k*1.42,.3+(k+1)*1.42; z=lambda x:.05-.0062*x*x; c=M@V((x0+x1)/2,0,(z(x0)+z(x1))/2); box(c,(1.44,.44 if k else .24,.045),'steel_yellow' if k==5 else 'steel_dark',rot=(.05,math.atan2(z(x0)-z(x1),1.42),a),bev=.012)
def rotor_tail():
    cyl((-.10,0,0),(.10,0,0),.12,'steel_dark',n=16)
    for i in range(3): a=i*math.tau/3; box((0,math.cos(a)*.86,math.sin(a)*.86),(.035,1.5,.20),'steel_dark',rot=(a,0,0),bev=.01); box((0,math.cos(a)*1.52,math.sin(a)*1.52),(.036,.2,.20),'steel_yellow',rot=(a,0,0),bev=.01)
ALL=dict(jam_base=jam_base,jam_mast=jam_mast,beacon=beacon,cat_gun=cat_gun,rotor_main=rotor_main,rotor_tail=rotor_tail)
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ALL):
    reset(); ALL[n](); gearlib.out(n); print('GEAR2',n)
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True; sc.render.resolution_x=560; sc.render.resolution_y=560; sc.render.image_settings.file_format='JPEG'; import numpy as np
    X=np.array([o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]); c=Vector(((X.min(0)+X.max(0))/2).tolist()); S=float(np.linalg.norm(np.ptp(X,0))); q=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(q); sc.camera=q; p=c+Vector((.55,-.95,.45)).normalized()*S*1.35; q.location=p; q.rotation_euler=(c-p).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{ROOT}/work/shots/rig/g2_{n}.jpg'; bpy.ops.render.render(write_still=True)
