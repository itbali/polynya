"""Рука целиком: плечо–локоть–предплечье–кисть–пальцы. Сборка: blender -b --factory-startup -P arm.py  → work/hands/arm.blend + game/models/arm.glb
покой: ось предплечья +Z от запястья, тыл −Y, большой палец +X (рука развёрнута ладонью вперёд, локтевой отросток −Y)"""
import sys; sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts')
import bpy,bmesh,math
from mathutils import Vector as V,Matrix,noise as N
from mathutils.bvhtree import BVHTree
import gearlib as G
from gearlib import mat,MATS,ROOT
CX,CY=.003,.001; ELB,SHO=.270,.560; F=['thumb','index','middle','ring','pinky']
CH=[('upper',.335),('elbow',.270),('fore',.215),('mid',.150),('twist',.080)]
def zw(z):
    if z>=CH[0][1]: return {'upper':1}
    for (a,za),(b,zb) in zip(CH,CH[1:]):
        if z>=zb: t=(z-zb)/(za-zb); t=t*t*(3-2*t); return {a:t,b:1-t}
    return {'twist':1}
def skin_w(o,fn):
    for v in o.data.vertices:
        for b,w in fn(v.co).items():
            if w>.001: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index],w,'REPLACE')
def rigid(o,b): skin_w(o,lambda c:{b:1}); return o
def lerp(pts,z):
    if z<=pts[0][0]: return pts[0][1]
    for (a,ra),(b,rb) in zip(pts,pts[1:]):
        if z<=b: t=(z-a)/(b-a); t=t*t*(3-2*t); return ra+(rb-ra)*t
    return pts[-1][1]
D=lambda an: V((math.sin(an),-math.cos(an),0)) # 0 — тыл/локоть, 90° — сторона большого пальца
RS=[(.012,.0385),(.040,.0400),(.075,.0445),(.130,.0505),(.200,.0560),(.270,.0560),(.340,.0590),(.450,.0650),(.600,.0690),(.880,.0720)]
RT=[(.012,.0318),(.040,.0325),(.075,.0350),(.130,.0410),(.200,.0465),(.270,.0465),(.340,.0490),(.450,.0540),(.600,.0580)]
def tube(name,prof,z0,z1,m,nu,nv,amp,tile,cuffz,seed):
    vs=[];fs=[]; pt=lambda z,an,r: V((CX,CY,z))+D(an)*r
    for j in range(nv+1):
        z=z0+(z1-z0)*j/nv
        for i in range(nu):
            an=2*math.pi*i/nu; c,s=math.cos(an),math.sin(an); k=z*34+1.6*N.noise(V((c*1.3,s*1.3,z*9+seed))); f=(1-abs(math.sin(k)))**1.6
            am=amp*(1.25*math.exp(-((z-cuffz-.045)/.05)**2)+.35+.95*math.exp(-((z-ELB)/.055)**2)*(1-.55*c)+.35*math.exp(-((z-.40)/.06)**2))
            r=lerp(prof,z)+am*(f-.35)*(.65+.5*N.noise(V((c*2,s*2,z*16+seed))))+.0016*N.noise(V((c*5,s*5,z*60+seed)))
            if z<cuffz+.016: r=min(r,lerp(prof,cuffz)+max(0,z-cuffz)*.2)
            vs.append(pt(z,an,r))
    for j in range(nv):
        for i in range(nu): fs.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); ul=me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        jj=p.index//nu; ii=p.index%nu
        for li,(di,dj) in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): ul[li].uv=((ii+di)/nu*round(.32/tile),(jj+dj)/nv*(z1-z0)/tile)
        p.use_smooth=True
    if sum((p.center-V((CX,CY,p.center.z))).dot(p.normal) for p in me.polygons)<0: me.flip_normals()
    me.materials.append(mat(m)); skin_w(o,lambda c:zw(c.z)); return o
def plate(z0,z1,ca,wd,th,m,off=.004,bev=.0016,prof=RS,bone='mid',ridge=.0035,taper=(.35,.25)):
    n=12; ks=10; V_=[]; Fc=[]
    for lay in(0,1):
        for j in range(ks+1):
            z=z0+(z1-z0)*j/ks; sh=1-taper[0]*max(0,(j/ks-.72)/.28)**2-taper[1]*max(0,(.2-j/ks)/.2)**2
            for i in range(n+1): an=ca+(i/n-.5)*wd*sh; V_.append(V((CX,CY,z))+D(an)*(lerp(prof,z)+off+ridge*math.exp(-((i/n-.5)/.16)**2)+(th if lay else 0)))
    w1=n+1; T=(ks+1)*w1
    for j in range(ks):
        for i in range(n): q=j*w1+i; Fc+=[(q,q+w1,q+w1+1,q+1),(T+q,T+q+1,T+q+w1+1,T+q+w1)]
    for j in range(ks): Fc+=[(j*w1,T+j*w1,T+(j+1)*w1,(j+1)*w1),(j*w1+n,(j+1)*w1+n,T+(j+1)*w1+n,T+j*w1+n)]
    for i in range(n): Fc+=[(i,i+1,T+i+1,T+i),(ks*w1+i,T+ks*w1+i,T+ks*w1+i+1,ks*w1+i+1)]
    me=bpy.data.meshes.new('pl'); me.from_pydata(V_,[],Fc); o=bpy.data.objects.new('pl',me); bpy.context.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return rigid(G.fin(o,m,bev),bone)
def ring(z,r,m,h,n=36,bev=.001,bone='twist',r2=None): return rigid(G.cyl((CX,CY,z),(CX,CY,z+h),r,m,r2,n,bev),bone)
def bx(z,an,r,s,m,bone,bev=.0012):
    q=V((CX,CY,z))+D(an)*r; return rigid(G.box(tuple(q),s,m,(0,0,an),bev),bone)
def patch(bvh,grid,h,m,bone,name='pa',edge=.32,sink=.0012,nx=10,ny=10):
    """выпуклая накладка, легшая на перчатку: grid(u,v)->(точка снаружи, направление внутрь)"""
    vs=[];fs=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx*2-1,j/ny*2-1; p,d=grid(u,v); hit=bvh.ray_cast(p,d,.08); q=hit[0] if hit[0] else p+d*.02; e=max(abs(u),abs(v)); co=(abs(u)**5+abs(v)**5)**.2
            t=max(0,min(1,(1-co)/edge)); t=1-(1-t)**2.4; vs.append(q-d*(-sink+(h+sink)*t))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; fs.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    g0=grid(0,0)[1]
    if sum(p.normal.dot(g0)*p.area for p in me.polygons)>0: me.flip_normals()
    me.materials.append(mat(m)); G.uvbox(o,MATS[m].get('tile',.4))
    for p in me.polygons:p.use_smooth=True
    return rigid(o,bone)
def join(obs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join() if len(obs)>1 else None; o=bpy.context.object; o.name=name; o.data.name=name; return o
def build():
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/work/hands/hands_rig.blend'); skin=bpy.data.objects['skin']; a=bpy.data.objects['rig']; a.name='arm'; A=a.data
    for b in a.pose.bones: b.rotation_mode='QUATERNION'; b.rotation_quaternion=(1,0,0,0)
    bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT'); E=A.edit_bones; E.remove(E['fore'])
    for n,h,t in(('upper',SHO,ELB),('elbow',ELB,ELB-.03),('fore',ELB,.150),('mid',.150,.080),('twist',.080,0)): b=E.new(n); b.head=(CX,CY,h); b.tail=(CX,CY,t); b.align_roll(V((0,-1,0)))
    bpy.ops.object.mode_set(mode='OBJECT'); skin.vertex_groups['fore'].name='twist'; skin.data.materials.clear(); skin.data.materials.append(mat('en_hand'))
    JP={f:[A.bones[f+str(i)].head_local.copy() for i in(1,2,3)]+[A.bones[f+'3'].tail_local.copy()] for f in F}; DZ={f+str(i):A.bones[f+str(i)].matrix_local.to_3x3().col[2].copy() for f in F for i in(1,2,3)}
    def cut(o,z): bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>z],context='VERTS'); bm.to_mesh(o.data); bm.free()
    # перчатка: сгладить ногти и сухожилия, надуть
    gl=skin.copy(); gl.data=skin.data.copy(); bpy.context.collection.objects.link(gl); gl.name='glove'; gl.data.materials.clear(); gl.data.materials.append(mat('en_glove')); me=gl.data
    nb={v.index:[] for v in me.vertices}
    for e in me.edges: nb[e.vertices[0]].append(e.vertices[1]); nb[e.vertices[1]].append(e.vertices[0])
    P=[v.co.copy() for v in me.vertices]; n0=[v.normal.copy() for v in me.vertices]
    for k in range(4): P=[p*.45+sum((P[j] for j in nb[i]),V())/len(nb[i])*.55 for i,p in enumerate(P)]
    for i,v in enumerate(me.vertices):
        lost=(v.co-P[i]).dot(n0[i]); v.co=P[i]+n0[i]*(max(0,lost)*.9+.0015+(.0006 if v.co.z>-.11 else 0))
    me.update(); bv=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[p.vertices[:] for p in me.polygons]); pl=[]
    for f in F: # накладки на фалангах
        for i,(t0,t1,wa,h) in enumerate(((.30,.80,50,.0021),(.24,.74,50,.0018))):
            i=i+(1 if f=='thumb' else 0)
            if i>2: continue
            p,q=JP[f][i],JP[f][i+1]; ax=(q-p); d=ax.normalized(); dz=(DZ[f+str(i+1)]-d*DZ[f+str(i+1)].dot(d)).normalized(); sx=d.cross(dz); W=math.radians(wa); L0=p+ax*(t0 if f!='thumb' or i<2 else .1); L1=p+ax*(t1 if f!='thumb' or i<2 else .5)
            def grid(u,v,L0=L0,L1=L1,dz=dz,sx=sx,W=W): c=L0+(L1-L0)*(v*.5+.5); n=dz*math.cos(u*W)+sx*math.sin(u*W); return c+n*.03,-n
            pl.append(patch(bv,grid,h,'gun_poly',f+str(i+1),nx=8,ny=8))
    # костяшки: общая оранжевая накладка с четырьмя буграми
    K=[JP[f][0] for f in F[1:]]
    def kg(u,v):
        t=(u*.5+.5)*3; k=min(2,int(t)); fr=t-k; c=K[k].lerp(K[k+1],fr); c=c+(K[0]-K[3]).normalized()*(-u*.007); return V((c.x,-.045,c.z+.010+v*.0125)),V((0,1,0))
    o=patch(bv,kg,.0034,'armor_or','hand',nx=26,ny=8,edge=.36)
    for v in o.data.vertices:
        s=min(math.hypot((v.co.x-k.x)/.0070,(v.co.z-k.z-.007)/.0105) for k in K); v.co.y-=.0024*math.exp(-s*s)
    pl.append(o)
    # тыл: стальная плата, резиновый кант, диод
    bg=lambda sx_,sz,cz,cx=-.001: (lambda u,v: (V((cx+u*sx_*(1+.16*-v),-.05,cz+v*sz)),V((0,1,0))))
    pl.append(patch(bv,bg(.0235,.0245,-.048),.0022,'gun_poly','hand',nx=12,ny=12,edge=.16)); pl.append(patch(bv,bg(.0190,.0200,-.048),.0046,'gun_steel','hand',nx=12,ny=12,edge=.14)); pl.append(patch(bv,bg(.0105,.0020,-.0375),.0056,'em_blue','hand',nx=6,ny=3,edge=.4)); pl.append(patch(bv,bg(.0120,.0060,-.0550),.0054,'gun_black','hand',nx=6,ny=5,edge=.3))
    cut(skin,.052); cut(gl,.030); glove=join([gl]+pl,'glove')
    # рукав костюма
    s=[tube('sleeve',RS,.024,.880,'suit',40,132,.0085,.25,.030,0)]
    s+=[ring(.002,.0385,'gun_poly',.028,32,.003,r2=.0395),ring(.022,.0415,'steel_yellow',.006,32),ring(.004,.0408,'gun_steel',.004,32,.0008)]
    for k in range(4): s.append(bx(.015,k*math.pi/2+.4,.0405,(.013,.007,.007),'gun_steel','twist'))
    ca=math.radians(38); s+=[plate(.078,.212,ca,1.75,.0045,'gun_steel'),plate(.098,.190,ca,.62,.004,'gun_black',.0095)]
    for z in(.098,.182): s.append(ring(z,lerp(RS,z)+.0046,'gun_poly',.013,36,.001,'mid',lerp(RS,z+.013)+.0046)); s.append(bx(z+.0065,ca+1.25,lerp(RS,z)+.007,(.017,.010,.015),'gun_steel','mid',.0015))
    for z,da in((.087,-.55),(.087,.55),(.203,-.42),(.203,.42)):
        q=V((CX,CY,z))+D(ca+da)*(lerp(RS,z)+.0085); s.append(rigid(G.cyl(tuple(q),tuple(q+D(ca+da)*.0028),.0036,'gun_black',.0030,10,.0004),'mid'))
    q=V((CX,CY,.144))+D(ca)*(lerp(RS,.144)+.0165); s.append(rigid(G.cyl(tuple(q-D(ca)*.002),tuple(q+D(ca)*.0015),.0042,'em_blue',.0042,12,0),'mid'))
    # налокотник и наплечная пластина
    s+=[plate(.222,.322,0,1.9,.005,'gun_poly',.005,.002,bone='elbow',ridge=.006,taper=(.75,.75)),plate(.243,.300,0,1.05,.005,'gun_steel',.012,.002,bone='elbow',ridge=.005,taper=(.6,.6))]
    s+=[plate(.355,.500,math.radians(80),1.5,.0045,'gun_steel',bone='upper'),plate(.385,.470,math.radians(80),.6,.004,'armor_or',.0095,bone='upper')]
    for z in(.335,.508): s.append(ring(z,lerp(RS,z)+.0040,'gun_poly',.014,36,.001,'upper',lerp(RS,z+.014)+.0040))
    sl=join(s,'sleeve')
    # рубашка под костюмом
    h=[tube('shirt',RT,.030,.600,'shirt',36,80,.0066,.16,.044,5)]
    c=tube('cuff',[(0,.0338),(.1,.0338)],.022,.050,'shirt',36,6,0,.16,.0,9)
    for v in c.data.vertices: v.co.x=CX+(v.co.x-CX)*(1+.0*v.co.z)
    h+=[c,rigid(G.cyl((CX+.0325,CY-.009,.036),(CX+.0352,CY-.0098,.036),.0048,'plaster_white' if 'plaster_white' in MATS else 'gun_steel',.0044,14,.0005),'twist')]
    sh=join(h,'shirt')
    for o in(glove,sl,sh):
        for m in list(o.modifiers): o.modifiers.remove(m)
        m=o.modifiers.new('arm','ARMATURE'); m.object=a; o.parent=a
    print('ТРЕУГОЛЬНИКИ',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in(skin,glove,sl,sh)}); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/hands/arm.blend')
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ROOT+'/game/models/arm.glb',export_format='GLB',export_yup=True,export_materials='EXPORT',export_image_format='NONE',export_tangents=True,export_animations=False,export_skins=True,export_influence_nb=4)
if __name__=='__main__': build()
