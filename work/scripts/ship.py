"""Разбитый корабль: обшивка с гладкими рваными краями, цельный набор (шпангоуты и стрингеры), палуба, переборки, отсеки.
Каждая деталь держится за соседнюю: висящих кусков нет."""
import math,random
from mathutils import Vector,Matrix,noise
nz1=lambda *a:noise.noise(Vector(a))
def msq(c,g):
    """клетка с полем в углах → многоугольник, где поле > 0; вершины (точка, на срезе ли)"""
    out=[]
    for k in range(4):
        a,b=c[k],c[(k+1)%4]; ga,gb=g[k],g[(k+1)%4]
        if ga>0: out.append((a,False))
        if (ga>0)!=(gb>0): t=ga/(ga-gb); out.append(((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),True))
    return out
def clip(q,f):
    """разрезать многоугольник [(точка, на срезе)] линией f=0 → (часть f>0, часть f<0)"""
    A,B=[],[]; n=len(q)
    for k in range(n):
        (a,ca),(b,cb)=q[k],q[(k+1)%n]; fa,fb=f(a),f(b); (A if fa>0 else B).append((a,ca))
        if (fa>0)!=(fb>0): t=fa/(fa-fb); p=((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),ca and cb); A.append(p); B.append(p)
    return [w for w in (A,B) if len(w)>2]
class Hull:
    """s=0 — излом, s=1 — нос (tip) или транец; ось +x, z=0 — ватерлиния грунта. holes: (u,v,a,b[,cut]) — пробоины: место вдоль корпуса в метрах, v −1…1 по обводу, полуоси в метрах; cut — проём без набора"""
    def __init__(s,Z,M,L,tip,seed,D=6.3,Bm=5.3,holes=(),hatches=(),dholes=(),bury=None):
        s.Z,s.M,s.L,s.tip,s.seed,s.D,s.Bm,s.holes,s.hatches,s.dholes,s.bury=Z,M,L,tip,seed,D,Bm,holes,hatches,dholes,bury; s.R=M.to_3x3()
    def bw(s,t): return s.Bm*(1-max(0,(t-.30)/.70)**2.0) if s.tip else s.Bm*(1-.22*t**3)
    def zk(s,t): return -3.1+(6.6*max(0,(t-.55)/.45)**2.2 if s.tip else 1.6*t**3)
    def zd(s,t): return s.D+(1.5*t*t if s.tip else 0)
    def yd(s,t): return s.bw(t)*(1+(.16 if s.tip else .05)*(.4+t)) # полуширина палубы
    def xd(s,t): return t*s.L+(1.9*t**3 if s.tip else 0)
    def loc(s,t,v,off=0):
        nb,nv=7,16; a=abs(v); sg=1 if v>=0 else -1; B=s.bw(t); K=s.zk(t); T=s.zd(t); hb=min(3.6,(T-K)*.42)
        if a<nb/nv: q=a/(nb/nv)*math.pi/2; y=B*math.sin(q)**.72; z=K+hb*(1-max(0,math.cos(q))**.72); w=q/(math.pi/2)
        else: w=(a-nb/nv)/(1-nb/nv); z=K+hb+(T-K-hb)*w; y=B*(1+(.16 if s.tip else .05)*w*w*(.4+t)); w=1
        x=t*s.L+(1.9*max(0,(z-K)/(T-K))*t**3 if s.tip else -.5*t**4*(1-(z-K)/(T-K))); c=Vector((x,sg*y,z))
        if off: n=Vector((0,-sg*min(1,y/.6),.25*(1-w))); c+=n.normalized()*off if n.length>.01 else Vector((0,0,off))
        return c
    def P(s,t,v,off=0): return s.M@s.loc(t,v,off)
    def field(s,t,v): # >0 — обшивка есть, метры до края
        u=t*s.L; g=u-(2.0+1.5*nz1(v*3.1,s.seed,1)+.7*nz1(v*9,s.seed,4)+.25*nz1(v*27,s.seed,2)+1.3*abs(v)**4)
        for h in s.holes:
            a,b=h[2],h[3]; dx,dy=(u-h[0])/a,(v-h[1])*9.6/b; r=math.hypot(dx,dy); an=math.atan2(dy,dx); r*=1+.22*nz1(math.cos(an)*1.6,math.sin(an)*1.6,h[0])+.10*nz1(math.cos(an)*5,math.sin(an)*5,h[0]); g=min(g,(r-1)*min(a,b))
        return g
    def cutaway(s,u,v): # проём, где набор срезан вместе с обшивкой
        return any(len(h)>4 and h[4] and math.hypot((u-h[0])/(h[2]+.1),(v-h[1])*9.6/(h[3]+.1))<1 for h in s.holes)
    def deep(s,p): return s.bury is not None and p.z<s.bury(p.x,p.y)-.7
    def plating(s):
        Z=s.Z; ns=int(s.L/.34); nv=72; V=lambda j:2*j/nv-1; G=[[s.field(i/ns,V(j)) for j in range(nv+1)] for i in range(ns+1)]; tl=.36; curl=lambda t,v,g:.30*math.exp(-max(0,g)/.22)*nz1(t*s.L*.9,v*7,s.seed+3) if g<1 else 0
        for i in range(ns):
            for j in range(nv):
                q=msq([(i/ns,V(j)),((i+1)/ns,V(j)),((i+1)/ns,V(j+1)),(i/ns,V(j+1))],[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]])
                if len(q)<3: continue
                for q in clip(q,lambda p:s.loc(*p).z-1.7):
                    pr=[p for p,_ in q]; gg=[max(0,s.field(*p)) for p in pr]; o=[s.P(p[0],p[1],curl(*p,g)) for p,g in zip(pr,gg)]
                    if all(s.deep(p) for p in o): continue
                    n=[s.P(p[0],p[1],.10+curl(*p,g)) for p,g in zip(pr,gg)]; uv=[(p[0]*s.L*tl,p[1]*9*.55*tl*1.8) for p in pr]; zz=sum(s.loc(*p).z for p in pr)/len(pr); m='hull_red' if zz<1.7 else 'hull_dark'
                    Z.face(o[::-1],m,uv[::-1],smooth=True); Z.face(n,'rust',uv,smooth=True)
                    for k in range(len(q)):
                        a,b=k,(k+1)%len(q)
                        if q[a][1] and q[b][1] and (o[a]-o[b]).length>.004: Z.face([o[a],o[b],n[b],n[a]],'rust')
        if not s.tip: # транец
            N=40; rim=[s.P(1,2*j/N-1) for j in range(N+1)]; c=sum(rim,Vector())/len(rim); [ (Z.face([c,rim[j],rim[j+1]],'hull_dark'),Z.face([c+s.R@Vector((-.1,0,0)),rim[j+1]+s.R@Vector((-.1,0,0)),rim[j]+s.R@Vector((-.1,0,0))],'rust')) for j in range(N)]
    def frames(s,step=1.35):
        Z=s.Z; nv=56; V=lambda j:2*j/nv-1; w=.055; k=0
        while .55+k*step<s.L*.965:
            u=.55+k*step; t=u/s.L; k+=1; dt=w/s.L
            for j in range(nv):
                a,b=V(j),V(j+1)
                if s.cutaway(u,(a+b)/2): continue
                q=[s.P(t-dt,a,.09),s.P(t-dt,b,.09),s.P(t-dt,b,.36),s.P(t-dt,a,.36)]; r=[s.P(t+dt,a,.09),s.P(t+dt,b,.09),s.P(t+dt,b,.36),s.P(t+dt,a,.36)]
                if all(s.deep(p) for p in q): continue
                Z.face([q[3],q[2],q[1],q[0]],'rust'); Z.face(r,'rust'); Z.face([r[3],r[2],q[2],q[3]],'rust')
                if s.field(t,(a+b)/2)<.1: Z.face([q[0],q[1],r[1],r[0]],'rust')
                for (e,f) in ((j-1,a),(j+1,b)): # торец у среза
                    if s.cutaway(u,(V(e)+V(e+1))/2) if 0<=e<nv else False: i=0 if e<j else 1; Z.face([q[i],r[i],r[3-i],q[3-i]] if i==0 else [r[i],q[i],q[3-i],r[3-i]],'rust')
        for v in (-.86,-.66,-.47,-.24,.24,.47,.66,.86): # стрингеры: держат шпангоуты на изломе
            m=int(s.L*.955/.5)
            for i in range(m):
                u0,u1=.45+i*.5,.95+i*.5
                if u1>s.L*.96 or s.cutaway((u0+u1)/2,v): continue
                t0,t1=u0/s.L,u1/s.L; h=.012; q=[[s.P(t,v-h,.09),s.P(t,v+h,.09),s.P(t,v+h,.24),s.P(t,v-h,.24)] for t in (t0,t1)]
                if all(s.deep(p) for p in q[0]+q[1]): continue
                for e in range(4): f=(e+1)%4; Z.face([q[0][e],q[0][f],q[1][f],q[1][e]],'rust')
                for q_,o_ in ((q[0],1),(q[1],-1)): Z.face(q_[::-1] if o_>0 else q_,'rust')
    def dfield(s,u,y): # палуба: y −1…1
        g=u-(2.6+1.3*nz1(y*2.3,s.seed,9)+.6*nz1(y*7,s.seed,6)); W=s.yd(u/s.L)
        for (u0,y0,u1,y1) in s.hatches: g=min(g,max(u0-u,u-u1,y0-y*W,y*W-y1))
        for h in s.dholes: dx,dy=(u-h[0])/h[2],(y*W-h[1])/h[3]; r=math.hypot(dx,dy); an=math.atan2(dy,dx); g=min(g,(r*(1+.25*nz1(math.cos(an)*1.7,math.sin(an)*1.7,h[0]+2)+.1*nz1(math.cos(an)*5,math.sin(an)*5,h[0]))-1)*min(h[2],h[3]))
        return g
    def deck(s,step=1.35):
        Z=s.Z; nu=int(s.L/.45); ny=22; Y=lambda j:2*j/ny-1; pt=lambda u,y,dz=0:s.M@Vector((s.xd(u/s.L),s.yd(u/s.L)*y,s.zd(u/s.L)+dz)); G=[[s.dfield(i*s.L/nu,Y(j)) for j in range(ny+1)] for i in range(nu+1)]
        for i in range(nu):
            for j in range(ny):
                q=msq([(i*s.L/nu,Y(j)),((i+1)*s.L/nu,Y(j)),((i+1)*s.L/nu,Y(j+1)),(i*s.L/nu,Y(j+1))],[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]])
                if len(q)<3: continue
                pr=[p for p,_ in q]; bend=lambda p:-.35*math.exp(-max(0,s.dfield(*p))/.35)*max(0,.4+nz1(p[0]*.8,p[1]*3,5)); a=[pt(*p,bend(p)) for p in pr]; b=[pt(*p,bend(p)-.07) for p in pr]
                if s.yd(pr[0][0]/s.L)<.05: continue
                Z.face(a,'hull_deck',smooth=True); Z.face(b[::-1],'rust',smooth=True)
                for k in range(len(q)):
                    l=(k+1)%len(q)
                    if q[k][1] and q[l][1] and (a[k]-a[l]).length>.004: Z.face([b[k],b[l],a[l],a[k]],'rust')
        for (u0,y0,u1,y1) in s.hatches: # комингс люка
            z=s.zd((u0+u1)/2/s.L)
            for (a,b,c,d) in ((u0-.12,y0-.12,u0,y1+.12),(u1,y0-.12,u1+.12,y1+.12),(u0,y0-.12,u1,y0),(u0,y1,u1,y1+.12)): Z.box(a,b,z-.42,c,d,z+.55,'rust',.0,M=s.M)
        k=0
        while .55+k*step<s.L*.93: # бимсы
            u=.55+k*step; k+=1; t=u/s.L; T=s.zd(t); X=s.xd(t); W=s.bw(t)*1.0
            if W<.7: continue
            seg=[(-W,W)]
            for (u0,y0,u1,y1) in s.hatches:
                if u0-.1<u<u1+.1: seg=[(-W,y0),(y1,W)]
            for (a,b) in seg: Z.box(X-.06,a,T-.36,X+.06,b,T-.08,'rust',.0,M=s.M)
        for sg in (-1,1): # фальшборт: стойки и поручень одной цепью
            pt2=[s.M@Vector((s.xd(t),sg*s.yd(t)*.985,s.zd(t)+1.0)) for t in [.20+.74*q/16 for q in range(17)]]; up=s.R@Vector((0,0,1)); Z.tube(pt2,.035,'rust',6); Z.tube([p-up*.5 for p in pt2],.02,'rust',5); [Z.cyl(p-up*1.05,p+up*.02,.03,'rust',6) for p in pt2]
    def wall(s,u,z0,z1,doors=(),mat='rust',th=.10):
        """поперечная переборка от z0 до z1 с дверями (y0,z0,y1,z1) в осях корабля"""
        Z=s.Z; t=u/s.L
        def hw(z): # полуширина корпуса на высоте z
            lo,hi=0,1
            for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if s.loc(t,m).z<z else (lo,m)
            return max(0,abs(s.loc(t,lo).y)-.03)
        zs=sorted({z0,z1,*[z0+(z1-z0)*i/10 for i in range(11)],*[d[1] for d in doors],*[d[3] for d in doors]}); zs=[z for z in zs if z0-1e-6<=z<=z1+1e-6]
        for a,b in zip(zs[:-1],zs[1:]):
            if b-a<1e-4: continue
            wa,wb=hw(a),hw(b); cuts=[(d[0],d[2]) for d in doors if d[1]<=a+1e-6 and d[3]>=b-1e-6]; run=[]; x=-1e9
            edges=[('L',None)]
            seg=[]; cur='L'
            for (p,q) in sorted(cuts): seg.append((cur,p)); cur=q
            seg.append((cur,'R'))
            for (l,r) in seg:
                la,lb=(-wa,-wb) if l=='L' else (l,l); ra,rb=(wa,wb) if r=='R' else (r,r)
                if ra-la<.02 and rb-lb<.02: continue
                n=max(1,int((ra-la)/1.2)); 
                for k in range(n):
                    f0,f1=k/n,(k+1)/n; ya0,ya1=la+(ra-la)*f0,la+(ra-la)*f1; yb0,yb1=lb+(rb-lb)*f0,lb+(rb-lb)*f1; e=th/2; X=s.xd(t) if s.tip else u
                    A=[s.M@Vector((X-e,y,z)) for y,z in ((ya0,a),(ya1,a),(yb1,b),(yb0,b))]; B=[s.M@Vector((X+e,y,z)) for y,z in ((ya0,a),(ya1,a),(yb1,b),(yb0,b))]; Z.face(A[::-1],mat); Z.face(B,mat)
        X=s.xd(t)
        for (y0,za,y1,zb) in doors: # коробка двери
            for (a,b,c,d) in ((y0-.10,za,y0+.02,zb+.10),(y1-.02,za,y1+.10,zb+.10),(y0,zb-.02,y1,zb+.10)): Z.box(X-.11,a,b,X+.11,c,d,'steel_yellow',.012,M=s.M)
        n=int(2*hw((z0+z1)/2)/1.15) # рёбра жёсткости
        for k in range(1,n):
            y=-hw((z0+z1)/2)+k*1.15
            if any(d[0]-.25<y<d[2]+.25 for d in doors): continue
            Z.box(X-.16,y-.04,z0+.1,X-.04,y+.04,z1-.1,mat,.0,M=s.M)
    def slab(s,u0,u1,z,y0=None,y1=None,mat='checker',th=.10,hole=None,ins=.0):
        """настил внутри корпуса на высоте z: от борта до борта или до линии y0/y1; hole=(u0,y0,u1,y1)"""
        Z=s.Z; n=max(1,int((u1-u0)/.6)); us=sorted({*[u0+(u1-u0)*i/n for i in range(n+1)],*([hole[0],hole[2]] if hole else [])})
        def hw(u):
            t=u/s.L; lo,hi=0,1
            for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if s.loc(t,m).z<z else (lo,m)
            return max(.05,abs(s.loc(t,lo).y)-.02)
        for a,b in zip(us[:-1],us[1:]):
            wa,wb=hw(a),hw(b); L_=lambda w:-w if y0 is None else max(-w,y0); R_=lambda w:w if y1 is None else min(w,y1); run=[(L_(wa),L_(wb),R_(wa),R_(wb))]
            if hole and hole[0]-1e-6<=a and b<=hole[2]+1e-6: run=[(L_(wa),L_(wb),hole[1],hole[1]),(hole[3],hole[3],R_(wa),R_(wb))]
            for (la,lb,ra,rb) in run:
                if ra-la<.02 and rb-lb<.02: continue
                m=max(1,int((ra-la)/1.0))
                for k in range(m):
                    f0,f1=k/m,(k+1)/m; q=[(a,la+(ra-la)*f0),(b,lb+(rb-lb)*f0),(b,lb+(rb-lb)*f1),(a,la+(ra-la)*f1)]; Z.face([s.M@Vector((x,y,z)) for x,y in q],mat); Z.face([s.M@Vector((x,y,z-th)) for x,y in q[::-1]],'rust')
        E=[((u0,L_(hw(u0))),(u0,R_(hw(u0)))),((u1,R_(hw(u1))),(u1,L_(hw(u1))))]
        if y1 is not None: E.append(((u0,y1),(u1,y1)))
        if y0 is not None: E.append(((u1,y0),(u0,y0)))
        if hole: a,b,c,d=hole; E+=[((c,b),(a,b)),((c,d),(c,b)),((a,d),(c,d)),((a,b),(a,d))]
        for (p,q) in E: Z.face([s.M@Vector((q[0],q[1],z-th)),s.M@Vector((p[0],p[1],z-th)),s.M@Vector((p[0],p[1],z)),s.M@Vector((q[0],q[1],z))][::-1],'rust')
