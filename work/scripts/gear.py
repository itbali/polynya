"""Оружие от первого лица (vm_*), предметы (pk_*), бочка. Ствол смотрит в +Y Blender (−Z Godot). Руки отдельно: arm.glb + data/grips.json (grasp.py)"""
import sys; sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts')
import gearlib,grasp
from gearlib import *
from grasp import hand
PV='view' in sys.argv
def out(name,tris=None): # руки в модель не вшиваются: только данные захвата
    w=name[3:]
    if name.startswith('vm_') and w in grasp.GR:
        grasp.save(w)
        if PV: grasp.view(w); 
        if PV: print('ВИД',w); return
        grasp.drop()
    gearlib.out(name,tris)
def crowbar(view):
    ks=ph('crowbar_01','P'); mn,mx=center(ks); L=mx-mn; ax=max(range(3),key=lambda i:L[i]); 
    R={0:Matrix.Rotation(math.radians(-90),4,'Y'),1:Matrix.Rotation(math.radians(90),4,'X'),2:Matrix()}[ax]
    for o in ks:o.matrix_world=R@Matrix.Translation(-(mn+mx)/2)@o.matrix_world
    return ks,max(L)
def pistol_parts(): return ph('service_pistol','P',keep=['pistol_a','slide_a','magazine_loaded','hammer_a','trigger_a'],M=RZ(90))
def loft(sec,m,n=28,e=2.6,sub=1):
    # тело по сечениям (y, z центра, полуширина, полувысота[, показатель]) — плавная ложа, скруглённая коробка
    import bmesh
    from mathutils.geometry import interpolate_bezier as _ib
    S=[tuple(x)+((e,) if len(x)<5 else ()) for x in sec]; R=[]
    for k in range(len(S)-1):
        a,b=S[k],S[k+1]; pa=S[max(k-1,0)]; nb=S[min(k+2,len(S)-1)]
        for t in range(6):
            u=t/6; f=lambda i:.5*((2*a[i])+(-pa[i]+b[i])*u+(2*pa[i]-5*a[i]+4*b[i]-nb[i])*u*u+(-pa[i]+3*a[i]-3*b[i]+nb[i])*u**3)
            R.append([f(i) for i in range(5)])
    R.append(list(S[-1])); bm=bmesh.new(); L=[]
    for y,z,w,h,ex in R:
        q=[]
        for a in range(n):
            t=a/n*2*math.pi; c,d=math.cos(t),math.sin(t); q.append(bm.verts.new((w*math.copysign(abs(c)**(2/ex),c),y,z+h*math.copysign(abs(d)**(2/ex),d))))
        L.append(q)
    for A,B in zip(L,L[1:]):
        for a in range(n): bm.faces.new((A[a],A[(a+1)%n],B[(a+1)%n],B[a]))
    bm.faces.new(L[0][::-1]) if S[0][0]<S[-1][0] else bm.faces.new(L[0]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('loft'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('loft',me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); return fin(o,m,0)
def shotgun(view):
    # помповик: ствол с вентилируемой планкой, магазин, скруглённая коробка, ореховые цевьё и ложа, патроны на левой щеке
    cyl((0,.10,.035),(0,.62,.035),.0125,'gun_steel'); cyl((0,.61,.035),(0,.637,.035),.0150,'gun_black'); cyl((0,.62,.035),(0,.639,.035),.0098,'black'); cyl((0,.10,.004),(0,.55,.004),.0135,'gun_steel'); cyl((0,.545,.004),(0,.572,.004),.0158,'gun_black'); tor((0,.553,.004),.0158,.0016,'gun_steel')
    box((0,.52,.020),(.034,.018,.046),'gun_black',bev=.006)
    loft([(-.118,.010,.0165,.034,3),(-.105,.014,.0195,.038,5),(-.06,.016,.0205,.040,6),(.08,.016,.0205,.040,6),(.112,.017,.0200,.038,5),(.125,.018,.0165,.032,3)],'gun_steel',n=40)
    box((0,.0,-.026),(.030,.17,.010),'gun_black',bev=.003); box((.0203,.028,.026),(.002,.078,.024),'black',bev=.001); cyl((.018,.03,.026),(.030,.03,.026),.005,'gun_steel')
    for y,z in((-.092,.034),(-.092,-.006),(.098,-.008)): cyl((-.0225,y,z),(.0225,y,z),.0042,'gun_black',n=16)
    box((0,.36,.0545),(.0085,.47,.0035),'gun_black',bev=.001)
    for i in range(12): box((0,.14+i*.040,.0500),(.0050,.010,.008),'gun_black',bev=.0008)
    box((0,.02,.0565),(.0085,.19,.003),'gun_black',bev=.001); cyl((0,.590,.054),(0,.590,.063),.0022,'gun_steel',n=12); sph((0,.590,.0655),.0042,'em_warm')
    tor((0,-.045,-.034),.025,.0034,'gun_steel',(0,math.pi/2,0)); box((0,-.045,-.026),(.006,.006,.026),'gun_steel',rot=(.3,0,0),bev=.001)
    # ложа: шейка, гребень, затыльник
    loft([(-.112,.010,.0170,.0330,2.6),(-.135,.001,.0172,.0270,2.3),(-.165,-.012,.0170,.0235,2.2),(-.205,-.018,.0185,.0270,2.3),(-.265,-.021,.0215,.0420,2.6),(-.335,-.027,.0225,.0530,2.8),(-.398,-.034,.0222,.0600,3.0),(-.402,-.0345,.0220,.0600,3.0)],'walnut',n=36)
    loft([(-.402,-.0345,.0226,.0610,3.0),(-.410,-.0355,.0230,.0618,3.0),(-.424,-.037,.0215,.0600,3.0)],'rubber',n=36)
    # патронташ слева
    box((-.0230,-.006,.013),(.005,.150,.030),'gun_poly',bev=.002)
    for i in range(5):
        y=-.062+i*.028; cyl((-.0345,y,-.012),(-.0345,y,.044),.0098,'redsheet',n=18); cyl((-.0345,y,-.020),(-.0345,y,-.008),.0104,'copper',n=18); tor((-.0345,y,.014),.0102,.0022,'gun_poly',(0,0,0),n=18)
    if view: hand('shotgun',V(0,-.146,-.008),V(0,.62,.80),True,elbow=V(.12,-.57,-.24),trig=V(.003,-.041,-.036),mf=.010,ms=.031,roll=-6,tilt=0,tt=V(-.016,-.118,.020),fix={'middle':(40,64,42,-4,0)})
    keep=[o for o in bpy.data.objects if o.type=='MESH']
    p=[loft([(.232,.004,.0190,.0190,2.2),(.240,.003,.0245,.0240,2.4),(.300,.001,.0262,.0265,2.6),(.372,.002,.0255,.0255,2.6),(.402,.003,.0225,.0225,2.3),(.412,.004,.0180,.0180,2.1)],'walnut',n=32)]+[loft([(.262+i*.0165,.001,.0272,.0275,2.6),(.267+i*.0165,.001,.0276,.0279,2.6),(.271+i*.0165,.001,.0272,.0275,2.6)],'walnut',n=32) for i in range(7)]
    if view:
        hand('shotgun',V(0,.315,.001),V(0,1,0),False,fwd=V(1,0,.25),rad=.027,zc=-.090,tilt=26,elbow=V(-.20,-.14,-.24),node='pump',tt=V(-.030,.350,.014))
    q=join(p,'pump'); empty('muzzle',(0,.66,.035))
def zev(view):
    """«Зев»: живая железа плевальщика с двумя костяными рукоятями"""
    with bpy.data.libraries.load(f'{ROOT}/work/blend/en_zev.blend') as (a,b): b.objects=['zev']
    o=b.objects[0]; bpy.context.scene.collection.objects.link(o); K=.80; oy,oz=.215,-.215; o.matrix_world=Matrix.Translation(V(0,oy,oz))@Matrix.Scale(K,4); q=lambda y,z:(0,y*K+oy,z*K+oz)
    if view: hand('zev',V(*q(-.285,.105)),V(0,.42,1),True,elbow=V(.13,-.54,-.32),mf=.006,ms=.033,roll=-8,tilt=8,tt=V(*q(-.235,.175))+V(-.022,0,0)); hand('zev',V(*q(.150,.115)),V(0,.30,1),False,elbow=V(-.22,-.16,-.34),mf=.010,ms=.033,roll=-8,tilt=10,tt=V(*q(.180,.165))+V(.018,0,0))
    empty('muzzle',q(.34,.275))
def arcgun(view):
    bl=f'{ROOT}/work/blend/en_arcgun.blend'
    if os.path.exists(bl):
        with bpy.data.libraries.load(bl) as (a,b): b.objects=['arcgun']
        o=b.objects[0]; bpy.context.scene.collection.objects.link(o); K=.70; oy,oz=.215,-.175; o.matrix_world=Matrix.Translation(V(0,oy,oz))@Matrix.Scale(K,4); q=lambda y,z:(0,y*K+oy,z*K+oz)
        sph(q(.452,.276),.011,'em_blue',(1,1.5,1))
        for a in range(3): t=a*2.094+.5; sph((math.cos(t)*.024,.43*K+oy,.276*K+oz+math.sin(t)*.024),.0045,'em_blue')
        if view: hand('arcgun',V(*q(-.366,.098)),V(0,.55,1),True,elbow=V(.13,-.54,-.32),mf=.004,ms=.031,roll=-8,tilt=8,tt=V(*q(-.300,.150))+V(-.020,0,0)); hand('arcgun',V(*q(.145,.085)),V(0,0,1),False,elbow=V(-.22,-.16,-.34),mf=.008,ms=.031,roll=-8,tilt=10,tt=V(*q(.175,.125))+V(.016,0,0))
        empty('muzzle',q(.47,.276)); return
    # «Ольха»: разрядник с катушками, стеклянной трубкой и батареей
    box((0,-.02,.0),(.066,.26,.080),'steel_yellow',bev=.012); box((0,-.02,.043),(.040,.24,.014),'gun_black',bev=.004); box((.035,-.03,.0),(.006,.17,.045),'gun_black',bev=.002); box((-.035,-.03,.0),(.006,.17,.045),'gun_black',bev=.002)
    cyl((0,.10,.004),(0,.40,.004),.017,'gun_steel'); cyl((0,.11,.004),(0,.385,.004),.0215,'em_blue',n=20)
    for i in range(6): tor((0,.135+i*.045,.004),.032,.0085,'copper'); 
    for i in range(6): box((0,.135+i*.045,-.036),(.020,.012,.016),'gun_black',bev=.002)
    box((0,.25,-.047),(.020,.31,.012),'gun_black',bev=.003); box((0,.25,.050),(.012,.30,.008),'gun_black',bev=.002)
    for a in(90,210,330): x,z=math.cos(math.radians(a))*.033,math.sin(math.radians(a))*.033; cyl((x,.38,z+.004),(x*.55,.485,z*.55+.004),.0055,'gun_steel',.002,12); sph((x*.55,.487,z*.55+.004),.006,'em_blue')
    tor((0,.385,.004),.034,.007,'gun_black'); cyl((0,-.155,.0),(0,-.235,.0),.034,'gun_black',bev=.005); cyl((0,-.165,.0),(0,-.225,.0),.0355,'em_blue',n=24,bev=0); 
    for i in range(4): tor((0,-.165-i*.02,0),.036,.003,'gun_steel')
    box((0,-.10,-.075),(.032,.046,.10),'gun_poly',rot=(-.35,0,0),bev=.010); tor((0,-.045,-.052),.023,.0035,'gun_black',(0,math.pi/2,0)); cable([(.03,-.2,.02),(.075,-.12,.05),(.078,.02,.05),(.052,.1,.04),(.03,.13,.03)],.0055,'cable'); cable([(-.03,-.2,.0),(-.07,-.1,-.03),(-.07,.05,-.05),(-.03,.12,-.04)],.0045,'cable')
    box((0,-.03,.056),(.030,.055,.016),'gun_black',bev=.003); box((0,-.059,.058),(.024,.002,.011),'scr_1',bev=0)
    if view: hand(V(0,-.100,-.078),V(0,-.33,1),True,elbow=V(.13,-.52,-.28),trig=True); cyl((0,.21,-.052),(0,.21,-.125),.014,'gun_poly',bev=.004); hand(V(0,.21,-.095),V(0,0,1),False,elbow=V(-.18,-.22,-.30),rad=.016)
    empty('muzzle',(0,.50,.004))
def rifle7(view):
    # «Граб»: самозарядка «Полюса» — светлая коробка, ореховое цевьё и щека, изогнутый магазин, оптика на планке
    loft([(-.135,.026,.0150,.024,4),(-.120,.026,.0185,.029,6),(.120,.026,.0185,.029,6),(.165,.028,.0190,.026,5),(.178,.028,.0165,.022,4)],'gun_white',n=40)
    loft([(-.128,-.012,.0140,.012,4),(-.110,-.014,.0165,.0165,5),(.092,-.014,.0165,.0165,5),(.108,-.010,.0140,.012,4)],'gun_black',n=32)
    box((.0190,.020,.034),(.002,.088,.020),'black',bev=.001); cyl((.0165,-.010,.034),(.0165,.052,.034),.0082,'gun_steel',n=20,bev=.001); cyl((.018,-.040,.036),(.040,-.040,.036),.0052,'gun_steel',n=16); sph((.041,-.040,.036),.0088,'gun_black')
    for y,z in((-.112,.012),(-.088,-.016),(.086,-.016),(.128,.010)): cyl((-.0202,y,z),(.0202,y,z),.0040,'gun_steel',n=16)
    box((-.0195,-.020,.012),(.003,.030,.008),'gun_steel',rot=(.25,0,0),bev=.001); sph((-.0212,-.030,.0095),.0045,'em_red',(.5,1,1))
    # ствол, газовая трубка, пламегаситель, мушка
    cyl((0,.17,.030),(0,.640,.030),.0098,'gun_steel'); cyl((0,.17,.030),(0,.450,.030),.0125,'gun_steel'); cyl((0,.17,.056),(0,.452,.056),.0088,'gun_black'); loft([(.438,.043,.0125,.0245,3),(.446,.043,.0150,.0270,4),(.470,.043,.0150,.0270,4),(.480,.043,.0115,.0220,3)],'gun_black',n=28)
    cyl((0,.630,.030),(0,.722,.030),.0155,'gun_black',n=28,bev=.002); cyl((0,.700,.030),(0,.7235,.030),.0086,'black',n=20)
    for i in range(4):
        for sx in(-1,1): box((sx*.0135,.650+i*.017,.030),(.007,.0085,.014),'black',bev=.001)
    box((0,.604,.052),(.0085,.020,.030),'gun_black',bev=.002); cyl((0,.604,.066),(0,.604,.080),.0018,'gun_steel',n=10); tor((0,.604,.078),.0095,.0016,'gun_black',n=24)
    # цевьё из ореха с прорезями
    loft([(.176,.026,.0205,.0250,2.8),(.186,.025,.0238,.0285,3.0),(.300,.024,.0232,.0275,3.0),(.415,.026,.0212,.0245,2.8),(.430,.027,.0185,.0215,2.6)],'walnut',n=40)
    for i in range(6):
        for sx in(-1,1): box((sx*.0232,.215+i*.031,.040),(.004,.017,.0065),'black',bev=.0015)
    tor((0,.180,.026),.0228,.0026,'gun_steel',n=28)
    # планка и оптика
    box((0,.030,.0585),(.0145,.215,.0065),'gun_black',bev=.001)
    for i in range(12): box((0,-.066+i*.0172,.0628),(.0170,.0085,.0045),'gun_black',bev=.0008)
    for y in(-.030,.098): box((0,y,.0735),(.0165,.020,.022),'gun_black',bev=.002); tor((0,y,.0965),.0178,.0042,'gun_black',n=28); cyl((.012,y,.074),(.0225,y,.074),.0052,'gun_steel',n=14)
    loft([(-.112,.0965,.0195,.0195,2),(-.106,.0965,.0215,.0215,2),(-.078,.0965,.0212,.0212,2),(-.062,.0965,.0150,.0150,2),(.018,.0965,.0145,.0145,2),(.030,.0965,.0150,.0150,2),(.116,.0965,.0150,.0150,2),(.140,.0965,.0248,.0248,2),(.196,.0965,.0265,.0265,2),(.202,.0965,.0255,.0255,2)],'gun_black',n=36)
    cyl((0,-.1128,.0965),(0,-.1105,.0965),.0168,'lens_dark',n=30,bev=0); cyl((0,.2005,.0965),(0,.2032,.0965),.0222,'lens_dark',n=30,bev=0); tor((0,.2030,.0965),.0232,.0022,'gun_steel',n=32)
    cyl((0,.034,.108),(0,.034,.1265),.0092,'gun_steel',n=24,bev=.001); cyl((.011,.034,.0965),(.0295,.034,.0965),.0092,'gun_steel',n=24,bev=.001); sph((-.0150,.050,.1010),.0026,'em_amber')
    # рукоять, скоба, спуск
    box((0,-.112,-.072),(.030,.046,.100),'gun_poly',rot=(-.30,0,0),bev=.011); box((0,-.106,-.034),(.026,.050,.020),'gun_black',bev=.005)
    cable([(0,-.082,-.030),(0,-.078,-.056),(0,-.050,-.062),(0,-.018,-.056),(0,-.010,-.028)],.0036,'gun_black'); box((0,-.046,-.040),(.0065,.0075,.026),'gun_steel',rot=(.28,0,0),bev=.002)
    # приклад: труба, щека, затыльник
    cyl((0,-.130,.022),(0,-.330,.016),.0125,'gun_steel'); loft([(-.176,.026,.0160,.0200,2.6),(-.196,.028,.0190,.0265,2.8),(-.300,.026,.0195,.0275,2.8),(-.322,.024,.0170,.0235,2.6)],'walnut',n=32)
    cable([(0,-.128,-.012),(0,-.190,-.030),(0,-.260,-.060),(0,-.330,-.082)],.0075,'gun_steel'); loft([(-.322,-.024,.0175,.0600,3),(-.332,-.025,.0190,.0660,3.2),(-.346,-.026,.0188,.0655,3.2)],'gun_black',n=36); loft([(-.346,-.026,.0196,.0670,3.2),(-.364,-.028,.0186,.0655,3.2)],'rubber',n=36)
    tor((-.0205,.150,.006),.0088,.0022,'gun_steel',(0,math.pi/2,0),n=20)
    if view: hand('rifle',V(0,-.108,-.066),V(0,.30,.95),True,elbow=V(.13,-.54,-.30),trig=V(.002,-.043,-.043),mf=-.012,ms=.030,roll=-8,tilt=4,tt=V(-.020,-.096,-.036))
    keep=[o for o in bpy.data.objects if o.type=='MESH']; mg=[]; old=set(bpy.data.objects)
    for i,(y,z,r) in enumerate(((.046,-.030,.02),(.0475,-.058,.07),(.052,-.086,.15),(.059,-.113,.25),(.069,-.139,.36))): box((0,y,z),(.0225,.050,.0335),'gun_black',rot=(r,0,0),bev=.004)
    for i,(y,z,r) in enumerate(((.0475,-.058,.07),(.052,-.086,.15),(.059,-.113,.25))): box((0,y,z),(.0250,.030,.006),'gun_steel',rot=(r,0,0),bev=.001)
    box((0,.0765,-.1565),(.0275,.056,.0085),'gun_steel',rot=(.42,0,0),bev=.002); mg=[o for o in bpy.data.objects if o not in old]
    if view: hand('rifle',V(0,.300,.018),V(0,1,0),False,fwd=V(1,0,.25),rad=.026,zc=-.090,tilt=26,elbow=V(-.20,-.14,-.24),tt=V(-.027,.335,.032))
    join(mg,'mag'); empty('muzzle',(0,.735,.030))
def wrench7():
    # разводной ключ: рукоять двутавром, губки, червяк
    loft([(-.17,0,.0075,.0150,3),(-.155,0,.0090,.0190,3.4),(-.10,0,.0085,.0165,3.6),(.10,0,.0085,.0160,3.6),(.20,0,.0095,.0190,3.6),(.245,.002,.0115,.0270,4),(.262,.004,.0115,.0300,4)],'steel_red',n=28)
    for sx in(-1,1): box((sx*.0078,.03,0),(.004,.25,.0145),'gun_steel',bev=.0015)
    tor((0,-.158,0),.0105,.0034,'gun_steel',(0,math.pi/2,0),n=22)
    loft([(.255,.010,.0120,.0330,4),(.285,.020,.0125,.0250,4),(.330,.036,.0125,.0140,4),(.352,.040,.0110,.0100,3.6)],'gun_steel',n=28); box((0,.300,-.020),(.0215,.020,.062),'gun_steel',bev=.003); box((0,.318,-.034),(.0230,.052,.016),'gun_steel',rot=(.10,0,0),bev=.003)
    cyl((0,.272,-.012),(0,.292,-.012),.0115,'gun_black',n=22,bev=.001)
    for i in range(4): tor((0,.274+i*.0055,-.012),.0118,.0012,'gun_steel',n=20)
    for i in range(6): box((0,.300+i*.0085,.0235+i*.0022),(.020,.0035,.0045),'gun_black',bev=.0006); box((0,.300+i*.0075,-.0255),(.020,.003,.0035),'gun_black',bev=.0006)
def grenade(): return ph('stick_grenade','P')
def mine():
    cyl((0,0,0),(0,0,.030),.085,'steel_green',.080,32,.005); cyl((0,0,.030),(0,0,.040),.052,'gun_black',.048,28,.003); cyl((0,0,.040),(0,0,.0435),.020,'em_red',n=20,bev=.001); tor((0,0,.032),.066,.004,'gun_steel',(0,0,0))
    for i in range(8): a=i*math.pi/4; box((math.cos(a)*.083,math.sin(a)*.083,.013),(.010,.016,.022),'gun_steel',rot=(0,0,a),bev=.002)
    for i in range(3): a=i*2.094+.5; cyl((math.cos(a)*.058,math.sin(a)*.058,.030),(math.cos(a)*.058,math.sin(a)*.058,.052),.004,'gun_steel',n=10)
def shield():
    """щит тяжёлого: начало координат — рукоять, лицом +Y, гнутая плита со смотровой щелью"""
    import bmesh
    W,Z0,Z1,R=.48,-.92,.66,1.5; f=lambda x:.12-(R-math.sqrt(R*R-x*x)); NX=16
    def plate(x0,x1,z0,z1,th,m,off=0,cut=0,bev=.006):
        bm=bmesh.new(); n=max(2,int(NX*(x1-x0)/(2*W))); V_=[]
        for i in range(n+1):
            x=x0+(x1-x0)*i/n; c=cut*max(0,abs(x)-(W-.12))/.12; V_.append([bm.verts.new((x,f(x)+off+a,z)) for (a,z) in ((0,z0+c),(th,z0+c),(th,z1-c),(0,z1-c))])
        for a,b in zip(V_,V_[1:]):
            for j in range(4): bm.faces.new((a[j],b[j],b[(j+1)%4],a[(j+1)%4]))
        bm.faces.new(V_[0]); bm.faces.new(V_[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(o); me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)); uv=me.uv_layers.new()
        for q in me.polygons:
            for li in q.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(v.x*2.2,v.z*2.2) if abs(q.normal.z)<.7 else (v.x*2.2,v.y*2.2)
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.angle_limit=.7; return o
    plate(-W,W,Z0,.36,.022,'gun_black',cut=.10); plate(-W,-.24,.36,.52,.022,'gun_black'); plate(.24,W,.36,.52,.022,'gun_black'); plate(-W,W,.52,Z1,.022,'gun_black',cut=0); plate(-.25,.25,.35,.53,.012,'glass',.004)
    for z in (.345,.525): plate(-.28,.28,z-.012,z+.012,.034,'gun_steel',-.002)
    for x in (-.262,.262): plate(x-.014,x+.014,.34,.53,.034,'gun_steel',-.002)
    for z in (Z0+.13,-.32,.22): plate(-W+.02,W-.02,z-.035,z+.035,.032,'gun_poly',0)
    plate(-.40,.40,-.20,-.06,.026,'steel_yellow',0); [plate(-.40+i*.16,-.32+i*.16,-.20,-.06,.0275,'gun_black',0) for i in range(5)]
    for x in (-W+.05,W-.05):
        for z in (-.70,-.45,.05,.6): cyl((x,f(x)+.018,z),(x,f(x)+.034,z),.012,'gun_steel',n=10,bev=.002)
    cyl((-.10,0,0),(.10,0,0),.017,'rubber',n=12); [cyl((x,0,0),(x,.115,0),.012,'gun_steel',n=10) for x in(-.11,.11)]; box((0,.10,-.35),(.30,.03,.16),'gun_poly',bev=.01); box((-.16,.04,-.02),(.05,.12,.22),'gun_poly',bev=.01)
def fit(ks,size=None,ground=True):
    mn,mx=center(ks)
    if size: s=size/max(mx-mn); 
    else: s=1
    c=(mn+mx)/2; T=Matrix.Scale(s,4)@Matrix.Translation(-V(c.x,c.y,mn.z if ground else c.z))
    for o in ks:o.matrix_world=T@o.matrix_world
todo=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='view'] if '--' in sys.argv else ['crowbar','pistol','shotgun','arcgun','grenade','mine','misc']
for t in todo:
    if t=='crowbar':
        reset(); ks,L=crowbar(True); s=.62/L
        for o in ks:o.matrix_world=Matrix.Rotation(math.radians(-22),4,'X')@Matrix.Translation(V(0,0,.17))@Matrix.Scale(s,4)@o.matrix_world
        hand('crowbar',V(0,0,0),V(0,.38,1),True,elbow=V(.12,-.42,-.22),mf=.014,ms=.0255,roll=-6,tilt=8,tt=V(-.012,.032,.028)); out('vm_crowbar')
        reset(); ks,L=crowbar(False); 
        for o in ks:o.matrix_world=Matrix.Scale(.62/L,4)@Matrix.Rotation(math.radians(90),4,'Y')@o.matrix_world
        fit(ks); out('pk_crowbar',4000)
    if t=='pistol':
        reset(); ks=pistol_parts()
        for o in ks: # запасной магазин из набора вставить в рукоять; начало координат — задний срез и верх затвора
            if 'magazine' in o.name: o.matrix_world=Matrix.Translation(V(0,.0893,.0012))@o.matrix_world
            o.matrix_world=Matrix.Translation(V(0,.0481,-.0785))@o.matrix_world
        hand('pistol',V(0,.042,-.100),V(0,.2,1),True,elbow=V(.13,-.42,-.27),trig=V(.002,.104,-.056),mf=.000,ms=.029,roll=-12,tilt=4,tt=V(-.018,.092,-.044)); hand('pistol',V(0,.050,-.108),V(0,.2,1),False,elbow=V(-.20,-.36,-.30),mf=.012,ms=.044,roll=-18,tilt=18,tt=V(-.018,.118,-.050)); empty('muzzle',(0,.226,-.019))
        for n,k in(('slide','slide_a'),('mag','magazine'),('trigger','trigger_a')): join([o for o in ks if o and k in o.name],n); ks=[o for o in bpy.data.objects if 'service_pistol' in o.name]
        out('vm_pistol')
        reset(); ks=pistol_parts()
        for o in ks:
            if 'magazine' in o.name: o.matrix_world=Matrix.Translation(V(0,.0893,.0012))@o.matrix_world
            o.matrix_world=Matrix.Rotation(math.radians(90),4,'Y')@o.matrix_world
        fit(ks,.24); out('pk_pistol',3500)
    if t=='shotgun': reset(); shotgun(True); out('vm_shotgun'); reset(); shotgun(False); ob=[o for o in bpy.data.objects if o.type=='MESH']; [setattr(o,'name','x') for o in ob]; ob=[join(ob,'body')]; ob[0].matrix_world=Matrix.Rotation(math.radians(90),4,'Y')@ob[0].matrix_world; fit(ob); out('pk_shotgun',5000)
    if t=='zev': reset(); zev(True); out('vm_zev'); reset(); zev(False); ob=[join([o for o in bpy.data.objects if o.type=='MESH'],'body')]; ob[0].matrix_world=Matrix.Rotation(math.radians(80),4,'Y')@ob[0].matrix_world; fit(ob); out('pk_zev',7000)
    if t=='arcgun': reset(); arcgun(True); out('vm_arcgun'); reset(); arcgun(False); ob=[join([o for o in bpy.data.objects if o.type=='MESH'],'body')]; ob[0].matrix_world=Matrix.Rotation(math.radians(80),4,'Y')@ob[0].matrix_world; fit(ob); out('pk_arcgun',7000)
    if t=='rifle': reset(); rifle7(True); out('vm_rifle'); reset(); rifle7(False); ob=[join([o for o in bpy.data.objects if o.type=='MESH'],'body')]; ob[0].matrix_world=Matrix.Rotation(math.radians(86),4,'Y')@ob[0].matrix_world; fit(ob); out('pk_rifle',5200)
    if t=='wrench':
        reset(); wrench7(); ob=join([o for o in bpy.data.objects if o.type=='MESH'],'body'); ob.matrix_world=Matrix.Translation(V(0,.030,.074))@Matrix.Rotation(math.radians(68),4,'X')@ob.matrix_world
        hand('wrench',V(0,0,0),V(0,.38,1),True,elbow=V(.12,-.42,-.22),mf=.014,ms=.0255,roll=-6,tilt=8,tt=V(-.012,.032,.028)); out('vm_wrench'); reset(); wrench7(); ob=[join([o for o in bpy.data.objects if o.type=='MESH'],'body')]; ob[0].matrix_world=Matrix.Rotation(math.radians(90),4,'Y')@ob[0].matrix_world; fit(ob); out('pk_wrench',3000)
    if t=='grenade':
        reset(); ks=grenade(); mn,mx=center(ks); L=mx-mn; print('gren',L); ax=max(range(3),key=lambda i:L[i]); R={0:Matrix.Rotation(math.radians(-90),4,'Y'),1:Matrix.Rotation(math.radians(90),4,'X'),2:Matrix()}[ax]
        for o in ks:o.matrix_world=Matrix.Translation(V(0,0,.05))@Matrix.Scale(.27/max(L),4)@R@Matrix.Translation(-(mn+mx)/2)@o.matrix_world
        hand('grenade',V(0,0,-.02),V(0,.25,1),True,elbow=V(.13,-.42,-.26),mf=.013,ms=.027,roll=-6,tilt=8,tt=V(-.014,.022,.016)); out('vm_grenade')
        reset(); ks=grenade(); fit(ks,.27); out('pk_grenade',2500)
    if t=='mine': reset(); mine(); o=join([o for o in bpy.data.objects if o.type=='MESH'],'body'); o.matrix_world=Matrix.Rotation(math.radians(35),4,'X')@o.matrix_world; o.location=V(0,.06,.03); c_=V(0,.06,.03); p1=V(1,0,0); p2=V(0,.8192,.5736); hand('mine',c_+p1*.040-p2*.050,p1*.80+p2*.60,True,fwd=p2*.80-p1*.60,elbow=V(.15,-.42,-.24),mf=0,ms=.017,roll=0,tilt=0,tt=c_+p1*.074+p2*.012+V(0,-.5736,.8192)*.034,open_=(-14,0,0)); out('vm_mine'); reset(); mine(); out('pk_mine')
    if t=='misc':
        reset(); fit(ph('medical_box','P'),.36); out('pk_medkit',3000)
        reset(); fit(ph('barrel_03','P'),.95); out('barrel_ex',5000)
        reset(); fit(ph('ammo_box','P'),.26); out('pk_ammo_pistol',2500)
        reset(); [cyl((-.06+i%4*.036,-.02+i//4*.04,.0),(-.06+i%4*.036,-.02+i//4*.04,.062),.0125,'redsheet',n=14) for i in range(8)]; [cyl((-.06+i%4*.036,-.02+i//4*.04,.0),(-.06+i%4*.036,-.02+i//4*.04,.014),.0132,'copper',n=14) for i in range(8)]; box((-.006,.0,.02),(.17,.10,.04),'steel_green',bev=.004); out('pk_ammo_shotgun')
        reset(); [(box((x,0,.075),(.062,.024,.15),'gun_black',bev=.004),box((x,.004,.152),(.050,.014,.012),'copper',bev=.003),box((x,-.013,.05),(.040,.003,.07),'gun_steel',bev=.001),box((x,0,.004),(.068,.030,.010),'gun_steel',bev=.002)) for x in(-.045,.030)]; [cyl((.09+i%2*.022,-.012+i//2*.024,0),(.09+i%2*.022,-.012+i//2*.024,.052),.0075,'copper',n=12,bev=.001) for i in range(4)]; [cyl((.09+i%2*.022,-.012+i//2*.024,.052),(.09+i%2*.022,-.012+i//2*.024,.070),.0045,'gun_steel',n=10,bev=.002) for i in range(4)]; box((-.008,-.0,.09),(.142,.030,.018),'steel_green',bev=.003); out('pk_ammo_rifle')
        reset(); [(cyl((x,0,.0),(x,0,.14),.034,'gun_black',n=20,bev=.004),cyl((x,0,.02),(x,0,.12),.0355,'em_blue',n=20,bev=0),tor((x,0,.02),.036,.005,'gun_steel',(0,0,0)),tor((x,0,.07),.036,.004,'gun_steel',(0,0,0)),tor((x,0,.12),.036,.005,'gun_steel',(0,0,0))) for x in(-.045,.045)]; box((0,0,.15),(.15,.05,.016),'steel_yellow',bev=.004); out('pk_cells')
        reset(); box((0,0,.075),(.24,.13,.15),'steel_blue',bev=.012); box((0,-.066,.08),(.16,.004,.08),'em_warm',bev=.001); box((0,-.068,.08),(.17,.004,.012),'gun_black'); box((0,0,.158),(.10,.05,.016),'gun_black',bev=.004); [cyl((x,0,.15),(x,0,.17),.012,'copper',n=14) for x in(-.08,.08)]; out('pk_battery')
    if t=='shield': reset(); shield(); ob=[join([o for o in bpy.data.objects if o.type=='MESH'],'body')]; out('shield')
    if t=='crate': reset(); fit(ph('wooden_crate_02','P'),.8); out('crate',2600)
json.dump({'propmats':used},open(f'{OUT}gear_{"_".join(todo)[:40]}.json','w'))
