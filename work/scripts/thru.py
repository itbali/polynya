"""blender -b --python thru.py -- ZT,ZU,ZV [шаг] [n лучей] [out.json] — сквозные стены по всем зонам, которые видны вместе.
Точки: внутри комнат (rooms) и по улице на высоте глаз. Луч идёт, как видит игрок: изнанка пропускается. Если до первой видимой грани он прошёл изнанку — место просвечивает."""
import bpy,sys,math,json,collections,random
from mathutils import Vector; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]; ZN=a[0].split(','); st=float(a[1]) if len(a)>1 else 1.0; n=int(a[2]) if len(a)>2 else 500; out=a[3] if len(a)>3 else None; R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; LV=a[4] if len(a)>4 else f'{R}/game/level'
V=[];F=[];Mt=[];Zo=[]; rooms=[]; JJ={}
mats=json.load(open(R+'/game/data/materials.json')); two={k for k,d in mats.items() if d.get('glass')}|{'P_coral_b','P_vintage_cabinet_01_2','P_wall_clock_1'}
for zn in ZN:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{LV}/{zn}.glb')
    for o in bpy.data.objects:
        if o.type!='MESH' or o.name.split('.')[0].endswith(('_dc','_gl')): continue
        me=o.data; me.calc_loop_triangles(); b=len(V); V.extend([o.matrix_world@v.co for v in me.vertices]); nm=[m.name.split('.')[0] if m else '' for m in me.materials]
        for t in me.loop_triangles: F.append(tuple(b+i for i in t.vertices)); Mt.append(nm[t.material_index] if nm else ''); Zo.append(zn)
    J=JJ[zn]=json.load(open(f'{LV}/{zn}.json')); rooms+=[(zn,min(r[0],r[3]),min(r[1],r[4]),min(r[2],r[5]),max(r[0],r[3]),max(r[1],r[4]),max(r[2],r[5])) for r in J.get('rooms',[])]
bv=BVHTree.FromPolygons(V,F); print('треугольников',len(F),'комнат',len(rooms),flush=True)
# rooms в осях Godot: x, вверх, −y → Blender
RB=[(z,x0,-z1,y0,x1,-z0,y1) for (z,x0,y0,z0,x1,y1,z1) in rooms]
P=[]
def floor(x,y,z0,z1,up=1.6): # точка на высоте глаз над полом
    z=z1; k=0
    while k<10:
        h=bv.ray_cast(Vector((x,y,z)),Vector((0,0,-1)))
        if h[0] is None or h[0].z<z0-.3: return
        if h[1].z>.6 and h[0].z+up<z1+.3:
            p=h[0]+Vector((0,0,up)); c=bv.ray_cast(h[0]+Vector((0,0,.05)),Vector((0,0,1)),up+.1)
            if c[0] is None: yield p
        z=h[0].z-.02; k+=1
for (z,x0,y0,z0,x1,y1,z1) in RB:
    nx=max(1,round((x1-x0-.6)/st)); ny=max(1,round((y1-y0-.6)/st))
    for i in range(nx+1):
        for j in range(ny+1):
            for p in floor(x0+.3+(x1-x0-.6)*i/nx,y0+.3+(y1-y0-.6)*j/ny,z0,z1): P.append((p,'внутри '+z))
        if len(P)>6000: break
for zn in ZN: # улица и залы без «комнат»: сетка по границам зоны
    pm=JJ[zn]['pano']; q0,q1=pm['mn'],pm['mx']; xa,xb=sorted((q0[0],q1[0])); ya,yb=sorted((-q0[2],-q1[2])); s=st*2.6; x=xa
    while x<=xb:
        y=ya
        while y<=yb:
            if not any(r[1]<=x<=r[4] and r[2]<=y<=r[5] for r in RB):
                for p in floor(x,y,min(q0[1],q1[1])-3,max(q0[1],q1[1])): P.append((p,'снаружи '+zn))
            y+=s
        x+=s
D=[]
for i in range(n): z=1-2*(i+.5)/n; r=math.sqrt(1-z*z); f=i*2.399963; D.append(Vector((math.cos(f)*r,math.sin(f)*r,z)))
def solid(p): return sum(1 for d in D[::11] for h in (bv.ray_cast(p,d),) if h[0] is not None and h[1].dot(d)>.02 and Mt[h[2]] not in two)>.30*len(D[::11])
print('точек',collections.Counter(w for _,w in P),flush=True)
C=collections.defaultdict(lambda:[0,set(),Vector(),collections.Counter(),None]); tot=collections.Counter(); bad=collections.Counter(); skip=0
for (p,w) in P:
    if solid(p): skip+=1; continue
    for d in D:
        h=bv.ray_cast(p,d); tot[w]+=1
        if h[0] is None or h[1].dot(d)<=.02 or Mt[h[2]] in two: continue
        hp=h[0]; m=Mt[h[2]]; q=hp+d*.004; see='небо'
        for _ in range(12):
            g=bv.ray_cast(q,d)
            if g[0] is None: break
            if g[1].dot(d)<=.02 or Mt[g[2]] in two: see=Mt[g[2]]; gap=(g[0]-hp).length; break
            q=g[0]+d*.004
        else: gap=99
        if see!='небо' and gap<.12: continue # сразу за изнанкой стоит видимая грань — глазом не заметно
        bad[(w,m)]+=1; c=C[(w,Zo[h[2]],m)+tuple(int(math.floor(x/2.5)) for x in hp)]; c[0]+=1; c[1].add(tuple(round(x,1) for x in p)); c[2]+=hp; c[3][see]+=1
        if c[4] is None or (Vector(c[4])-hp).length>(p-hp).length: c[4]=tuple(p)
print('внутри сплошного пропущено',skip); 
for w in tot: print('%-14s лучей %d, сквозь изнанку %.2f %%'%(w,tot[w],100*sum(v for k,v in bad.items() if k[0]==w)/tot[w]),[(k[1],v) for k,v in bad.most_common(40) if k[0]==w][:14])
L=sorted(C.items(),key=lambda q:-q[1][0])
for k,c in L[:45]: h=c[2]/c[0]; print('  ×%-5d %-12s %s %-13s место (%.1f, %.1f, %.1f) из %d точек; глаз (%.1f, %.1f, %.1f); видно %s'%(c[0],k[0],k[1],k[2],h.x-1700,h.y,h.z,len(c[1]),c[4][0]-1700,c[4][1],c[4][2],c[3].most_common(2)))
if out: json.dump([dict(w=k[0],z=k[1],m=k[2],n=c[0],h=list(c[2]/c[0]),eye=c[4],see=c[3].most_common(2)) for k,c in L[:300]],open(out,'w'))
