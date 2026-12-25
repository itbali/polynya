"""blender -b --factory-startup -P work/scripts/drone_hi.py — дрон из чётких форм (панели, кольца, винты) → work/ml/hi/drone.npz в метрах ('abs'). +Y — вперёд, Z — вверх."""
import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector as V, Matrix as M
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''; pi=math.pi
MT={'arm':((.150,.162,.172),.55,.50),'arm2':((.105,.114,.122),.55,.55),'gap':((.034,.037,.041),.5,.62),'steel':((.42,.43,.44),.95,.34),'dark':((.050,.052,.056),.7,.42),'yel':((.62,.40,.03),.2,.6),'rub':((.030,.030,.032),.0,.85)}
bpy.ops.wm.read_factory_settings(use_empty=True); BM={k:bmesh.new() for k in MT}; OB=[]
def add(bm,m,bev=0,seg=2,sharp=.55): # готовая часть → общий список
    if bev:
        es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>sharp]; bmesh.ops.bevel(bm,geom=es,offset=bev,segments=seg,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.verts.ensure_lookup_table(); v=np.array([x.co for x in bm.verts]); bm.verts.index_update(); f=np.array([[q.index for q in x.verts] for x in bm.faces]); OB.append((v,f,m)); bm.free()
def box(c,s,m,rot=(0,0,0),bev=.004,ch=None): # ch — срезанные углы в плоскости XY
    bm=bmesh.new(); T=M.Translation(c)@M.Rotation(rot[2],4,'Z')@M.Rotation(rot[1],4,'Y')@M.Rotation(rot[0],4,'X'); x,y,z=(q/2 for q in s)
    P=[(-x,-y),(x,-y),(x,y),(-x,y)] if not ch else [(-x+ch,-y),(x-ch,-y),(x,-y+ch),(x,y-ch),(x-ch,y),(-x+ch,y),(-x,y-ch),(-x,-y+ch)]
    a=[bm.verts.new(T@V((p[0],p[1],-z))) for p in P]; b=[bm.verts.new(T@V((p[0],p[1],z))) for p in P]; n=len(P); bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    add(bm,m,bev)
def lathe(prof,c,ax,m,n=48,closed=False,a0=0,a1=2*pi,sc=(1,1)): # профиль (радиус, высота) вокруг оси
    bm=bmesh.new(); ax=V(ax).normalized(); u=ax.orthogonal().normalized() if abs(ax.z)<.9 else V((1,0,0)); w=ax.cross(u); full=abs(a1-a0-2*pi)<1e-5; k=n if full else n+1; R=[]
    for i in range(k):
        a=a0+(a1-a0)*i/n; d=u*math.cos(a)*sc[0]+w*math.sin(a)*sc[1]; R.append([bm.verts.new(V(c)+d*r+ax*h) for r,h in prof])
    P=len(prof); E=P if closed else P-1
    for i in range(k if full else k-1):
        A,B=R[i],R[(i+1)%k]
        for j in range(E): 
            q=(A[j],A[(j+1)%P],B[(j+1)%P],B[j])
            try: bm.faces.new(q)
            except ValueError: pass
    if not full and closed: bm.faces.new(R[0]); bm.faces.new(R[-1][::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); add(bm,m)
def cyl(a,b,r,m,r2=None,n=20,bv=.002): a,b=V(a),V(b); r2=r if r2 is None else r2; L=(b-a).length; bv=min(bv,r*.4,r2*.4,L*.3); lathe([(0,0),(r-bv,0),(r,bv),(r2,L-bv),(r2-bv,L),(0,L)],a,b-a,m,n)
def pipe(P,r,m,n=10,sub=6): # труба по точкам
    P=[V(p) for p in P]; Q=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for t in range(sub): u=t/sub; Q.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    Q.append(P[-1]); bm=bmesh.new(); up=None; R=[]
    for i,p in enumerate(Q):
        t=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); up=(t.orthogonal() if up is None else up-t*up.dot(t)).normalized(); w=t.cross(up); R.append([bm.verts.new(p+(up*math.cos(2*pi*j/n)+w*math.sin(2*pi*j/n))*r) for j in range(n)])
    for A,B in zip(R,R[1:]):
        for j in range(n): bm.faces.new((A[j],A[(j+1)%n],B[(j+1)%n],B[j]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); add(bm,m)
def bolt(p,n,r=.0052,m='steel'): p,n=V(p),V(n).normalized(); cyl(p-n*.002,p+n*.0032,r,m,n=6,bv=.001)
# ---------- корпус: сплюснутый шар с плоским носом
SEC=[(-.335,.262,.085,.080),(-.315,.264,.130,.120),(-.25,.270,.185,.170),(-.14,.275,.222,.200),(0,.276,.234,.208),(.13,.276,.226,.200),(.235,.278,.196,.172),(.300,.282,.158,.140),(.330,.286,.118,.112)]
Y=np.array([s[0] for s in SEC]); 
def surf(y,a,off=0.0): # a — угол от верха, + вправо
    zc,w,h=(np.interp(y,Y,[s[i] for s in SEC]) for i in (1,2,3)); e=2/2.35; s,c=math.sin(a),math.cos(a); p=lambda y:None
    x=math.copysign(abs(s)**e,s)*w; z=math.copysign(abs(c)**e,c)*h
    if off:
        d=.004; f=lambda yy,aa:V(surf(yy,aa)); tu=f(y,a+.01)-f(y,a-.01); tv=f(min(y+d,Y[-1]),a)-f(max(y-d,Y[0]),a); n=tv.cross(tu); n=n.normalized() if n.length>1e-9 else V((0,1,0)); q=V((x,0,z)); n=n if n.dot(q)>0 else -n; return (x+n.x*off,y+n.y*off,zc+z+n.z*off)
    return (x,y,zc+z)
bm=bmesh.new(); R=[]
for y in np.concatenate([np.linspace(Y[0],Y[-1],22)]): R.append([bm.verts.new(surf(float(y),2*pi*j/40)) for j in range(40)])
for A,B in zip(R,R[1:]):
    for j in range(40): bm.faces.new((A[j],A[(j+1)%40],B[(j+1)%40],B[j]))
bm.faces.new(R[0]); bm.faces.new(R[-1]); add(bm,'gap')
def plate(y0,y1,a0,a1,off=.012,th=.013,m='arm',cut=(.03,.03,.03,.03),bev=.004,ny=None,na=None,bolts=True):
    """бронепанель на поверхности: многоугольник в развёртке (y, угол), углы срезаны, край скошен"""
    r=.21; c=[min(q,abs(y1-y0)*.42,abs(a1-a0)*r*.42) for q in cut]; k=[q/r for q in c]
    ny=ny or max(3,int(abs(y1-y0)/.024)); na=na or max(3,int(abs(a1-a0)*r/.022)); bm=bmesh.new(); G={}
    ys=sorted(set(np.round(np.concatenate([np.linspace(y0,y1,ny+1),[y0+c[0],y1-c[2]]]),5))); 
    def lim(y): # границы угла на данной строке с учётом среза
        lo,hi=a0,a1
        if y<y0+c[0]: lo=a0+k[0]*(1-(y-y0)/c[0])
        if y<y0+c[1]: hi=a1-k[1]*(1-(y-y0)/c[1])
        if y>y1-c[2]: hi=min(hi,a1-k[2]*(1-(y1-y)/c[2]))
        if y>y1-c[3]: lo=max(lo,a0+k[3]*(1-(y1-y)/c[3]))
        return lo,hi
    top=[];mid=[];bot=[]; Sg=[]
    def row(y,ins,o):
        yy=min(max(y,y0+ins),y1-ins); lo,hi=lim(yy); g=ins/r; return [bm.verts.new(surf(yy,lo+g+(hi-lo-2*g)*j/na,o)) for j in range(na+1)]
    T=[row(y,bev,off+th) for y in ys]; E=[row(y,0,off+th-bev) for y in ys]; B=[row(y,0,-.004) for y in ys]; n=len(ys)-1
    for i in range(n):
        for j in range(na): bm.faces.new((T[i][j],T[i][j+1],T[i+1][j+1],T[i+1][j]))
    def ring(Q): return Q[0]+[Q[i][-1] for i in range(1,n)]+Q[n][::-1]+[Q[i][0] for i in range(n-1,0,-1)]
    for A,Bb in ((T,E),(E,B)):
        a,b=ring(A),ring(Bb)
        for i in range(len(a)): bm.faces.new((a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]))
    add(bm,m)
    if bolts:
        for yy,aa in ((y0+.022+c[0]*.5,a0+.09+k[0]*.5),(y0+.022+c[1]*.5,a1-.09-k[1]*.5),(y1-.022-c[2]*.5,a1-.09-k[2]*.5),(y1-.022-c[3]*.5,a0+.09+k[3]*.5)):
            p=V(surf(yy,aa,off+th)); q=V(surf(yy,aa,off+th+.01)); bolt(p,q-p)
def vent(y,a,sy,sa,n=4,off=.024,m='arm2'): # решётка: рамка и планки
    p=V(surf(y,a,off)); nn=(V(surf(y,a,off+.02))-p).normalized(); t=(V(surf(y+.01,a,off))-V(surf(y-.01,a,off))); t=(t-nn*t.dot(nn)).normalized(); u=nn.cross(t); T=M((( u.x,t.x,nn.x,p.x),(u.y,t.y,nn.y,p.y),(u.z,t.z,nn.z,p.z),(0,0,0,1)))
    def bx(c,s,m,tilt=0,bv=.0018):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.transform(bm,matrix=T@M.Translation(c)@M.Rotation(tilt,4,'X')@M.Diagonal((*s,1)),verts=bm.verts); add(bm,m,bv,1)
    bx((0,0,-.004),(sa,sy,.010),'gap',0,0); fw=.007
    for s in (-1,1): bx((s*(sa/2),0,0),(fw,sy+fw,.016),m); bx((0,s*(sy/2),0),(sa+fw,fw,.016),m)
    for i in range(n): bx((0,-sy/2+sy*(i+.5)/n,0),(sa-.004,sy/n*.62,.0035),'steel',.7,0)
# верх: гребень, две створки, наплечники
plate(-.225,.115,-.36,.36,.018,.016,cut=(.05,.05,.04,.04)); plate(.140,.262,-.44,.44,.014,.014,cut=(.02,.02,.045,.045)); vent(.205,0,.044,.085,3,.030)
plate(-.300,-.240,-.55,.55,.012,.012,'arm2',cut=(.02,)*4,bolts=False)
box((0,-.055,.516),(.150,.200,.016),'arm2',bev=.004,ch=.030); box((0,-.055,.528),(.090,.130,.012),'arm',bev=.003,ch=.018)
for s in (1,-1):
    A=lambda a,b:(a,b) if s>0 else (-b,-a); C=lambda q:q if s>0 else (q[1],q[0],q[3],q[2])
    plate(-.265,.165,*A(.42,1.12),.020,.017,cut=C((.05,.02,.02,.06))) # наплечник
    plate(.150,.285,*A(.52,1.30),.010,.013,cut=C((.02,.03,.05,.02)),m='arm'); plate(-.21,.115,*A(1.24,1.86),.010,.013,cut=C((.03,.03,.03,.03)),m='arm2')
    plate(.120,.300,*A(1.42,2.10),.012,.014,cut=C((.03,.02,.05,.05))); vent(.215,s*1.76,.060,.052,4,.030)
    plate(-.290,.080,*A(1.98,2.62),.010,.013,cut=C((.05,.02,.02,.04))); vent(-.13,s*2.30,.105,.050,6,.028,'arm'); vent(-.22,s*1.55,.050,.060,4,.028,'arm')
    plate(.135,.322,*A(2.22,3.02),.010,.014,cut=C((.03,.03,.03,.05))); plate(.302,.326,*A(.10,1.35),.004,.010,'arm2',cut=(.006,)*4,bolts=False,bev=.003); plate(.306,.326,*A(1.45,2.12),.004,.010,'arm2',cut=(.006,)*4,bolts=False,bev=.003)
    plate(-.326,-.296,*A(.62,1.50),.006,.012,'arm',cut=(.008,)*4,bolts=False,bev=.003); plate(-.326,-.296,*A(1.62,2.55),.006,.012,'arm',cut=(.008,)*4,bolts=False,bev=.003)
    # антенна
    bx,by=s*.150,-.03; z0=surf(by,s*.70)[2]+.018; cyl((bx,by,z0-.02),(bx,by,z0+.022),.013,'steel',n=14); cyl((bx,by,z0+.022),(bx,by,z0+.030),.0095,'dark',n=12); cyl((bx,by,z0+.030),(bx,by,z0+.118),.0055,'dark',.0045,n=10); cyl((bx,by,z0+.114),(bx,by,z0+.124),.0066,'steel',n=10)
    # ручка-скоба на наплечнике
    p=[surf(.045,s*.93,.034),surf(.040,s*.93,.062),surf(.0,s*.93,.074),surf(-.040,s*.93,.062),surf(-.045,s*.93,.034)]; pipe(p,.0068,'steel')
    for y in (.045,-.045): q=V(surf(y,s*.93,.030)); w=V(surf(y,s*.93,.046)); cyl(q,w,.0115,'dark',n=12)
    # пилон к винту
    y=.09; cyl((s*.195,y,.25),(s*.262,y,.25),.034,'dark',n=20,bv=.004); box((s*.262,y,.25),(.062,.074,.050),'arm',bev=.005,ch=.012); cyl((s*.262,y+.034,.25),(s*.262,y+.045,.25),.016,'steel',n=16); cyl((s*.262,y+.043,.25),(s*.262,y+.048,.25),.008,'dark',n=6); cyl((s*.262,y-.034,.25),(s*.262,y-.045,.25),.016,'steel',n=16)
    pipe([(s*.205,y-.075,.215),(s*.250,y-.082,.205),(s*.290,y-.070,.222),(s*.315,y-.055,.232)],.0065,'rub'); pipe([(s*.205,y+.070,.285),(s*.245,y+.084,.296),(s*.290,y+.070,.285),(s*.318,y+.050,.275)],.0050,'rub')
    # кожух винта: гранёное кольцо, стыки, накладки, статор
    c=(s*.455,y,.25); O=.172; I=.138; h=.066; lathe([(I,-h+.012),(I+.008,-h),(O-.018,-h),(O,-h+.020),(O,h-.024),(O-.016,h),(I+.010,h),(I,h-.012)],c,(0,0,1),'arm',n=64,closed=True)
    lathe([(I+.002,h-.004),(I+.002,h+.007),(I+.014,h+.007),(I+.014,h-.004)],c,(0,0,1),'steel',n=64,closed=True); lathe([(O-.002,-.004),(O+.0032,-.004),(O+.0032,.004),(O-.002,.004)],c,(0,0,1),'dark',n=64,closed=True)
    for i in range(6):
        a=2*pi*i/6+pi/6; d=V((math.cos(a),math.sin(a),0)); q=V(c)+d*(O-.001); box(q,(.007,.030,.092),'arm2',rot=(0,0,a),bev=.002)
        for zz in (-.034,.034): bolt(q+d*.003+V((0,0,zz)),d,.0042)
    for i in range(4):
        a=2*pi*i/4+pi/4; d=V((math.cos(a),math.sin(a),0)); q=V(c)+d*.083+V((0,0,-.030)); box(q,(.116,.011,.026),'dark',rot=(.0,0,a),bev=.002)
    cyl((c[0],c[1],c[2]-.050),(c[0],c[1],c[2]+.036),.031,'arm2',n=24,bv=.005); lathe([(0,-.030),(.012,-.026),(.022,-.014),(.026,0)],(c[0],c[1],c[2]-.050),(0,0,1),'steel',n=20)
    d=V((s,0,0)); q=V(c)+d*(O+.001); box(q+V((0,0,.004)),(.007,.066,.046),'arm2',bev=.002,rot=(0,0,0))
    for yy in (-.026,.026):
        for zz in (-.014,.022): bolt(q+d*.003+V((0,yy,zz)),d,.0036)
    # нижняя дуга-полоз
    pipe([surf(.16,s*2.15,.014),(s*.205,.150,.105),(s*.170,.120,.058),(s*.120,.02,.046),(s*.120,-.09,.046),(s*.165,-.17,.062),(s*.185,-.195,.110),surf(-.20,s*2.2,.010)],.0080,'dark',sub=5)
# нос: стальное кольцо объектива с болтами
lathe([(.066,.050),(.070,.074),(.082,.080),(.098,.076),(.106,.060),(.112,.020),(.112,-.03),(.066,-.03)],(0,.326,.293),(0,1,0),'steel',n=56,closed=True); lathe([(.112,.004),(.124,.004),(.128,-.004),(.128,-.05),(.112,-.05)],(0,.326,.293),(0,1,0),'arm2',n=56,closed=True)
lathe([(0,.004),(.066,.004),(.066,.052),(.060,.052),(.058,.014),(0,.014)],(0,.326,.293),(0,1,0),'gap',n=40)
for i in range(8): a=2*pi*i/8+pi/8; bolt((math.cos(a)*.090,.404,.293+math.sin(a)*.090),(0,1,0),.0048,'dark')
# орудие под брюхом: короб, два ребристых ствола, шланги
box((0,.185,.100),(.150,.170,.070),'arm2',bev=.006,ch=.022); box((0,.200,.134),(.110,.130,.020),'arm',bev=.004,ch=.018); box((0,.09,.082),(.090,.120,.050),'dark',bev=.005,ch=.015)
for s in (1,-1):
    x=s*.036; cyl((x,.255,.096),(x,.300,.096),.0235,'dark',n=20,bv=.004); cyl((x,.29,.096),(x,.500,.096),.0125,'steel',n=18)
    for i in range(6): cyl((x,.306+i*.017,.096),(x,.315+i*.017,.096),.0185,'dark',n=18)
    lathe([(.0085,.0),(.0165,.0),(.0185,.005),(.0185,.034),(.0160,.040),(.0085,.040)],(x,.478,.096),(0,1,0),'dark',n=20,closed=True); cyl((x,.40,.096),(x,.503,.096),.0084,'gap',n=12)
    pipe([(s*.050,.13,.070),(s*.052,.150,.030),(s*.040,.200,.018),(s*.028,.245,.030),(s*.030,.262,.074)],.0078,'rub')
    for zz in (.082,.118): bolt((s*.0755,.16,zz),(s,0,0),.0042); bolt((s*.0755,.215,zz),(s,0,0),.0042)
    box((s*.079,.185,.100),(.012,.070,.030),'arm',bev=.003,ch=.004)
lathe([(.096,-.016),(.128,-.012),(.134,.0),(.134,.03),(.096,.03)],(0,-.328,.264),(0,1,0),'arm2',n=8,closed=True)
# корма: сопло с жалюзи, аккумулятор
lathe([(.058,-.050),(.066,-.060),(.082,-.058),(.092,-.044),(.096,.0),(.096,.05),(.058,.05)],(0,-.328,.264),(0,1,0),'steel',n=44,closed=True); lathe([(0,.0),(.060,.0),(.060,.02),(0,.02)],(0,-.345,.264),(0,1,0),'gap',n=32)
for i in range(7): z=-.045+i*.015; w=math.sqrt(max(.058**2-z*z,1e-6)); box((0,-.366,.264+z),(w*2,.014,.0035),'dark',rot=(.6,0,0),bev=.001)
for s in (1,-1): box((s*.120,-.285,.205),(.060,.070,.056),'arm2',rot=(0,0,s*.35),bev=.005,ch=.012); cyl((s*.128,-.322,.205),(s*.132,-.334,.205),.014,'steel',n=14)
box((0,-.10,.068),(.150,.220,.034),'arm',bev=.006,ch=.03); box((0,-.10,.050),(.090,.150,.020),'arm2',bev=.004,ch=.02)
for x in (-.055,.055):
    for y in (-.18,-.02): bolt((x,y,.051),(0,0,-1),.005)
v0=0; Vs=[];Fs=[];Cs=[];Ms=[]
for v,f,m in OB: c,me,ro=MT[m]; Vs.append(v); Fs.append(f+v0); v0+=len(v); Cs.append(np.tile(c,(len(v),1))); Ms.append(np.tile((me,ro),(len(v),1)))
v=np.concatenate(Vs); f=np.concatenate(Fs); a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); f=f[a>1e-10]
v[:,2]-=v[:,2].min(); print('дрон: вершин',len(v),'треугольников',len(f),'рамка',v.min(0).round(3),v.max(0).round(3)); np.savez(ROOT+'/work/ml/hi/drone.npz',v=v.astype('f4'),f=f.astype('i4'),c=np.concatenate(Cs).astype('f4'),mr=np.concatenate(Ms).astype('f4'),abs=1)
