"""описание скелетов: суставы сняты с рендеров work/shots/rig/<вид>_*.jpg (метры, лицо +Y, право +X)"""
import math, anims as A, numpy as np
from mathutils import Vector as V
def biped(c,R,L,r,gun=None):
    """c: центр — hips spine chest neck head top [(x,y,z)…]; R/L: sh el wr tip hip kn an toe; r: радиусы влияния"""
    B=[('hips',None,c[0],c[1],r['hips']),('spine','hips',c[1],c[2],r['spine']),('chest','spine',c[2],c[3],r['chest']),('neck','chest',c[3],c[4],r['neck']),('head','neck',c[4],c[5],r['head'])]
    for sd,J in (('R',R),('L',L)):
        s={'x':1 if sd=='R' else -1,'xm':0.0}
        B+=[('uarm_'+sd,'chest',J[0],J[1],r['uarm'],s),('farm_'+sd,'uarm_'+sd,J[1],J[2],r['farm'],s),('hand_'+sd,'farm_'+sd,J[2],J[3],r['hand'],s),('thigh_'+sd,'hips',J[4],J[5],r['thigh'],s),('shin_'+sd,'thigh_'+sd,J[5],J[6],r['shin'],s),('foot_'+sd,'shin_'+sd,J[6],J[7],r['foot'],s)]
    if gun: B.append(('gun','chest',gun[0],gun[1],1,{'none':1}))
    return B
RAD=dict(hips=.16,spine=.16,chest=.17,neck=.08,head=.13,uarm=.075,farm=.06,hand=.055,thigh=.11,shin=.09,foot=.08)
def mite():
    B=[('body',None,(0,-.10,.17),(0,.10,.17),.17),('head','body',(0,.17,.165),(0,.30,.13),.07),('fang','head',(0,.27,.135),(0,.30,.075),.04)]
    for sd,sx in (('R',1),('L',-1)):
        for k,(h,kn,tp) in enumerate((((.10,.20,.145),(.18,.245,.185),(.21,.33,.0)),((.165,.10,.15),(.215,.10,.225),(.348,.102,.035)),((.10,-.115,.145),(.165,-.15,.185),(.212,-.235,.0)))):
            f=lambda v:(v[0]*sx,v[1],v[2]); o={'x':sx,'xm':.05}; B+=[(f'leg{sd}{k}_a','body',f(h),f(kn),.055,o),(f'leg{sd}{k}_b',f'leg{sd}{k}_a',f(kn),f(tp),.06,o)]
    return B
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hound():
    B=[('hips',None,(0,-.31,.80),(0,-.05,.86),.19),('chest','hips',(0,-.05,.86),(0,.40,.84),.21),('neck','chest',(0,.44,.88),(0,.60,.87),.12),('head','neck',(0,.60,.87),(0,.83,.77),.13),('jaw','head',(0,.62,.76),(0,.77,.67),.05),
       ('tail1','hips',(0,-.44,.75),(.0,-.60,.67),.09),('tail2','tail1',(.0,-.60,.67),(.09,-.83,.64),.07)]
    for sd,sx,fy,by in (('R',1,0,0),('L',-1,.07,-.06)):
        o={'x':sx,'xm':.03}; P=lambda x,y,z:(x*sx,y,z)
        B+=[('f%s_a'%sd,'chest',P(.21,.37,.74),P(.27,.30+fy*.8,.51),.10,o),('f%s_b'%sd,'f%s_a'%sd,P(.27,.30+fy*.8,.51),P(.265,.39+fy,.17),.075,o),('f%s_c'%sd,'f%s_b'%sd,P(.265,.39+fy,.17),P(.30,.55+fy*.6,.03),.08,o),
            ('b%s_a'%sd,'hips',P(.15,-.31,.72),P(.23,-.23+by*.4,.47),.11,o),('b%s_b'%sd,'b%s_a'%sd,P(.23,-.23+by*.4,.47),P(.25,-.535+by,.29),.075,o),('b%s_c'%sd,'b%s_b'%sd,P(.25,-.535+by,.29),P(.30,-.44+by,.03),.075,o)]
    return B
def hound_paint(D):
    l=D.mean(-1); m=sm(l,.27,.36)*sm(D[...,2]-D[...,0],-.045,-.01); sk=np.clip(D*np.array([1.75,1.85,2.25]),0,1); return sk*(1-m[...,None])+m[...,None]*np.clip(l[...,None]*np.array([.75,2.0,1.95]),0,1)
def mir(J): return [(-x,y,z) for x,y,z in J]
SOL=[(.205,.03,1.44),(.325,.025,1.26),(.485,.09,1.09),(.565,.14,.88),(.115,.03,.92),(.155,.045,.565),(.225,-.065,.15),(.25,.15,.03)]
def add_rifle(g):
    import rifle,bpy; o=rifle.rifle(tuple(g.h['gun'])); v=o.vertex_groups.new(name='gun'); v.add(list(range(len(o.data.vertices))),1,'REPLACE'); m=o.modifiers.new('arm','ARMATURE'); m.object=g.a; o.parent=g.a; return [o]
HVY=[(.295,-.01,1.50),(.425,-.03,1.31),(.580,.07,1.10),(.62,.14,.93),(.140,-.01,.96),(.195,.02,.58),(.235,-.07,.13),(.26,.15,.03)]
def add_lmg(g):
    import rifle,bpy; o=rifle.lmg(tuple(g.h['gun'])); p=rifle.pack((0,-.27,1.40)); L=[]
    for (x,b) in ((o,'gun'),(p,'chest')): v=x.vertex_groups.new(name=b); v.add(list(range(len(x.data.vertices))),1,'REPLACE'); m=x.modifiers.new('arm','ARMATURE'); m.object=g.a; x.parent=g.a; L.append(x)
    return L
SPT=[(.46,.09,1.40),(.65,-.03,1.09),(.70,.21,.86),(.69,.27,.68),(.36,-.13,.85),(.45,.28,.59),(.41,-.34,.37),(.475,.14,.04)]
RSP=dict(hips=.30,spine=.34,chest=.36,neck=.25,head=.25,uarm=.15,farm=.11,hand=.10,thigh=.21,shin=.13,foot=.15)
def drone():
    n={'none':1}; B=[('body',None,(0,-.30,.27),(0,.35,.27),.25),('gun','body',(0,.20,.09),(0,.50,.10),.045)]
    for sd,sx in (('R',1),('L',-1)): c=(.455*sx,.09); o={'x':sx,'xm':.285}; B+=[('duct_'+sd,'body',(.30*sx,c[1],.24),(c[0],c[1],.24),.10,o),('rot_'+sd,'duct_'+sd,(c[0],c[1],.277),(c[0],c[1],.337),1,n)]
    return B
def skat():
    B=[('body',None,(0,.10,.42),(0,.84,.42),.24),('head','body',(0,.88,.43),(0,1.24,.40),.17),('sac','body',(0,.70,.10),(0,.88,.10),.125,{'f':lambda X:1+9*sm(X[:,2],.17,.25)}),('tail1','body',(0,.10,.50),(0,-.35,.53),.13),('tail2','tail1',(0,-.35,.53),(0,-.80,.53),.10),('tail3','tail2',(0,-.80,.53),(0,-1.28,.47),.10)]
    for sd,sx in (('R',1),('L',-1)): o={'x':sx,'xm':.17}; B+=[('wing_%s_a'%sd,'body',(.23*sx,.56,.47),(.56*sx,.52,.50),.23,o),('wing_%s_b'%sd,'wing_%s_a'%sd,(.56*sx,.52,.50),(1.27*sx,.32,.46),.27,dict(o,xm=.4))]
    return B
def drone_x(g):
    """линза и крутящиеся винты поверх статора"""
    import bpy,math; G={}; exec(open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts/gear.py').read().split('\ntodo=')[0],G); out=[]
    def fin(b,mk):
        old=set(bpy.data.objects); mk(); ob=[o for o in bpy.data.objects if o not in old]; o=G['join'](ob,'x_'+b); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        v=o.vertex_groups.new(name=b); v.add(list(range(len(o.data.vertices))),1,'REPLACE'); m=o.modifiers.new('arm','ARMATURE'); m.object=g.a; o.parent=g.a; out.append(o)
    def lens(): G['sph']((0,.336,.283),.064,'em_red')
    fin('body',lens)
    for sd,sx in (('R',1),('L',-1)):
        def rot():
            h=g.h['rot_'+sd]; G['cyl']((h.x,h.y,h.z-.005),(h.x,h.y,h.z+.028),.026,'gun_steel',n=14,bev=.004)
            for i in range(3): a=math.tau*i/3; G['box']((h.x+math.cos(a)*.078,h.y+math.sin(a)*.078,h.z+.012),(.115,.026,.004),'gun_black',rot=(.32,0,a),bev=0)
        fin('rot_'+sd,rot)
    return out
BSR=[(.76,-.18,4.27),(1.60,-.12,3.36),(2.27,.07,2.40),(2.32,.45,1.45)]
BSL=[(-.76,-.18,4.27),(-1.66,-.12,3.36),(-2.27,.07,2.40),(-2.32,.45,1.45)]
def vera_drop(c): # от бюста нужна голова с шеей, без куртки
    x,y,z=(c.x+.017)/.79,(c.y+.073)/.79,(c.z-1.378)/.79; rn=math.hypot(x-.005,(y-.078)*1.05)
    return z<.150-max(0,y+.005)*.80 and rn>.064+max(0,z-.05)*.06
_bx=lambda lo,hi,w=.5:(lambda X:1+9*np.clip(np.max(np.concatenate([(np.array(lo)-X)/w,(X-np.array(hi))/w],1),1),0,1))
KRB=[('body',None,(0,0,1),(0,0,9),3.0),('jaw_U','body',(0,4.1,9.2),(0,5.9,8.9),1.0,dict(f=_bx((-1.7,4.3,7.6),(1.7,9,11)))),('jaw_D','body',(0,3.2,4.7),(0,6.2,3.5),1.1,dict(f=_bx((-1.9,3.5,2.7),(1.9,9,5.3)))),('jaw_L','body',(-1.4,3.3,6.1),(-3.5,5.1,6.1),1.1,dict(f=_bx((-9,3.4,4.9),(-1.4,9,7.2)))),('jaw_R','body',(1.4,3.3,6.1),(3.5,5.1,6.1),1.1,dict(f=_bx((1.4,3.4,4.9),(9,9,7.2))))]
def boss(o):
    """корпус вручную, щупальца — по самой сетке: кончики ищутся по расстоянию вдоль поверхности, оси — центры колец"""
    import heapq
    B=[('hips',None,(0,0,2.75),(0,0,3.12),.62),('spine','hips',(0,0,3.12),(0,0,3.5),.5),('chest','spine',(0,0,3.5),(0,0,4.4),.62),('neck','chest',(0,0,4.42),(0,.05,4.86),.30),('head','neck',(0,.05,4.86),(0,.1,5.6),.52)]
    for sd,J in (('R',BSR),('L',BSL)): s={'x':1 if sd=='R' else -1,'xm':.35}; B+=[('uarm_'+sd,'chest',J[0],J[1],.38,s),('farm_'+sd,'uarm_'+sd,J[1],J[2],.36,s),('hand_'+sd,'farm_'+sd,J[2],J[3],.42,s)]
    me=o.data; X=np.array([v.co for v in me.vertices]); n=len(X); nb=[[] for _ in range(n)]
    for e in me.edges: a,b=e.vertices; d=float(np.linalg.norm(X[a]-X[b])); nb[a].append((b,d)); nb[b].append((a,d))
    def geo(src,ok):
        D=np.full(n,1e9); h=[(0.0,int(i)) for i in src]; D[src]=0; heapq.heapify(h)
        while h:
            d,i=heapq.heappop(h)
            if d>D[i]: continue
            for j,w in nb[i]:
                if ok[j] and d+w<D[j]: D[j]=d+w; heapq.heappush(h,(d+w,j))
        return D
    rad=np.hypot(X[:,0],X[:,1]); low_=(X[:,2]<2.75)&(rad<3.2)&~((np.abs(X[:,0])>1.5)&(X[:,2]>1.25)); ring=np.where(low_&(X[:,2]>2.55)&(rad<1.2))[0]; H=geo(ring,low_); H[H>1e8]=-1; tips=[]; c=H.copy(); c[(rad<1.3)|(X[:,2]>.32)]=-1
    while len(tips)<14:
        i=int(np.argmax(c))
        if c[i]<1.9: break
        g=geo([i],low_); tips.append((i,g)); c[(g<1.15)|(np.linalg.norm(X-X[i],axis=1)<.55)]=-1
    G=np.stack([g for _,g in tips],1); lab=np.where(low_&(H>=0),G.argmin(1),-1); print('щупалец',len(tips))
    CH=[]; near=np.full(n,2.0)
    def seg(a,b): ab=b-a; u=np.clip(((X-a)@ab)/max(ab@ab,1e-6),0,1); return np.linalg.norm(X-(a+u[:,None]*ab),axis=1)
    for k,(i,g) in enumerate(tips):
        L=H[i]; w=np.where(lab==k)[0]; P=[]
        for u in (.0,.27,.52,.77): q=w[np.abs(H[w]-u*L)<.16]; P.append(X[q].mean(0) if len(q)>3 else X[w[np.argmin(np.abs(H[w]-u*L))]])
        d=X[i,:2]/rad[i]; P[0]=np.array([d[0]*.42,d[1]*.36,2.62]); P.append(X[i])
        for j in range(3):   # не даём звеньям схлопнуться
            if np.linalg.norm(P[j+1]-P[j])<.25: P[j+1]=P[j]+(P[4]-P[j])/(4-j)
        print('  щуп',k,len(w),round(float(L),2),[tuple(np.round(p,2).tolist()) for p in P])
        CH.append(P)
    DC=np.stack([np.min([seg(np.array(P[j]),np.array(P[j+1])) for j in range(4)],0) for P in CH],1); own=np.where(lab>=0,DC[np.arange(n),np.maximum(lab,0)],9); alien=(X[:,2]<2.75)&~low_; w=(own>.40)&(X[:,2]<2.5)&(DC.min(1)<own*.75)&(rad<3.2)&(DC.min(1)<.7); w&=~((X[:,2]>.95)&(np.abs(X[:,0])>1.5)); lab[w]=DC[w].argmin(1); print('  переназначено',int(w.sum()))
    B=[tuple(list(b[:5])+[dict(b[5],f=lambda Y:np.where(lab>=0,14.0,1.0))]) if b[0][:4] in ('uarm','farm','hand') else b for b in B]
    for k,P in enumerate(CH):
        f=(lambda k:(lambda Y:np.where(lab==k,1.0,np.where(lab<0,2.0,4.5))))(k)
        for j in range(4): B.append((f'ten{k:x}_{j}','hips' if j==0 else f'ten{k:x}_{j-1}',tuple(P[j]),tuple(P[j+1]),(.34,.30,.24,.18)[j],{'f':f}))
    return B
def boss_x(g):
    """ядро в груди и светящаяся щель на лице"""
    import bpy,math,bmesh; G={}; exec(open((__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts/gear.py').read().split('\ntodo=')[0],G); out=[]
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([v.co for v in g.o.data.vertices],[p.vertices for p in g.o.data.polygons])
    def fin(b,o):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        v=o.vertex_groups.new(name=b); v.add(list(range(len(o.data.vertices))),1,'REPLACE'); m=o.modifiers.new('arm','ARMATURE'); m.object=g.a; o.parent=g.a; out.append(o)
    old=set(bpy.data.objects); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.27,location=(0,.20,3.78)); o=bpy.context.object; o.scale=(.85,.7,1.35); G['fin'](o,'em_void',0); fin('chest',o)
    me=bpy.data.meshes.new('slit'); bm=bmesh.new(); N=22; rows=[]
    for i in range(N+1):
        u=i/N; z=4.42+(5.36-4.42)*u; w=.034*math.sin(math.pi*u)**.7*(1+.5*math.sin(u*9)); r=[]
        for x in (-w,0,w):
            h=bv.ray_cast(V((x,2.0,z)),V((0,-1,0))); y=h[0].y if h[0] else .3; r.append(bm.verts.new((x,y+(.030 if x==0 else .012),z)))
        rows.append(r)
    for a,b in zip(rows,rows[1:]):
        for k in (0,1): bm.faces.new((a[k],b[k],b[k+1],a[k+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('slit',me); bpy.context.scene.collection.objects.link(o)
    if sum(p.normal.y for p in me.polygons)<0: me.flip_normals()
    G['fin'](o,'em_void',0); fin('head',o); return out
SCR=[(.150,-.04,1.41),(.326,-.055,1.215),(.468,.01,1.0),(.528,.02,.857),(.085,-.03,.90),(.115,-.02,.475),(.163,-.10,.107),(.196,.14,.03)]
SCL=[(-.195,-.04,1.41),(-.385,-.055,1.215),(-.522,.01,1.0),(-.587,.02,.857),(-.125,-.03,.90),(-.163,-.02,.475),(-.196,-.10,.107),(-.207,.14,.03)]
OBR=[(.170,-.057,1.50),(.241,-.057,1.227),(.310,.0,.963),(.280,.02,.825),(.09,-.03,.95),(.15,-.03,.50),(.184,-.09,.10),(.23,.10,.03)]
OBL=[(-.182,-.057,1.50),(-.253,-.057,1.227),(-.306,.0,.963),(-.280,.02,.825),(-.09,-.03,.95),(-.155,-.03,.50),(-.184,-.09,.10),(-.23,.10,.03)]
GDR=[(.189,-.01,1.444),(.334,-.01,1.244),(.485,.06,1.01),(.545,.075,.843),(.105,-.01,.93),(.145,.02,.532),(.222,-.055,.11),(.267,.12,.03)]
VER=[(.180,-.03,1.360),(.336,.01,1.085),(.442,.07,.881),(.452,.085,.755),(.095,-.02,.90),(.126,-.02,.45),(.143,-.084,.124),(.151,.13,.025)]
SUR=[(.205,.03,1.452),(.375,.05,1.259),(.534,.11,1.066),(.598,.16,.884),(.11,.02,.95),(.182,.07,.543),(.223,-.055,.133),(.24,.15,.04)]
def suit_paint(D):
    k=sm(D[...,0]/np.maximum(D[...,1],.02),1.35,1.9)[...,None]; return np.clip(D*(1-k)+k*D*np.array([1.32,1.75,.95]),0,1)
WMN=[(.205,-.02,1.25),(.342,.0,1.02),(.460,.04,.835),(.485,.055,.70),(.10,-.01,.84),(.115,-.03,.45),(.115,-.05,.085),(.12,.09,.025)]
MAN=[(.222,-.03,1.367),(.36,-.01,1.14),(.475,.02,.93),(.485,.03,.76),(.10,-.03,.93),(.118,-.05,.49),(.135,-.07,.09),(.14,.10,.03)]
def zina_paint(D): k=sm(D[...,1]-D[...,0],.015,.05)[...,None]; return D*(1-k)+k*D*np.array([1.15,1.25,.80])
def zinah_paint(D): # платок — в цвет шали на плечах, бирюзовые блики с лица убрать
    t=sm(D[...,1]-D[...,0],-.015,.03)[...,None]*sm(D[...,1],.22,.40)[...,None]; D=D*(1+t*np.array([.16,-.03,-.08])); k=sm(D[...,0]-D[...,1],.03,.07)[...,None]; return D*(k+(1-k)*np.array([1.52,1.44,1.42]))
def petr_paint(D): # бирюзу с одежды убрать, красные кисти сделать живыми
    k=sm(D[...,1]-D[...,0],.012,.04)[...,None]; l=D.mean(-1,keepdims=True); D=D*(1-k)+k*l*np.array([1.0,1.0,1.05]); q=sm(D[...,0]-D[...,1],.12,.20)[...,None]*sm(D[...,2]-D[...,1],-.06,-.01)[...,None]; return D*(1-q)+q*(D*.55+l*.52*np.array([1.12,.98,.86]))
def coat_paint(D):
    l=D.mean(-1,keepdims=True); k=1-sm(l,.10,.30); return D*(1-k)+k*(np.array([.150,.155,.175])+D*1.1)
def lab_paint(D):
    l=D.mean(-1,keepdims=True); mx=D.max(-1,keepdims=True)-D.min(-1,keepdims=True); k=sm(l,.16,.30)*(1-sm(mx,.10,.18)); return D*(1-k)+k*l*np.array([1.10,1.07,1.0])
HUM=dict(idle=(4.0,A.h_idle),walk=(1.07,A.h_walk),run=(.78,A.h_run),talk=(2.4,A.h_talk),tie=(2.6,A.h_tie),reach=(2.0,A.h_reach),corpse=(.1,A.h_dead),corpse2=(.1,A.h_dead2))
RH=dict(hips=.17,spine=.17,chest=.17,neck=.075,head=.13,uarm=.075,farm=.06,hand=.055,thigh=.13,shin=.10,foot=.09)
R={
'carrier':dict(h=1.8,tris=20000,tex=2048,yaw=180,grade=dict(gain=.92,sat=1.35,gamma=1.05,rough=1.0,ao=1.3),emit=lambda r,g,b:((b-r)*9-.9)*((b>.3)*1.0),
  bones=biped([(0,-.02,.93),(0,-.02,1.08),(0,-.02,1.25),(0,-.02,1.46),(0,.02,1.55),(0,.05,1.80)],
    [(.18,-.03,1.38),(.345,0,1.17),(.49,.06,.99),(.56,.12,.70),(.105,-.02,.92),(.135,.0,.52),(.165,-.08,.12),(.19,.13,.03)],
    [(-.22,-.03,1.38),(-.42,0,1.17),(-.55,.04,1.01),(-.64,.08,.86),(-.125,-.02,.92),(-.185,.0,.52),(-.215,-.08,.12),(-.24,.13,.03)],RAD),
  anims=dict(idle=(3.2,A.z_idle),walk=(1.0,A.z_walk),run=(.84,A.z_run),turn=(1.1,A.z_turn),attack=(.95,A.z_attack),pain=(.45,A.z_pain),death=(1.5,A.z_death))),
'mite':dict(h=.34,tris=11000,tex=2048,yaw=180,cx='bb',grade=dict(gain=.68,sat=1.5,ao=1.4,gamma=1.1),bones=mite(),smooth=2,
  anims=dict(idle=(2.4,A.m_idle),walk=(.30,A.m_walk),run=(.165,A.m_run),leap=(.8,A.m_leap),attack=(.7,A.m_attack),pain=(.35,A.m_pain),death=(1.1,A.m_death))),
'hound':dict(h=1.15,tris=20000,tex=2048,yaw=180,cx='bb',grade=dict(gain=.95,sat=1.1,ao=1.3),paint=hound_paint,emit=lambda r,g,b:sm(g-r,.18,.35)*sm(g,.4,.6)*.8,bones=hound(),smooth=5,
  anims=dict(idle=(2.6,A.d_idle),walk=(.54,A.d_walk),run=(.44,A.d_run),attack=(1.6,A.d_attack),pain=(.4,A.d_pain),death=(1.3,A.d_death))),
'soldier':dict(h=1.86,tris=21000,tex=2048,yaw=180,grade=dict(gain=.98,sat=1.4,ao=1.3),emit=lambda r,g,b:sm(r-g,.16,.3)*1.6,extra=add_rifle,
  bones=biped([(0,.03,.95),(0,.03,1.10),(0,.02,1.28),(0,.02,1.55),(0,.05,1.64),(0,.10,1.86)],SOL,mir(SOL),RAD,gun=((.17,.36,1.38),(.17,.70,1.38))),
  anims=dict(idle=(3.0,A.s_idle),walk=(1.04,A.s_walk),run=(.70,A.s_run),turn=(.8,A.s_turn),attack=(.7,A.s_attack),pain=(.4,A.s_pain),throw=(1.2,A.s_throw),death=(1.4,A.s_death))),
'spitter':dict(h=1.75,tris=20000,tex=2048,yaw=180,grade=dict(gain=1.12,sat=1.35,ao=1.3),emit=lambda r,g,b:sm(g-b,.20,.32)*sm(g-r,-.05,.03)*.6,scaled=('belly',),smooth=8,
  bones=biped([(0,-.17,.72),(0,-.14,.95),(0,-.10,1.16),(0,.05,1.42),(0,.30,1.42),(0,.70,1.44)],SPT,mir(SPT),RSP)+[('belly','spine',(0,.18,1.02),(0,.46,.93),.27)],
  anims=dict(idle=(2.8,A.p_idle),walk=(.95,A.p_walk),run=(.66,A.p_run),turn=(.9,A.p_turn),attack=(1.0,A.p_attack),spit=(1.5,A.p_spit),pain=(.45,A.p_pain),death=(1.6,A.p_death))),
'drone':dict(h=.572,tris=22000,tex=2048,yaw=180,cx='bb',charts=20,grade=dict(gain=1.0,sat=1.1,ao=1.2),bump=1.6,bones=drone(),pw=12,smooth=1,extra=drone_x,emit=lambda r,g,b:sm(r-g,.12,.3)*sm(g-b,.12,.02),
  anims=dict(idle=(2.0,A.o_idle),attack=(.4,A.o_attack))),
'boss':dict(h=5.6,tris=44000,tex=2048,yaw=180,charts=70,grade=dict(gain=1.35,sat=1.25,gamma=.88,ao=1.25,rough=.9),emit=lambda r,g,b:sm(b-g,.16,.34)*sm(r,.26,.42)*1.4,bones=boss,extra=boss_x,smooth=6,
  anims=dict(idle=(4.0,A.f_idle),slam=(1.5,A.f_slam),volley=(2.0,A.f_volley),beam=(1.6,A.f_beam),stun=(2.4,A.f_stun),roar=(1.8,A.f_roar),death=(3.2,A.f_death),emerge=(6.0,A.f_emerge),jump=(.9,A.f_jump),land=(2.4,A.f_land),lift=(4.2,A.f_lift),howl=(3.6,A.f_howl),drag=(2.6,A.f_drag))),
'sci':dict(h=1.78,paint=lab_paint,head=dict(src='sci_h',s=.74,at=(-.006,.004,1.466),zh=1.3,zb=1.503,tilt=(0,20),bc=(-.015,-.01),glasses='sci',drop=lambda c:c.x<-.042 and c.z<1.500 and c.y>.0),tris=12000,tex=1024,yaw=180,grade=dict(gain=1.25,sat=1.25,ao=1.2),bones=biped([(-.02,-.03,.93),(-.02,-.03,1.07),(-.02,-.03,1.23),(-.02,-.03,1.50),(-.015,.0,1.57),(-.01,.02,1.78)],SCR,SCL,RH),anims=dict(HUM,pound=(1.0,A.h_pound),grab=(4.4,A.h_grab))),
'guard':dict(h=1.82,head=dict(src='guard_h',s=.75,at=(0,.012,1.512),zh=1.3,zb=1.598,tilt=(0,19),bc=(0,0)),tris=12000,tex=1024,yaw=180,grade=dict(gain=1.55,sat=1.25,ao=1.2,rough=1.1,radd=.08),bones=biped([(0,-.01,.97),(0,-.01,1.10),(0,0,1.26),(0,0,1.55),(0,.01,1.62),(0,.03,1.82)],GDR,mir(GDR),RH),anims=HUM),
'suit':dict(h=1.86,tris=13000,tex=1024,yaw=180,grade=dict(gain=1.2,sat=1.15,ao=1.2),paint=suit_paint,bones=biped([(0,0,.97),(0,0,1.12),(0,0,1.28),(0,0,1.55),(0,.02,1.62),(0,.06,1.86)],SUR,mir(SUR),dict(RAD,chest=.2,head=.17)),anims=HUM),
'observer':dict(h=1.88,tris=13000,tex=1024,yaw=180,grade=dict(gain=1.1,sat=1.0,ao=1.3,rough=1.15,radd=.2),paint=coat_paint,head=dict(src='observer_h',s=.72,at=(0,-.005,1.575),zh=1.55,zb=1.607,bc=(0,-.02),flare=(1.625,1.12),glasses='observer'),bones=biped([(0,-.03,.98),(0,-.03,1.13),(0,-.03,1.30),(0,-.03,1.58),(0,-.01,1.65),(0,.02,1.88)],OBR,OBL,RH),anims=HUM),
'heavy':dict(h=1.98,tris=22000,tex=2048,yaw=180,grade=dict(gain=1.15,sat=1.15,ao=1.3),emit=lambda r,g,b:sm(r-g,.18,.34)*1.6,extra=add_lmg,
  bones=biped([(0,-.01,.99),(0,-.01,1.13),(0,0,1.31),(0,0,1.60),(0,.01,1.69),(0,.04,1.98)],HVY,mir(HVY),dict(hips=.20,spine=.21,chest=.24,neck=.10,head=.16,uarm=.10,farm=.08,hand=.07,thigh=.14,shin=.12,foot=.11),gun=((.36,.22,1.0),(.36,.6,1.0)))+[('shield','chest',(-.13,.52,1.05),(-.13,.70,1.05),1,{'none':1})],
  anims=dict(idle=(3.2,A.v_idle),walk=(1.30,A.v_walk),turn=(1.0,A.v_turn),shoot=(.16,A.v_shoot),bash=(1.4,A.v_bash),reload=(2.1,A.v_reload),pain=(.5,A.v_pain),death=(1.6,A.v_death))),
'zev':dict(h=.74,axis=1,tris=12000,tex=1024,yaw=90,cx='bb',grade=dict(gain=1.25,sat=1.25,gamma=.95,ao=1.3,rough=.8,radd=-.05),bump=1.8,ecol=(.42,1.0,.10),emit=lambda r,g,b:sm(g-np.maximum(r,b),.07,.20)*sm(g,.14,.40)),
'arcgun':dict(h=.95,axis=1,tris=11000,tex=1024,yaw=180,cx='bb',grade=dict(gain=1.4,sat=1.35,gamma=.95,ao=1.3,rough=1.1,radd=.12),bump=1.6,ecol=(.12,.75,.85),emit=lambda r,g,b:sm(b-r,.10,.22)),
'skat':dict(h=2.6,axis=0,tris=17000,tex=2048,yaw=180,cx='bb',charts=30,grade=dict(gain=.92,sat=1.15,ao=1.25),emit=lambda r,g,b:sm(r-b,.35,.6)*sm(g-b,.15,.3),bones=skat(),scaled=('sac',),smooth=6,
  anims=dict(idle=(1.5,A.r_idle),attack=(1.2,A.r_attack),spit=(1.1,A.r_spit),pain=(.4,A.r_pain),death=(1.5,A.r_death))),
'leviathan':dict(h=40,axis=1,tris=30000,tex=2048,yaw=180,cx='bb',charts=30,grade=dict(gain=1.0,sat=1.1,ao=1.2),emit=lambda r,g,b:sm(np.minimum(g,b)-r,.1,.2)*sm(g,.5,.65)),
'vera':dict(h=1.72,head=dict(src='vera_h',s=.79,at=(-.017,-.073,1.378),zh=1.385,drop=vera_drop,collar=((0,-.012,1.418),.088,.034,.30,(.12,.10,1.12)),bdrop=lambda c:c.z>1.535 or (c.z>1.385 and abs(c.x)<.074 and -.06<c.y<.095) or (c.z>1.435 and (c.x/.095)**2+((c.y+.02)/.112)**2<1) or (c.z>1.476 and c.y>-.02 and abs(c.x)<.105)),tris=13000,tex=1024,yaw=180,grade=dict(gain=1.35,sat=1.1,ao=1.2,rough=1.2,radd=.24),bones=biped([(0,-.03,.90),(0,-.03,1.03),(0,-.03,1.18),(0,-.03,1.43),(0,-.01,1.50),(0,.01,1.72)],VER,mir(VER),dict(RH,head=.12)),anims=HUM),
'woman5':dict(h=1.64,head=dict(src='woman5_h',s=.86,at=(.005,-.025,1.279),zh=1.345,bdrop=lambda c:c.z>1.418 or (c.z>1.36 and (c.x/.085)**2+((c.y+.02)/.10)**2<1)),tris=13000,tex=1024,yaw=180,paint=zina_paint,grade=dict(gain=1.35,sat=1.1,ao=1.2,rough=1.2,radd=.32),bones=biped([(0,0,.84),(0,0,.96),(0,-.01,1.10),(0,-.02,1.32),(0,-.015,1.40),(0,-.02,1.64)],WMN,mir(WMN),dict(RH,hips=.20,thigh=.15,head=.13)),anims=HUM),
'man5':dict(h=1.78,head=dict(src='man5_h',s=.80,at=(-.004,-.075,1.4355),zh=1.44,drop=lambda c:c.z<1.535 and math.hypot(c.x+.004,c.y+.045)>.092 and not (abs(c.x+.004)<.085 and c.y>.02 and c.z>1.462+.25*max(0,.09-c.y)),bdrop=lambda c:c.z>1.578 or (c.z>1.505 and (c.y>-.01 and abs(c.x)<.11 or (c.x/.088)**2+((c.y+.03)/.10)**2<1))),tris=13000,tex=1024,yaw=180,paint=petr_paint,grade=dict(gain=1.35,sat=1.1,ao=1.2,rough=1.2,radd=.32),bones=biped([(0,-.02,.93),(0,-.02,1.05),(0,-.03,1.22),(0,-.04,1.47),(0,-.05,1.54),(0,-.05,1.78)],MAN,mir(MAN),dict(RH,hips=.19,thigh=.15)),anims=HUM),
'woman5_h':dict(h=.42,tris=10000,tex=1024,yaw=180,paint=zinah_paint,grade=dict(gain=1.4,sat=.8,ao=1.2,rough=1.1,radd=.12)),
'man5_h':dict(h=.42,tris=10000,tex=1024,yaw=180,grade=dict(gain=1.4,sat=.75,ao=1.2,rough=1.1,radd=.12)),
'uaz':dict(h=4.4,axis=1,tris=15000,tex=2048,yaw=180,cx='bb',charts=40,grade=dict(gain=1.3,sat=1.1,ao=1.2)),
'vera_h':dict(h=.42,tris=11000,tex=1024,yaw=180,grade=dict(gain=1.4,sat=.8,ao=1.2,rough=1.1,radd=.12)),
'kraken':dict(h=11.5,bones=KRB,smooth=3,anims=dict(idle=(.2,lambda P,u:None)),tris=24000,tex=2048,yaw=180,charts=50,grade=dict(gain=1.35,sat=1.2,gamma=.9,ao=1.25,rough=.75),emit=lambda r,g,b:sm(np.minimum(g,b)-r,.14,.3)*sm(g,.5,.7)*1.3),
'sedov':dict(h=1.82,tris=16000,tex=2048,yaw=180,grade=dict(gain=1.3,sat=1.15,ao=1.2),emit=lambda r,g,b:sm(b-r,.07,.24)*sm(b,.30,.55)*1.5,bones=biped([(0,-.02,.95),(0,-.015,1.09),(0,-.02,1.25),(0,-.03,1.49),(0,-.01,1.575),(0,.0,1.82)],
    [(.205,-.05,1.385),(.333,-.02,1.142),(.444,.07,.898),(.473,.09,.742),(.10,-.02,.90),(.149,-.025,.487),(.178,-.075,.12),(.20,.13,.028)],
    [(-.205,-.05,1.385),(-.349,-.02,1.142),(-.444,.07,.925),(-.478,.09,.742),(-.10,-.02,.90),(-.142,-.025,.487),(-.167,-.075,.12),(-.20,.13,.028)],dict(RH,chest=.20)),
  anims=dict(HUM,hover=(3.4,A.e_idle),cast=(1.9,A.e_cast),press=(3.2,A.e_press),slam=(2.3,A.e_slam),spread=(2.2,A.e_spread),ray=(4.4,A.e_ray),kneel=(3.6,A.e_kneel),rise=(2.4,A.e_rise),fall=(2.3,A.e_fall))),
'console':dict(h=1.25,tris=7000,tex=1024,yaw=180,cx='bb'),
'crowbar':dict(h=.75,tris=3000,tex=1024,yaw=180,cx='bb'),
'observer_h':dict(h=.42,tris=9000,tex=1024,yaw=180,grade=dict(gain=1.5,sat=.62,ao=1.2,rough=1.1,radd=.12)),
'sci_h':dict(h=.42,tris=9000,tex=1024,yaw=180,grade=dict(gain=1.5,sat=.75,ao=1.2,rough=1.1,radd=.12)),
'guard_h':dict(h=.42,tris=8000,tex=1024,yaw=180,grade=dict(gain=1.5,sat=.75,ao=1.2,rough=1.1,radd=.12)),
}
R['misha']=dict(R['sci'],src='sci',anims=R['carrier']['anims'])   # лаборант, ставший носителем
