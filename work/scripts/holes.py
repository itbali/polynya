"""blender -b --python holes.py -- Z9 [шаг]  — дыры и парящие куски: из точек, где может стоять игрок, пускаем лучи и ищем, где видна изнанка грани (стена «прозрачная»);
связные куски сетки, которые не касаются остального мира, — парят в воздухе"""
import bpy,sys,math,json,numpy as np,collections
from mathutils import Vector; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; zn=a[0]; st=float(a[1]) if len(a)>1 else 3.0; R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/game/level/{zn}.glb')
V=[];F=[];Mt=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.endswith(('_dc','_gl')): continue
    me=o.data; me.calc_loop_triangles(); b=len(V); V.extend([o.matrix_world@v.co for v in me.vertices]); nm=[m.name for m in me.materials]
    for t in me.loop_triangles: F.append(tuple(b+i for i in t.vertices)); Mt.append(nm[t.material_index] if nm else '')
two={k for k,d in json.load(open(R+'/game/data/materials.json')).items() if d.get('glass')}
bv=BVHTree.FromPolygons(V,F); J=json.load(open(f'{R}/game/level/{zn}.json')); q0,q1=np.array(J['pano']['mn']),np.array(J['pano']['mx']); q0,q1=np.array([q0[0],-q0[2],q0[1]]),np.array([q1[0],-q1[2],q1[1]]); mn,mx=np.minimum(q0,q1),np.maximum(q0,q1); # в JSON оси Godot: x, вверх, −y print(zn,len(F),'треугольников',mn,mx)
# точки игрока: пол под сеткой, над головой 1.8 м свободно
P=[]
x=min(mn[0],mx[0])
while x<=max(mn[0],mx[0]):
    y=min(mn[1],mx[1])
    while y<=max(mn[1],mx[1]):
        z=max(mn[2],mx[2])-.05; k=0
        while k<8:
            h=bv.ray_cast(Vector((x,y,z)),Vector((0,0,-1)))
            if h[0] is None: break
            if h[1].z>.6 and not (bv.ray_cast(h[0]+Vector((0,0,.05)),Vector((0,0,1)),1.75)[0]): P.append(h[0]+Vector((0,0,1.6)))
            z=h[0].z-.02; k+=1
        y+=st
    x+=st
S0=[Vector((e['p'][0],-e['p'][2],e['p'][1]+1.6)) for e in J['ents'] if e['t'] in ('start','start9','pickup','trigger','tape','button')]
def near(p,q): return abs(p.x-q.x)<=st*1.01 and abs(p.y-q.y)<=st*1.01 and abs(p.z-q.z)<=max(1.15,st*.62)
grid=collections.defaultdict(list)
for i,p in enumerate(P): grid[(round(p.x/st),round(p.y/st))].append(i)
seen=set(); Q=[]
for q in S0:
    c=[i for i in range(len(P)) if (P[i]-q).length<max(2.2,st*1.2) and not bv.ray_cast(q,(P[i]-q).normalized(),(P[i]-q).length)[0]]
    for i in c:
        if i not in seen: seen.add(i); Q.append(i)
while Q:
    i=Q.pop(); p=P[i]
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for j in grid[(round(p.x/st)+dx,round(p.y/st)+dy)]:
                if j in seen or not near(p,P[j]): continue
                v=P[j]-p; h=bv.ray_cast(p,v.normalized(),v.length)
                if h[0] is None: seen.add(j); Q.append(j)
print('точек пола',len(P),'достижимых',len(seen)); P=[P[i] for i in sorted(seen)]
n=700; D=[]; 
for i in range(n): z=1-2*(i+.5)/n; r=math.sqrt(1-z*z); f=i*2.399963; D.append(Vector((math.cos(f)*r,math.sin(f)*r,z)))
bad=collections.Counter(); cell=collections.defaultdict(lambda:[0,set(),Vector(),0]); tot=0
def solid(p): # точка внутри скалы или ящика: почти всё вокруг — изнанка
    k=sum(1 for d in D[::9] for h in (bv.ray_cast(p,d),) if h[0] is not None and h[1].dot(d)>.02 and Mt[h[2]] not in two); return k>.22*len(D[::9])
P=[p for p in P if not solid(p)]
for p in P:
    for d in D:
        h=bv.ray_cast(p,d)
        if h[0] is None: continue
        tot+=1
        if h[1].dot(d)>.02 and Mt[h[2]] not in two: m=Mt[h[2]]; bad[m]+=1; c=cell[(m,)+tuple(int(math.floor(q/3)) for q in h[0])]; c[0]+=1; c[1].add(tuple(round(q,1) for q in p)); c[2]+=h[0]; c[3]+=1
print('точек',len(P),'лучей',tot,'изнанка',sum(bad.values()),dict(bad.most_common(12)))
for k,c in sorted(cell.items(),key=lambda q:-q[1][0])[:int(a[2]) if len(a)>2 else 30]: s=sorted(c[1])[0]; print('  %-14s ×%d  место (%.1f, %.1f, %.1f)  видно из %d точек, напр. %s'%(k[0],c[0],*(c[2]/c[3]),len(c[1]),s))
# связные куски
key={}; par=list(range(len(V)))
def fd(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
for i,v in enumerate(V):
    k=(round(v.x,2),round(v.y,2),round(v.z,2)); j=key.setdefault(k,i); par[fd(i)]=fd(j)
for f in F: par[fd(f[1])]=fd(f[0]); par[fd(f[2])]=fd(f[0])
C=collections.defaultdict(list)
for i,f in enumerate(F): C[fd(f[0])].append(i)
fl=[]
for r,L in C.items():
    S={v for i in L for v in F[i]}; pts=[V[v] for v in S]; lo=Vector([min(p[k] for p in pts) for k in range(3)]); hi=Vector([max(p[k] for p in pts) for k in range(3)])
    if (hi-lo).length<.35: continue
    own=set(L); tb=None; near=9.
    oth=bv
    for p in pts[::max(1,len(pts)//60)]:
        for q in bv.find_nearest_range(p,.35):
            if q[2] not in own: near=min(near,q[3])
        if near<.12: break
    if near>.12: fl.append(((hi-lo).length,near,lo,hi,Mt[L[0]],len(L)))
print('парящих кусков',len(fl))
for q in sorted(fl,key=lambda q:-q[0])[:40]: print('  %.1f м  зазор %s  %s  гр.%d  (%.1f, %.1f, %.1f)–(%.1f, %.1f, %.1f)'%(q[0],'>0.35' if q[1]>8 else '%.2f'%q[1],q[4],q[5],*q[2],*q[3]))
