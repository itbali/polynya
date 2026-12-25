"""Глава 6 «Привратник»: «Дверь помнит всё, что мы ей показали». Куски прежних мест, вырезанные кубами, висят в пустоте по обе стороны нейтральной плоскости.
Центр x=2200, путь вдоль +y. Сторона 1 строится прямо (путь вдоль −y), потом поворачивается на 180° вокруг оси X в плоскости z=N.
ZG — первая половина пути, ZI — вторая, ZH — зал кольца и озеро над ним."""
import math,random,os
from mathutils import Vector,Matrix,Quaternion,noise
from kit import *; from furn import *; from rooms import rot_of
import level,town,ext
O=2200.0; N=14.0; TEAL=(.25,.85,1.0); WARM=(1,.78,.50); COOL=(.70,.88,1); PALE=(.80,.93,1)
def BM(): return dict(tent=os.path.exists(f'{ROOT}/work/models/tent/tent.gltf'))
SRC={}
def src(k):
    if k not in SRC:
        Z=Zone('S_'+k)
        if k=='flat': town.flat(Z,'A',1,3,1,'zina',random.Random(51))
        elif k=='school': town.school_in(Z,random.Random(53))
        elif k=='play': town.playground(Z,random.Random(5))
        elif k=='lake': ext.lake(Z)
        elif k=='lamp': town.lamp5(Z,0,0,0,5.6,520)
        elif k=='lampoff': town.lamp5(Z,0,0,0,5.6,0,False)
        else: Z=level.ALL[k]()
        SRC[k]=Z
    return SRC[k]
def clip(L,box):
    for ax in range(3):
        for s,lim in ((1,box[0][ax]),(-1,box[1][ax])):
            out=[]
            for i in range(len(L)):
                (p,u),(q,w)=L[i-1],L[i]; a=(p[ax]-lim)*s; b=(q[ax]-lim)*s
                if (a>=0)!=(b>=0): t=a/(a-b); out.append((p.lerp(q,t),(u[0]+(w[0]-u[0])*t,u[1]+(w[1]-u[1])*t)))
                if b>=0: out.append((q,w))
            L=out
            if len(L)<3: return None
    return L
def graft(Z,S,box=None,M=None,drop=None,crust='conc_layers',ents=(),props=True,lights=True,pdrop=None,cdrop=None,rot=None,crustf=None):
    """перенести из зоны S всё, что лежит в коробке box, преобразованием M. Крупные грани режутся ровно по коробке, стены и плиты получают толщину и срез"""
    M=M or Matrix.Identity(4); B=S.b; big=1e9; box=box or ((-big,)*3,(big,)*3); lo,hi=Vector(box[0]),Vector(box[1]); I=lambda p:all(lo[k]-1e-6<=p[k]<=hi[k]+1e-6 for k in range(3)); a=math.degrees(math.atan2(M[1][0],M[0][0])) if rot is None else rot; Q=M.to_quaternion()
    vm={}; c=0; fm={}
    def vert(i):
        if i not in vm: vm[i]=len(Z.b.v); Z.b.v.append(tuple(M@Vector(B.v[i])))
        return vm[i]
    for i,f in enumerate(B.f):
        n=len(f); uv=B.uv[c:c+n]; c+=n; P=[Vector(B.v[k]) for k in f]; cen=sum(P,Vector())/n
        ins=[I(p) for p in P]
        if not any(ins) and not I(cen): # крупная грань может пересекать коробку, не имея вершин внутри
            if max((P[k]-P[k-1]).length for k in range(n))<1.2: continue
        if drop and drop(cen,B.m[i],(P[1]-P[0]).cross(P[2]-P[0])): continue
        if all(ins) or (I(cen) and max((P[k]-P[k-1]).length for k in range(n))<.9):
            fm[i]=len(Z.b.f); Z.b.f.append(tuple(vert(k) for k in f)); Z.b.m.append(B.m[i]); Z.b.sm.append(B.sm[i]); Z.b.uv.extend(uv)
        elif max((P[k]-P[k-1]).length for k in range(n))>=.9:
            L=clip(list(zip(P,uv)),(lo,hi))
            if L:
                k0=len(Z.b.v); fm[i]=len(Z.b.f); Z.b.v.extend(tuple(M@p) for p,_ in L); Z.b.f.append(tuple(range(k0,k0+len(L)))); Z.b.m.append(B.m[i]); Z.b.sm.append(B.sm[i]); Z.b.uv.extend(u for _,u in L)
    for (i0,i1,sf,nv) in S.solid:
        L=[fm[i] for i in range(i0,i1) if i in fm]
        if L: Z.solid.append((min(L),max(L)+1,sf,nv))
    # стёкла
    c=0
    for i,f in enumerate(S.glass.f):
        n=len(f); uv=S.glass.uv[c:c+n]; c+=n; P=[Vector(S.glass.v[k]) for k in f]
        if I(sum(P,Vector())/n): Z.face([M@p for p in P],S.glass.m[i],uv=uv,buf=Z.glass)
    # коллизии и толща стен
    for q in S.cols:
        R=Quaternion(q['q']).to_matrix(); C=Vector(q['c']); ax=all(min(abs(abs(R[i][j])-1),abs(R[i][j]))<1e-3 for i in range(3) for j in range(3))
        if cdrop and cdrop(C,q): continue
        if ax:
            s=Vector([sum(abs(R[i][j])*q['s'][j] for j in range(3)) for i in range(3)]); p0=Vector([max(lo[k],C[k]-s[k]/2) for k in range(3)]); p1=Vector([min(hi[k],C[k]+s[k]/2) for k in range(3)]); d=p1-p0
            if min(d)<.02: continue
            Z.col(*p0,*p1,q['surf'],M,q['nav']); e=.012; g=sorted(d)
            if crust and q['surf']!='clip' and (crustf is None or crustf(C,q)) and g[0]<=.62 and g[1]>=.5 and g[2]>=.85 and g[0]>.05: Z.box(p0.x+e,p0.y+e,p0.z+e,p1.x-e,p1.y-e,p1.z-e,crust,M=M)
        elif I(C): Z.cols.append({'c':list(M@C),'s':list(q['s']),'q':list(Q@Quaternion(q['q'])),'surf':q['surf'],'nav':q['nav']})
    if props:
        for p in S.props:
            v=Vector(p['p'])
            if I(v) and not (pdrop and pdrop(p,v)): Z.props.append(dict(p,p=tuple(M@v),rot=p['rot']+a))
    if lights:
        for l in S.lights:
            if I(Vector(l['p'])): Z.lights.append(dict(l,p=list(M@Vector(l['p'])),rot=[l['rot'][0],l['rot'][1],l['rot'][2]+a]))
    for t,P in S.decals:
        if I(sum((Vector(p) for p in P),Vector())/len(P)): Z.decals.append((t,[M@Vector(p) for p in P]))
    for t,P,uv in S.decal_uv:
        if I(sum((Vector(p) for p in P),Vector())/len(P)): Z.decal_uv.append((t,[M@Vector(p) for p in P],uv))
    for e in S.ents:
        if e['t'] in ents and I(Vector(e['p'])):
            d=dict(e,p=list(M@Vector(e['p'])),rot=e['rot']+a,zone=Z.name)
            if 'dir' in d: d['dir']=list(Q@Vector(d['dir']))
            if e['t'] in ('den','burst'): d['id']='k'+d['id'] # имена логов прежних глав не пересекаются с новыми
            Z.ents.append(d)
def over(Z): # сторона 1: поворот на 180° вокруг оси X в плоскости z=N
    R=Matrix.Translation((0,0,2*N))@Matrix.Rotation(math.pi,4,'X'); Q=R.to_quaternion(); f=lambda p:tuple(R@Vector(p)); Z.b.v=[f(v) for v in Z.b.v]; Z.glass.v=[f(v) for v in Z.glass.v]
    for c in Z.cols: c['c']=list(f(c['c'])); c['q']=list(Q@Quaternion(c['q']))
    for p in Z.props: p['p']=f(p['p']); p['rot']=-p['rot']; p['tilt']=(180+p['tilt'][0],p['tilt'][1])
    for l in Z.lights: l['p']=list(f(l['p'])); a,b,c=l['rot']; l['rot']=[180+a,-b,-c]
    for e in Z.ents: e['p']=list(f(e['p'])); e['rot']=180-e['rot']; e['up']=1
    Z.decals=[(t,[R@Vector(v) for v in P_]) for t,P_ in Z.decals]; Z.decal_uv=[(t,[R@Vector(v) for v in P_],uv) for t,P_,uv in Z.decal_uv]; return Z
def merge(Z,S): # S уже в осях главы
    k=len(Z.b.v); j=len(Z.b.f); Z.b.v+=S.b.v; Z.b.f+=[tuple(i+k for i in f) for f in S.b.f]; Z.b.m+=S.b.m; Z.b.uv+=S.b.uv; Z.b.sm+=S.b.sm; Z.solid+=[(a+j,b+j,s,n) for a,b,s,n in S.solid]
    k=len(Z.glass.v); Z.glass.v+=S.glass.v; Z.glass.f+=[tuple(i+k for i in f) for f in S.glass.f]; Z.glass.m+=S.glass.m; Z.glass.uv+=S.glass.uv; Z.glass.sm+=S.glass.sm
    Z.cols+=S.cols; Z.props+=S.props; Z.lights+=S.lights; Z.decals+=S.decals; Z.decal_uv+=S.decal_uv; Z.ents+=[dict(e,zone=Z.name) for e in S.ents]
def at(u,y,p=(0,0,0),rot=0,z=0): return T(O+u,y,z,rot)@Matrix.Translation(-Vector(p)) # точка p источника встаёт в (u,y)
# ---------------------------------------------------------------- пустота: глыбы, плиты, обломки
def root(Z,u,y,w,d,z,dep,seed,k=.52): # каменный корень под куском
    i0=len(Z.b.f); Z.rock((O+u,y,z-.46),(w*k,d*k,dep),'basalt',None,z-.44,seed,20,10,.36); Z.solid_from(i0,'concrete',nav=False)
    r=random.Random(seed)
    for i in range(max(2,int(w*d/40))): a=r.uniform(0,6.28); q=r.uniform(.25,.85); growth(Z,O+u+math.cos(a)*w*.42*q,y+math.sin(a)*d*.42*q,z-.5-dep*(1-q)*.75,(math.cos(a)*.6,math.sin(a)*.6,-1),1.0,5)
def isle(Z,u,y,rx,ry,dep,seed,top='snow',z=0.0,rim=5):
    i0=len(Z.b.f); Z.rock((O+u,y,z),(rx,ry,dep),'basalt',top,z,seed,30,12,.26,.35); Z.solid_from(i0,'snow' if top=='snow' else 'concrete'); r=random.Random(seed*3+1)
    for i in range(rim): a=r.uniform(0,6.28); q=r.uniform(.5,.9); growth(Z,O+u+math.cos(a)*rx*q,y+math.sin(a)*ry*q,z-dep*(1-q)*.8-.3,(math.cos(a),math.sin(a),-.7),1.3,6)
def slab(Z,u,y,z,w,d,rot,mat,seed,dep=1.3): # осколок пола: держит человека
    M=T(O+u,y,z,rot); Z.box(-w/2,-d/2,-.30,w/2,d/2,0,'conc_layers',.03,True,None,'',{'t':mat},M); r=random.Random(seed)
    Z.rock((O+u,y,z-.3),(w*.46,d*.46,dep),'basalt',None,z-.29,seed,14,7,.30); growth(Z,O+u+r.uniform(-.4,.4),y+r.uniform(-.4,.4),z-.3-dep*.7,(r.uniform(-.5,.5),r.uniform(-.5,.5),-1),.8,5)
def lights_in(Z,u,y,z,col=TEAL,w=60,rng=9): Z.light(O+u,y,z,col,w,.5,.5,(0,0,0),rng=rng)
def spire(Z,u,y,z,h,seed,lean=(0,0)): # базальтовый клык на краю острова
    r=random.Random(seed); n=r.randint(3,5)
    for i in range(n):
        a=r.uniform(0,6.28); q=r.uniform(0,.7); hh=h*r.uniform(.45,1); p=Vector((O+u+math.cos(a)*q,y+math.sin(a)*q,z-.4)); e=p+Vector((lean[0]+r.uniform(-.2,.2),lean[1]+r.uniform(-.2,.2),hh)); w=.22+.10*hh; Z.cyl(p,e,w,'basalt',6,r1=w*.55,smooth=False)
    Z.col(O+u-.6,y-.6,z-.3,O+u+.6,y+.6,z+h*.7,'concrete')
def lamp(Z,u,y,rot=0,on=True,z=0): S=src('lamp' if on else 'lampoff'); graft(Z,S,None,T(O+u,y,z,rot)@Matrix.Translation((-town.O,0,-town.H(0,0))),crust=None)
JUNK=['SchoolChair_01','SchoolDesk_01','metal_office_desk','sofa_02','ArmChair_01','old_bed_frame','wooden_crate_01','cardboard_box_01','Barrel_02','vintage_cabinet_01','electric_stove','wheelchair_01','metal_trash_can','potted_plant_02','plastic_crate_01','wooden_bookshelf_worn','drawer_cabinet','utility_box_01','steel_frame_shelves_02','CoffeeTable_01','painted_wooden_bench','concrete_road_barrier_02']
def debris(Z,r,u0,u1,y0,y1,z0,z1,n,clear=6.0): # медленный мусор памяти: мебель и обломки застыли в пустоте
    for i in range(n):
        for _ in range(9):
            u,y,z=r.uniform(u0,u1),r.uniform(y0,y1),r.uniform(z0,z1)
            if abs(u)>clear or z<-5: break
        if r.random()<.62: Z.prop(r.choice(JUNK),O+u,y,z,r.uniform(0,360),r.uniform(.9,1.15),None,'wood',(r.uniform(-180,180),r.uniform(-80,80)))
        else:
            M=T(O+u,y,z,r.uniform(0,360))@Matrix.Rotation(r.uniform(-1.4,1.4),4,'X')@Matrix.Rotation(r.uniform(-.9,.9),4,'Y'); w,d=r.uniform(.8,2.6),r.uniform(.8,2.2); m=r.choice(['metlah','tile_white','parquet','paint_green','brick','lino_k','wp_rose','wp_blue','st_lo','tw_a']); Z.box(-w/2,-d/2,-.14,w/2,d/2,.14,'conc_layers',.03,mats={'t':m,'b':r.choice(['conc_layers','ceiling'])},M=M)
def door_free(Z,u,y,z,rot,mat='door_br'): # дверь без стены, распахнута в пустоту
    M=T(O+u,y,z,rot); [Z.box(*q,mat,.01,M=M) for q in ((-.55,-.06,0,-.47,.06,2.16),(.47,-.06,0,.55,.06,2.16),(-.55,-.06,2.08,.55,.06,2.16))]; Z.box(-.02,0,0.01,.92,.04,2.07,mat,.01,M=M@T(-.46,.02,0,70)); Z.cyl(M@T(-.46,.02,0,70)@Vector((.84,-.05,1.0)),M@T(-.46,.02,0,70)@Vector((.84,.09,1.0)),.025,'chrome',8)
def well(Z,k,u,y,z=0): # колодец света: кольцо в полу; сам столб рисует игра
    for q,m,h in ((1.95,'steel_dark',.10),(1.72,'em_portal',.115),(1.60,'basalt',.13)): Z.cyl((O+u,y,z-.02),(O+u,y,z+h),q,m,36)
    n=9; [Z.box(1.85,-.16,-.05,2.25,.16,.34,'steel_dark',.04,M=T(O+u,y,z,i*360/n)) for i in range(n)]; Z.light(O+u,y,z+.9,TEAL,240,1.2,1.2,(180,0,0),rng=11); Z.light(O+u,y,z+3.0,PALE,160,.8,.8,(0,0,0),rng=10)
# ---------------------------------------------------------------- сторона 0, начало: раздевалка и коридор первой главы
def side0_a(Z):
    I=Matrix.Translation((O,0,0)); graft(Z,src('Z0'),((-5.4,-.35,-.45),(5.4,8.32,3.62)),I,ents=('corpse',)); graft(Z,src('Z1'),((-1.96,8.32,-.45),(3.6,19.2,3.45)),I,ents=('corpse','steam','sparks'),pdrop=lambda p,v:v.x<-.2 and 11<v.y<15)
    root(Z,0,4,10.6,8.6,0,5.2,3); root(Z,.4,13.8,4.4,10.6,0,3.4,4)
    for (x,y) in ((-1.96,19.2),(1.96,19.2)): Z.box(O+x-.01,y-.02,-.42,O+x+.01,y+.02,3.4,'em_portal')
    slab(Z,-.6,22.0,.05,3.4,3.0,9,'metlah',11); slab(Z,.7,25.5,.30,3.4,3.0,-16,'tile_white',12); slab(Z,-.4,28.9,.45,3.4,3.0,22,'metlah',13); door_free(Z,1.3,26.4,.30,-16)
    # остров лагеря: снег, палатка, прожектор
    isle(Z,0,38.5,7.6,7.8,6.5,21,'snow'); well(Z,1,0,40.6)
    if BM()['tent']: Z.prop('tent',O-4.5,37.4,-.06,70,1.0)
    for (n,x,y,q,z) in (('wooden_military_crate',4.7,35.4,20,0),('wooden_military_crate',4.8,35.3,-8,.6),('concrete_road_barrier_02',2.2,34.6,10,0),('concrete_road_barrier_02',-3.0,33.9,-14,0),('portable_generator',5.3,40.4,-60,0),('metal_jerrycan',5.0,41.6,30,0),('barrel_03',-5.4,41.4,10,0),('ammo_box',4.2,36.6,60,0)): Z.prop(n,O+x,y,z-.03,q)
    lamp(Z,-3.6,42.8,150); lamp(Z,4.6,33.2,20,False)
    for (x,y,h,s) in ((-6.3,34.6,2.4,1),(6.4,43.2,3.0,2),(-3.4,44.8,2.0,3)): spire(Z,x,y,0,h,s)
    debris(Z,random.Random(6),-26,26,-14,60,-13,4.6,46,8.5); debris(Z,random.Random(7),-5,5,20,31,-9,-3,8,0)
    for (u,y,z) in ((-9,24,-4),(9,30,-6),(-10,46,-5),(10,14,-7)): lights_in(Z,u,y,z,TEAL,90,12)
# ---------------------------------------------------------------- сторона 1: двор и квартира тёти Зины, каюта-лаборатория ледокола (y = −v)
def side1_b():
    Z=Zone('ZG'); Rz180=180
    isle(Z,0,-40.6,7.4,7.4,6.0,31,'snow'); well(Z,11,0,-40.6); lamp(Z,-4.8,-42.4,200); graft(Z,src('play'),((town.O-9-2.4-1.9,-13+1.0-1.9,-1),(town.O-9-2.4+1.9,-13+1.0+1.9,8)),T(O+4.6,-37.6,-.05)@Matrix.Translation((-(town.O-11.4),12.0,-town.H(*town.PLAY))),crust=None)
    Z.prop('painted_wooden_bench',O-5.2,-38.6,-.02,80,1.3); Z.prop('concrete_road_barrier_02',O+3.8,-44.8,-.03,12); spire(Z,-6.0,-36.0,0,2.6,7); spire(Z,6.3,-42.8,0,2.2,8)
    # квартира: фасадом к острову, балкон в пустоту
    x0,y0,f=town.O-23.5,34.0,town.FL(3); M=at(0,-49.6,(x0+.2,y0,f),180); graft(Z,src('flat'),((x0-.21,y0-.02,f-.26),(x0+7.72,y0+12.05,f+2.9)),M,drop=lambda c,m,n:m=='black' and False)
    F=lambda *q,m='st_hi',b=0,c=True:Z.box(*q,m,b,c,M=M@Matrix.Translation((x0,y0,f)))
    Z.box(-1.35,-.62,-.32,1.5,6.0,0,'conc_layers',.02,True,None,'',{'t':'terrazzo'},M@Matrix.Translation((x0,y0,f)))
    for (u0,z0,u1,z1) in ((.3,0,4.38,2.62),(5.72,0,6.0,2.62),(4.38,2.10,5.72,2.62)):
        F(1.36,u0,z0,1.485,u1,min(1.35,z1),m='st_lo') if z0<1.35 else None; F(1.36,u0,max(z0,1.35),1.485,u1,z1)
    F(-.02,5.88,0,1.36,5.995,1.35,m='st_lo'); F(-.02,5.88,1.35,1.36,5.995,2.62); F(-.22,5.88,-.05,-.075,12.05,2.72,m='tw_a'); [F(1.30,a,0,1.5,a+.07,2.16,m='door_br') for a in (4.38,5.65)]; F(1.30,4.38,2.09,1.5,5.72,2.16,m='door_br')
    Z.decal('num7',tuple(M@Matrix.Translation((x0,y0,f))@Vector((1.352,3.9,1.75))),tuple(M.to_3x3()@Vector((-1,0,0))),.34,.34) if os.path.exists(f'{ROOT}/game/tex/decals/num7.png') else None
    Z.box(.55,12.0,-.30,3.4,13.35,0,'conc_layers',.02,True,None,'',{'t':'conc_floor'},M@Matrix.Translation((x0,y0,f))); root(Z,-3.0,-55.6,9.6,12.6,0,5.0,33); [F(a,12.0,0,a+.05,13.3,1.0,m='tw_w') for a in (.55,3.35)]
    lights_in(Z,.0,-46.8,3.0,WARM,60,7); L=M@Matrix.Translation((x0,y0,f))@Vector((0,3.0,2.5)); Z.cyl(L,L+Vector((0,0,.12)),.16,'em_warm',14); Z.light(L.x,L.y,L.z-.1,WARM,70,.3,.3,rng=7)
    # плиты к лаборатории
    slab(Z,-1.8,-65.6,.15,3.05,3.05,12,'parquet',41); slab(Z,-3.6,-69.1,.35,2.95,2.95,-20,'lino_k',42); slab(Z,-4.0,-72.95,.10,3.05,3.0,2,'hull_deck',43)
    g=4.0; bx=((1187.65,33.96,g-.42),(1206.35,53.92,g+4.05)); graft(Z,src('ZB'),bx,at(-4.0,-74.6,(1193,34.0,g),180),drop=lambda c,m,n:c.z>g+4.0 or (abs(c.x-1201.6)<.9 and abs(c.y-40.6)<.7 and c.z>g+.02),cdrop=lambda C,q:abs(C.x-1201.6)<.8 and abs(C.y-40.6)<.6,ents=('tankbody','corpse'),pdrop=lambda p,v:abs(v.x-1201.6)<.9 and abs(v.y-40.6)<.7)
    root(Z,-8.2,-84.0,18.6,20.0,0,8.0,34); 
    slab(Z,-.4,-97.0,.0,3.05,3.05,-8,'checker',44); isle(Z,0,-104.0,6.2,6.0,5.0,35,'snow'); well(Z,12,0,-104.0); spire(Z,-5.0,-106.6,0,2.8,9); spire(Z,4.9,-101.2,0,2.0,10); Z.prop('concrete_road_barrier_02',O-3.2,-100.6,-.03,30); Z.prop('wooden_military_crate',O+3.9,-105.6,-.03,-30); lamp(Z,4.4,-107.0,30)
    debris(Z,random.Random(16),-26,26,-112,-26,-13,4.0,44,10.0)
    for (u,y,z) in ((8,-52,-3),(9,-70,-5),(-20,-60,-6),(7,-88,-5)): lights_in(Z,u,y,z,TEAL,90,12)
    return over(Z)
def zg():
    Z=Zone('ZG'); side0_a(Z); merge(Z,side1_b()); ents_g(Z); return Z
def mk(Z,id_,u,v,z=0,rot=0,up=False): Z.ent('mark',O+u,v,(2*N-z) if up else z,rot,id=id_)
def E0(Z,t,u,v,z=.05,rot=0,**k): Z.ent(t,O+u,v,z,rot,**k)
def E1(Z,t,u,v,z=.05,rot=0,**k): Z.ent(t,O+u,v,2*N-z,180-rot,up=1,**k) # сторона 1: вещь висит вверх ногами, пока мир не перевернётся
def ents_g(Z):
    mk(Z,'start6',-1.2,3.0,.05); mk(Z,'w1',0,40.6); mk(Z,'w2',0,104.0); mk(Z,'c1',0,38.5); mk(Z,'v1',-12.6,81.2,0,0,True); mk(Z,'lab6',-7,83,0,0,True); mk(Z,'yard6',-4.6,37.0,0,0,True); mk(Z,'cor6',0,17.6,.05); mk(Z,'flat6',-2.2,58.0,0,0,True)
    for t,u,v,z,kw in (('pickup',3.4,6.6,.05,dict(kind='medkit')),('pickup',-3.4,6.2,.05,dict(kind='ammo_rifle')),('pickup',2.4,1.6,.05,dict(kind='battery')),('pickup',2.6,17.0,.05,dict(kind='grenade')),('crate',-2.4,33.0,0,{}),('crate',5.6,37.8,0,{}),('pickup',-4.4,37.4,.05,dict(kind='ammo_shotgun',respawn=40)),('pickup',-5.0,38.6,.05,dict(kind='medkit',respawn=40)),('pickup',4.0,44.2,.05,dict(kind='cells',respawn=50))): E0(Z,t,u,v,z,**kw)
    Z.ent('trigger',O,16.4,1.2,0,id='k_cor',s=[3.4,1.6,2.6])
    for t,u,v,z,kw in (('pickup',4.2,42.6,.05,dict(kind='ammo_rifle',respawn=45)),('pickup',-4.6,36.6,.05,dict(kind='medkit',respawn=45)),('pickup',-2.2,52.6,.05,dict(kind='medkit')),('pickup',-6.6,51.4,.05,dict(kind='ammo_shotgun')),('crate',-6.4,58.0,0,{}),('pickup',-2.8,56.8,.05,dict(kind='cells')),('pickup',-4.4,54.4,.05,dict(kind='battery')),
        ('pickup',-15.8,76.4,.05,dict(kind='ammo_rifle',respawn=30)),('pickup',-1.0,77.0,.05,dict(kind='medkit',respawn=30)),('pickup',-14.8,88.6,.05,dict(kind='cells',respawn=40)),('pickup',-.4,86.0,.05,dict(kind='grenade',respawn=40)),('crate',-9.6,88.6,0,{}),('crate',-16.0,83.4,0,{}),('pickup',-3.6,103.4,.05,dict(kind='medkit',respawn=30)),('pickup',3.8,103.2,.05,dict(kind='ammo_shotgun',respawn=30))): E1(Z,t,u,v,z,**kw)
    for i,u,v in (('fbed',-5.9,51.4),('fliv',-2.0,58.6),('fbd2',-5.6,58.8),('fkit',-2.0,51.0),('lx',-.7,92.6),('cl_carrier',-4.9,92.8),('cl_spitter',-8.7,92.8),('cl_hound',-12.5,92.8)): Z.den(i,O+u,v,2*N-.05,up=1)
    Z.ent('trigger',O+.2,54.6,2*N-1.2,0,id='k_flat',s=[2.6,2.2,2.4]); Z.ent('trigger',O-4.0,77.0,2*N-1.2,0,id='k_lab',s=[3.4,1.6,2.6])
    for u in (-4.9,-8.7,-12.5): Z.ent('glass',O+u,90.72,2*N-1.52,0,up=1,w=3.44,h=2.80)
# ---------------------------------------------------------------- сторона 0, середина: лаборатория второй главы и насосная
def side0_c(Z):
    isle(Z,0,104,6.0,6.0,5.0,51,'snow'); well(Z,2,0,104.0); spire(Z,-4.9,101.4,0,2.6,14); spire(Z,4.8,106.8,0,2.0,15); Z.prop('wooden_military_crate',O-3.8,106.2,-.03,24); Z.prop('concrete_road_barrier_02',O+3.4,101.2,-.03,-28); lamp(Z,-4.6,107.6,130,False)
    slab(Z,.1,112.55,.0,3.3,3.1,3,'tile_floor',52); y0=114.6; M=at(0,y0,(31.0,18.0,0))
    # лаборатория: потолок сорван над северной половиной
    dr=lambda c,m,n:c.z>3.35 and c.y>24.5 or m=='black' and c.z>3.3
    graft(Z,src('Z2'),((13.68,17.68,-.45),(34.32,34.32,4.62)),M,drop=dr,cdrop=lambda C,q:C.z>4.0 and q['s'][2]<.7 and q['s'][0]>3,ents=('corpse','tankbody','glass','den','burst'),pdrop=lambda p,v:v.z>3.0 and v.y>24.5); graft(Z,src('Z2'),((34.32,30.2,-.45),(36.95,34.2,2.9)),M,ents=('den','burst','pickup')); graft(Z,src('Z2'),((27.0,12.6,-.45),(34.1,17.68,3.3)),None and M or at(0,y0,(31.0,18.0,0))) if False else None
    Z.floor(O-17.2,y0+6.0,O+3.2,y0+16.2,4.2,'ceiling',up=False,col=False) if False else None
    # выступы за проёмами: отсюда лезут твари
    slab(Z,-18.9,y0+9.6,.0,2.6,3.4,0,'tile_floor',53); root(Z,-7,y0+8,20.6,16.6,0,8.5,54); root(Z,4.6,y0+14.2,2.6,3.6,0,2.0,55)
    y1=y0+16.3; slab(Z,-1.1,y1+2.3,.10,3.2,3.0,-10,'tile_white',56)
    # площадка насосной: пол, насос и пульт
    y2=y1+5.4; graft(Z,src('Z4'),((23.6,60.0,-9.42),(36.0,75.6,-4.35)),at(-1.0,y2,(29.8,60.0,-9.0)),pdrop=lambda p,v:v.z>-5.2,ents=()); Z.pipe([(O-6.6,y2+11.6,.0),(O-6.6,y2+11.6,2.6),(O-6.6,y2+16.2,4.4),(O-9.6,y2+21.0,6.0)],.30,'steel_plain',16,2.2); Z.pipe([(O+4.6,y2+3.0,.0),(O+4.6,y2+3.0,3.4),(O+9.4,y2+1.0,5.2)],.24,'rust',14,2.2); root(Z,-1.0,y2+7.8,12.8,15.8,0,6.5,57)
    [Z.light(O+x,y,3.6,COOL,130,.6,.6,(0,0,0),rng=9) for x,y in ((-4.8,y2+3.4),(2.8,y2+12.6))]; [(Z.cyl((O+x,y,3.7),(O+x,y,4.1),.10,'steel_green',14,r1=.02),Z.cyl((O+x,y,3.62),(O+x,y,3.70),.42,'em_cool',18,r1=.36),Z.cyl((O+x,y,3.66),(O+x,y,3.95),.46,'steel_green',18,r1=.12)) for x,y in ((-4.8,y2+3.4),(2.8,y2+12.6))]
    y3=y2+15.6; slab(Z,-.4,y3+2.2,.10,3.2,2.9,14,'conc_dark',58); isle(Z,0,157.0,5.6,5.6,5.0,59,'snow'); well(Z,3,0,157.0); spire(Z,4.4,154.0,0,2.6,16); spire(Z,-4.6,159.2,0,2.2,17); lamp(Z,-4.0,153.6,70); print('ПУТЬ C',y0,y1,y2,y3)
    # последний остров перед залом
    isle(Z,0,195.0,6.4,6.0,5.4,60,'snow'); well(Z,14,0,195.0); spire(Z,-5.4,197.4,0,3.4,18); spire(Z,5.5,197.0,0,3.0,19); lamp(Z,4.4,192.0,-40); Z.prop('concrete_road_barrier_02',O-3.4,199.2,-.03,16); [Z.prop(n,O+x,y,-.03,q) for n,x,y,q in (('wooden_military_crate',3.8,198.6,-20),('medical_box',-3.6,193.0,30))]
    debris(Z,random.Random(26),-28,28,98,206,-13,4.4,52,20.5); debris(Z,random.Random(27),7,20,100,200,-12,5,26,7)
    for (u,y,z) in ((9,112,-5),(-22,140,-5),(9,146,-4),(-9,158,-6),(10,190,-5)): lights_in(Z,u,y,z,TEAL,90,12)
# ---------------------------------------------------------------- сторона 1: школа
def side1_d():
    Z=Zone('ZI'); isle(Z,0,-157.0,6.0,6.0,5.2,61,'snow'); well(Z,13,0,-157.0); lamp(Z,4.2,-159.6,120); spire(Z,5.0,-154.6,0,2.4,20); tcar_=None; Z.prop('concrete_road_barrier_02',O+3.2,-160.6,-.03,-16)
    f=.6; u0=-7.8; ys=-164.0; Q=lambda x,y,z=0:at(u0,ys,(town.O-31.0,-2.0,f),90)@Vector((town.O+x,y,z+f)) # точка школы → место на стороне 1
    M=at(u0,ys,(town.O-31.0,-2.0,f),90); X0,X1=town.O-49.05,town.O-30.98
    slab(Z,-4.6,-162.0,.10,3.15,2.95,30,'terrazzo',62)
    graft(Z,src('school'),((X0,-22.05,f-.27),(X1,-.18,7.62)),M,drop=lambda c,m,n:m=='water_black' or (c.x<town.O-49.0) or (math.hypot(c.x-(town.O-43.2),c.y+9.8)<2.5 and c.z<f+.7 and m in('conc_layers','conc_dirty','roofing')) or (c.x>town.O-35.95 and c.y<-3.9),cdrop=lambda C,q:C.x>town.O-35.9 and C.y<-4.0 or C.x<town.O-49.1,pdrop=lambda p,v:v.x>town.O-35.95 and v.y<-3.9 or v.x<town.O-48.2)
    graft(Z,src('school'),((town.O-40.72,-.60,f-.27),(X1,12.05,4.6)),M,cdrop=lambda C,q:C.y<-.25)
    [Z.light(O+x,y,6.6,COOL,520,1.0,1.0,(0,0,0),rng=11) for x,y in ((-2.6,-172.0),(3.0,-172.4),(-2.6,-179.4),(3.0,-179.4))]; [Z.cyl((O+x,y,6.66),(O+x,y,6.74),.30,'em_cool',16) for x,y in ((-2.6,-172.0),(3.0,-172.4),(-2.6,-179.4),(3.0,-179.4))]
    for (x0,y0,x1,y1) in ((-6.12,-182.17,-1.97,-168.88),(1.97,-182.17,5.97,-168.88),(-1.97,-182.17,1.97,-178.37),(-1.97,-174.03,1.97,-168.88)): Z.box(O+x0,y0,6.72,O+x1,y1,7.0,'conc_layers',0,mats={'t':'roofing'}) # крыша спортзала вокруг люка: сверху потолок не виден
    root(Z,-7.8,-173.0,4.4,18.4,0,4.0,63); root(Z,3.2,-175.8,17.6,13.6,0,8.0,64); root(Z,-15.8,-169.0,11.8,10.0,0,5.0,65)
    ye=ys-18.05; slab(Z,1.6,ye-2.5,.05,3.25,3.05,-12,'parquet',66); slab(Z,.2,ye-5.9,.25,2.95,2.95,16,'st_lo',67); isle(Z,0,-195.0,6.0,6.0,5.2,68,'snow'); well(Z,4,0,-195.0); spire(Z,4.8,-197.4,0,2.6,21); spire(Z,-5.0,-193.0,0,2.2,22); lamp(Z,-4.0,-198.4,30,False); print('ПУТЬ D',ys,ye)
    debris(Z,random.Random(36),-28,28,-204,-150,-13,4.2,40,21); debris(Z,random.Random(37),-18,18,-204,-184,-13,-2,16,0)
    for (u,y,z) in ((14,-164,-4),(-14,-184,-5),(8,-190,-5)): lights_in(Z,u,y,z,TEAL,90,12)
    return over(Z)
def zi():
    Z=Zone('ZI'); side0_c(Z); merge(Z,side1_d()); ents_i(Z); return Z
def ents_i(Z):
    mk(Z,'w3',0,157.0); mk(Z,'w4',0,195.0); mk(Z,'v2',-7,122.2,.05); mk(Z,'v3',0,176.2,.6,0,True); mk(Z,'lab7',-4,119,.05); mk(Z,'pump6',2.8,144,.05); mk(Z,'gym6',0,176,.6,0,True); mk(Z,'last6',0,192.0,.05)
    for t,u,v,z,kw in (('pickup',3.6,103.8,.05,dict(kind='medkit',respawn=40)),('pickup',-3.4,104.6,.05,dict(kind='ammo_rifle',respawn=40)),('crate',2.6,108.0,0,{}),('pickup',-.4,117.6,.05,dict(kind='ammo_shotgun',respawn=30)),('pickup',-13.0,123.4,.05,dict(kind='medkit',respawn=30)),('pickup',-13.5,127.5,.95,dict(kind='battery',respawn=30)),('pickup',-16.0,129.6,.05,dict(kind='cells',respawn=40)),('pickup',4.6,129.6,.05,dict(kind='grenade',respawn=40)),('crate',-12.0,117.4,0,{}),('crate',.4,127.4,0,{}),
        ('pickup',3.6,138.2,.05,dict(kind='ammo_rifle',respawn=40)),('pickup',-5.6,149.6,.05,dict(kind='medkit',respawn=40)),('pickup',3.4,147.0,.05,dict(kind='cells',respawn=50)),('crate',-5.8,144.0,0,{}),('pickup',-3.2,155.6,.05,dict(kind='battery',respawn=50)),
        ('pickup',3.6,195.4,.05,dict(kind='medkit',respawn=20)),('pickup',3.9,194.0,.05,dict(kind='ammo_rifle',respawn=20)),('pickup',-4.2,195.4,.05,dict(kind='battery',respawn=30)),('pickup',-3.9,196.8,.05,dict(kind='cells',respawn=20)),('pickup',2.6,198.6,.05,dict(kind='ammo_shotgun',respawn=20)),('pickup',-1.8,198.8,.05,dict(kind='grenade',respawn=30))): E0(Z,t,u,v,z,**kw)
    for t,u,v,z,kw in (('pickup',3.8,157.6,.05,dict(kind='ammo_rifle',respawn=40)),('pickup',-3.8,157.4,.05,dict(kind='medkit',respawn=40)),('crate',2.8,153.4,0,{}),('pickup',-10.8,172.2,.65,dict(kind='ammo_shotgun',respawn=30)),('pickup',-20.4,170.0,.65,dict(kind='medkit',respawn=30)),('pickup',-11.0,165.2,.65,dict(kind='battery',respawn=40)),('crate',-12.4,172.8,.6,{}),('pickup',4.6,170.2,.65,dict(kind='cells',respawn=30)),('pickup',4.4,178.6,.65,dict(kind='medkit',respawn=30)),('pickup',-4.6,180.6,.65,dict(kind='ammo_rifle',respawn=30)),('pickup',-4.8,170.4,.65,dict(kind='grenade',respawn=40)),('pickup',3.8,195.8,.05,dict(kind='medkit',respawn=40))): E1(Z,t,u,v,z,**kw)
    Z.den('lwest',O-18.9,124.2,.05,via='cave')
    for i,u,v in (('scl1',-20.6,172.6),('scl2',-20.6,166.4),('scor',-7.8,181.0),('sgy',4.6,181.2),('sgx',4.8,169.8)): Z.den(i,O+u,v,2*N-.65,up=1)
    Z.ent('trigger',O-1,117.2,1.2,0,id='k_lab2',s=[4.0,1.6,2.6]); Z.ent('trigger',O-1,138.6,1.2,0,id='k_pump',s=[12.0,1.6,3.0]); Z.ent('trigger',O-7.8,166.6,2*N-1.8,0,id='k_sch',s=[3.4,1.6,2.6]); Z.ent('trigger',O-4.4,176.6,2*N-1.8,0,id='k_gym',s=[2.4,2.4,2.6])
# ---------------------------------------------------------------- зал кольца и озеро над ним
CY=226.0
def side0_h(Z):
    M=at(0,CY,(-4,156,-9.0)); z0=-9.0
    ring=lambda c:abs(c.x+4)<7.6 and 165.6<c.y<170.2
    graft(Z,src('Z8'),((-25.2,134.9,-9.5),(17.2,177.2,-1.55)),M,drop=lambda c,m,n:c.z>-2.0 and not ring(c),cdrop=lambda C,q:False,pdrop=lambda p,v:v.z>-2.2,crustf=lambda C,q:abs(C.x+4)<3.2 or math.hypot(C.x+4,C.y-156)<19.0)
    graft(Z,src('Z8'),((-12.6,165.4,-1.55),(4.6,170.6,4.7)),M,drop=lambda c,m,n:not ring(c) or m in('corrug','black'),crust=None,props=False,lights=False)
    Z.b.m[:]=['coil_cu' if m=='copper' else m for m in Z.b.m]
    for x,y in ((-15,149),(7,149),(-15.5,161),(7.5,161)): # катушки: огни между витками и свет, чтобы не стояли чёрными столбами
        p=M@Vector((x,y,-9.0)); q=Vector((O-p.x,CY-p.y,0)).normalized(); [Z.cyl(p+Vector((0,0,1.27+k*.36)),p+Vector((0,0,1.31+k*.36)),.50-.018*k,'em_cry',20) for k in (1,4,7)]
        Z.light(p.x+q.x*2.6,p.y+q.y*2.6,3.4,WARM,210,.7,.7,rng=9); Z.light(p.x-q.x*2.4,p.y-q.y*2.4,2.6,TEAL,120,.7,.7,rng=8)
    root(Z,0,CY,42,42,0,10.5,71); slab(Z,.0,202.9,.0,3.4,3.4,4,'checker',72)
    for i in range(12):
        a=2*math.pi*(i+.5)/12; p=Vector((O+math.cos(a)*17.0,CY+math.sin(a)*17.0,6.7)); Z.light(p.x,p.y,p.z,COOL if i%3 else WARM,340,.7,.7,(0,0,0),rng=14); Z.cyl(p+Vector((0,0,.05)),p+Vector((0,0,.12)),.34,'em_cool' if i%3 else 'em_warm',14)
    for (a,rr) in ((2.0,17.5),(1.1,17),(.42,18),(2.70,18),(3.6,17.5),(5.82,17.5),(.0,19),(3.14,19)): growth(Z,O+math.cos(a)*rr,CY+math.sin(a)*rr,0,(-math.cos(a)*.4,-math.sin(a)*.4,1),1.7,16); Z.light(O+math.cos(a)*(rr-1),CY+math.sin(a)*(rr-1),1.6,TEAL,60,.8,.8,rng=7)
    shell(Z)
def shell(Z,R=20.0,t=.62,h=6.0): # зал снаружи: у кольца стен прежней главы была только внутренняя сторона, с подхода сквозь неё был виден весь зал
    n=24; A=[2*math.pi*(i+.5)/n for i in range(n+1)]; P=lambda a,q,z:Vector((O+math.cos(a)*q,CY+math.sin(a)*q,z)); ent=min(range(n),key=lambda i:abs((A[i]+A[i+1])/2-1.5*math.pi))
    for i in range(n):
        a,b=A[i],A[i+1]; m=(a+b)/2; M=T(O,CY,0,math.degrees(a)); Z.box(R+t-.10,-.17,-.42,R+t+.30,.17,h+.16,'steel_grey',.03,M=M); Z.box(R+t-.10,-.30,-.42,R+t+.40,.30,.34,'steel_dark',.03,M=M)
        Z.col(R-.05,-.30,-.42,R+t+.40,.30,h+.16,'metal',M) # упор на пилястре
        if i==ent: continue
        w=(P(b,R,0)-P(a,R,0)).length; q0=R*math.cos(math.pi/n); K=T(O,CY,0,math.degrees(m)); Z.col(q0,-w/2,-.42,q0+t,w/2,h+.04,'metal',K) # повёрнутые секции стены при переносе теряли столкновения: зал можно было пройти насквозь
        for (u,v,mm) in ((-.42,1.3,'conc_dark'),(1.3,h-.62,'conc_layers'),(h-.62,h+.04,'steel_yellow')): Z.face([P(a,R+t,u),P(b,R+t,u),P(b,R+t,v),P(a,R+t,v)],mm)
        Z.face([P(a,R-.01,h+.04),P(a,R+t,h+.04),P(b,R+t,h+.04),P(b,R-.01,h+.04)],'steel_dark')
        if i%3==0 or i in (ent-2,ent+2,ent-4,ent+4): # лампы на стене: снаружи зал не чёрный
            q=(R+t)*math.cos(math.pi/n); Z.box(q-.02,-.52,4.02,q+.16,.52,4.22,'steel_grey',.02,M=K); Z.box(q+.03,-.46,3.95,q+.12,.46,4.02,'em_cool',M=K); p=K@Vector((q+1.5,0,3.7)); Z.light(p.x,p.y,p.z,COOL,190,.8,.8,(0,0,0),rng=9)
def side1_h():
    Z=Zone('ZH'); r=random.Random(88); lx,ly=ext.OX+ext.LAKE[0],ext.OY+ext.LAKE[1]
    i0=len(Z.b.f); Z.rock((O,-CY,-.9),(23.5,23.5,9.5),'basalt','snow',-.75,73,40,14,.10,.35); Z.solid_from(i0,'snow'); graft(Z,src('lake'),None,T(O,-CY,0)@Matrix.Translation((-lx,-ly,-ext.ICE)),crust=None)
    n=30
    for i in range(n): # снежный вал по краю
        a=2*math.pi*i/n+r.uniform(-.05,.05); q=20.6+r.uniform(-.6,.9); i0=len(Z.b.f); Z.rock((O+math.cos(a)*q,-CY+math.sin(a)*q,-.5),(2.6,2.6,r.uniform(1.2,2.6)),'snow','snow',None,100+i,14,8,.32); Z.solid_from(i0,'snow',nav=False)
    for (u,v,q) in ((-8.5,-7.5,30),(8.0,-8.5,-25),(-10.5,6.5,80),(9.8,7.2,-70),(0,12.6,4),(0,-13.0,-6),(-13.4,-1.0,88),(13.2,0,95)): Z.prop('concrete_road_barrier_02',O+u,-CY+v,-.02,q)
    for (u,v,q,z) in ((-9.2,-10.2,20,0),(-9.0,-10.3,-10,.6),(11.2,-5.4,45,0),(-12.6,8.8,10,0),(8.2,11.4,-30,0),(8.3,11.3,12,.6)): Z.prop('wooden_military_crate',O+u,-CY+v,z,q)
    BM()['tent'] and Z.prop('tent',O+13.8,-CY+11.2,-.1,140); container(Z,O-14.8,-CY-9.6,-.05,38,'container_r'); container(Z,O+14.4,-CY-11.2,-.05,-42,'container_b')
    for i in range(6):
        a=2*math.pi*(i+.5)/6; lamp(Z,math.cos(a)*16.4,-CY+math.sin(a)*16.4,math.degrees(a)-90)
    for i in range(7): a=r.uniform(0,6.28); q=r.uniform(16,19); growth(Z,O+math.cos(a)*q,-CY+math.sin(a)*q,0,(-math.cos(a)*.5,-math.sin(a)*.5,1),1.8,14); Z.light(O+math.cos(a)*(q-1),-CY+math.sin(a)*(q-1),1.4,TEAL,60,.8,.8,rng=7)
    return over(Z)
def zh():
    Z=Zone('ZH'); side0_h(Z); merge(Z,side1_h()); debris(Z,random.Random(46),-34,34,196,256,-14,9,40,24); ents_h(Z); return Z
def ents_h(Z):
    mk(Z,'ring',0,CY+11.5,6.6); mk(Z,'arena',0,CY); mk(Z,'arena1',0,CY,0,0,True); mk(Z,'hall6',0,206.4,.05); mk(Z,'home6',0,208.6,.05); mk(Z,'icev',4.6,CY-9.4,0,0,True)
    for (a,rr,k,rs) in ((.35,15.2,'medkit',28),(1.25,15.6,'ammo_rifle',24),(1.9,15.6,'cells',26),(2.8,15.2,'medkit',28),(3.45,15.0,'ammo_shotgun',24),(4.2,15.4,'battery',34),(5.2,15.4,'grenade',34),(5.95,15.0,'ammo_rifle',24)): E0(Z,'pickup',math.cos(a)*rr,CY+math.sin(a)*rr,.05,kind=k,respawn=rs); E1(Z,'pickup',math.cos(a+.3)*rr,CY-math.sin(a+.3)*rr,.05,kind=k,respawn=rs)
