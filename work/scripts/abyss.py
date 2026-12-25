"""Z9 «По ту сторону»: сухое дно океана, вода висит наверху. Центр x=-400. Игрок идёт с юга (кольцо) на север.
ребро-коридор y −38…−8 → чаша: слева разломленный ледокол «Вега» (замок A), справа грот (замок B), на севере базальтовая терраса (замок C)"""
import math,random,os
from mathutils import Vector,Matrix,Euler,noise
from kit import *; from furn import *
OX,OY=-400,0; CYAN=(.25,.8,1); AMBER=(1,.52,.16); GOLD=(1,.86,.62)
SUN=Vector((-.45,.30,.84)).normalized()
LA=(-23.5,14.5); LB=(29.0,16.0); LC=(0,37.0); TOPC=7.4; RING=(0,-51.5)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
N=lambda x,y,z,f:noise.noise(Vector((x*f,y*f,z)))
def cxw(y):
    t=ss(-13,6,y); w=(8.3+1.3*math.sin(y*.23+1))*(1-t)+37.5*t+2.2*N(y,0,3,.09)*t*3; c=2.0*math.sin((y+50)*.085)*(1-t)*ss(-46,-38,y)
    if y>34: w*=math.sqrt(max(0,1-((y-34)/20.5)**2))
    if y<-50: w*=math.sqrt(max(0,1-((-50-y)/8.0)**2))
    return c,w
def inside(x,y): # запас до обрыва, метры (приближённо)
    if y<-58 or y>54.5: return -1
    c,w=cxw(y); d=w-abs(x-c)
    if y>34: d=min(d,54.5-y+2)
    if y<-50: d=min(d,y+58)
    return d
def perim(step=1.0):
    ys=[-58+.0005]+[-58+8*(1-math.cos(i/24*math.pi/2)) for i in range(1,24)]+[-50+i*.5 for i in range(0,168)]+[34+20.5*math.sin(i/40*math.pi/2) for i in range(1,40)]+[54.4995]
    L=[];R=[]
    for y in ys: c,w=cxw(y); L.append(Vector((c-w,y))); R.append(Vector((c+w,y)))
    P=L+R[::-1]; P.append(P[0]); out=[P[0]]; acc=0
    for a,b in zip(P[:-1],P[1:]):
        d=(b-a).length
        while acc+d>=step and d>1e-9: t=(step-acc)/d; a=a.lerp(b,t); out.append(a.copy()); d=(b-a).length; acc=0
        acc+=d
    return out
# ходы в скалах: точки (x, y, высота оси над дном, радиус). Из них выходят твари, там темно, туда можно зайти
CAVES=dict(w=[(-5.2,-25,1.3,2.1),(-9.5,-25.6,1.3,1.9),(-13.2,-24.2,1.3,2.0),(-15,-20,1.5,2.8),(-15.4,-15,1.3,2.0),(-15.6,-10,1.3,1.9),(-14.4,-4.5,1.3,2.1)],
 e=[(6.6,-14.2,1.3,2.1),(11.5,-15,1.3,1.9),(15,-17.5,1.3,2.0),(17,-20.8,1.5,2.9)],
 l=[(-33,6.2,1.4,2.3),(-38.5,5.8,1.3,2.0),(-42,7.5,1.3,2.1),(-43.2,11,1.5,2.8)],
 g=[(32,16.8,1.4,2.2),(38,17.8,1.3,1.9),(42.5,15.8,1.5,2.7),(43,11.5,1.3,2.0),(40.2,8.6,1.3,1.9),(34.6,7.2,1.4,2.2)],
 n=[(-20.5,45.5,1.4,2.2),(-24,50.2,1.3,1.9),(-23,54.2,1.5,2.7)], m=[(20.5,46,1.4,2.2),(24.4,50,1.3,1.9),(22.6,54.2,1.5,2.7)])
DOOR=[[(29,16,1.5,3.0),(24,15.6,1.6,3.0),(19,15.2,1.8,3.3)],[(30.2,17.2,5,1.5),(30.8,17.8,12,2.1)]] # вход в грот и дыра в своде
def cave2(x,y): # запас внутри ходов в плане
    o=-9
    for P in CAVES.values():
        for (a,b) in zip(P[:-1],P[1:]): dx,dy=b[0]-a[0],b[1]-a[1]; t=min(1,max(0,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))); o=max(o,a[3]+(b[3]-a[3])*t-math.hypot(x-a[0]-dx*t,y-a[1]-dy*t))
    return o
def flat(x,y):
    k=1.0
    for (a,b,r0,r1) in ((*LA,5.5,12),(*LB,5,10),(*LC,12,17),(*RING,5,10)): k=min(k,ss(r0,r1,math.hypot(x-a,y-b)))
    return min(k,1) if y>-10 else k*(.25+.75*ss(1.5,6,abs(x)))
def H(x,y):
    h=noise.fractal(Vector((x*.04,y*.04,5.1)),.8,2.1,4)*1.7*flat(x,y); h+=N(x,y,2.2,.33)*.16+N(x,y,8,.9)*.05; d=inside(x,y); c=cave2(x,y) if d<6 else -9; h+=1.5*math.exp(-max(0,d)/1.5)*(.5+N(x,y,4,.3))*(1-ss(-1.6,.6,c)); return h
G=lambda x,y,z=0:Vector((OX+x,OY+y,z))
def terrain(Z):
    st=.6; nx=int(92/st); ny=int(118/st); X=[-46+i*st for i in range(nx+1)]; Y=[-60+j*st for j in range(ny+1)]; hh=[[H(x,y) for y in Y] for x in X]
    for i in range(nx):
        for j in range(ny):
            mx,my=(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2
            if inside(mx,my)>-2.6 or cave2(mx,my)>-1.2: Z.face([G(X[a],Y[b],hh[a][b]) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],'seabed',smooth=True)
ROCK={}
def rocks(Z):
    """утёсы, ходы и грот одной поверхностью"""
    import numpy as np; from rocksdf import fbm,perlin,ssn,smax,tubes,nets
    st=.70; org=np.array([-50.0,-63.0,-2.4]); X,Y,Zz=np.meshgrid(*[np.arange(o,e,st,dtype=np.float32) for o,e in zip(org,(50.01,61.5,27.5))],indexing='ij'); P=np.array([(p.x,p.y) for p in perim(.9)]); x2,y2=X[:,:,0],Y[:,:,0]; d2=np.full(x2.shape,1e9,np.float32)
    for (ax,ay),(bx,by) in zip(P[:-1],P[1:]): dx,dy=bx-ax,by-ay; t=np.clip(((x2-ax)*dx+(y2-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1); d2=np.minimum(d2,np.hypot(x2-ax-dx*t,y2-ay-dy*t))
    sg=np.array([[1 if inside(float(x2[i,0]),float(y2[0,j]))>0 and abs(x2[i,0]-cxw(float(y2[0,j]))[0])<cxw(float(y2[0,j]))[1] else -1 for j in range(x2.shape[1])] for i in range(x2.shape[0])],np.float32) if True else None
    d2=(d2*sg)[:,:,None]; k=ssn(-10,10,Y); Hc=(11.5+2.5*perlin(X*.05,Y*.05,X*0+1))*(1-k)+(19+7*perlin(X*.035,Y*.035,X*0+6))*k
    v=np.clip((Zz+1.6)/(Hc+1.6),0,1.4); out=.22*np.maximum(0,Zz)+3.5*np.maximum(0,v-.82)/.18
    d=fbm(X*.13,Y*.13,Zz*.13)*1.7+(1-np.abs(perlin(X*.32,Y*.32,Zz*.12))*2)**3*1.0+fbm(X*.7,Y*.7,Zz*.7,3)*.4; w=(Zz+.8*perlin(X*.2,Y*.2,Zz*.2)*3)/2.7; f=w-np.floor(w); f=np.where(f<.75,f/.75,1-(f-.75)/.25); d+=(f*f*(3-2*f)-.5)*.75
    e=np.clip((Zz+1.6)/2.2,0,1); dd=d*e*.95; dd=np.where(Zz<4,np.minimum(dd,out+.6),dd); o=d2+out-dd # воздух до стены
    o=smax(o,(Zz-Hc-.9*perlin(X*.3,Y*.3,Zz*.1)+.16*np.maximum(0,-d2-3))*.9,1.2) # верх плато
    gx,gy,gz=X-LB[0],Y-LB[1],(Zz+.9)*7.6/6.8; rr=np.sqrt(gx*gx+gy*gy+gz*gz); sh=np.abs(rr-8.5-1.2*fbm(X*.22,Y*.22,Zz*.22+5,3))-1.05+.35*fbm(X*.6+9,Y*.6,Zz*.6,3); o=np.minimum(o,sh) # грот: каменная чаша
    inn=tubes(X,Y,Zz,[[(x,y,z+H(x,y),r) for (x,y,z,r) in (q[1:-1] if k=='g' else q[1:])] for k,q in CAVES.items() if k in 'lgnm']); o=np.minimum(o,-(inn+1.9+.5*fbm(X*.45+7,Y*.45,Zz*.45,3))) # слой камня вокруг камер: иначе неровности утёса прорывают тонкую стенку
    n=.55*fbm(X*.35+3,Y*.35,Zz*.35,3)+.16*perlin(X*1.3,Y*1.3,Zz*1.3); o=smax(o,tubes(X,Y,Zz,[[(x,y,z+H(x,y),r) for (x,y,z,r) in q] for q in CAVES.values()])+n*.8,.5); o=smax(o,tubes(X,Y,Zz,DOOR)+n,.5)
    V,F=nets(o,org,st); ROCK.update(o=o,org=org,st=st); hh=np.array([H(float(a),float(b))-.55 for a,b in V[:,:2]]); up=V[:,2]>hh; ii=np.clip(((V[:,:2]-org[:2])/st).astype(int),0,np.array(x2.shape)-1); near=d2[ii[:,0],ii[:,1],0]>-(.22*np.maximum(0,V[:,2])+6.2)
    cv=np.array([cave2(float(a),float(b)) for a,b in V[:,:2]])>-3.5; ok=(up&(near|cv))[F]; F=F[ok.any(1)]; print('скалы: граней',len(F),flush=True); V[:,0]+=OX; b=Z.b; base=len(b.v); b.v.extend(map(tuple,V.tolist())); t=.4
    for q in F: b.f.append(tuple(int(i)+base for i in q)); b.m.append('basalt'); b.sm.append(True); b.uv.extend([(V[i][0]*t,V[i][1]*t) for i in q])
def surf(p,dirv,far=12,step=.12): # ближайшая скала по лучу (местные координаты)
    from rocksdf import probe
    p=Vector(p); d=Vector(dirv).normalized(); t=0
    while t<far:
        if probe(ROCK['o'],ROCK['org'],ROCK['st'],p+d*t)<0: return p+d*t
        t+=step
    return None
def cliffs(Z):
    P=perim(.95); n=len(P); rocks(Z)
    # невидимая стена: выше кромки не выбраться даже в прыжке
    for i in range(0,n-1,3):
        a,b=P[i],P[min(i+3,n-1)]; t=b-a
        if t.length<.2: continue
        u=t.normalized(); nn=Vector((u.y,-u.x)); c=Vector((0,min(max(a.y,-48),36))); nn=nn if nn.dot(c-a)>0 else -nn; M=Matrix.Translation(G(*((a+b)/2-nn*2.1),0))@Matrix.Rotation(math.atan2(u.y,u.x),4,'Z'); Z.col(-t.length/2-.3,-.3,3.0,t.length/2+.3,.3,46,'concrete',M,nav=False)
def hexcol(Z,x,y,r,z0,z1,rot=0,mat='basalt',tilt=0):
    a=[Vector((x+math.cos(rot+k*math.pi/3)*r,y+math.sin(rot+k*math.pi/3)*r)) for k in range(6)]; b=min(.09,r*.12); T=lambda p,q,z:G(x+(p.x-x)*q,y+(p.y-y)*q,z); sl=lambda p:tilt*((p.x-x)*math.cos(rot)+(p.y-y)*math.sin(rot)); n=max(1,int((z1-z0)/1.3)); jz=[z0+(z1-b-z0)*k/n for k in range(n+1)]; w=[1+.035*N(x,y,z*3.7,1.3) for z in jz]; w[-1]=1
    for k in range(6):
        p,q=a[k],a[(k+1)%6]
        for i in range(n): Z.face([T(p,w[i],jz[i]),T(q,w[i],jz[i]),T(q,w[i+1],jz[i+1]+(sl(q) if i==n-1 else 0)),T(p,w[i+1],jz[i+1]+(sl(p) if i==n-1 else 0))],mat)
        Z.face([T(p,1,z1-b+sl(p)),T(q,1,z1-b+sl(q)),T(q,1-b/r,z1+sl(q)),T(p,1-b/r,z1+sl(p))],mat)
    Z.face([T(p,1-b/r,z1+sl(p)) for p in a],mat)
def hexset(Z,L,r,mat='basalt',tilt=.04): # пучок столбов без невидимых внутренних стенок
    for x,y,h in L:
        nb=[q for a,b,q in L if 0<math.hypot(a-x,b-y)<r*1.85]; z0=min(nb)-.35 if len(nb)>=6 else min(-.6,H(x,y)-1.1); z0=max(z0,H(x,y)-1.1)
        if h>z0+.05: hexcol(Z,x,y,r*.985,z0,h,math.pi/6,mat,tilt=0 if tilt==0 else Z.rng.uniform(-tilt,tilt) if math.hypot(x-LC[0],y-LC[1])>4.3 else 0)
def hexgrid(x0,y0,R,r):
    dx=r*math.sqrt(3); k=int(R/r)+2
    for j in range(-k,k+1):
        for i in range(-k,k+1):
            x=x0+dx*(i+.5*(j%2)); y=y0+1.5*r*j
            if math.hypot(x-x0,y-y0)<=R: yield x,y
def terrace(Z):
    r=1.12; rn=Z.rng; L=[]
    for x,y in hexgrid(*LC,14.2,r):
        d=math.hypot(x-LC[0],y-LC[1]); j=N(x,y,5,.9)*.55
        h=TOPC if d<4.3 else 5.45+j if d<6.6 else 3.6+j if d<8.9 else 1.75+j*.9 if d<11.2 else .65+j*.7
        if d>12.6 and rn.random()<.45: continue
        if y>LC[1]+8 and rn.random()<.75: h=max(h,8.5+3.5*N(x,y,1,.4)+d*.35) # задняя стенка-орган
        L.append((x,y,h))
    hexset(Z,L,r,tilt=.03)
def organ(Z,x,y,R,r,h0,h1,seed=0): # пучок столбов у скал
    hexset(Z,[(a,b,H(a,b)+max(.25,h0+(h1-h0)*(1-math.hypot(a-x,b-y)/R)**1.2*(.6+.8*(N(a,b,seed,.7)+.5)))) for a,b in hexgrid(x,y,R,r)],r,tilt=.05)
def taper(Z,pts,r0,r1,mat,seg=10,flat_=1.0,bump=0,sd=0):
    """сужающаяся труба по точкам; flat_ — сплющивание поперёк плоскости изгиба"""
    P=[Vector(p) for p in pts]; n=len(P); b=Z.b; base=len(b.v); up=None
    for i,p in enumerate(P):
        d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); up=d.orthogonal() if up is None else up; up=(up-d*up.dot(d)).normalized(); c=d.cross(up); t=i/(n-1); r=r0+(r1-r0)*t
        for k in range(seg): an=2*math.pi*k/seg; q=p+(up*math.cos(an)*flat_+c*math.sin(an))*r; b.v.append(tuple(q+(q-p)*bump*noise.noise(q*1.7+Vector((sd,0,0)))))
    for i in range(n-1):
        for k in range(seg):
            q=(base+i*seg+k,base+i*seg+(k+1)%seg,base+(i+1)*seg+(k+1)%seg,base+(i+1)*seg+k); b.f.append(q); b.m.append(mat); b.sm.append(True); b.uv.extend([(k/seg,i*.3),((k+1)/seg,i*.3),((k+1)/seg,(i+1)*.3),(k/seg,(i+1)*.3)])
    for e,s in ((0,-1),(n-1,1)): ids=[base+e*seg+k for k in range(seg)]; Z.face([b.v[i] for i in (ids if s>0 else ids[::-1])],mat,smooth=True)
def vertebra(Z,M,q,sd=0):
    """позвонок: тело-катушка с вогнутыми торцами, остистый и два поперечных отростка. M — центр тела, X вдоль хребта, Z вверх; q — длина тела"""
    b=Z.b; W=lambda x,y,z:M@(Vector((x,y,z))*q)
    def grid(rows,rep=1.0): # ряды точек по кругу → гладкая поверхность
        n=len(rows[0]); s=len(b.v); [b.v.append(tuple(W(*(p+p*.05*noise.noise(p*3+Vector((sd*3.1,0,0))))))) for r_ in rows for p in r_]
        for j in range(len(rows)-1):
            for k in range(n): b.f.append((s+j*n+k,s+j*n+(k+1)%n,s+(j+1)*n+(k+1)%n,s+(j+1)*n+k)); b.m.append('bone'); b.sm.append(True); b.uv.extend([(k/n*rep,j*.11),((k+1)/n*rep,j*.11),((k+1)/n*rep,(j+1)*.11),(k/n*rep,(j+1)*.11)])
    N=18; grid([[Vector((x,math.sin(a)*r*1.06,-math.cos(a)*r)) for a in (2*math.pi*k/N for k in range(N))] for (x,r) in ((-.40,.01),(-.42,.20),(-.47,.37),(-.52,.46),(-.48,.55),(-.36,.52),(-.14,.41),(0,.385),(.14,.41),(.36,.52),(.48,.55),(.52,.46),(.47,.37),(.42,.20),(.40,.01))])
    def blade(P,wd,th,ax): # сплюснутый отросток: ширина вдоль хребта, толщина вдоль ax
        rows=[]
        for i,p in enumerate(P):
            for (s_,k) in (((.0,1),) if i<len(P)-1 else ((.0,1),(.05,.72),(.07,.02))): d=(Vector(P[i])-Vector(P[i-1])).normalized() if i else Vector((0,0,0)); rows.append([Vector(p)+d*s_+Vector((1,0,0))*math.cos(a)*wd[i]*k+ax*math.sin(a)*th[i]*k for a in (2*math.pi*j/12 for j in range(12))])
        d=(Vector(P[-1])-Vector(P[0])); grid(rows if Vector((1,0,0)).cross(ax).dot(d)>0 else [r_[::-1] for r_ in rows])
    blade([(.02,0,.36),(-.06,0,.62),(-.16,0,.95),(-.30,0,1.32),(-.42,0,1.62)],(.34,.25,.21,.23,.29),(.20,.12,.075,.07,.085),Vector((0,1,0)))
    for s in (-1,1):
        blade([(0,s*.34,.10),(-.04,s*.70,.22),(-.12,s*1.10,.20),(-.22,s*1.50,.06)],(.30,.22,.18,.24),(.19,.10,.07,.06),Vector((0,0,1)))
        blade([(.28,s*.20,.40),(.52,s*.26,.56),(.70,s*.27,.60)],(.12,.12,.10),(.10,.08,.05),Vector((0,1,0))) # суставные выступы вперёд
def ribs(Z):
    r=Z.rng; ys=[-37.5+i*2.9 for i in range(11)]
    sp=lambda y:(cxw(y)[0]*.8,8.9+.7*math.sin((y+38)/30*math.pi)-.05*max(0,y+14)) # хребет
    for i,y in enumerate(ys):
        x,z=sp(y); k=.82+.28*math.sin((i+1)/12*math.pi)
        for s in (-1,1):
            brk=(i,s) in ((2,1),(5,-1),(8,1)); W=6.3*k*r.uniform(.96,1.04); g=H(x+s*W*.80,y+.6); C=[Vector((x+s*.35,y,z-.1)),Vector((x+s*W*.75,y+.25,z+.9)),Vector((x+s*W*1.22,y+.7,z*.52)),Vector((x+s*W*.80,y+.9,g-1.0))]
            bz=lambda t:C[0]*(1-t)**3+C[1]*3*t*(1-t)**2+C[2]*3*t*t*(1-t)+C[3]*t**3; te=.42+.1*r.random() if brk else 1; pts=[bz(te*q/20) for q in range(21)]; taper(Z,[G(p.x,p.y,p.z) for p in pts],.40*k,.40*k-.16*te,'bone',11,.62,.35,i*3+s)
            if brk: # обломок лежит рядом
                p=Vector((x+s*W*.55,y+1.1)); a=r.uniform(.6,1.4); L=3.4; q=[p+Vector((math.cos(a),math.sin(a)))*L*(t-.5) for t in [j/9 for j in range(10)]]; taper(Z,[G(c.x,c.y,H(c.x,c.y)+.16+.22*math.sin(j/9*math.pi)) for j,c in enumerate(q)],.33,.24,'bone',10,.65,.35,i)
    y=-40.4
    while y<-7.2: # позвонки
        x,z=sp(y); x2,z2=sp(y+.4); vertebra(Z,Matrix.Translation(G(x,y,z+.1))@Matrix.Rotation(math.atan2(.4,x2-x),4,'Z')@Matrix.Rotation(-math.atan2(z2-z,.4),4,'Y')@Matrix.Rotation(r.uniform(-.08,.08),4,'X'),1.12,int(y*7))
        y+=1.32
def wreck(Z):
    from ship import Hull
    a=math.atan2(9.0,-24.0); A=math.degrees(a); M1=Matrix.Translation(G(-12.6,10.4,.0))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.radians(-4),4,'Y')@Matrix.Rotation(math.radians(5),4,'X'); bury=lambda x,y:H(x-OX,y-OY); r=Z.rng; i0=len(Z.b.f)
    # носовая часть: трюм с замком, переборка, тёмные отсеки внизу и на твиндеке, антресоль вдоль борта
    S=Hull(Z,M1,27,True,3,holes=((8.3,.56,1.35,1.75,1),(19.3,-.50,1.15,1.5,1),(5.4,-.80,1.7,.9),(12.4,.86,1.3,.8),(23.2,.72,.8,.7)),hatches=((8.4,-1.7,12.0,1.7),),dholes=((4.4,3.4,1.5,1.1),(14.6,-3.0,.9,1.2)),bury=bury)
    S.plating(); S.frames(); S.deck(); UB=16.0; TW=3.05; lo=-1.0
    dl=(-1.05,lo,.45,lo+2.25); du=(-4.05,TW,-2.36,TW+2.15); S.wall(UB,-3.0,S.zd(UB/27)-.05,(dl,du)); S.wall(21.6,-2.2,TW-.12,()); S.wall(24.6,TW-.4,S.zd(24.6/27)-.05,())
    S.slab(UB,21.6,lo,mat='checker'); S.slab(UB,24.6,TW,mat='hull_deck',hole=(18.6,-.8,20.2,.8)) # пол нижнего отсека и твиндек с проломом
    S.slab(6.2,UB,TW,y1=-2.35,mat='checker'); R=lambda u,y,z:M1@Vector((u,y,z))
    for u in (6.35,8.9,11.5,13.6): Z.cyl(R(u,-2.42,TW-.1),R(u,-2.42,-1.6),.075,'steel_yellow',8) # стойки антресоли
    Z.box(6.2,-2.42,TW-.26,UB,-2.30,TW-.02,'steel_yellow',.0,M=M1); us=[6.3+i*1.21 for i in range(9)]
    for u in us: Z.cyl(R(u,-2.36,TW),R(u,-2.36,TW+1.0),.024,'steel_yellow',7)
    for h in (.55,1.0): Z.tube([R(u,-2.36,TW+h) for u in us],.026,'steel_yellow',7)
    q0,q1=Vector((-.2,0,-.35)),Vector((6.25,0,TW)); L=(q1-q0).length; an=math.atan2(q1.z-q0.z,q1.x-q0.x); MR=M1@Matrix.Translation((q0.x,-3.35,q0.z))@Matrix.Rotation(-an,4,'Y') # сорванный настил — сходня наверх
    Z.box(0,-.85,-.10,L,.85,0,'checker',.0,M=MR); [Z.box(.35+i*.55,-.8,0,.41+i*.55,.8,.035,'steel_yellow',.0,M=MR) for i in range(int((L-.5)/.55))]; [Z.box(0,k-.05,-.24,L,k+.05,.05,'rust',.0,M=MR) for k in (-.88,.88)]; Z.cyl(R(3.2,-3.35,TW*.5-.25),R(3.2,-3.35,-1.2),.09,'rust',8)
    # лестница-трап из пролома вниз и ящики под ним
    for k in (-.28,.28): Z.cyl(R(20.1,k,lo),R(20.1,k,TW+.9),.03,'steel_yellow',7)
    for i in range(12): Z.cyl(R(20.1,-.28,lo+.3+i*.34),R(20.1,.28,lo+.3+i*.34),.018,'steel_yellow',6)
    for (y,z) in ((3.6,4.6),(-3.9,5.3),(3.9,5.2)): Z.tube([S.P((1.5+k*1.0)/27,(1 if y>0 else -1)*(.80 if z<5 else .90),.52)+Vector((0,0,-.06*math.sin(k*1.7)**2)) for k in range(14)],.075 if z<5 else .05,'insul' if z<5 else 'steel_red',9) # трубы по бортам
    Z.solid_from(i0,'metal')
    for (s_,v,sg) in ((.60,.80,1),(.60,-.80,-1)): # имя на скулах
        P=S.P; c=P(s_,v); u=(P(s_+.04,v)-P(s_-.04,v)).normalized(); w=(P(s_,v+.06*sg)-P(s_,v-.06*sg)).normalized(); n=u.cross(w); n=n if n.dot(c-(M1@Vector((s_*27,0,3))))>0 else -n; h=(w-u*w.dot(u)).normalized(); wd,hh=5.6,1.4; r_=u if u.cross(h).dot(n)>0 else -u; cols=16
        for i in range(cols):
            Q=[P(s_+q*wd/27*(1 if r_.dot(u)>0 else -1),v)+h*z_*hh+n*.10 for (q,z_) in ((i/cols-.5,-.5),((i+1)/cols-.5,-.5),((i+1)/cols-.5,.5),(i/cols-.5,.5))]; Z.decal_uv.append(('sign_vega',Q,[(i/cols,0),((i+1)/cols,0),((i+1)/cols,1),(i/cols,1)]))
    IN=lambda nm,u,y,z,q=0,sc=1,**k:Z.prop(nm,*R(u,y,z),A+q,sc,tilt=(5,-4),**k)
    for (nm,u,y,q) in (('wooden_crate_02',13.6,2.9,20),('wooden_military_crate',14.6,1.5,75),('plastic_crate_02',4.2,1.6,12),('barrel_03',5.2,3.0,60)): p=R(u,y,0); Z.prop(nm,p.x,p.y,H(p.x-OX,p.y-OY)-.03,A+q,1,tilt=(3,2))
    for (nm,u,y,q) in (('wooden_military_crate',17.2,2.4,10),('wooden_military_crate',18.4,2.6,80),('barrel_03',16.8,-2.6,0),('barrel_03',17.5,-2.9,40),('metal_jerrycan',20.8,1.0,30)): IN(nm,u,y,lo,q)
    for (nm,u,y,q) in (('wooden_crate_01',17.4,2.6,15),('plastic_crate_02',18.0,-2.9,50),('barrel_03',22.4,1.2,0),('wooden_military_crate',22.6,-1.2,20),('metal_jerrycan',9.4,-3.6,80)): IN(nm,u,y,TW,q)
    IN('ammo_box',8.0,-3.9,TW,30); IN('ammo_box',21.0,-1.6,TW,70)
    for (x,y,rr,k) in ((-28.0,11.6,1.3,12),(-19.0,17.8,1.0,8),(-16.4,9.6,.8,7)): growth(Z,*G(x,y,H(x,y)-.08),(0,0,1),rr,k); Z.light(*G(x,y,H(x,y)+rr*.8),CYAN,34*rr,.6,.6,rng=7)
    for (u,y,z,c_,w_,s_) in ((2.8,2.2,4.6,(.55,.70,1),190,2.4),(10.2,1.8,5.4,(1,.86,.66),190,2.0),(15.4,-1.7,4.9,AMBER,170,.25),(7.0,-4.0,5.6,AMBER,120,.25)): Z.light(*R(u,y,z),c_,w_,s_,s_*.6,rng=9)
    for (u,y,z) in ((15.86,-1.7,5.0),(6.6,-4.35,5.7)): Z.box(u-.07,y-.16,z-.10,u+.07,y+.16,z+.10,'em_amber',.02,M=M1)
    for (u,y,c_) in ((13,7.2,CYAN),(20,-6.2,(.6,.45,1)),(4,-7.0,(.6,.45,1))): p=R(u,y,0); z=H(p.x-OX,p.y-OY); growth(Z,p.x,p.y,z-.08,(0,0,1),.9,8); Z.light(p.x,p.y,z+1.1,c_,150,1,1,rng=8) # снаружи у бортов: чёрных стен не остаётся
    for (u0,u1,w0,w1,z0,z1,sf) in ((16.05,20.2,-4.2,4.2,-2.5,6.2,(.1,.1,.1,.1)),(20.2,24.5,-3.0,3.0,-1.5,7.6,(.1,.1,.1,.1))): Z.dark(u0,w0,z0,u1,w1,z1,sf,yaw=A,c=G(-12.6,10.4)[:2])
    SHIP.update(R=R,lo=lo,TW=TW,A=A)
    # корма: завалена на борт, внутри тёмный трюм
    A2=152; M2=Matrix.Translation(G(-15.5,33.0,.2))@Matrix.Rotation(math.radians(A2),4,'Z')@Matrix.Rotation(math.radians(5),4,'Y')@Matrix.Rotation(math.radians(-13),4,'X'); i0=len(Z.b.f); Q=lambda u,y,z:M2@Vector((u,y,z)); S2=Hull(Z,M2,17,False,11,holes=((10.2,.52,1.2,1.6,1),(6.3,-.70,1.4,1.0),(13.4,.80,.9,.7)),dholes=((4.4,-2.0,1.2,1.6),),bury=bury); S2.plating(); S2.frames(); S2.deck()
    T=6.3
    for (x0,y0,z0,x1,y1,z1) in ((5.2,-3.6,T,13.0,3.6,T+2.6),(6.2,-3.1,T+2.6,11.8,3.1,T+5.0),(7.2,-2.6,T+5.0,10.6,2.6,T+7.2)):
        Z.box(x0,y0,z0,x1,y1,z1,'hull_white',.05,M=M2); Z.box(x0-.12,y0-.12,z1-.06,x1+.12,y1+.12,z1+.06,'rust',.02,M=M2); nw=int((y1-y0)/1.0)
        for k in range(nw): y=y0+(y1-y0)*(k+.5)/nw; Z.box(x0-.03,y-.32,z0+1.1,x0+.02,y+.32,z0+1.8,'lens_dark',.0,M=M2); Z.box(x0-.05,y-.38,z0+1.04,x0-.01,y+.38,z0+1.10,'rust',0,M=M2)
        nw=int((x1-x0)/1.3)
        for k in range(nw):
            for sg in (-1,1): x=x0+(x1-x0)*(k+.5)/nw; Z.box(x-.32,sg*y1-.03,z0+1.1,x+.32,sg*y1+.03,z0+1.8,'lens_dark',.0,M=M2)
    Z.cyl(Q(12.6,0,T+2.4),Q(13.1,0,T+6.2),.95,'hull_red',20,r1=.8); Z.cyl(Q(13.02,0,T+5.6),Q(13.1,0,T+6.25),.86,'black',20); Z.cyl(Q(8.4,0,T+7.0),Q(8.2,0,T+12.2),.13,'rust',10,r1=.06); [Z.cyl(Q(8.3,-1.6+.2*k,T+9.2+k),Q(8.3,1.6-.2*k,T+9.2+k),.045,'rust',6) for k in range(3)]
    c=Q(17.2,0,-1.3); Z.cyl(Q(15.4,0,-1.2),Q(17.7,0,-1.35),.34,'rust',14,r1=.2)
    for k in range(4):
        an=k*math.pi/2+.5; q=M2.to_3x3(); d=q@Vector((0,math.cos(an),math.sin(an))); t=q@Vector((.55,-math.sin(an),math.cos(an))).normalized(); pr=[(.2,.18),(.7,.55),(1.25,.72),(1.7,.45),(1.9,.05)]
        for (r0,w0),(r1,w1) in zip(pr[:-1],pr[1:]): f=[c+d*r0-t*w0,c+d*r0+t*w0,c+d*r1+t*w1,c+d*r1-t*w1]; Z.face(f,'copper'); Z.face([p+q@Vector((.05,0,0)) for p in f[::-1]],'copper')
    # машина в трюме: блок с цилиндрами, за ним темнота
    Z.box(8.6,-1.9,-2.2,13.4,-.1,1.5,'steel_green',.06,M=M2); [Z.cyl(Q(9.2+k*.95,-1.0,1.5),Q(9.2+k*.95,-1.0,2.15),.33,'steel_dark',14) for k in range(5)]; Z.pipe([Q(9.2,-1.0,2.1),Q(9.2,-1.0,2.7),Q(13.0,-1.0,2.7),Q(13.0,-1.0,6.0)],.14,'rust',10,1.4); Z.box(8.3,-2.1,-2.3,13.7,.1,-.35,'conc_dirty',.03,M=M2)
    Z.solid_from(i0,'metal')
    for (u,y,q_) in ((5.4,2.2,10),(6.4,2.6,50),(14.6,1.9,0)): p=Q(u,y,0); Z.prop('barrel_03' if u!=6.4 else 'wooden_crate_02',p.x,p.y,H(p.x-OX,p.y-OY)-.03,A2+q_)
    Z.dark(3.6,-4.7,-3,16.4,4.7,6.0,(3.0,.1,.1,.1),yaw=A2,c=G(-15.5,33.0)[:2]); p=Q(3,-7.2,0); z=H(p.x-OX,p.y-OY); growth(Z,p.x,p.y,z-.1,(0,0,1),1.0,9); Z.light(p.x,p.y,z+1.2,(.6,.45,1),150,1,1,rng=8); SHIP.update(Q=Q)
SHIP={}
def grotto(Z):
    cx,cy=LB; r=Z.rng; C=Vector((cx,cy,1.9)); k=0; n=0
    while k<17 and n<200: # друза: каждый кристалл сидит на своём месте скалы
        n+=1; a=r.uniform(0,6.283); t=r.uniform(-.05,1.0); d=Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t))); p=surf(C,d,11)
        if p is None or p.z<H(p.x,p.y)+.1: continue
        k+=1; rr=r.uniform(.55,1.35)
        for i in range(r.randint(6,11)):
            e=(d+Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*rr*.055).normalized(); q=surf(C,e,11)
            if q is None or (q-p).length>rr*1.5: continue
            ln=r.uniform(.3,1.0)*rr*(1.15-min(1,(q-p).length/rr)*.6); w=ln*r.uniform(.12,.2); ax=(-e+Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*.3).normalized(); q=G(q.x,q.y,q.z)+e*.12; Z.cyl(q-ax*.35,q+ax*ln*.72,w,'crystal',6,r1=w*.85,caps=False,smooth=False); Z.cyl(q+ax*ln*.72,q+ax*ln,w*.85,'crystal',6,r1=.004,caps=False,smooth=False)
    for (a,t,c_) in ((.9,.5,CYAN),(2.0,.35,(.55,.5,1)),(4.4,.4,CYAN),(5.4,.7,CYAN)):
        d=Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t))); p=surf(C,d,11) or C+d*6; q=p-d*1.3; Z.light(*G(q.x,q.y,q.z),c_,85,.9,.9,rng=9)
def claws(Z,x,y,z,R=1.55,n=5,h=3.1): # костяные когти замка
    for k in range(n):
        a=2*math.pi*k/n+.3; d=Vector((math.cos(a),math.sin(a),0)); p=[G(x,y,z)+d*(R*q)+Vector((0,0,w)) for q,w in ((1.0,-.5),(1.28,.45),(1.36,1.15),(1.18,1.9),(.80,2.55),(.42,h))]; pts=[]
        for i in range(len(p)-1): pts+= [p[i].lerp(p[i+1],t/3) for t in range(3)]
        pts.append(p[-1]); taper(Z,pts,.27,.05,'bone',9,.75,.2,k)
    for k in range(6): a=2*math.pi*k/6; hexcol(Z,x+math.cos(a)*.62*math.sqrt(3)/1.02,y+math.sin(a)*.62*math.sqrt(3)/1.02,.61,z-1.0,z+.10+.10*(k%3),math.pi/6+0)
    hexcol(Z,x,y,.61,z-1.0,z+.42,math.pi/6)
def ring(Z):
    x0,y0=RING; r=Z.rng; R=3.5; cz=3.15; n=40
    for k in range(n): # тор из сросшихся глыб
        a=2*math.pi*k/n; q=G(x0+math.cos(a)*(R+.45),y0+.0,cz+math.sin(a)*(R+.45))
        if q.z<-.9: continue
        s=.62+.22*r.random(); Z.rock(q,(s*.95,s*(1.05+.3*r.random()),s*.95),'basalt',seed=k,nu=12,nv=8,amp=.45)
    for k in range(9):
        a=2*math.pi*(k+.5)/9-.35; d=Vector((math.cos(a),0,math.sin(a))); p=G(x0,y0,cz)+d*(R+.9)
        if p.z<.4: continue
        taper(Z,[p-d*.3,p+d*.35+Vector((0,.45,0)),p+d*.25+Vector((0,1.15,0)),p-d*.35+Vector((0,1.7,0))],.34,.05,'bone',9,.7,.25,k); growth(Z,*(p-d*.5+Vector((0,.55,0))),(-d.x*.3,1,-d.z*.3),.5,5)
    for s in (-1,1): Z.light(*G(x0+s*2.6,y0+1.4,1.0),CYAN,46,.7,.7,rng=8)
    for (dx,dy,q) in ((-5.6,1.6,1.3),(5.7,1.2,1.5),(-6.4,-1.6,1.9),(6.2,-2.2,1.8)): Z.rock(G(x0+dx,y0+dy,H(x0+dx,y0+dy)+q*.2),(q,q*.9,q*.8),'basalt',seed=int(dx*9),amp=.5)
def smoker(Z,x,y,h,k):
    z=H(x,y); r=Z.rng; pts=[G(x+.12*math.sin(t*7+k)*t,y+.12*math.cos(t*5+k)*t,z-.4+(h+.4)*t) for t in [i/9 for i in range(10)]]; taper(Z,pts,.62+.1*h*.5,.20,'basalt',11,1,.95,k); p=pts[-1]; Z.cyl(p-Vector((0,0,.03)),p+Vector((0,0,.015)),.155,'em_amber',10)
    for j in range(3): a=r.random()*6.28; q=r.uniform(.7,1.1); hh=h*r.uniform(.25,.6); taper(Z,[G(x+math.cos(a)*q,y+math.sin(a)*q,z-.3+(hh+.3)*t+0) for t in (0,.3,.6,1)],.34,.13,'basalt',9,1,.9,k*5+j)
    Z.ent('vent9',OX+x,OY+y,p.z+.1); Z.light(p.x,p.y,p.z+.35,AMBER,60,.35,.35,rng=6)
def z9():
    Z=Zone('Z9'); r=Z.rng; Z.decal_uv=[]
    i0=len(Z.b.f); terrain(Z); Z.solid_from(i0,'snow'); i0=len(Z.b.f); cliffs(Z); Z.solid_from(i0,'concrete')
    i0=len(Z.b.f); terrace(Z)
    for (x,y,R,s,h0,h1,k) in ((-34.5,-1.5,4.6,.95,1,9.5,1),(33.5,0.5,4.4,.9,1,8,2),(-7.0,-32.5,2.0,.55,.4,4.6,3),(9.4,-21.5,2.2,.6,.4,5.2,4),(36.6,30.5,4.8,1.0,1,11,5),(-36.5,27.5,3.4,.9,1,7,6),(15.8,27.0,2.7,.7,.4,3.2,7),(14.5,-1.0,1.9,.6,.3,2.4,8),(-6.2,20.5,1.8,.6,.3,2.0,9),(-8.0,-46.5,1.7,.5,.3,3.4,10),(20.5,38.5,3.3,.9,1,8,11)): organ(Z,x,y,R,s,h0,h1,k)
    ring(Z); grotto(Z)
    for i in range(26): # валуны
        for _ in range(40):
            x,y=r.uniform(-40,40),r.uniform(-48,50); d=inside(x,y)
            if 1.0<d<6 and cave2(x,y)<-2.2 and all(math.hypot(x-a,y-b)>q for a,b,q in ((*LA,11),(*LB,10),(*LC,15),(*RING,8))) and (y>-6 or abs(x-cxw(y)[0])>5.2): break
        s=r.uniform(.5,1.9) if y>-6 else r.uniform(.35,.9); Z.rock(G(x,y,H(x,y)+s*.18),(s*1.15,s,s*.78),'basalt',seed=i+20,nu=18,nv=11,amp=.5)
    Z.solid_from(i0,'concrete')
    i0=len(Z.b.f); ribs(Z)
    for (x,y,z) in ((*LA,H(*LA)),(*LB,H(*LB)),(*LC,TOPC)): claws(Z,x,y,z)
    Z.solid_from(i0,'wood')
    wreck(Z)
    if os.path.exists(ROOT+'/work/models/skull/skull.gltf'): Z.prop('skull',OX+10.8,OY+5.6,H(10.8,5.6)-.75,148,1.0,col='mesh',surf='wood',tilt=(-4,7))
    # кораллы
    for i in range(46):
        for _ in range(60):
            x,y=r.uniform(-38,38),r.uniform(-47,50); d=inside(x,y)
            if d>1.2 and cave2(x,y)<-1.8 and all(math.hypot(x-a,y-b)>q for a,b,q in ((*LA,10),(*LB,9.5),(*LC,13.5),(*RING,6),(10.8,5.6,8),(-22,36.5,11))) and (y>-7 or abs(x-cxw(y)[0])>4.2) and (abs(x)>3.5 or y>0): break
        k='coral_b' if i%3 else 'coral_a'; sc=r.uniform(.45,1.25)*(1 if i%7 else 1.7)
        if os.path.exists(ROOT+f'/work/models/{k}/{k}.gltf'): Z.prop(k,OX+x,OY+y,H(x,y)-.07*sc,r.uniform(0,360),sc,col='box' if sc>.9 else None,surf='concrete',tilt=(r.uniform(-7,7),r.uniform(-7,7)))
        if i%5==0: Z.light(*G(x,y,H(x,y)+1.0*sc),AMBER if k=='coral_b' else (.8,.4,1),20,.4,.4,rng=5)
    for k,(x,y,h) in enumerate(((12.5,14.5,2.6),(15.2,19.8,3.4),(-4.5,12.5,2.2),(6.0,20.6,1.8),(-30.5,31.5,3.2),(24.6,-1.2,2.7),(-7.6,-3.8,1.9),(22.8,31.4,3.0),(-6.3,-33.6,1.6),(33.4,24.5,2.2))): i0=len(Z.b.f); smoker(Z,x,y,h,k); Z.solid_from(i0,'concrete')
    for (x,y,rr,k) in ((-6.4,-41,1.0,9),(6.1,-31,1.2,9),(-5.6,-18,.9,8),(5.2,-9,1.1,9),(18.6,8.4,1.0,8),(2.6,9.8,.8,7),(-10.6,24.8,1.3,10),(9.6,46.4,1.6,11),(-11.8,44.6,1.4,10),(26,26,1.1,9),(-34.2,3.4,1.2,10),(31.4,11.2,.9,8),(-13.0,-2.4,.8,7),(8.6,-11.6,.8,7)): z=H(x,y); growth(Z,*G(x,y,z-.08),(0,0,1),rr,k); Z.light(*G(x,y,z+rr*.9),CYAN,40*rr,.6,.6,rng=8)
    for k in range(5): a=k*1.3; growth(Z,*G(LC[0]+math.cos(a)*3.4,LC[1]+math.sin(a)*3.4,TOPC-.05),(math.cos(a)*.4,math.sin(a)*.4,1),.5,5)
    Z.light(*G(*LC,TOPC+2.6),CYAN,110,1,1,rng=11); Z.light(*G(*LA,3.0),CYAN,60,1,1,rng=9)
    i0=len(Z.b.f)
    for k in range(13): # цепочка полузасыпанных позвонков через чашу
        V_=lambda t:(-31+t*27+2*math.sin(t*5),-6.5+t*9.5*math.sin(t*2.2)-1.5); t=k/12; x,y=V_(t); x2,y2=V_(t+.03); q=1.15*(1-.45*t); z=H(x,y); h=math.atan2(y2-y,x2-x)
        vertebra(Z,Matrix.Translation(G(x,y,z+.16*q))@Matrix.Rotation(h+r.uniform(-.25,.25),4,'Z')@Matrix.Rotation(r.uniform(-.14,.14),4,'Y')@Matrix.Rotation((r.uniform(-.25,.25) if k%4 else r.choice((-1,1))*r.uniform(.9,1.3)),4,'X'),q,k+60)
    Z.solid_from(i0,'wood')
    for k in range(20): # листы и трубы, вырванные из корпуса
        x,y=-9+r.gauss(0,5),14+r.gauss(0,6)
        if math.hypot(x-LC[0],y-LC[1])<15: continue
        z=H(x,y); M=Matrix.Translation(G(x,y,z-.05))@Euler((r.uniform(-.25,.25),r.uniform(-.25,.25),r.uniform(0,6.28))).to_matrix().to_4x4()
        if k%3: Z.box(-r.uniform(.4,1.1),-r.uniform(.3,.7),0,r.uniform(.4,1.1),r.uniform(.3,.7),.035,r.choice(['rust','hull_red','hull_dark']),M=M)
        else: L=r.uniform(.8,2.2); Z.cyl(M@Vector((-L,0,.08)),M@Vector((L,0,.08)),r.uniform(.05,.12),'rust',10)
    q0=(.1,.1,.1,.1)
    for (x0,y0,x1,y1,sf) in ((-20,-28,-11.2,-10.5,(1.2,2.4,1.2,2.4)),(13.9,-24.6,22,-17.6,q0),(11.9,-18.2,20,-12.5,(2.4,.1,.1,.1)),(-49,3,-40.6,16,(1.2,2.4,1.2,1.2)),(40.0,7.4,48,20.5,(2.2,1.2,1.2,1.2)),(-29,52.0,-19.9,60,(1.2,.1,2.2,1.2)),(18,51.2,29,60,(1.2,1.2,2.2,1.2))): Z.dark(OX+x0,OY+y0,-2.5,OX+x1,OY+y1,5.2,sf)
    # группа Седова
    for (x,y,q,k) in ((-3.1,-9.2,40,'sci'),(5.6,1.2,-70,'guard'),(-19.6,12.0,110,'sci'),(24.2,12.4,200,'guard')): Z.ent('corpse',OX+x,OY+y,H(x,y)+.02,q,kind=k)
    for (x,y,q,nm) in ((-4.2,-8.0,15,'wooden_military_crate'),(-4.6,-8.7,60,'plastic_crate_02'),(6.7,2.4,-20,'wooden_military_crate'),(25.3,11.2,30,'plastic_crate_01')): Z.prop(nm,OX+x,OY+y,H(x,y)-.02,q)
    Z.ent('tape',OX-21.4,OY+18.5,H(-21.6,18.6)+.62,200,id='log5')
    for (k,x,y,rs) in (('medkit',-2.4,-8.6,0),('cells',-3.6,-10.2,0),('ammo_shotgun',5.0,2.3,0),('ammo_pistol',4.4,.9,0),('battery',6.4,.6,0),('grenade',4.8,3.2,0),('medkit',-18.4,13.4,50),('cells',-20.8,10.6,60),('ammo_shotgun',-22.6,19.2,60),('medkit',24.8,18.8,50),('ammo_shotgun',25.6,13.8,60),('battery',23.6,14.4,60),('ammo_pistol',26.0,20.2,60),('medkit',-9.5,28.5,45),('cells',9.0,28.0,45),('ammo_shotgun',12.4,36.0,45),('battery',-12.8,37.0,45)): Z.ent('pickup',OX+x,OY+y,H(x,y)+.03,kind=k,respawn=rs)
    Z.ent('start9',OX+RING[0],OY+RING[1]+4.2,H(RING[0],RING[1]+4.2)+.05); Z.ent('gate',OX+RING[0],OY+RING[1],3.15,r=3.55)
    for k,(x,y,z) in enumerate(((*LA,H(*LA)),(*LB,H(*LB)),(*LC,TOPC))): Z.ent('lock',OX+x,OY+y,z+.42,k=k)
    # в ходах и отсеках: припасы и последний след отряда
    R,Q,lo,TW=SHIP['R'],SHIP['Q'],SHIP['lo'],SHIP['TW']; at=lambda p,dz=.05:(p.x,p.y,p.z+dz); gr=lambda x,y,dz=.05:(OX+x,OY+y,H(x,y)+dz)
    for (k,c,rs) in (('ammo_shotgun',gr(-14.2,-21.4),60),('battery',gr(-16.6,-19.0),0),('medkit',gr(18.4,-21.6),60),('grenade',gr(16.2,-22.6),0),('cells',gr(-43.6,12.2),60),('ammo_pistol',gr(-42.0,11.6),50),('medkit',gr(43.4,14.2),60),('ammo_shotgun',gr(41.6,16.8),60),('battery',gr(-22.4,55.2),0),('ammo_shotgun',gr(23.4,55.0),50),
        ('medkit',at(R(18.8,-1.6,lo)),50),('ammo_shotgun',at(R(20.4,1.9,lo)),50),('battery',at(R(22.4,-.2,TW)),0),('cells',at(R(19.4,2.4,TW)),50),('grenade',at(R(10.6,-3.7,TW)),60),('ammo_pistol',at(R(13.8,-3.7,TW)),50)): Z.ent('pickup',*c,kind=k,respawn=rs)
    q=Q(12.2,1.9,0); Z.ent('pickup',*gr(q.x-OX,q.y-OY),kind='cells',respawn=50); q=Q(14.4,.9,0); Z.ent('pickup',*gr(q.x-OX,q.y-OY),kind='medkit',respawn=60)
    for (x,y,q,k) in ((-13.6,-19.4,60,'sci'),(16.4,-19.2,-30,'guard')): Z.ent('corpse',*gr(x,y,.02),q,kind=k)
    # логова: откуда выходят твари. Игра берёт то, которого игрок сейчас не видит
    q=Q(14.2,.6,0); D=dict(w=gr(-15.4,-19.4,.1),wn=gr(-15.5,-12.6,.1),e=gr(17.4,-21.4,.1),l=gr(-43.4,11.8,.1),g=gr(42.8,14.6,.1),gs=gr(42.4,10.4,.1),n=gr(-23,54.8,.1),m=gr(22.6,54.8,.1),bow=at(R(20.2,-1.0,lo),.1),up=at(R(23.4,.4,TW),.1),st=gr(q.x-OX,q.y-OY,.1))
    for i,c in D.items(): Z.den(i,*c)
    def sp(tr,L): [Z.ent('spawn',*D[ds.split()[0]],0,kind=k,trig=tr,dens=ds.split()) for (k,ds) in L]
    def sky(tr,L): [Z.ent('spawn',OX+x,OY+y,z,q,kind='skat',trig=tr,via='sky') for (x,y,z,q) in L] # скат падает из воды над головой
    Z.ent('trigger',OX+0,OY-34.5,2,s=[18,2,8],id='t9_ribs'); sp('t9_ribs',[('mite','w'),('mite','e'),('mite','w'),('mite','e'),('hound','e w')])
    Z.ent('trigger',OX+0,OY-6.0,3,s=[34,2,12],id='t9_field'); sky('t9_field',[(-9,17,7,180),(13,20,8,180)])
    sp('lk0_0',[('mite','bow l'),('hound','bow l'),('mite','l up'),('hound','l wn')]); sp('lk0_1',[('hound','bow up l'),('mite','up l'),('mite','bow l')]); sky('lk0_1',[(-10,14,6,90)]); sp('lk0_2',[('spitter','l st bow'),('hound','bow up l'),('mite','up l')])
    sp('lk1_0',[('spitter','g gs m'),('mite','g m'),('mite','gs m')]); sky('lk1_1',[(14,16,7,-90),(17,24,7,-90)]); sp('lk1_1',[('hound','g gs m')]); sp('lk1_2',[('spitter','gs m g'),('hound','g m'),('mite','m g')])
    sky('lk2_0',[(-10,30,10,0),(10,31,10,0)]); sp('lk2_0',[('mite','n st'),('mite','m st')]); sky('lk2_1',[(0,24,11,0),(-13,40,11,0),(13,40,11,0)]); sp('lk2_1',[('hound','st n m')]); sky('lk2_2',[(-8,27,10,0),(9,27,10,0)]); sp('lk2_2',[('hound','n m st'),('spitter','m n st')])
    sp('t9_run',[('hound','l wn st'),('hound','g gs m'),('mite','w wn'),('mite','e'),('mite','w e')])
    # солнце сквозь толщу воды и холодный отсвет
    m=SUN*170; Z.light(OX+m.x,OY+m.y,m.z,GOLD,168000,11,11,(math.degrees(math.acos(SUN.z)),0,math.degrees(math.atan2(m.x,-m.y))),rng=200,dyn=False)
    Z.light(*G(0,18,17),(1,.84,.62),700,1,1,rng=62) # для подвижных тел: рассеянный верхний свет
    return Z
