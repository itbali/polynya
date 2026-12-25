"""автомат бойца: собирается из примитивов gear.py, рукоять в начале координат, ствол +Y, верх +Z"""
import bpy,math
from mathutils import Vector
G={}; exec(open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts/gear.py').read().split('\ntodo=')[0],G)
def rifle(at=(0,0,0),tris=2600):
    box,cyl,tor,sph,cable=G['box'],G['cyl'],G['tor'],G['sph'],G['cable']; old=set(bpy.data.objects); bpy.ops.object.select_all(action='DESELECT')
    box((0,-.01,-.045),(.032,.044,.105),'gun_poly',rot=(-.32,0,0),bev=.009); tor((0,.045,-.012),.023,.0035,'gun_black',(0,math.pi/2,0))
    box((0,.055,.035),(.046,.27,.062),'gun_black',bev=.007); box((0,.03,.073),(.034,.21,.016),'gun_steel',bev=.004); box((.0245,.07,.045),(.003,.09,.02),'gun_steel',bev=.001)
    for i,(y,r) in enumerate(((.105,.10),(.118,.22),(.137,.34))): box((0,y,-.028-i*.05),(.026,.055,.060),'gun_black',rot=(r,0,0),bev=.004)
    cyl((0,.18,.045),(0,.40,.045),.027,'gun_poly',n=12,bev=.003)
    for i in range(7): tor((0,.205+i*.028,.045),.027,.0035,'gun_black',n=16)
    box((0,.29,.012),(.03,.18,.02),'gun_black',bev=.004); cyl((0,.40,.045),(0,.45,.045),.011,'gun_steel',n=12); cyl((0,.43,.045),(0,.60,.045),.021,'gun_black',n=16,bev=.004); cyl((0,.585,.045),(0,.603,.045),.012,'black',n=12)
    box((0,.10,.094),(.022,.13,.012),'gun_black',bev=.002); cyl((0,.035,.128),(0,.165,.128),.025,'gun_black',n=18,bev=.004); cyl((0,.160,.128),(0,.168,.128),.0215,'em_green' if 'em_green' in G['MATS'] else 'em_blue',n=18,bev=0); box((0,.10,.108),(.014,.05,.022),'gun_black',bev=.002)
    for z in(.062,.012): cyl((0,-.08,z),(0,-.29,z-.004),.0065,'gun_steel',n=8)
    box((0,-.30,.028),(.034,.022,.115),'rubber',bev=.007); box((0,-.17,.066),(.03,.09,.014),'gun_poly',bev=.004)
    for y in(.24,.33): cyl((0,y,.045),(0,y+.035,.045),.0285,'plaster_white',n=12,bev=0)
    ob=[o for o in bpy.data.objects if o not in old]; o=G['join'](ob,'gun'); o.location=Vector(at); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    n=len(o.data.polygons); o.data.calc_loop_triangles(); n=len(o.data.loop_triangles)
    if n>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    print('rifle',n,[m.name for m in o.data.materials]); return o

def _fin(old,name,at,tris):
    ob=[o for o in bpy.data.objects if o not in old]; o=G['join'](ob,name); o.location=Vector(at); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.data.calc_loop_triangles(); n=len(o.data.loop_triangles)
    if n>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    print(name,n,[m.name for m in o.data.materials]); return o
def lmg(at=(0,0,0),tris=3000):
    """пулемёт тяжёлого: рукоять в начале координат, ствол +Y, короб с лентой слева"""
    box,cyl,tor=G['box'],G['cyl'],G['tor']; old=set(bpy.data.objects); bpy.ops.object.select_all(action='DESELECT')
    box((0,-.01,-.05),(.036,.05,.11),'gun_poly',rot=(-.3,0,0),bev=.009); box((0,.10,.045),(.064,.40,.085),'gun_black',bev=.008); box((0,.04,.095),(.046,.26,.02),'gun_steel',bev=.004); box((-.085,.10,-.01),(.10,.17,.15),'gun_poly',bev=.010); box((-.085,.10,.075),(.09,.13,.02),'gun_steel',bev=.004)
    cyl((0,.28,.05),(0,.86,.05),.0155,'gun_steel',n=14); cyl((0,.32,.05),(0,.66,.05),.034,'gun_black',n=14,bev=.004)
    for i in range(8): tor((0,.345+i*.04,.05),.034,.0045,'gun_steel',n=16)
    cyl((0,.84,.05),(0,.94,.05),.026,'gun_black',n=14,bev=.004); cyl((0,.34,.0),(0,.62,.0),.012,'gun_steel',n=10); box((0,-.17,.04),(.05,.16,.10),'gun_poly',bev=.012); box((0,.20,.135),(.02,.16,.03),'gun_black',bev=.004); cyl((-.05,.12,.12),(-.05,.12,.17),.008,'gun_steel',n=8)
    cyl((.045,.16,.05),(.075,.16,.05),.010,'gun_steel',n=10); return _fin(old,'gun',at,tris)
def pack(at=(0,0,0),tris=2200):
    """ранец с лентой и батареей: слабое место на спине"""
    box,cyl,tor=G['box'],G['cyl'],G['tor']; old=set(bpy.data.objects); bpy.ops.object.select_all(action='DESELECT')
    box((0,0,0),(.40,.15,.44),'gun_poly',bev=.02); box((0,-.085,.02),(.30,.04,.32),'gun_black',bev=.01)
    for s in(-1,1): cyl((s*.12,-.10,-.17),(s*.12,-.10,.15),.055,'steel_red' if 'steel_red' in G['MATS'] else 'gun_steel',n=18,bev=.01); cyl((s*.12,-.10,.15),(s*.12,-.10,.20),.022,'gun_steel',n=12); tor((s*.12,-.10,.05),.057,.006,'gun_black',n=20); tor((s*.12,-.10,-.10),.057,.006,'gun_black',n=20)
    box((0,-.115,.02),(.05,.02,.10),'em_amber' if 'em_amber' in G['MATS'] else 'em_warm',bev=.004); return _fin(old,'pack',at,tris)
