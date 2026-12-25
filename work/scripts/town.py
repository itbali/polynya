"""Глава 5 «Посёлок»: двор северных пятиэтажек, над которым висит океан. Центр x=1700.
ZT — двор и оболочка домов, ZU — подъезды и квартиры, ZV — школа, убежище, котельная, ZO — океанская сторона (строится прямо, потом переворачивается)."""
import math,random,json,os
from mathutils import Vector,Matrix,noise
from kit import *; from furn import *; from houses import cuts,sides,frame,leaf,plate,rail,bulk,table,bunk
from rooms import rot_of
from ext import ss,seg as sdist,snowcap,icicles
O=1700; F1=1.0; FH=2.9; RF=15.75; N=24.0; SEA=36.0; PAR=.9
WARM=(1,.74,.46); COLD=(.72,.86,1); SKYC=(.20,.52,.80); TEAL=(.25,.85,1.0)
Rz=lambda a:Matrix.Rotation(math.radians(a),4,'Z'); Rx=lambda a:Matrix.Rotation(math.radians(a),4,'X')
BL=dict(A=dict(M=Matrix.Translation((O-23.5,34,0)),n=3,mat='tw_a',tr='tw_w'),B=dict(M=Matrix.Translation((O+30,14.5,0))@Rz(-90),n=3,mat='tw_b',tr='tw_w'),C=dict(M=Matrix.Translation((O+2.5,-34,0))@Rz(180),n=3,mat='tw_c',tr='tw_w'))
STAIR={('A',1):(0,5),('B',1):(0,5),('C',1):(3,5)} # подъезды, куда можно войти: с какого по какой этаж есть лестница
OPEN={('A',1):{(0,-1):'loot',(1,1):'nest',(3,1):'zina',(4,-1):'home'},('B',1):{(0,1):'home',(2,-1):'loot',(3,1):'nest',(4,1):'old'},('C',1):{(4,-1):'home',(4,1):'loot'}}
FL=lambda k:F1+FH*k
def sec(b,i): return BL[b]['M']@Matrix.Translation(((i-(BL[b]['n']-1)/2)*15,0,0))
def P(M,x,y,z=0): return M@Vector((x,y,z))
SCH=(-50,-16,-22,12); BOI=(4,52,24,66) # школа и котельная: x0,y0,x1,y1 местные
GATE=(-47,-38)
PATHS=[[GATE,(-34,-31),(-18,-27),(2,-24),(10,-10),(13,2),(4,20),(-14,28),(-23.5,33)],[(-21,-2),(-8,-3),(3,-6),(10,-10)],[(13,2),(20,12),(29.5,14.5)],[(4,20),(12,34),(14,51)],[(2,-24),(2.5,-33.5)],[(-34,-31),(-22,-14),(-20.5,-2)],[(12,34),(26,46),(30,58)]]
def dpath(x,y): return min(sdist((x,y),a,b) for p in PATHS for a,b in zip(p[:-1],p[1:]))
def rdist(x,y,r): # расстояние до прямоугольника, внутри — отрицательное
    qx=max(r[0]-x,x-r[2]); qy=max(r[1]-y,y-r[3]); return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)
FOOT=[(-46,34,-1,46),(30,-8,42,37),(-20,-46,25,-34),SCH,BOI]
DOORS=[(-25.4,31.5,-21.6,34.3),(27.5,12.6,30.3,16.4),(.6,-34.3,4.4,-31.5),(8.7,49.4,12.3,52.5)] # перед входами снег расчищен: три подъезда и ворота котельной
CAMPC=(9,13); PLAY=(-9,-13)
def H(x,y):
    d=dpath(x,y); b=min(rdist(x,y,r) for r in FOOT); far=max(abs(x+3)-56,abs(y-10)-60); w=x*.9+y*.4
    h=.34+.24*noise.noise(Vector((w*.10,y*.22,3)))+.10*noise.noise(Vector((x*.4,y*.4,7)))
    h+=.42*math.exp(-((d-3.2)/.9)**2)*(.5+max(0,noise.noise(Vector((x*.35,y*.35,5)))+.2)) # отвалы вдоль тропы
    h*=ss(1.2,3.4,d); h+=.35*math.exp(-max(0,b)/.9)*(.4+.9*max(0,noise.noise(Vector((x*.3,y*.3,9)))+.35))*ss(1.6,3.2,d)
    c=math.hypot(x-CAMPC[0],y-CAMPC[1]); h*=.18+.82*ss(8,12,c); p=math.hypot(x-PLAY[0],y-PLAY[1]); h=h*(.5+.5*ss(7,10,p))*ss(0,1.5,min(rdist(x,y,q) for q in DOORS))
    if far>0: h+=ss(0,30,far)*(3.2+2.5*noise.noise(Vector((x*.03,y*.03,1))))
    return h
# ---------------------------------------------------------------- стены
def wl(Z,p,q,t,ops=(),mR=None,mL=None,z0=0,z1=3,M=None,rv=None,col=True,surf=None,uvk=2.0):
    """стена от p к q (оси M): правая грань — по линии p→q, левая — на толщину t левее. mR/mL=None — грань не рисуется. ops: (u0,z0,u1,z1)"""
    M=M or Matrix.Identity(4); d=Vector((q[0]-p[0],q[1]-p[1],0)); w=d.length; D=M@Matrix.Translation((p[0],p[1],0))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); U=cuts(0,w,99,[c for o in ops for c in (o[0],o[2])]); X=lambda x,y,z:D@Vector((x,y,z)); C=[]
    for a,b in zip(U[:-1],U[1:]):
        v=z0
        for (c,e) in sorted([(o[1],o[3]) for o in ops if o[0]-1e-3<(a+b)/2<o[2]+1e-3])+[(z1,z1)]:
            if c-v>.01: C.append((a,b,v,c))
            v=e
    k=uvk
    for (a,b,c,e) in C:
        if mR: Z.face([X(a,0,c),X(b,0,c),X(b,0,e),X(a,0,e)],mR,[(a/k,c/k),(b/k,c/k),(b/k,e/k),(a/k,e/k)])
        if mL: Z.face([X(b,t,c),X(a,t,c),X(a,t,e),X(b,t,e)],mL,[(-b/k,c/k),(-a/k,c/k),(-a/k,e/k),(-b/k,e/k)])
    if rv:
        r0,r1=(0,t) if rv[1:]==() else (rv[1],rv[2]); m=rv[0]
        for (a,c,b,e) in ops:
            Z.face([X(a,r0,c),X(a,r0,e),X(a,r1,e),X(a,r1,c)][::-1],m); Z.face([X(b,r0,c),X(b,r0,e),X(b,r1,e),X(b,r1,c)],m)
            if e<z1-.01: Z.face([X(a,r0,e),X(b,r0,e),X(b,r1,e),X(a,r1,e)][::-1],m)
            if c>z0+.01: Z.face([X(a,r0,c),X(b,r0,c),X(b,r1,c),X(a,r1,c)],m)
    if col:
        s=surf or surf_of(mL or mR or 'conc_wall')
        for a,b in zip(U[:-1],U[1:]):
            v=z0
            for (c,e) in sorted([(o[1],o[3]) for o in ops if o[0]-1e-3<(a+b)/2<o[2]+1e-3])+[(z1,z1)]:
                if c-v>.02 and b-a>.02: Z.col(a,0,v,b,t,c,s,D)
                v=e
    return D
def win(Z,D,o,dep,kind,r,mat='wood_w',curt=True):
    """окно снаружи: рама, переплёт с форточкой, отлив; kind: d — тёмное, w/c/g/r — светится, o — без стекла"""
    a,c,b,e=o; w=b-a; y=dep-.05; B=lambda *q,m=mat:Z.box(*q,m,M=D)
    B(a-.10,-.05,c-.07,b+.10,dep-.04,c-.01,m='steel_grey')
    for q in ((a,y,c,a+.06,y+.05,e),(b-.06,y,c,b,y+.05,e),(a,y,e-.06,b,y+.05,e),(a,y,c,b,y+.05,c+.06)): B(*q)
    if w>.95: x=a+w*(.38 if r.random()<.5 else .62); B(x-.035,y,c+.06,x+.035,y+.05,e-.06); L=(a,x) if x-a<b-x else (x,b); B(L[0]+.04,y+.01,e-.46,L[1]-.04,y+.05,e-.41)
    if kind=='o': return
    m={'d':'lens_dark','w':'em_win','c':'em_tv','g':'em_wing','r':'em_winr'}[kind]; q=lambda x0,x1,z0,z1,yy,mm:Z.face([D@Vector(v) for v in ((x0,yy,z0),(x1,yy,z0),(x1,yy,z1),(x0,yy,z1))],mm)
    q(a,b,c,e,dep,m)
    if curt and kind!='d':
        cm=r.choice(('curt_w','curt_r','curt_g','curt_w')); k=r.uniform(.14,.34); q(a+.06,a+w*k,c+.06,e-.06,dep-.012,cm); q(b-w*r.uniform(.14,.34),b-.06,c+.06,e-.06,dep-.012,cm)
        if r.random()<.3: q(a+w*.30,a+w*.42,c+.06,c+.34,dep-.010,'black') # цветок на подоконнике
KW=lambda k:(2.35,FL(k)+.85,3.65,FL(k)+2.25) # кухня, спальня с балконом, комната с балконом, спальня во двор — в осях квартиры
def openings(k,side,back,bal):
    """проёмы фасада одной квартиры в координатах секции: список (x0,z0,x1,z1)"""
    f=FL(k); L=[]
    if not back: L=[(2.35,f+.85,3.65,f+2.25)]+([(5.1,f+.06,5.9,f+2.25),(5.9,f+.85,6.9,f+2.25)] if bal else [(5.35,f+.85,6.65,f+2.25)])
    else: L=([(1.1,f+.06,1.9,f+2.25),(1.9,f+.85,3.1,f+2.25)] if bal else [(1.3,f+.85,2.9,f+2.25)])+[(5.3,f+.85,6.6,f+2.25)]
    return [(a,c,b,e) for a,c,b,e in L] if side>0 else [(-b,c,-a,e) for a,c,b,e in L]
def balc(b,i,k,back): return k>=1 and (i+k+(1 if back else 0))%3!=1 or k>=1 and back
# ---------------------------------------------------------------- оболочка дома
def shell(Z,b,r):
    d=BL[b]; n=d['n']; W=15*n; M=d['M']; mat,tr=d['mat'],d['tr']; Mw=M.to_3x3()
    for i in range(n):
        S=sec(b,i); st=STAIR.get((b,i)); op=OPEN.get((b,i),{})
        for back in (0,1):
            G=S if not back else S@Matrix.Translation((0,12,0))@Rz(180) # на задней стене ось x секции смотрит в обратную сторону
            sx=-1 if back else 1; D=G@Matrix.Translation((-7.5,0,0)); E=[]
            for k in range(5):
                for sd in (-1,1):
                    L=openings(k,sd,back,balc(b,i,k,back)); isop=(k,sd) in op
                    if back: L=[(-x1,c,-x0,e) for x0,c,x1,e in L]
                    lit=r.random()<.36; kd='o' if isop else ('w' if r.random()<.7 else r.choice('cgr')) if lit else 'd'
                    E+=[(x0+7.5,c,x1+7.5,e,kd) for x0,c,x1,e in L]
                if not back and k<4: E.append((7.5-.7,FL(k)+2.25,7.5+.7,FL(k)+3.35,'o' if st and st[0]<=k else 'd'))
            if not back: E.append((7.5-.8,0,7.5+.8,2.15,'n' if st and st[0]==0 else 'D'))
            ops=[e[:4] for e in E]
            wl(Z,(-7.5,0),(7.5,0),.3,ops,mR=None,z0=0,z1=RF,M=G,rv=('tw_w',0,.16),col=False)
            for k in range(-1,6): # полосы этажей: цоколь, стены, карниз
                z0,z1=(0,F1-.05) if k<0 else (FL(k)-.05,FL(k+1)-.05) if k<5 else (FL(5)-.05,RF+PAR); m='tw_pl' if k<0 else tr if k==5 or (k+i)%5==4 else mat
                cl=[(a,max(c,z0),e_,min(f,z1)) for a,c,e_,f in ops if c<z1-.01 and f>z0+.01]; wl(Z,(-7.5,0),(7.5,0),.3,cl,mR=m,z0=z0,z1=z1,M=G,col=False,uvk=4.0)
                if k>=0: Z.box(-7.5,-.012,z0-.02,7.5,0,z0+.02,'conc_dark',M=G)
            for x in (-7.5,-4.5,-1.5,1.5,4.5,7.5): Z.box(x-.018,-.010,F1,x+.018,0,RF,'conc_dark',M=G)
            for (a,c,e_,f,kd) in E:
                if kd in 'nD':
                    frame(Z,D,(a,c,e_,f),.3,'door_br'); Z.box(a-.9,-1.7,2.42,e_+.9,.0,2.60,'tw_pl',.02,M=D); snowcap(Z,D@Matrix.Translation(((a+e_)/2,-.85,0)),e_-a+1.8,1.7,2.60,.22,i*3+ord(b),.08); [Z.cyl(D@Vector((x,-1.55,-.3)),D@Vector((x,-1.55,2.42)),.05,'steel_dark',9) for x in (a-.8,e_+.8)]
                    Z.box(a-.9,-1.75,-.4,e_+.9,0,.06,'conc_dirty',.02,M=D,col=True); Z.box((a+e_)/2-.16,-.45,2.32,(a+e_)/2+.16,-.25,2.42,'em_warm',M=D); p=D@Vector(((a+e_)/2,-.6,2.2)); Z.light(p.x,p.y,p.z,WARM,70,.4,.3,rng=7)
                    Z.box(a-.55,-.04,1.35,a-.2,0,1.75,'steel_blue',.01,M=D); [Z.box(x,-1.3,0,x+.35,-.35,.42,'planks',.02,M=D,col=True) for x in (a-1.3,e_+.95) if not (b=='C' and i==1 and x<a)]
                    if kd=='D': Z.box(a+.02,.10,.06,e_-.02,.15,2.12,'steel_red',.01,M=D); Z.box(a+.1,.07,.9,a+.16,.11,1.15,'chrome',.006,M=D)
                else: win(Z,D,(a,c,e_,f),.16,kd,r,curt=not(e_-a<.85 or abs(a-6.8)<.05))
            for k in range(5): # балконы
                if not balc(b,i,k,back): continue
                for sd in (-1,1):
                    x0,x1=((4.7,7.2) if sd>0 else (-7.2,-4.7)) if not back else ((.7,3.5) if sd<0 else (-3.5,-.7)); f=FL(k); cm=r.choice(('tw_w',mat,'steel_blue','redsheet','corrug'))
                    Z.box(x0,-1.15,f-.14,x1,0,f,'tw_pl',.01,M=G,col=True); wb=lambda p,q,ty:Z.box(*p,f,*q,f+.95,ty,.008,M=G,col=True)
                    wb((x0,-1.15),(x1,-1.09),cm); wb((x0,-1.15),(x0+.05,-.02),cm); wb((x1-.05,-1.15),(x1,-.02),cm); Z.box(x0-.02,-1.18,f+.95,x1+.02,-1.05,f+1.0,'wood_w',M=G)
                    if r.random()<.42 and (k,sd) not in op: # остеклён
                        [Z.box(x,-1.15,f+1.0,x+.05,-1.10,f+2.35,'wood_w',M=G) for x in (x0,(x0+x1)/2-.025,x1-.05)]; Z.box(x0,-1.15,f+2.35,x1,-.0,f+2.42,'steel_grey',M=G); Z.pane([G@Vector(v) for v in ((x0+.05,-1.12,f+1.0),(x1-.05,-1.12,f+1.0),(x1-.05,-1.12,f+2.35),(x0+.05,-1.12,f+2.35))],'glass')
                    elif r.random()<.5: snowcap(Z,G@Matrix.Translation(((x0+x1)/2,-1.11,0)),x1-x0,.16,f+1.0,.12,k+i,.03)
                    if r.random()<.45: q=G@Vector((x0+r.uniform(.4,x1-x0-.4),-.7,f)); Z.prop(r.choice(('wooden_crate_01','plastic_crate_01','cardboard_box_01','old_military_crate')),q.x,q.y,q.z,r.uniform(-20,20),.7,None)
        # коллизии: закрытые секции — сплошные
        if not st: Z.col(-7.5,0,-.5,7.5,12,RF,'concrete',S)
        elif st[0]>0: Z.col(-7.5,0,-.5,7.5,12,FL(st[0])+1.2,'concrete',S)
        # крыша
        hole=[(-1.6,-.05,1.6,6.1)] if st else []
        X=cuts(-7.5,7.5,3.0,[h[j] for h in hole for j in (0,2)]); Y=cuts(0,12,3.0,[max(0,h[j]) for h in hole for j in (1,3)])
        for a,b_ in zip(X[:-1],X[1:]):
            for c,e_ in zip(Y[:-1],Y[1:]):
                if hole and -1.6<(a+b_)/2<1.6 and (c+e_)/2<6.1: continue
                Z.face([P(S,x,y,RF) for x,y in ((a,c),(b_,c),(b_,e_),(a,e_))],'roofing',[(x/5,y/5) for x,y in ((a,c),(b_,c),(b_,e_),(a,e_))])
        for q in ([(-7.5,0,7.5,12)] if not hole else [(-7.5,0,-1.6,12),(1.6,0,7.5,12),(-1.6,6.1,1.6,12)]): Z.col(q[0],q[1],RF-.25,q[2],q[3],RF,'concrete',S)
        for (x,y,w_,h_) in ((-4.6,7.8,1.0,1.25),(4.6,7.8,1.0,1.25),(-4.6,2.6,.7,.9)):
            Z.box(x-w_/2,y-w_/2,RF,x+w_/2,y+w_/2,RF+h_,'tw_pl',.02,M=S,col=True); Z.box(x-w_/2-.12,y-w_/2-.12,RF+h_+.18,x+w_/2+.12,y+w_/2+.12,RF+h_+.26,'steel_grey',.01,M=S,col=True); [Z.box(x+a*w_*.4-.03,y+c*w_*.4-.03,RF+h_,x+a*w_*.4+.03,y+c*w_*.4+.03,RF+h_+.18,'steel_dark',M=S) for a in (-1,1) for c in (-1,1)]; snowcap(Z,S@Matrix.Translation((x,y,0)),w_+.24,w_+.24,RF+h_+.26,.16,int(x*3),.05)
        for (x,y,h_) in ((-6.4,5.0,3.2),(6.2,9.6,2.6),(2.6,3.2,3.6)): # антенны
            q=P(S,x,y,RF); Z.cyl(q,q+Vector((0,0,h_)),.025,'steel_grey',7); a=Mw@Vector((1,.25,0)); c=Mw@Vector((-.25,1,0)); [Z.cyl(q+Vector((0,0,h_-.15))+a*t-c*l,q+Vector((0,0,h_-.15))+a*t+c*l,.010,'steel_plain',5) for t,l in ((-.5,.55),(-.2,.48),(.1,.42),(.4,.36))]; Z.cyl(q+Vector((0,0,h_-.15))-a*.6,q+Vector((0,0,h_-.15))+a*.5,.012,'steel_plain',5)
        for (x0,y0,x1,y1) in ((-7.2,.4,-2.0,5.0),(2.0,6.6,7.2,11.6),(-7.0,8.8,-1,11.6)) if (i+ord(b))%2 else ((2.0,.4,7.2,4.6),(-7.2,6.4,-1.8,11.6)): snowcap(Z,S@Matrix.Translation(((x0+x1)/2,(y0+y1)/2,0)),x1-x0,y1-y0,RF-.03,.20,i+3,.0)
        if st: # будка выхода на крышу
            H1=RF+2.35; Sb=S; kw=dict(M=S,col=True,uvk=3.0); wl(Z,(-1.75,-.0),(1.75,-.0),.32,[],'tw_w','st_hi',RF-.0,H1,**kw); wl(Z,(1.75,.0),(1.75,6.2),.25,[],'tw_w','st_hi',RF,H1,**kw); wl(Z,(1.75,6.2),(-1.75,6.2),.2,[(1.1,RF,2.4,RF+2.08)],'tw_w','st_hi',RF,H1,rv=('st_hi',),**kw); wl(Z,(-1.75,6.2),(-1.75,0),.25,[],'tw_w','st_hi',RF,H1,**kw)
            Z.box(-2.0,-.25,H1,2.0,6.6,H1+.18,'tw_pl',.02,M=S,col=True); snowcap(Z,S@Matrix.Translation((0,3.17,0)),4.0,6.85,H1+.18,.24,7,.08); Z.face([P(S,x,y,H1-.002) for x,y in ((-1.5,.25),(-1.5,6.0),(1.5,6.0),(1.5,.25))],'ceiling'); D2=S@Matrix.Translation((1.75,6.2,0))@Rz(180); frame(Z,D2,(1.1,RF,2.4,RF+2.08),.2,'steel_dark'); leaf(Z,D2,(1.1,RF,2.4,RF+2.08),.2,104,'steel_red',False)
            [Z.box(*c,'planks' if j else 'steel_green',.02,M=S,col=True) for j,c in enumerate(((1.98,4.2,RF,3.18,5.5,RF+.95),(2.0,4.25,RF+.95,2.9,5.2,RF+1.62)))]; [Z.box(2.0+a,4.17,RF+.02,2.08+a,5.53,RF+.97,'steel_dark',.0,M=S) for a in (.2,.85)]; snowcap(Z,S@Matrix.Translation((2.45,4.72,0)),.9,.9,RF+1.62,.08,5,.03) # ящики: с них залезают на будку
            Z.box(-.2,6.2,RF+2.15,.2,6.36,RF+2.27,'em_warm',M=S); q=P(S,-.1,6.7,RF+2.1); Z.light(q.x,q.y,q.z,WARM,90,.4,.2,rng=8); bulk(Z,S,0,3.4,H1,'em_warm',WARM,42,6)
    # парапет по кругу
    for (x0,y0,x1,y1) in ((-W/2,0,W/2,.25),(-W/2,11.75,W/2,12),(-W/2,.25,-W/2+.25,11.75),(W/2-.25,.25,W/2,11.75)):
        segs=[(x0,x1)]
        if y0==0: # парапет прерывается у будок
            segs=[]; a=x0
            for i in range(n):
                if STAIR.get((b,i)): c=(i-(n-1)/2)*15; segs.append((a,c-1.75)); a=c+1.75
            segs.append((a,x1))
        for (a,c) in segs: Z.box(a,y0,RF,c,y1,RF+PAR-.002,'tw_pl',.0,M=M,col=True,skip='s' if y0==0 else 'n' if y1==12 else ''); Z.box(a-.03,y0-.05,RF+PAR,c+.03,y1+.05,RF+PAR+.05,'steel_grey',.0,M=M)
    nz=Mw@Vector((0,-1,0)); num={'A':1,'B':2,'C':3}[b]
    for x,z,w in ((3.0-(0 if b!='C' else 6.65),3.62,2.0),(-W/2+2.2,6.1,3.4)): q=P(M,x,-.02,z); Z.decal(f'sign_h{num}',tuple(q),tuple(nz),w,w/4,off=.03)
    # торцы
    for sd in (-1,1):
        p,q=((W/2,0),(W/2,12)) if sd>0 else ((-W/2,12),(-W/2,0))
        for k in range(-1,6): z0,z1=(0,F1-.05) if k<0 else (FL(k)-.05,FL(k+1)-.05) if k<5 else (FL(5)-.05,RF+PAR); D=wl(Z,p,q,.3,[],mR='tw_pl' if k<0 else tr if k==5 else mat,z0=z0,z1=z1,M=M,col=False,uvk=4.0); k>=0 and Z.box(0,-.012,z0-.02,12,0,z0+.02,'conc_dark',M=D)
        for x in (3,6,9): Z.box(x-.018,-.010,F1,x+.018,0,RF,'conc_dark',M=D)
        Z.pipe([P(D,.4,-.14,RF+.2),P(D,.4,-.14,.25),P(D,.4,-.5,.12)],.06,'steel_grey',10,2.9)
    for x in (-W/2+.35,W/2-.35): Z.pipe([P(M,x,-.14,RF+.2),P(M,x,-.14,.25),P(M,x,-.5,.12)],.06,'steel_grey',10,2.9)
    icicles(Z,M,(-W/2,-.06,RF+PAR-.02),(W/2,-.06,RF+PAR-.02),int(W*1.6),r)
# ---------------------------------------------------------------- подъезд
def flight(Z,M,x0,x1,y0,y1,z0,z1,n=9,inner=1,mat='conc_floor'):
    """лестничный марш: ступени, плита снизу, перила у внутреннего края; inner=±1 — с какой стороны x перила"""
    sg=1 if y1>y0 else -1; rs=(z1-z0)/n
    for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; z=z0+rs*(i+1); Z.box(x0,min(a,b),z-rs-.10,x1,max(a,b),z,mat,.0,M=M,skip='b' if False else '')
    L=math.hypot(y1-y0,z1-z0); a=math.atan2(z1-z0,abs(y1-y0)); S=M@Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Rotation(math.pi/2*sg,4,'Z')@Matrix.Rotation(-a,4,'Y'); w=(x1-x0)/2; Z.col(-L/2-.05,-w,-.24,L/2+.05,w,.02,'concrete',S)
    xi=x1-.04 if inner>0 else x0+.04; p,q=M@Vector((xi,y0,z0)),M@Vector((xi,y1,z1)); up=Vector((0,0,1)); [Z.cyl(p.lerp(q,(i+.5)/n),p.lerp(q,(i+.5)/n)+up*(.92),.012,'steel_dark',6,caps=False) for i in range(n)]; D=(q-p).normalized(); Z.tube([p+up*.92,p.lerp(q,.5)+up*.92,q+up*.92],.028,'door_br',8); Z.tube([p+up*.12,q+up*.12],.012,'steel_dark',6)
    for i in range(8): a,b=y0+(y1-y0)*i/8,y0+(y1-y0)*(i+1)/8; Z.col(xi-.03,min(a,b),z0+(z1-z0)*i/8-.1,xi+.03,max(a,b),z0+(z1-z0)*(i+.5)/8+1.0,'metal',M)
def fdoor(Z,M,x,y,z,sd,num,mat='door_br'):
    """закрытая дверь квартиры на стене подъезда x=±1.5"""
    D=M@Matrix.Translation((x,y,z))@Rz(90*sd) # ось −y смотрит на площадку
    Z.box(-.52,-.05,0,.52,.0,2.12,'steel_dark',.0,M=D); Z.box(-.45,-.075,.02,.45,-.05,2.05,mat,.01,M=D); [Z.box(-.45,-.082,a,.45,-.075,a+.02,'steel_dark',M=D) for a in (.5,1.0,1.5)]; Z.box(.30,-.12,.98,.38,-.07,1.10,'chrome',.006,M=D); Z.cyl(D@Vector((0,-.075,1.5)),D@Vector((0,-.085,1.5)),.018,'chrome',8); Z.box(-.62,-.03,1.3,-.56,.0,1.38,'wood_w',M=D)
def stairs5(Z,b,i,r):
    M=sec(b,i); k0,k1=STAIR[(b,i)]; op=OPEN[(b,i)]; lo,hi='st_lo','st_hi'; X=1.5
    top=RF
    for k in range(k0,k1):
        f=FL(k); up=k<4; f2=FL(k+1) if up else RF; mid=(f+f2)/2; z0=f-.0; ce=f2-.2 if up else RF
        base=f if (k>0 or k0>0) else 0.0
        # стены: низ крашеный, верх побелён
        def two(p,q,t,ops,zz0,zz1,sp,rv=None):
            for (a,b_,m) in ((zz0,min(sp,zz1),lo),(min(sp,zz1),zz1,hi)):
                if b_-a>.02: wl(Z,p,q,t,[(o[0],max(o[1],a),o[2],min(o[3],b_)) for o in ops if o[1]<b_-.01 and o[3]>a+.01],mR=m,z0=a,z1=b_,M=M,col=False)
            wl(Z,p,q,t,ops,z0=zz0,z1=zz1,M=M,col=True,surf='concrete',rv=rv)
        z1=f2
        for sd in (-1,1): # боковые стены с дверями квартир
            isop=(k,sd) in op; o=[(.3,f,1.6,f+2.1)] if isop else []; pts=((X,6.0),(X,.3)) if sd>0 else ((-X,.3),(-X,6.0))
            if sd<0: o=[(5.7-b_,c,5.7-a,e) for a,c,b_,e in o]
            two(*pts,.14,o,base,z1,f+1.45)
            if isop: DD=M@Matrix.Translation((pts[0][0],pts[0][1],0))@Rz(-90 if sd>0 else 90); frame(Z,DD,o[0],.14,'door_br',w=.07)
            else: fdoor(Z,M,sd*X,5.05,f,sd,k*4+(1 if sd<0 else 2),r.choice(('door_br','steel_red','steel_blue','door_br')))
        two((-X,6.0),(X,6.0),.12,[],base,z1,f+1.45)
        fw=[(.8,f+2.25,2.2,f+3.35)] if up else []
        if k==0 and k0==0: fw=[(.7,0,2.3,2.15)]+fw
        sp=mid+1.0
        wl(Z,(-X,0),(X,0),.3,fw,mL=hi,z0=base,z1=z1,M=M,rv=(hi,.16,.3),surf='concrete');
        if fw: # рама окна на площадке
            D=M@Matrix.Translation((-X,0,0)); o=fw[-1]; Z.pane([D@Vector(v) for v in ((o[0],.2,o[1]),(o[2],.2,o[1]),(o[2],.2,o[3]),(o[0],.2,o[3]))],'glass_dirty'); Z.col(o[0],.05,o[1],o[2],.25,o[3],'clip',D)
        # площадки и марши
        plate(Z,M,-X,4.2,X,6.0,f,'terrazzo');
        if k>k0 or k0>0: Z.face([P(M,x,y,f-.2) for x,y in ((-X,4.2),(-X,6.0),(X,6.0),(X,4.2))],'ceiling'); Z.face([P(M,x,4.2,z) for x,z in ((-X,f-.2),(X,f-.2),(X,f),(-X,f))],'terrazzo')
        plate(Z,M,-X,.3,X,1.6,mid,'terrazzo'); Z.face([P(M,x,y,mid-.2) for x,y in ((-X,.3),(-X,1.6),(X,1.6),(X,.3))],'ceiling'); Z.face([P(M,x,1.6,z) for x,z in ((X,mid-.2),(-X,mid-.2),(-X,mid),(X,mid))],'terrazzo')
        flight(Z,M,-X,-.08,4.2,1.6,f,mid,9,1); flight(Z,M,.08,X,1.6,4.2,mid,f2,9 if up else 10,-1)
        Z.col(-.08,1.5,mid,.08,1.66,mid+1.0,'metal',M); Z.col(-.08,4.1,f,.08,4.26,f+1.0,'metal',M)
        bulk(Z,M,0,5.2,(f2 if up else RF)-.2 if k<4 else RF+2.3,'em_warm' if k%2==0 else 'em_cool',WARM if k%2==0 else COLD,34 if k!=2 else 16,6)
        # мелочи: почтовые ящики, батарея, мусоропровод, велосипед
        Z.box(-.5,.32,mid+.1,.5,.42,mid+.7,'steel_grey',.02,M=M) if up else None; [Z.box(-.5+j*.1,.42,mid+.12,-.44+j*.1,.46,mid+.68,'steel_grey',.01,M=M) for j in range(10)] if up else None
        Z.pipe([P(M,-1.38,4.35,base),P(M,-1.38,4.35,z1)],.04,'steel_green',8,2.9); Z.pipe([P(M,-1.28,4.35,base),P(M,-1.28,4.35,z1)],.03,'steel_green',8,2.9)
        q=P(M,1.40 if (k,1) not in op else -1.40,4.35 if (k,1) not in op else 5.85,f+1.5); Z.box(*(1.38,4.24,f+1.2),*(1.5,4.42,f+1.75),'steel_grey',.01,M=M)
        if r.random()<.6: q=P(M,-1.1,.7,mid); Z.prop(r.choice(('cardboard_box_01','plastic_crate_01','metal_trash_can','potted_plant_02')),q.x,q.y,q.z,r.uniform(0,90),.8,None)
    # верхняя площадка под будкой: выход на крышу
    q=P(M,0,3.4,RF+2.12); Z.light(q.x,q.y,q.z,WARM,42,.5,.16,rng=6,dyn=False) # тот же плафон, что и в будке: свет стен ниже крыши сходится с её стенами
    plate(Z,M,-X,4.2,X,6.2,RF,'terrazzo'); Z.face([P(M,x,y,RF-.2) for x,y in ((-X,4.2),(-X,6.2),(X,6.2),(X,4.2))],'ceiling'); Z.face([P(M,x,4.2,z) for x,z in ((-X,RF-.2),(X,RF-.2),(X,RF),(-X,RF))],'terrazzo'); rail(Z,M,[(-X+.02,4.26),(-.06,4.26)],RF,.95,'steel_dark'); Z.col(-X,4.2,RF,-.04,4.3,RF+1.0,'metal',M)
    if k0==0:
        # вход: тамбур и нижний марш
        plate(Z,M,-X,.3,X,1.6,.0,'terrazzo'); plate(Z,M,-.8,-.03,.8,.31,.014,'conc_dirty',col=False); flight(Z,M,.08,X,1.6,4.2,0,F1,7,-1); Z.box(-X,1.6,0,.08,4.2,.02,'conc_dark',M=M); wl(Z,(.08,1.6),(.08,4.2),.08,[],mR=None,mL=lo,z0=0,z1=F1,M=M); Z.col(-X,1.6,-.3,.1,4.2,0,'concrete',M)
        Z.box(-1.46,2.0,1.3,-1.36,3.6,2.0,'steel_blue',.01,M=M); [Z.box(-1.36,2.06+j*.31,1.36+l*.32,-1.345,2.33+j*.31,1.64+l*.32,'steel_grey',M=M) for j in range(5) for l in range(2)]; bulk(Z,M,-.7,1.0,2.25,'em_warm',WARM,30,5)
    else: # обрушенная часть: ниже — завал
        f=FL(k0); zz=f-1.45; plate(Z,M,-X,.3,X,6.0,zz,'conc_dirty'); [wl(Z,p,q,.14,[],mR=lo,z0=zz,z1=f,M=M,surf='concrete') for p,q in (((X,6.0),(X,.3)),((-X,.3),(-X,6.0)),((-X,6.0),(X,6.0)))]; wl(Z,(-X,0),(X,0),.3,[],mL=hi,z0=zz,z1=f,M=M,surf='concrete')
        for j in range(16): q=P(M,r.uniform(-1.3,1.3),r.uniform(.6,5.6),zz+r.uniform(-.05,.35)); s=r.uniform(.25,.7); Z.box(-s,-s*.7,-.12,s,s*.7,.12,r.choice(('conc_dirty','conc_layers','terrazzo')),.03,M=Matrix.Translation(q)@Matrix.Rotation(r.uniform(-.6,.6),4,'X')@Matrix.Rotation(r.uniform(-.6,.6),4,'Y')@Rz(r.uniform(0,180)))
# ---------------------------------------------------------------- квартира
STY=dict(home=dict(liv='wp_rose',bed='wp_blue',bd2='wp_green',kit='tw_w',hall='wp_old',fl='parquet',lit=1.0,tidy=1),zina=dict(liv='wp_green',bed='wp_rose',bd2='wp_blue',kit='tw_w',hall='wp_rose',fl='parquet',lit=1.1,tidy=1),old=dict(liv='wp_old',bed='wp_green',bd2='wp_old',kit='st_lo',hall='wp_old',fl='lino_b',lit=.8,tidy=1),loot=dict(liv='wp_old',bed='wp_old',bd2='wp_rose',kit='st_hi',hall='wp_old',fl='lino_b',lit=.28,tidy=0),nest=dict(liv='wp_old',bed='wp_old',bd2='wp_old',kit='st_hi',hall='st_hi',fl='planks',lit=0,tidy=0))
def flat(Z,b,i,k,sd,style,r):
    M=sec(b,i); f=FL(k); c=f+FH-.25; s=STY[style]; tid=s['tidy']; lit=s['lit']
    def W(p,q,t,ops=(),mR=None,mL=None,rv=None,col=True):
        L=math.hypot(q[0]-p[0],q[1]-p[1]); ops=[(o[0],f+o[1],o[2],f+o[3]) for o in ops]
        if sd<0: p,q=(-q[0],q[1]),(-p[0],p[1]); ops=[(L-o[2],o[1],L-o[0],o[3]) for o in ops]
        return wl(Z,p,q,t,ops,mR,mL,f,c,M,rv,col,'wood' if t<.13 else 'concrete'),ops
    pt=lambda x,y,z=0:P(M,sd*x,y,f+z)
    bx=lambda x0,y0,z0,x1,y1,z1,m,bev=.0,col=False:Z.box(min(sd*x0,sd*x1),y0,f+z0,max(sd*x0,sd*x1),y1,f+z1,m,bev,M=M,col=col)
    a0=math.degrees(math.atan2(M[1][0],M[0][0]))
    def pr(n,x,y,z=0,rot=0,sc=1.0,col='box',tilt=(0,0)): q=pt(x,y,z); Z.prop(n,q.x,q.y,q.z,a0+sd*rot,sc,col,'wood',tilt)
    # пол и потолок
    R=dict(kit=(1.64,.3,4.45,3.6),bed=(4.55,.3,7.35,3.6),hall=(1.64,3.7,6.0,6.0),bath=(6.1,3.7,7.35,6.0),liv=(.07,6.12,4.45,11.7),bd2=(4.55,6.12,7.35,11.7)); FM=dict(kit='lino_k',bed=s['fl'],hall='lino_b',bath='metlah',liv=s['fl'],bd2=s['fl'])
    q4=lambda x0,y0,x1,y1:(min(sd*x0,sd*x1),y0,max(sd*x0,sd*x1),y1)
    for n,(x0,y0,x1,y1) in R.items(): plate(Z,M,*q4(x0,y0,x1,y1),f,FM[n],col=False,seg=2.2); plate(Z,M,*q4(x0,y0,x1,y1),c,'ceiling',up=False,col=False,seg=2.8)
    for q in ((1.5,.3,7.35,6.12),(.0,6.0,7.35,11.7)): Z.col(*q4(*q)[:2],f-.2,*q4(*q)[2:],f,'wood',M); Z.col(*q4(*q)[:2],c,*q4(*q)[2:],c+.2,'concrete',M)
    for (x0,y0,x1,y1) in ((2.0,3.6,3.3,3.7),(4.65,3.6,5.95,3.7),(2.0,6.0,3.3,6.12),(4.65,6.0,5.95,6.12)): plate(Z,M,*q4(x0,y0,x1,y1),f+.001,'door_br',col=False)
    # наружные стены
    F=[o for o in openings(k,1,0,balc(b,i,k,0))]; B_=[o for o in openings(k,1,1,balc(b,i,k,1))]; rel=lambda L,x0,rev=False:[((x0-o[2]) if rev else (o[0]-x0),o[1]-f,(x0-o[0]) if rev else (o[2]-x0),o[3]-f) for o in L]
    W((1.64,0),(4.5,0),.3,rel([o for o in F if o[0]<4.4],1.64),mL=s['kit'],rv=('wood_w',.16,.3)); Db,ob=W((4.5,0),(7.35,0),.3,rel([o for o in F if o[0]>4.4],4.5),mL=s['bed'],rv=('wood_w',.16,.3))
    W((7.35,12),(4.5,12),.3,rel([o for o in B_ if o[0]>4.4],7.35,True),mL=s['bd2'],rv=('wood_w',.16,.3)); W((4.5,12),(.07,12),.3,rel([o for o in B_ if o[0]<4.4],4.5,True),mL=s['liv'],rv=('wood_w',.16,.3))
    W((7.5,.3),(7.5,3.6),.15,(),mL=s['bed']); W((7.5,3.6),(7.5,6.0),.15,(),mL='tile_white'); W((7.5,6.0),(7.5,11.7),.15,(),mL=s['bd2']); W((0,11.7),(0,6.12),.07,(),mL=s['liv'])
    W((1.5,6.0),(1.5,3.65),.14,[(.3,0,1.6,2.1)],mL=s['hall'],rv=('door_br',),col=False); W((1.5,3.65),(1.5,.3),.14,(),mL=s['kit'],col=False); W((.0,6.0),(1.64,6.0),.12,(),mL=s['liv'],col=False)
    d1,d2=(.36,0,1.66,2.1),(3.01,0,4.31,2.1)
    D,o=W((1.64,3.6),(7.35,3.6),.10,[d1,d2],rv=('wood_w',),mR=None,mL=None); W((1.64,3.6),(4.5,3.6),.10,[d1],mR=s['kit'],col=False); W((4.5,3.6),(7.35,3.6),.10,[(.15,0,1.45,2.1)],mR=s['bed'],col=False); W((1.64,3.6),(6.05,3.6),.10,[d1,d2],mL=s['hall'],col=False); W((6.05,3.6),(7.35,3.6),.10,(),mL='tile_white',col=False)
    for q in o: frame(Z,D,q,.10,'wood_w',w=.08)
    D,o=W((1.64,6.0),(7.35,6.0),.12,[d1,d2],rv=('wood_w',)); W((1.64,6.0),(6.05,6.0),.12,[d1,d2],mR=s['hall'],col=False); W((6.05,6.0),(7.35,6.0),.12,(),mR='tile_white',col=False); W((1.64,6.0),(4.5,6.0),.12,[d1],mL=s['liv'],col=False); W((4.5,6.0),(7.35,6.0),.12,[(.15,0,1.45,2.1)],mL=s['bd2'],col=False)
    for q in o: frame(Z,D,q,.12,'wood_w',w=.08)
    W((4.45,3.6),(4.45,.3),.10,(),mR=s['kit'],mL=s['bed']); W((4.45,11.7),(4.45,6.12),.10,(),mR=s['liv'],mL=s['bd2']); D,o=W((6.0,6.0),(6.0,3.7),.10,[(.5,0,1.8,2.1)],mR=s['hall'],mL='tile_white',rv=('wood_w',)); frame(Z,D,o[0],.10,'wood_w',w=.08)
    # стёкла и невидимая преграда в окнах; балконная дверь у «своих» квартир открыта
    for (L,back) in ((F,0),(B_,1)):
        for (x0,z0,x1,z1) in L:
            door=x1-x0<.85; y=.18 if not back else 11.82;
            if door: # распахнутая дверь на балкон
                HD=M@Matrix.Translation((sd*x0,.3 if not back else 11.7,0))@Rz((78 if not back else -78) if sd>0 else (102 if not back else -102)); Z.box(0,-.025,z0+.02,.78,.025,z0+.9,'wood_w',.006,M=HD); Z.box(0,-.025,z0+.9,.08,.025,z1-.03,'wood_w',M=HD); Z.box(.70,-.025,z0+.9,.78,.025,z1-.03,'wood_w',M=HD); Z.box(.08,-.025,z1-.12,.70,.025,z1-.03,'wood_w',M=HD); continue
            Z.pane([P(M,sd*x,y,z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))],'glass' if tid else 'glass_dirty'); Z.col(*q4(x0,y-.05,x1,y+.05)[:2],z0,*q4(x0,y-.05,x1,y+.05)[2:],z1,'clip',M)
            yy=.32 if not back else 11.68; cm={'home':'curt_w','zina':'curt_g','old':'curt_r','loot':'curt_w','nest':'curt_g'}[style]
            for (xa,xb) in ((x0-.22,x0+.16),(x1-.16,x1+.22)): # шторы складками
                n=7; g=[(xa+(xb-xa)*j/n,yy+(.05 if j%2 else .0)*(1 if not back else -1)) for j in range(n+1)]
                for (p,q) in zip(g[:-1],g[1:]):
                    for fl in (0,1): v=[P(M,sd*p[0],p[1],f+.12),P(M,sd*q[0],q[1],f+.12),P(M,sd*q[0],q[1],z1+.12),P(M,sd*p[0],p[1],z1+.12)]; Z.face(v if fl else v[::-1],cm)
            bx(x0-.35,yy-.02,z1-f+.12,x1+.35,yy+.02,z1-f+.15,'door_br')
            [bx(x0+.05+j*.11,yy+(.02 if not back else -.10),.12,x0+.12+j*.11,yy+(.10 if not back else -.02),.68,'enamel',.012) for j in range(int((x1-x0-.1)/.11))]
    # свет
    lamp=lambda x,y,w,m='em_warm',col=WARM,rng=6,blink=0:(bx(x-.02,y-.02,FH-.55,x+.02,y+.02,FH-.25,'steel_dark'),Z.cyl(pt(x,y,FH-.62),pt(x,y,FH-.50),.20,m,14,r1=.10),Z.light(*pt(x,y,FH-.70),col,w,.35,.35,rng=rng,blink=blink))
    if lit>.5: lamp(2.3,8.9,62*lit); lamp(3.0,1.9,46*lit); lamp(3.6,4.8,28*lit); lamp(6.0,8.9,30*lit,'em_winr',(1,.55,.32)); k%2 and lamp(5.9,1.9,26*lit)
    elif lit>0: lamp(3.6,4.8,16,'em_cool',COLD,5,1); q=pt(2.0,8.0,.5); Z.light(q.x,q.y,q.z,(.35,.55,1.0),12,.3,.3,(180,0,0),rng=4)
    else: # гнездо: светятся наросты
        for (x,y,n,rr) in ((.6,11.2,(.7,-.7,0),.95),(6.9,7.0,(-1,.2,0),.8),(2.8,5.7,(0,-1,.4),.6),(4.0,1.2,(-1,0,.2),.7)): q=pt(x,y,.35 if y>6 else 1.2); growth(Z,q.x,q.y,q.z,tuple(M.to_3x3()@Vector((sd*n[0],n[1],n[2]))),rr,8); Z.light(q.x,q.y,q.z+.6,(.35,1,.55),14,.3,.3,rng=5)
        Z.dark(*[v for v in (0,0,0,0,0,0)]) if False else None
    J=lambda a:r.uniform(-a,a); tl=lambda:(0,0) if tid or r.random()<.45 else (r.choice((-88,86,0)),r.choice((0,8)))
    # ковры, картины
    fy=lambda x0,y0,x1,y1,m,z=.012:Z.face([pt(*v,z) for v in (((x0,y0),(x1,y0),(x1,y1),(x0,y1)) if sd>0 else ((x0,y0),(x0,y1),(x1,y1),(x1,y0)))],m)
    M3=M.to_3x3()
    def rug(tex,x,y,L,w,along=True,a=0): # ковёр с орнаментом (tools/carpets.py): L — длинная сторона
        q=pt(x,y,.014); e=M3@Vector((0,1,0) if along else (1,0,0)); Z.decal(tex,tuple(q),(0,0,1),L,w,rot=math.atan2(e.y,e.x)+math.radians(a),off=.002)
    rug('carpet_red' if style!='zina' else 'carpet_grn',2.3,9.0,2.9,2.28,a=J(3)); rug('carpet_run',5.75,9.0,2.8,1.1,a=J(2))
    if tid: v=[pt(4.444,y,z) for y,z in ((7.5,1.1),(9.9,1.1),(9.9,2.45),(7.5,2.45))]; Z.decal('carpet_wall',tuple(pt(4.444,8.7,1.78)),tuple(M3@Vector((-sd,0,0))),2.4,1.35,off=.012) # ковёр на стене
    for (x,y,rot,n) in ((.10,9.9,90,'hanging_picture_frame_02'),(7.33,8.0,-90,'hanging_picture_frame_01'),(1.68,4.05,90,'hanging_picture_frame_01')): pr(n,x,y,1.65,rot,1.0,None)
    # большая комната
    pr('sofa_02',3.95,8.7,0,-90+(0 if tid else J(20))); pr('CoffeeTable_01',2.55 if tid else 2.2,8.7,0,90+(0 if tid else J(40)),.8,'box',(0,0) if tid else (180,0)) if tid else pr('CoffeeTable_01',2.0,8.4,.42,60,.8,'box',(180,0)); pr('drawer_cabinet' if style=='loot' else 'vintage_cabinet_01',.48,8.35 if style!='loot' else 7.6,0,90); pr('ArmChair_01',3.6,10.7,0,-140+J(10)); pr('side_table_01',.42,10.15,0,90); pr('Television_01',.42,10.15,.55,80); pr('potted_plant_01' if tid else 'trashbag',.6,11.25,0,40,.9 if tid else 1,None)
    if tid and lit>.5 and style!='zina': q=pt(.70,10.15,.86); Z.light(q.x,q.y,q.z,(.35,.55,1),16,.3,.3,(0,90 if sd>0 else -90,0),rng=4,blink=1); v=[pt(.632,y,z) for y,z in ((9.96,.66),(10.30,.66),(10.30,.94),(9.96,.94))]; Z.face(v if sd>0 else v[::-1],'em_tv')
    # спальня
    pr('old_bed_frame',6.82,10.2,0,0+(0 if tid else 9),1.0); bx(6.40,9.25,.40,7.24,11.12,.62,'plaster_white',.05); bx(6.38,9.22,.58,7.26,10.55,.68,'carpet_g' if style!='home' else 'suit',.05); bx(6.50,10.65,.60,7.14,11.05,.76,'plaster_white',.06); pr('painted_wooden_cabinet_02' if tid else 'drawer_cabinet',4.95,7.55,0,90,.95); pr('painted_wooden_nightstand',6.05,11.35,0,0); pr('alarm_clock_01',6.05,11.35,.62,10,1,None); pr('wooden_bookshelf_worn',4.92,9.8,0,90,.95) if style in('home','old','zina') else pr('wooden_bookshelf_worn',5.4,9.4,.5,60,.9,'box',(84,0))
    # детская или вторая спальня
    pr('vintage_day_bed',6.85,2.3,0,-90) if tid else pr('vintage_day_bed',6.5,2.1,0,-70); pr('SchoolDesk_01',4.95,1.2,0,90); pr('SchoolChair_01',5.5,1.3,0,-80+J(30)); tid and pr('rubber_duck_toy',5.9,.6,.05,30,1,None); [bx(5.5+j*.16,2.9+J(.1),0,5.62+j*.16,3.02,.12,('toy_r','toy_b','toy_y')[j%3],.01) for j in range(4)]; style=='home' and rug('carpet_grn',5.7,2.1,1.8,1.41,a=12)
    # кухня
    pr('electric_stove',1.98,.72,0,90); bx(1.64,1.05,0,2.22,1.85,.86,'wood_w',.01,True); bx(1.62,1.02,.86,2.26,1.88,.90,'steel_plain',.006); bx(1.72,1.15,.80,2.12,1.75,.905,'black',.02); Z.tube([pt(1.72,1.45,.9),pt(1.72,1.45,1.14),pt(1.92,1.45,1.16),pt(1.94,1.45,1.08)],.012,'chrome',7); bx(1.64,1.88,0,2.2,2.45,1.55,'enamel',.05,True); bx(2.2,1.95,.62,2.23,2.38,.65,'steel_dark'); bx(2.2,2.34,.7,2.25,2.37,1.2,'chrome',.006)
    [bx(1.64,.9+j*.55,1.45,1.98,1.42+j*.55,2.1,'wood_w',.01) for j in range(2)]; Tb=M@Matrix.Translation((sd*3.95,1.25,f))
    table(Z,Tb,0,0,0,.8,1.1,.76,'wood_w') if tid else None; pr('painted_wooden_stool',3.4,1.7,0 if tid else .19,20,.85,'box',(0,0) if tid else (90,0)); pr('painted_wooden_stool',3.95,2.15,0,50,.85); tid and (pr('vintage_electric_kettle',3.9,1.0,.76,40,1,None),pr('russian_food_cans_01',4.1,1.5,.76,10,1.2,None),pr('potted_plant_04',3.3,.45,.0 if False else .87,0,1,None)); pr('pot_enamel_01',2.0,.65,.87,20,1,None); pr('painted_wooden_cabinet',4.08,3.0,0,-90,.8) if k%2 else pr('wicker_basket_01',4.1,3.2,0,10,1.2,None)
    # ванная
    bx(6.12,3.75,0,7.33,4.45,.56,'enamel',.06,True); bx(6.24,3.84,.56,7.22,4.36,.565,'lens_dark'); Z.tube([pt(7.28,4.1,.9),pt(7.05,4.1,.95),pt(7.02,4.1,.85)],.014,'chrome',7); Z.cyl(pt(7.0,5.55,0),pt(7.0,5.55,.40),.17,'enamel',14); bx(6.82,5.75,.38,7.18,5.96,.82,'enamel',.03); bx(6.9,4.75,.74,7.33,5.2,.88,'enamel',.04); bx(7.325,4.75,1.2,7.345,5.2,1.8,'mirror'); Z.cyl(pt(7.2,4.97,0),pt(7.2,4.97,.75),.05,'enamel',10)
    lit>.5 and Z.light(*pt(6.7,4.9,2.3),COLD,16,.3,.3,rng=4)
    # прихожая
    bx(5.2,5.78,1.55,6.0,5.99,1.62,'door_br',.01); [bx(5.25+j*.14,5.90,.75+j%2*.1,5.36+j*.14,5.99,1.52,('suit','glove','shirt','curt_r','steel_blue')[j],.03) for j in range(5)]; pr('painted_wooden_nightstand',5.75,4.02,0,180,.9); [bx(3.5+j*.24,3.74,0,3.6+j*.24,4.0,.12,'black',.03) for j in range(4)]; bx(4.14,3.70,1.04,4.66,3.715,2.01,'door_br',.01); bx(4.2,3.705,1.1,4.6,3.725,1.95,'mirror'); bx(4.10,3.70,.96,4.70,3.84,1.0,'door_br',.01)
    if style=='zina':
        pr('medical_box',2.4,8.7,.45,20,1,None); pr('medical_box',3.0,10.9,0,-30,1); [pr('potted_plant_02',x,y,z,rr,.7,None) for x,y,z,rr in ((1.5,11.4,0,0),(3.3,11.3,0,90),(5.0,11.3,0,40),(4.1,.55,0,10))]; pr('vintage_radio_transceiver',.42,7.05,.95,90,1,None)
    if not tid: [pr(n,2+r.random()*4.5,7+r.random()*4,.02,r.uniform(0,360),1.0,None) for n in ('cardboard_box_01','trashbag','office_notepads','vintage_suitcase')]; [Z.decal('grime_floor',tuple(pt(2+r.random()*4,1+r.random()*9.5,0)),(0,0,1),1.6,1.6,r.uniform(0,6),.006) for _ in range(4)]
def zu():
    Z=Zone('ZU'); r=random.Random(51)
    for (b,i) in STAIR: stairs5(Z,b,i,r)
    for (b,i),L in OPEN.items():
        for (k,sd),st in L.items(): flat(Z,b,i,k,sd,st,r)
    def rm(M,x0,y0,z0,x1,y1,z1): p,q=P(M,x0,y0,z0),P(M,x1,y1,z1); Z.rooms.append((min(p.x,q.x),min(p.y,q.y),z0,max(p.x,q.x),max(p.y,q.y),z1))
    for (b,i),(k0,k1) in STAIR.items(): rm(sec(b,i),-1.6,.05,FL(k0)-1.6 if k0 else -.5,1.6,6.1,RF+2.3)
    for (b,i),L in OPEN.items():
        for (k,sd) in L: rm(sec(b,i),*((1.5,.05) if sd>0 else (-7.5,.05)),FL(k)-.2,*((7.5,11.95) if sd>0 else (-1.5,11.95)),FL(k+1)-.2); rm(sec(b,i),*((0,6.1) if sd>0 else (-1.5,6.1)),FL(k)-.2,*((1.5,11.95) if sd>0 else (0,11.95)),FL(k+1)-.2)
    ents_u(Z); return Z
def ents_u(Z):
    """подъезды и квартиры: логова, припасы, записи, метки"""
    def q(b,k,sd,x,y,z=.05): return P(sec(b,1),sd*x,y,FL(k)+z)
    E=lambda t,b,k,sd,x,y,z=.05,rot=0,**kw:Z.ent(t,*q(b,k,sd,x,y,z),rot,**kw); D=lambda i,b,k,sd,x,y,**kw:Z.den(i,*q(b,k,sd,x,y),**kw); mk=lambda i,b,k,sd,x,y,z=.05:E('mark',b,k,sd,x,y,z,id=i)
    for i,b,k,sd,x,y in (('a1n','A',1,1,6.2,2.2),('a1m','A',1,1,5.8,9.0),('a0l','A',0,-1,2.4,9.6),('a4h','A',4,-1,5.8,9.2),('b0h','B',0,1,5.8,9.2),('b2l','B',2,-1,5.8,8.6),('b2m','B',2,-1,2.6,1.9),('b3n','B',3,1,6.2,2.2),('b3m','B',3,1,5.6,9.0),('b4o','B',4,1,5.8,9.0),('c4h','C',4,-1,5.8,9.0),('c4l','C',4,1,5.8,9.0)): D(i,b,k,sd,x,y)
    for t,b,k,sd,x,y,z,kw in (('pickup','A',0,-1,3.2,5.0,.05,dict(kind='ammo_shotgun')),('pickup','A',0,-1,5.4,2.6,.05,dict(kind='battery')),('crate','A',0,-1,1.2,7.0,0,{}),('pickup','A',1,1,2.4,2.8,.05,dict(kind='medkit')),('pickup','A',1,1,3.4,10.9,.05,dict(kind='grenade')),('pickup','A',3,1,5.4,4.7,.05,dict(kind='medkit')),('pickup','A',4,-1,3.6,5.4,.05,dict(kind='ammo_rifle')),('pickup','A',4,-1,5.6,2.7,.05,dict(kind='cells')),
        ('pickup','B',0,1,3.4,5.3,.05,dict(kind='medkit')),('pickup','B',0,1,2.8,2.8,.05,dict(kind='ammo_rifle')),('pickup','B',2,-1,3.4,5.1,.05,dict(kind='grenade')),('pickup','B',2,-1,5.4,2.7,.05,dict(kind='ammo_shotgun')),('crate','B',2,-1,1.0,10.6,0,{}),('pickup','B',3,1,5.2,4.8,.05,dict(kind='battery')),('pickup','B',4,1,3.4,4.8,.05,dict(kind='medkit')),('pickup','B',4,1,5.3,2.7,.05,dict(kind='cells')),('pickup','B',4,1,2.9,11.0,.05,dict(kind='ammo_rifle')),
        ('pickup','C',4,-1,3.4,5.0,.05,dict(kind='medkit')),('pickup','C',4,1,3.4,5.0,.05,dict(kind='ammo_rifle')),('pickup','C',4,1,5.2,2.7,.05,dict(kind='cells')),('crate','C',4,1,1.0,10.6,0,{}),('tape','B',4,1,3.72,1.45,.77,dict(id='log_town'))): E(t,b,k,sd,x,y,z,0,**kw)
    mk('zina','A',3,1,3.1,7.3); mk('zland','A',3,1,.0,5.1); mk('astair','A',1,1,0,5.1); mk('bland','B',3,1,0,5.1)
    for i,b,k,x,y,z,sz in (('a_in','A',0,0,5.0,1.2,(2.6,1.8,2.4)),('a_z','A',3,0,5.0,1.2,(2.8,2.0,2.4)),('b_in','B',0,0,5.0,1.2,(2.6,2.6,2.4)),('b_mid','B',2,0,5.0,1.2,(2.8,2.8,2.4))): E('trigger',b,k,1,x,y,z,0,id=i,s=[sz[0],sz[2],sz[1]])
# ---------------------------------------------------------------- двор
def lamp5(Z,x,y,rot=0,h=6.2,w=420,on=True,col=WARM):
    z=H(x,y); M=Matrix.Translation((O+x,y,z))@Rz(rot); Z.cyl(P(M,0,0,-.4),P(M,0,0,h),.075,'steel_grey',10,r1=.05); Z.cyl(P(M,0,0,-.1),P(M,0,0,.5),.13,'steel_dark',12); Z.tube([P(M,0,0,h-.2),P(M,0,-.35,h+.15),P(M,0,-1.1,h+.25)],.035,'steel_grey',8); Z.box(-.16,-1.65,h+.16,.16,-1.0,h+.32,'steel_dark',.04,M=M); Z.box(-.12,-1.6,h+.13,.12,-1.05,h+.16,'em_warm' if on else 'lens_dark',M=M); Z.col(-.12,-.12,-.4,.12,.12,h,'metal',M)
    if on: q=P(M,0,-1.32,h+.05); Z.light(q.x,q.y,q.z,col,w,.4,.4,rng=13,angle=120)
def drop(x0,x1): pass
def tcar(Z,x,y,rot,col,r):
    """занесённая снегом легковая машина: нос смотрит в −y. Кузов и кабина — замкнутые оболочки, стёкла и мелочи лежат поверх, стоит по склону сугроба"""
    M0=Matrix.Translation((O+x,y,H(x,y)))@Rz(rot); a_=math.radians(rot); hw=lambda u,v:H(x+u*math.cos(a_)-v*math.sin(a_),y+u*math.sin(a_)+v*math.cos(a_)); q=[[hw(u,v) for v in (-1.28,1.28)] for u in (-.7,.7)]
    ex=Vector((1,0,(sum(q[1])-sum(q[0]))/2.8)).normalized(); ez=ex.cross(Vector((0,1,(q[0][1]+q[1][1]-q[0][0]-q[1][0])/5.12))).normalized(); ey=ez.cross(ex); M=Matrix.Translation((O+x,y,sum(map(sum,q))/4-.03))@Rz(rot)@Matrix((ex,ey,ez)).transposed().to_4x4(); w=.80; B=lambda *q,m,b=.0:Z.box(*q,m,b,M=M)
    # кузов: сечения вдоль машины (y, низ, верх, полуширина)
    ST=[(-2.02,.40,.69,.70),(-1.96,.34,.77,.77),(-1.70,.32,.80,.79),(-.96,.30,.88,w),(0,.28,.90,w),(.60,.28,.905,w),(1.20,.30,.90,w),(1.70,.32,.87,.79),(1.94,.34,.85,.77),(2.02,.40,.77,.70)]
    ring=lambda y_,b,t,h:[(-h+.10,y_,b),(-h,y_,b+.10),(-h,y_,t-.11),(-h+.07,y_,t),(h-.07,y_,t),(h,y_,t-.11),(h,y_,b+.10),(h-.10,y_,b)]
    R=[[P(M,*q) for q in ring(*s)] for s in ST]
    for a,b in zip(R[:-1],R[1:]):
        for k in range(8): l=(k+1)%8; Z.face([a[k],a[l],b[l],b[k]],'black' if k==7 else col)
    Z.face(R[0][::-1],col); Z.face(R[-1],col)
    # кабина: усечённая пирамида, 4 стороны и крыша со скруглённой кромкой
    lo=[(-.73,-.92,.89),(.73,-.92,.89),(.73,1.16,.89),(-.73,1.16,.89)]; mi=[(-.62,-.38,1.33),(.62,-.38,1.33),(.62,.80,1.33),(-.62,.80,1.33)]; hi=[(-.55,-.28,1.38),(.55,-.28,1.38),(.55,.70,1.38),(-.55,.70,1.38)]
    for k in range(4): l=(k+1)%4; Z.face([P(M,*q) for q in (lo[k],lo[l],mi[l],mi[k])],col); Z.face([P(M,*q) for q in (mi[k],mi[l],hi[l],hi[k])],col)
    Z.face([P(M,*q) for q in hi],col)
    def glass(k,u0,u1,v0,v1): # окно на стороне кабины k: доли вдоль и по высоте; под стеклом тёмный уплотнитель
        a,b,c,d=(Vector(q) for q in (lo[k],lo[(k+1)%4],mi[(k+1)%4],mi[k])); n=(b-a).cross(d-a).normalized(); at=lambda u,v:(a.lerp(b,u)).lerp(d.lerp(c,u),v)
        for (e,off,m) in ((.018,.006,'black'),(0,.012,'lens_dark')):
            Z.face([P(M,*(at(u,v)+n*off)) for u,v in ((u0-e,v0-e*2.5),(u1+e,v0-e*2.5),(u1+e,v1+e*2.5),(u0-e,v1+e*2.5))],m)
    glass(0,.07,.93,.12,.90); glass(2,.08,.92,.16,.88); glass(1,.20,.49,.12,.86); glass(1,.54,.82,.12,.86); glass(3,.18,.46,.12,.86); glass(3,.51,.80,.12,.86)
    def turned(s,yy,prof,m,n=20): # точёная деталь колеса: (радиус, вынос наружу)
        g=[[P(M,s*(w+a),yy+math.cos(t)*r_,.30+math.sin(t)*r_) for t in (2*math.pi*i/n for i in range(n))] for r_,a in prof]
        for a,b in zip(g[:-1],g[1:]):
            for i in range(n): k=(i+1)%n; f=[a[i],a[k],b[k],b[i]]; Z.face(f if s>0 else f[::-1],m,smooth=True)
    for s in (-1,1):
        X=lambda a,b:sorted((s*a,s*b))
        for yy in (-1.28,1.28): # колёса: тёмная арка, шина, диск, колпак
            Z.cyl(P(M,s*(w-.30),yy,.355),P(M,s*(w+.004),yy,.355),.365,'black',24,smooth=False)
            turned(s,yy,((.298,-.16),(.300,.006),(.286,.026),(.206,.030),(.196,.016)),'rubber'); turned(s,yy,((.198,.016),(.186,.024),(.150,.010),(.088,.012)),'steel_grey'); turned(s,yy,((.088,.012),(.078,.030),(.040,.036),(.004,.037)),'chrome')
        for yy,z0,z1 in ((-.74,.38,.86),(.14,.36,.87),(.88,.60,.87)): B(X(w-.004,w+.003)[0],yy-.005,z0,X(w-.004,w+.003)[1],yy+.005,z1,m='black') # щели дверей
        for yy in (-.02,.76): B(X(w,w+.03)[0],yy-.08,.73,X(w,w+.03)[1],yy+.06,.755,m='chrome',b=.006)
        B(X(w-.004,w+.010)[0],-.87,.57,X(w-.004,w+.010)[1],.87,.60,m='chrome') # молдинг между арками
        B(X(.72,.88)[0],-.80,.93,X(.72,.88)[1],-.72,1.03,m=col,b=.02) # зеркало
        Z.cyl(P(M,s*.50,-2.00,.585),P(M,s*.50,-2.050,.585),.105,'chrome',18); Z.cyl(P(M,s*.50,-2.04,.585),P(M,s*.50,-2.062,.585),.088,'tw_w',18); B(X(.62,.69)[0],-2.050,.51,X(.62,.69)[1],-2.022,.66,m='toy_y',b=.006)
        B(X(.40,.66)[0],2.022,.53,X(.40,.66)[1],2.050,.70,m='steel_red',b=.008); B(X(.31,.385)[0],2.022,.53,X(.31,.385)[1],2.045,.70,m='tw_w',b=.006)
        for yy in (-2.085,2.085): B(X(.48,.56)[0],yy-.035,.34,X(.48,.56)[1],yy+.035,.52,m='rubber',b=.01) # клыки бамперов
    B(-.38,-2.040,.50,.38,-2.022,.67,m='black'); [B(-.38,-2.050,.515+j*.034,.38,-2.036,.525+j*.034,m='chrome') for j in range(5)]
    for d_ in (-1,1): Y=lambda a,b:sorted((d_*a,d_*b)); B(-.82,Y(2.030,2.10)[0],.37,.82,Y(2.030,2.10)[1],.47,m='steel_grey',b=.02); B(-.26,Y(2.10,2.112)[0],.37,.26,Y(2.10,2.112)[1],.475,m='tw_w')
    snowcap(Z,M@Matrix.Translation((0,.21,0)),1.16,1.04,1.375,.17,int(x*7),.03); snowcap(Z,M@Matrix.Translation((0,-1.42,.832))@Rx(math.degrees(math.atan(.08/.74))),1.26,.70,.0,.10,int(x*3)+2,.0); snowcap(Z,M@Matrix.Translation((0,1.56,.880))@Rx(-math.degrees(math.atan(.03/.5))),1.26,.62,.0,.13,int(x*5),.0)
    Z.col(-.78,-2.1,0,.78,2.1,1.0,'metal',M0); Z.col(-.78,-.8,1.0,.78,.7,1.45,'metal',M0)
def fence(Z,pts):
    for a,b in zip(pts[:-1],pts[1:]):
        a,b=Vector(a),Vector(b); d=b-a; n=max(1,round(d.length/2.5)); 
        for i in range(n):
            p=a+d*(i+.5)/n; q=T(O+p.x,p.y,H(p.x,p.y)-.25,math.degrees(math.atan2(d.y,d.x))); w=d.length/n; Z.box(-w/2+.02,-.07,0,w/2-.02,.07,2.45,'tw_pl',.0,M=q); [Z.box(-w/2+.14+j*(w-.28)/4,-.10,.35,-w/2+.14+(j+.86)*(w-.28)/4,-.07,2.2,'conc_dirty',.02,M=q) for j in range(4) if a.y<48]; Z.box(-w/2-.06,-.12,0,-w/2+.06,.12,2.6,'tw_pl',M=q)
        Z.col(0,-.12,-1,d.length,.12,2.4,'concrete',T(O+a.x,a.y,0,math.degrees(math.atan2(d.y,d.x)))); Z.col(0,-.12,2.4,d.length,.12,14,'clip',T(O+a.x,a.y,0,math.degrees(math.atan2(d.y,d.x))))
def garages(Z,r):
    """ряд гаражей вдоль южной стороны, ворота на север"""
    for i in range(6):
        x=-49+i*4.1; M=Matrix.Translation((O+x+2,-43.5,0))@Rz(180); w,d,h=3.9,5.6,2.7; op=i in (1,4); m=('steel_green','steel_red','corrug','steel_blue','rust','steel_green')[i]
        o=[(.45,0,3.45,2.3)]; D=wl(Z,(-w/2,0),(w/2,0),.16,o,m,'steel_dark',-.3,h,M,('steel_dark',)); [wl(Z,p,q,.12,[],m,'steel_dark',-.3,h,M) for p,q in (((w/2,0),(w/2,d)),((w/2,d),(-w/2,d)),((-w/2,d),(-w/2,0)))]; plate(Z,M,-w/2,.1,w/2,d,.03,'conc_dirty'); plate(Z,M,-w/2,.1,w/2,d,h-.02,'steel_dark',up=False); Z.box(-w/2-.12,-.25,h,w/2+.12,d+.12,h+.08,'steel_dark',M=M,col=True); snowcap(Z,M@Matrix.Translation((0,d/2-.05,0)),w+.2,d+.3,h+.08,.34,i,.12)
        for s in (0,1): # створки
            HD=D@Matrix.Translation((.45 if s==0 else 3.45,-.02,0))@Rz((-108 if s==0 else 288) if op else (0 if s==0 else 180)); Z.box(.02,-.035,.05,1.47,.02,2.27,m,.01,M=HD,col=True); [Z.box(.1,-.06,z,1.4,-.035,z+.07,'steel_dark',M=HD) for z in (.3,1.2,2.0)]
        if op:
            Z.dark(*sorted((O+x+2-w/2,O+x+2+w/2)),0,0,0,0) if False else None
            rack(Z,O+x+.7,-46.0,.03,90,2.0); Z.prop('metal_tool_chest',O+x+3.3,-48.2,.03,-90); Z.prop('Barrel_02',O+x+3.4,-46.6,.03,0); Z.prop('hand_truck',O+x+1.0,-48.4,.03,30); bulk(Z,M,0,3.0,h-.05,'em_warm',WARM,30,6); Z.ent('pickup',O+x+2.0,-47.6,.10,0,kind=('ammo_rifle','medkit')[i%2]); Z.ent('pickup',O+x+2.8,-47.2,.10,0,kind=('grenade','battery')[i%2])
def playground(Z,r):
    x0,y0=O+PLAY[0],PLAY[1]
    # ракета-лазалка
    M=T(x0-2.4,y0+1.0,H(*PLAY)); R_=1.25
    for i in range(10):
        a=2*math.pi*i/10; prof=[(R_*1.0,0),(R_*1.12,1.2),(R_*1.05,2.6),(R_*.72,4.0),(.10,5.6)]; Z.tube([P(M,math.cos(a)*q,math.sin(a)*q,z) for q,z in prof],.028,('toy_r','toy_b')[i%2],7)
    for q,z in ((1.12,1.2),(1.05,2.6),(.72,4.0),(1.03,.45),(1.10,1.9),(.90,3.3)): Z.tube([P(M,math.cos(2*math.pi*j/20)*R_*q,math.sin(2*math.pi*j/20)*R_*q,z) for j in range(21)],.024,'toy_y',7)
    [Z.box(-.03,-1.75,0,.03,-1.05,1.5,'toy_r',.01,M=M@Rz(a),col=False) for a in (0,90,180,270)]; Z.cyl(P(M,0,0,5.5),P(M,0,0,6.1),.05,'toy_r',8,r1=.01); Z.col(-1.2,-1.2,0,1.2,1.2,3.8,'metal',M)
    # качели, горка, песочница, лавки
    M=T(x0+3.6,y0+2.6,H(PLAY[0]+3.6,PLAY[1]+2.6),20); [Z.tube([P(M,sx*1.7,sy*.8,0),P(M,sx*1.5,0,2.3)],.035,'toy_b',8) for sx in (-1,1) for sy in (-1,1)]; Z.tube([P(M,-1.6,0,2.3),P(M,1.6,0,2.3)],.04,'toy_b',8)
    for x,a in ((-.7,.12),(.7,-.05)): [Z.tube([P(M,x+s*.22,0,2.3),P(M,x+s*.22,math.sin(a)*1.75,2.3-math.cos(a)*1.75)],.010,'steel_grey',5) for s in (-1,1)]; Z.box(x-.26,math.sin(a)*1.75-.12,2.3-math.cos(a)*1.75-.03,x+.26,math.sin(a)*1.75+.12,2.3-math.cos(a)*1.75+.01,'toy_r',.01,M=M); snowcap(Z,M@Matrix.Translation((x,math.sin(a)*1.75,0)),.5,.22,2.3-math.cos(a)*1.75,.06,3,.0)
    M=T(x0+1.0,y0-4.0,H(PLAY[0]+1,PLAY[1]-4),-35); Z.box(-.4,-.4,1.6,.4,.4,1.66,'toy_y',.01,M=M); [Z.cyl(P(M,a,b,0),P(M,a,b,2.4),.03,'toy_r',7) for a in (-.4,.4) for b in (-.4,.4)]; Z.box(-.32,0,-.03,.32,3.0,.0,'steel_plain',M=M@Matrix.Translation((0,.4,1.62))@Matrix.Rotation(-.56,4,'X')); [Z.box(s-.02,0,-.03,s+.02,3.0,.14,'toy_r',M=M@Matrix.Translation((0,.4,1.62))@Matrix.Rotation(-.56,4,'X')) for s in (-.33,.33)]; [Z.box(-.32,-.55-j*.22,1.36-j*.3,.32,-.40-j*.22,1.40-j*.3,'toy_y',M=M) for j in range(5)]; Z.col(-.45,-1.3,0,.45,2.6,1.2,'metal',M)
    M=T(x0-4.8,y0-3.6,H(PLAY[0]-4.8,PLAY[1]-3.6),10); [Z.box(*q,'planks',.01,M=M) for q in ((-1.3,-1.3,0,1.3,-1.2,.35),(-1.3,1.2,0,1.3,1.3,.35),(-1.3,-1.2,0,-1.2,1.2,.35),(1.2,-1.2,0,1.3,1.2,.35))]; snowcap(Z,M,2.4,2.4,.1,.22,9,.0)
    M=T(x0-7.0,y0+4.2,H(PLAY[0]-7,PLAY[1]+4.2)); Z.cyl(P(M,0,0,0),P(M,0,0,2.3),.07,'planks',9); Z.cyl(P(M,0,0,2.2),P(M,0,0,2.9),1.3,'toy_r',18,r1=.05); Z.cyl(P(M,0,0,2.195),P(M,0,0,2.2),1.28,'tw_w',18); Z.cyl(P(M,0,0,.0),P(M,0,0,.42),.85,'planks',14) # грибок
    for (x,y,a) in ((-3,6.0,0),(5.6,-2.0,90),(-8.6,-.5,95)): Z.prop('painted_wooden_bench',x0+x,y0+y,H(PLAY[0]+x,PLAY[1]+y)-.02,a,1.3)
def tree(Z,x,y,h,r):
    """голая северная берёза"""
    z=H(x,y)-.2; p=Vector((O+x,y,z)); pts=[p]; d=Vector((r.uniform(-.1,.1),r.uniform(-.1,.1),1))
    for i in range(6): pts.append(pts[-1]+d*h/6); d=(d+Vector((r.uniform(-.16,.16),r.uniform(-.16,.16),0))).normalized()
    for a,b,k in zip(pts[:-1],pts[1:],range(6)): Z.cyl(a,b,.11*(1-k/7),'tw_w' if k<4 else 'bone',7,r1=.11*(1-(k+1)/7),caps=False)
    for j in range(13):
        t=r.uniform(.35,.98)*6; i=min(5,int(t)); q=pts[i].lerp(pts[i+1],t-i); a=r.uniform(0,6.28); L=(1.05-t/6)*h*.36+.35; u=Vector((math.cos(a),math.sin(a),r.uniform(.5,1.0))).normalized(); e=q+u*L; Z.cyl(q,e,.026,'bone',5,r1=.008,caps=False)
        for _ in range(2): s=r.uniform(.35,.85); q2=q.lerp(e,s); a2=a+r.uniform(-1.0,1.0); Z.cyl(q2,q2+Vector((math.cos(a2),math.sin(a2),r.uniform(.2,.9))).normalized()*L*.45,.012,'bone',4,r1=.004,caps=False)
    Z.col(O+x-.12,y-.12,z,O+x+.12,y+.12,z+3,'wood')
SW=dict(e=[(-13.6,'o'),(-9.6,'o'),(5.2,'o'),(9.0,'o')],n=[(-25.2,'o'),(-28.4,'o'),(-33.2,'o'),(-35.9,'o'),(-38.6,'o'),(-42.2,'o'),(-45,'o'),(-47.8,'o')],w=[(-2,'o'),(3.6,'o'),(8.0,'o'),(-13,'O'),(-9.6,'O'),(-6.2,'O')],s=[(-47.4,'O'),(-44.0,'O'),(-40.6,'O'),(-37.6,'d'),(-33.4,'d'),(-29,'o'),(-25,'o')])
def swall(k,lower=True): # стена школы: точки p→q (внутренность слева) и проёмы первого этажа (окна спортзала высокие)
    x0,y0,x1,y1=SCH; p,q=dict(e=((x1,y0),(x1,y1)),n=((x1,y1),(x0,y1)),w=((x0,y1),(x0,y0)),s=((x0,y0),(x1,y0)))[k]; f=dict(e=lambda c:c-y0,n=lambda c:x1-c,w=lambda c:y1-c,s=lambda c:c-x0)[k]; E=[]
    for c,kd in SW[k]:
        if kd=='O': E.append((f(c)-1.15,2.9,f(c)+1.15,6.1,'o'))
        else: E.append((f(c)-.95,1.5,f(c)+.95,3.4,kd))
    if k=='e': E.append((f(-2)-1.1,.6,f(-2)+1.1,3.0,'n'))
    return p,q,E
def school_ext(Z,r):
    x0,y0,x1,y1=SCH; M=T(O,0,0); h=8.6
    for k in 'enws':
        p,q,E=swall(k); L=(Vector(q)-Vector(p)).length; busy=[e for e in E if e[3]>5]
        for i in range(int((L-1.2)//3.6)):
            a=1.6+i*(L-3.2-1.9)/max(1,int((L-1.2)//3.6)-1)
            if not any(a<e[2]+.4 and a+1.9>e[0]-.4 for e in busy): E.append((a,5.5,a+1.9,7.4,'w' if r.random()<.2 else 'd'))
        ops=[e[:4] for e in E]; D=wl(Z,p,q,.35,ops,None,None,0,h,M,('tw_w',0,.18),col=False)
        for (a,b,m) in ((0,.6,'tw_pl'),(.6,4.5,'tw_w'),(4.5,4.9,'tw_b'),(4.9,h,'tw_w'),(h,h+.5,'tw_pl')): cl=[(o[0],max(a,o[1]),o[2],min(b,o[3])) for o in ops if o[1]<b-.01 and o[3]>a+.01]; wl(Z,p,q,.35,cl,mR=m,z0=a,z1=b,M=M,col=False,uvk=4.0)
        for e in E:
            if e[4]=='n': frame(Z,D,e[:4],.35,'steel_blue')
            else: win(Z,D,e[:4],.18,e[4],r)
        Z.col(0,0,4.6 if k in 'en' else 6.4,L,.35,h,'concrete',D)
    # крыльцо, козырёк, надпись
    M2=M@Matrix.Translation((x1,-2,0)); [Z.box(-.0,-2.4-j*.0,-.3,1.9+j*.34,2.4+j*.0,.6-j*.15,'terrazzo',.01,M=M2,col=True) for j in range(4)]; Z.box(0,-2.6,3.35,2.3,2.6,3.55,'tw_pl',.03,M=M2,col=True); snowcap(Z,M2@Matrix.Translation((1.15,0,0)),2.3,5.2,3.55,.3,4,.12); [Z.cyl(P(M2,2.05,s*2.3,.6),P(M2,2.05,s*2.3,3.35),.09,'tw_w',12) for s in (-1,1)]; [Z.col(1.95,s*2.3-.1,.6,2.15,s*2.3+.1,3.35,'concrete',M2) for s in (-1,1)]; Z.box(.9,-.5,3.27,1.2,.5,3.35,'em_warm',M=M2); q=P(M2,1.2,0,3.2); Z.light(q.x,q.y,q.z,WARM,190,1.0,.3,rng=10)
    Z.decal('sign_school',(O+x1,-2,4.7),(1,0,0),7.4,1.05,off=.05); Z.decal('sign_shelter',(O+x1,1.0,2.2),(1,0,0),1.1,1.1,off=.03)
    Z.box(x0-.25,y0-.25,h,x1+.25,y1+.25,h+.14,'roofing',M=M,col=True); [Z.box(*q,'tw_pl',M=M,col=True) for q in ((x0,y0,h+.14,x1,y0+.3,h+.7),(x0,y1-.3,h+.14,x1,y1,h+.7),(x0,y0+.3,h+.14,x0+.3,y1-.3,h+.7),(x1-.3,y0+.3,h+.14,x1,y1-.3,h+.7))]; snowcap(Z,M@Matrix.Translation(((x0+x1)/2,(y0+y1)/2,0)),x1-x0-1,y1-y0-1,h+.12,.34,8,0)
    [Z.box(x,y,h+.14,x+1.6,y+1.6,h+1.3,'steel_grey',.03,M=M,col=True) for x,y in ((-44,-8),(-34,4),(-30,-10))]; [Z.pipe([(O+x,y,h+.5),(O+x,y,.3)],.07,'steel_grey',10,2.6) for x,y in ((x1+.12,y0+.3),(x1+.12,y1-.3))]; icicles(Z,M,(x1+.24,y0,h),(x1+.24,y1,h),44,r)
    Z.cyl((O+x1+3.5,-6.5,0),(O+x1+3.5,-6.5,8),.05,'steel_plain',9) # флагшток
def boiler_ext(Z,r):
    x0,y0,x1,y1=BOI; M=T(O,0,0); h=9.0
    def wall(p,q,E):
        ops=[e[:4] for e in E]; D=wl(Z,p,q,.4,ops,None,None,0,h,M,('brick',0,.2),col=False)
        for (a,b,m) in ((0,.5,'tw_pl'),(.5,h-.4,'brick'),(h-.4,h+.4,'tw_pl')): cl=[(o[0],max(a,o[1]),o[2],min(b,o[3])) for o in ops if o[1]<b-.01 and o[3]>a+.01]; wl(Z,p,q,.4,cl,mR=m,z0=a,z1=b,M=M,col=False,uvk=3.0)
        for e in E:
            if e[4]=='n': frame(Z,D,e[:4],.4,'steel_yellow')
            else:
                a,c,b,f,_=e; n=max(2,round((b-a)/.8)); [Z.box(a+(b-a)*i/n-.025,.12,c,a+(b-a)*i/n+.025,.17,f,'steel_dark',M=D) for i in range(1,n)]; [Z.box(a,.12,c+(f-c)*i/4-.02,b,.17,c+(f-c)*i/4+.02,'steel_dark',M=D) for i in range(1,4)]; Z.pane([D@Vector(v) for v in ((a,.145,c),(b,.145,c),(b,.145,f),(a,.145,f))],'glass_dirty'); Z.col(a,.05,c,b,.3,f,'clip',D)
        for x in range(1,int((Vector(q)-Vector(p)).length/4)+1): Z.box(x*4-.18,-.14,0,x*4+.18,0,h-.4,'brick',M=D)
    wall((x0,y0),(x1,y0),[(1.0,4.2,4.4-.6,7.6,'o'),(5.0,.0,8.0,3.2,'n'),(8.6,4.2,11.4,7.6,'o'),(12.6,4.2,15.4,7.6,'o'),(16.6,4.2,19.4,7.6,'o')]); wall((x1,y0),(x1,y1),[(2.6,.0,3.9,2.2,'n'),(8.6,4.2,11.4,7.6,'o')]); wall((x1,y1),(x0,y1),[(4.6,4.2,7.4,7.6,'o'),(12.6,4.2,15.4,7.6,'o')]); wall((x0,y1),(x0,y0),[(4.6,4.2,7.4,7.6,'o')])
    Z.box(x0-.2,y0-.2,h+.0,x1+.2,y1+.2,h+.2,'roofing',M=M,col=True); snowcap(Z,M@Matrix.Translation(((x0+x1)/2,(y0+y1)/2,0)),x1-x0,y1-y0,h+.2,.36,2,.1); Z.box(x0+4.6,y0-1.3,3.6,x0+8.4,y0,3.76,'steel_dark',.02,M=M); [Z.box(x0+6.2,y0-.6,3.5,x0+6.8,y0-.3,3.6,'em_warm',M=M)]; Z.light(O+x0+6.5,y0-.8,3.4,WARM,170,1,.3,rng=10); Z.decal('sign_boiler',(O+x0+6.5,y0,4.05),(0,-1,0),4.6,.62,off=.2)
    # труба: пронзает нейтральную плоскость и уходит к воде
    cx,cy=29.0,60.0; hh=33.2; b=O+cx
    for (z0,z1,ra,rb,m) in ((-.5,2.4,2.2,1.95,'tw_pl'),(2.4,12,1.75,1.52,'brick'),(12,14.4,1.52,1.46,'tw_w'),(14.4,20,1.46,1.34,'brick'),(20,22.4,1.34,1.28,'tw_w'),(22.4,28,1.28,1.16,'brick'),(28,30.4,1.16,1.12,'toy_r'),(30.4,hh,1.12,1.06,'brick')): Z.cyl((b,cy,z0),(b,cy,z1),ra,m,24,r1=rb,caps=False)
    Z.cyl((b,cy,hh),(b,cy,hh+.3),1.2,'conc_dirty',24); Z.cyl((b,cy,hh+.29),(b,cy,hh+.31),.85,'black',20); [Z.tube([(b+(1.8+.0*z if z<2 else 1.85-.024*z)*math.cos(a),cy+(1.85-.024*z)*math.sin(a),z) for z in range(3,34,3)],.02,'steel_dark',5) for a in (-1.7,-1.45)]; [Z.box(b-1.15*0+(1.85-.024*z)*math.cos(-1.575)-.16,cy+(1.85-.024*z)*math.sin(-1.575)-.02,z,b+(1.85-.024*z)*math.cos(-1.575)+.16,cy+(1.85-.024*z)*math.sin(-1.575)+.02,z+.03,'steel_dark') for z in [3+j*.42 for j in range(71)]]; Z.col(b-1.6,cy-1.6,-1,b+1.6,cy+1.6,14,'concrete'); Z.col(b-1.15,cy-1.15,14,b+1.15,cy+1.15,hh,'concrete')
    [Z.box(b-1.2,cy-.12,z,b+1.2,cy+.12,z+.2,'em_red',M=None) for z in (22.6,)] if False else [Z.box(b+math.cos(a)*1.25-.09,cy+math.sin(a)*1.25-.09,29.0,b+math.cos(a)*1.25+.09,cy+math.sin(a)*1.25+.09,29.25,'em_red',.03) for a in (0,1.57,3.14,4.71)]
    Z.pipe([(O+x1,58,5.6),(O+27.6,58.6,5.6)],.62,'rust',16,1.4); [Z.cyl((O+26,58.4,0),(O+26,58.4,5),.08,'steel_dark',8)]
    # теплотрасса: трубы в изоляции на опорах к дому A
    for k in (0,.62): Z.pipe([(O+4,55+k,1.15),(O-3,55+k,1.15),(O-3,55+k,4.4),(O-10,55+k,4.4),(O-10,55+k,1.15),(O-14,55+k,1.15),(O-14-k,46,1.15)],.24,'insul' if k==0 else 'tw_pl',14,2.2)
    [Z.box(O+x-.2,54.8,0,O+x+.2,55.9,.95,'conc_dirty',.02,col=True) for x in (1.5,-1.5,-11.6)]; [Z.box(O+x-.08,54.9,.0,O+x+.08,55.8,4.1,'steel_dark') for x in (-4.4,-8.6)]
    # куча угля
    for (x,y,s) in ((1.0,63.5,2.6),(-1.2,61.0,1.7)): Z.rock((O+x,y,-.3),(s,s*.9,s*.62),'black',seed=int(s*3),nu=18,nv=8,amp=.25)
    Z.col(O-2.4,60,-1,O+3.2,66,1.1,'gravel' if False else 'concrete')
def poles(Z):
    """антенна дворовой сети, провода между домами, бельевые верёвки"""
    for a,b,s in (((-12,40,16.5),(33,20,16.4),2.6),((-30,40,16.4),(-30,10,8.8),1.6),((36,-6,16.5),(12,-36,16.5),1.8),((36,30,16.4),(14,53,9.2),1.4)): Z.cable((O+a[0],a[1],a[2]),(O+b[0],b[1],b[2]),s,.02,'cable',18); Z.cable((O+a[0]+.3,a[1],a[2]+.1),(O+b[0]+.3,b[1],b[2]+.1),s*1.1,.014,'cable',18)
    for x in (-37,-31): Z.cyl((O+x,30.0,-.2),(O+x,30.0,2.2),.04,'steel_dark',8); Z.box(O+x-.6,29.97,2.15,O+x+.6,30.03,2.2,'steel_dark')
    for k in (-.5,0,.5): Z.cable((O-37+k*0,30+0,2.2),(O-31,30,2.2),.08+abs(k)*.05,.006,'cable',8)
    r=random.Random(4)
    for i in range(9): x=-36.4+i*.62; w=r.uniform(.32,.5); h=r.uniform(.45,.95); [Z.face([Vector((O+x,30+.004*s,2.13)),Vector((O+x+w,30+.004*s,2.12)),Vector((O+x+w+.03,30+.02*s+.08,2.12-h)),Vector((O+x-.02,30+.02*s+.05,2.13-h))][::s],r.choice(('curt_w','shirt','wood_w','curt_g'))) for s in (1,-1)]
def camp5(Z,r):
    """стоянка «Полюса»: сорок ящиков с кристаллами"""
    cx,cy=CAMPC; k=0
    for (gx,gy,a) in ((0,0,8),(3.4,.6,-4),(-3.4,.8,14),(.4,3.6,-10),(-3.0,4.2,3),(3.9,4.2,6)):
        M=T(O+cx+gx,cy+gy,H(cx+gx,cy+gy),a); Z.box(-1.15,-.85,0,1.15,.85,.12,'planks',.01,M=M)
        for z in range(2 if gy<3 else 1):
            for ix in (-.72,0,.72):
                for iy in (-.38,.38):
                    if k>=40: continue
                    k+=1; zz=.12+z*.62; q=M@Matrix.Translation((ix,iy,zz)); [Z.box(sx*.30-.03,sy*.30-.03,0,sx*.30+.03,sy*.30+.03,.58,'steel_dark',M=q) for sx in (-1,1) for sy in (-1,1)]; Z.box(-.33,-.33,0,.33,.33,.05,'steel_yellow',M=q); Z.box(-.33,-.33,.54,.33,.33,.59,'steel_yellow',M=q)
                    for j in range(3): b=r.uniform(-.15,.15),r.uniform(-.15,.15); Z.cyl(q@Vector((b[0],b[1],.05)),q@Vector((b[0]+r.uniform(-.1,.1),b[1]+r.uniform(-.1,.1),r.uniform(.28,.5))),r.uniform(.05,.09),'em_cry',5,r1=.01)
        Z.col(-1.15,-.8,0,1.15,.8,1.3 if gy<3 else .72,'metal',M); q=P(M,0,0,1.6); Z.light(q.x,q.y,q.z,(.25,.85,1.0),46,1.4,.8,(180,0,0),rng=8)
    for (x,y,a) in ((-7.6,3.0,75),(8.6,5.6,-70)): Z.prop('tent',O+cx+x,cy+y,H(cx+x,cy+y)-.05,a,1.0,'box')
    for (x,y,a) in ((-6.4,-3.6,35),(7.2,-2.6,-40),(0,8.6,180)): Z.prop('flood_lights',O+cx+x,cy+y,H(cx+x,cy+y),a,1.0,'box'); q=T(O+cx+x,cy+y,H(cx+x,cy+y),a)@Vector((0,-.6,2.1)); Z.light(q.x,q.y,q.z,(1,.95,.86),520,.6,.4,(62,0,a),kind='area',rng=16)
    for (x,y,a) in ((-4.6,-5.2,10),(-2.4,-5.8,0),(3.0,-5.4,-12),(5.4,-4.2,-30),(-8.4,-1.6,80),(9.6,.8,95)): Z.prop('concrete_road_barrier_02',O+cx+x,cy+y,H(cx+x,cy+y)-.03,a,1.0)
    Z.prop('portable_generator',O+cx+6.4,cy+2.0,H(cx+6.4,cy+2),20); [Z.prop('old_military_crate',O+cx+x,cy+y,H(cx+x,cy+y),a) for x,y,a in ((-5.4,1.0,10),(-5.6,2.0,-14),(6.2,8.4,30),(-1.8,7.2,5))]
def roadk(x,y): # <0 — расчищенный асфальт
    return min(dpath(x,y)-1.75-.5*noise.noise(Vector((x*.5,y*.5,2))),math.hypot(x-CAMPC[0],y-CAMPC[1])-7.6-1.2*noise.noise(Vector((x*.4,y*.4,6)))) or 1e-4
def outdoors(pg):
    """земля двора кончается в толще стен: кусок клетки внутри здания вырезается, иначе сугробы вылезают в подъездах и в котельной"""
    def cut(P_,ax,c,s): # часть выпуклого куска, где s*(координата−c)>0
        R=[]
        for a,b in zip(P_,P_[1:]+P_[:1]):
            u,v=s*(a[ax]-c),s*(b[ax]-c)
            if u>0: R.append(a)
            if (u>0)!=(v>0): R.append(a.lerp(b,u/(u-v)))
        return R if len(R)>2 else None
    L=[pg] if len(pg)>2 else []
    for q,m in zip(FOOT,(.29,.29,.29,.34,.39)):
        x0,y0,x1,y1=O+q[0]+m,q[1]+m,O+q[2]-m,q[3]-m; N=[]
        for P_ in L:
            if max(v.x for v in P_)<=x0 or min(v.x for v in P_)>=x1 or max(v.y for v in P_)<=y0 or min(v.y for v in P_)>=y1: N.append(P_); continue
            for ax,c,s in ((0,x0,-1),(0,x1,1),(1,y0,-1),(1,y1,1)): # отрезаем по одной стороне, остаток режем дальше
                if P_: A=cut(P_,ax,c,s); A and N.append(A); P_=cut(P_,ax,c,-s)
        L=N
    return L
def zt():
    Z=Zone('ZT'); r=random.Random(5); s=.75
    xs=[-150,-120,-96,-80,-70]+[-62+i*s for i in range(int(120/s)+1)]+[66,76,92,116,146]; ys=[-140,-110,-86,-70,-62]+[-54+i*s for i in range(int(130/s)+1)]+[84,94,110,136,160]; hh=[[H(x,y) for y in ys] for x in xs]; i0=len(Z.b.f)
    fine=lambda x,y:-62<x<58 and -54<y<76
    CE=[(i,j) for i in range(len(xs)-1) for j in range(len(ys)-1)]; CE.sort(key=lambda c:not fine((xs[c[0]]+xs[c[0]+1])/2,(ys[c[1]]+ys[c[1]+1])/2)); done=False
    for i,j in CE:
        cx,cy=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2; f=fine(cx,cy)
        if not f and not done: Z.solid_from(i0,'snow'); done=True
        ix=((i,j),(i+1,j),(i+1,j+1),(i,j+1)); q=[Vector((O+xs[a],ys[b],hh[a][b])) for a,b in ix]; g=[roadk(xs[a],ys[b]) for a,b in ix] if f else [1]*4
        for sg,mt in ((-1,'road'),(1,'snow' if f else 'snowfar')): # клетка на границе режется по линии
            pg=[]
            for k in range(4):
                a,b,u,v=q[k],q[(k+1)%4],g[k]*sg,g[(k+1)%4]*sg
                if u>0: pg.append(a)
                if (u>0)!=(v>0): pg.append(a.lerp(b,u/(u-v)))
            for pg in outdoors(pg): Z.face(pg,mt,uv=[(v.x/4,v.y/4) for v in pg],smooth=True)
    for b in BL: shell(Z,b,r)
    school_ext(Z,r); boiler_ext(Z,r); garages(Z,r); playground(Z,r); poles(Z); camp5(Z,r)
    for (x,y,a,on) in ((-37,-33,20,1),(-20,-30.5,200,1),(-3,-27.0,180,1),(13.5,-14,90,1),(17,3,90,0),(3,23.6,150,1),(-12,30.6,170,1),(-34,29.5,180,1),(-12,-5.4,180,1),(24.4,9,90,1),(16,33,60,1),(12,46.5,40,1),(29,43,20,0),(-16,16,250,1)): lamp5(Z,x,y,a,on=bool(on))
    fence(Z,[(-51,-49.6),(-54,-49.6),(-54,49),(-46,49.5),(-46,70),(46,70),(46,-49),(-24,-49.6)]); fence(Z,[(-54,-40.2),(-49.6,-40.2)]) if False else None
    for (x,y,a,c) in ((-14,-29.8,95,'toy_b'),(-6.4,-31.0,88,'tw_w'),(9.6,-29.4,100,'toy_r'),(24.6,4.6,4,'steel_green'),(25.4,22.6,-6,'tw_b'),(-38,31.0,92,'toy_b')): tcar(Z,x,y,a,c,r)
    for (x,y,h) in ((-17,8,8),(-14.6,11,7),(-19,18,8.5),(19.5,-8,7.5),(21,-16,8),(-27,-26,7),(-6,24,7.4),(20.8,24,7.6),(-40,27,8),(0,44,8),(38,46,7),(-52,24,8),(15,-29,6.6)): tree(Z,x,y,h,r)
    for (x,y,a,n) in ((-15.4,-30.6,10,'metal_trash_can'),(24.8,19.0,40,'trashbag'),(24.4,18.4,0,'trashbag'),(24.9,17.4,80,'metal_trash_can')): Z.prop(n,O+x,y,H(x,y),a,1.2)
    # небо-океан: слабый зеленоватый свет сверху
    for x in (-30,8,40):
        for y in (-24,14,52): Z.light(O+x,y,33.5,SKYC,2600,34,34,rng=1,dyn=False)
    ents_t(Z); return Z
def ents_t(Z):
    E=lambda t,x,y,z=.05,rot=0,**k:Z.ent(t,O+x,y,H(x,y)+z,rot,**k); mk=lambda i,x,y,z=.05:E('mark',x,y,z,id=i)
    mk('startt',-45,-36); mk('gate',-47,-38); mk('school',-18.6,-2); mk('yard',0,-4); mk('camp',*CAMPC); mk('adoor',-23.5,31.6); mk('bdoor',27.8,14.5); mk('boiler',10.5,49.6); mk('cdoor',2.5,-31.6)
    for i,(b,x,y,z) in dict(roofa=('A',0,9.2,RF+.1),roofb=('B',0,9.4,RF+.1),hutb=('B',0,3.6,RF+2.75),roofc=('C',4.0,8.6,RF+.1),rez1=('C',-3.2,3.2,RF+.1),rez2=('C',-4.0,2.6,RF+.1)).items(): q=P(sec(b,1),x,y,z); Z.ent('mark',*q,0,id=i)
    for i,x,y in (('ga1',-42.9,-46.6),('ga2',-30.6,-46.6),('na',-30,48.0),('nb',-2.4,47.4),('eb',44.0,-14),('sc',28.0,-44),('ns',-48,19),('en',37,41.5),('wg',-52.4,-44.6),('wn',-51.5,30)): Z.den(i,O+x,y,H(x,y)+.05)
    for k,x,y,kw in (('pickup',-9.6,17,dict(kind='ammo_rifle',respawn=45)),('pickup',18.0,-6,dict(kind='medkit',respawn=45)),('pickup',1.6,9.0,dict(kind='cells',respawn=60)),('pickup',26.6,30.4,dict(kind='ammo_shotgun',respawn=45)),('pickup',-14,-26,dict(kind='grenade',respawn=60)),('pickup',9.4,17.6,dict(kind='battery',respawn=60)),('crate',-41.6,17.6,{}),('crate',20.8,46.4,{}),('crate',13.6,20.6,{}),('barrel',2.2,14.4,{}),('barrel',2.9,14.9,{}),('barrel',17.0,17.4,{}),('barrel',12.8,48.6,{}),('barrel',-20.4,-27.6,{})): E(k,x,y,.0 if k in('crate','barrel') else .06,(x*37)%360,**kw)
    q=P(sec('B',1),3.6,9.0,RF+.12); Z.ent('pickup',*q,0,kind='medkit',respawn=45); q=P(sec('B',1),-4.6,8.2,RF+.12); Z.ent('pickup',*q,0,kind='ammo_rifle',respawn=45); q=P(sec('C',1),5.6,3.0,RF+.12); Z.ent('pickup',*q,0,kind='medkit',respawn=45); q=P(sec('C',1),5.6,8.4,RF+.12); Z.ent('pickup',*q,0,kind='ammo_rifle',respawn=45); q=P(sec('C',1),-6.0,9.4,RF+.12); Z.ent('pickup',*q,0,kind='cells',respawn=60)
    q=P(sec('C',1),-2.15,-.35,RF+.2); Z.ent('mark',*q,0,id='ladtop'); q=P(sec('C',1),-2.15,-1.4,.1); Z.ent('mark',*q,0,id='ladbot')


# ---------------------------------------------------------------- школа изнутри, убежище, котельная
def zv():
    Z=Zone('ZV'); r=random.Random(77); school_in(Z,r); boiler_in(Z,r); ents_v(Z); return Z
def school_in(Z,r):
    x0,y0,x1,y1=SCH; M=T(O,0,0); f=.6; c=4.3; X0,Y0,X1,Y1=x0+.35,y0+.35,x1-.35,y1-.35; g=7.3
    lo,hi,mid='sc_lo','st_hi',2.1
    def two(p,q,t,ops,side,z0=f,z1=c,a=lo,b=hi,col=False,rv=None,sp=mid):
        for (u,v,m) in ((z0,min(sp,z1),a),(min(sp,z1),z1,b)):
            if v-u>.02: wl(Z,p,q,t,[(o[0],max(o[1],u),o[2],min(o[3],v)) for o in ops if o[1]<v-.01 and o[3]>u+.01],mR=m if side in 'RB' else None,mL=m if side in 'LB' else None,z0=u,z1=v,M=M,col=False)
        if col or rv: wl(Z,p,q,t,ops,z0=z0,z1=z1,M=M,rv=rv,col=col,surf='concrete')
    # наружные стены по комнатам: (сторона, от, до, низ, верх, краски)
    for k in 'enws':
        p,q,E=swall(k); L=(Vector(q)-Vector(p)).length; D=wl(Z,p,q,.35,[e[:4] for e in E],z0=0,z1=g,M=M,rv=('wood_w',.18,.35),col=True,surf='concrete')
        for e in E:
            if e[4]!='n' : Z.pane([D@Vector(v) for v in ((e[0],.2,e[1]),(e[2],.2,e[1]),(e[2],.2,e[3]),(e[0],.2,e[3]))],'glass_dirty'); Z.col(e[0],.05,e[1],e[2],.3,e[3],'clip',D); Z.box(e[0]-.05,.33,e[1]-.05,e[2]+.05,.55,e[1],'wood_w',.01,M=D)
            if e[4]!='n' and e[1]<2: [Z.box(e[0]+.2+j*.12,.36,f+.12,e[0]+.28+j*.12,.46,f+.72,'enamel',.012,M=D) for j in range(int((e[2]-e[0]-.4)/.12))]
    def outer(k,a,b,z0,z1,A,B,sp=mid): # внутренняя грань наружной стены на отрезке a..b (координата вдоль стены)
        p,q,E=swall(k); F=dict(e=lambda c:c-y0,n=lambda c:x1-c,w=lambda c:y1-c,s=lambda c:c-x0)[k]; u,v=sorted((F(a),F(b))); P_=Vector(p); d=(Vector(q)-P_).normalized(); p2,q2=P_+d*u,P_+d*v; ops=[(max(e[0],u)-u,e[1],min(e[2],v)-u,e[3]) for e in E if e[0]<v-.01 and e[2]>u+.01]; two(tuple(p2),tuple(q2),.35,ops,'L',z0,z1,A,B,sp=sp)
    HX=-31; CY0,CY1=-3.6,-.4; GX=-36
    def rect(a,b,c_,d,z,fl,ce,zc): 
        plate(Z,M,a,b,c_,d,z,fl,seg=2.6,col=False); plate(Z,M,a,b,c_,d,zc,ce,up=False,seg=3.0,col=False)
    rect(HX,-6.5,X1,2.5,f,'terrazzo','ceiling',c); rect(X0,CY0,HX,CY1,f,'terrazzo','ceiling',c); rect(-40.3,-.2,HX-.2,Y1,f,'parquet','ceiling',c); rect(X0,-.2,-40.5,Y1,f,'parquet','ceiling',c); rect(HX,2.7,X1,Y1,f,'lino_b','ceiling',c); rect(HX,Y0,X1,-6.7,f,'lino_k','ceiling',c); rect(-35.8,-6.0,HX-.2,CY0-.2,f,'terrazzo','ceiling',c); plate(Z,M,-35.8,Y0,HX-.2,-6.0,c,'ceiling',up=False,col=False)
    for (a,b,c_,d) in ((HX,2.5,X1,2.7),(HX,-6.7,X1,-6.5)): pass
    # полы — коллизии (над лестницей в убежище — проём)
    for q in ((X0,CY0-.2,X1,Y1),(HX-.2,Y0,X1,CY0-.2),(X0,Y0,GX+.2,CY0-.2),(GX+.2,-6.0,HX-.2,CY0-.2)): Z.col(O+q[0],q[1],f-.25,O+q[2],q[3],f,'wood')
    Z.col(O+GX,-CY1*0+CY0-.2,c,O+X1,Y1,c+.2,'concrete'); Z.col(O+X0,CY0-.2,c,O+GX,Y1,c+.2,'concrete'); Z.col(O+GX,Y0,c,O+X1,CY0,c+.2,'concrete')
    # перегородки: (p,q,проёмы,левая краска,правая краска)
    W=lambda p,q,ops,A,B,z1=c,t=.2:(two(p,q,t,ops,'R',f,z1,*A),two(p,q,t,ops,'L',f,z1,*B),two(p,q,t,ops,'',f,z1,col=True,rv=('wood_w',)),[frame(Z,M@Matrix.Translation((p[0],p[1],0))@Matrix.Rotation(math.atan2(q[1]-p[1],q[0]-p[0]),4,'Z'),o,t,'wood_w',w=.09) for o in ops])
    dr=lambda a,b:(a,f,b,f+2.25); S1,S2=(lo,hi),('st_lo','st_hi'); K=('tile_white','st_hi'); G_=('planks','st_hi')
    W((X0,CY1),(HX,CY1),[dr(44.3*-1-X0-1.3,-44.3-X0),dr(-36.4-X0,-35.1-X0)],S1,S2) # коридор | классы
    W((HX,CY1),(X1,CY1),[],S1,S1) if False else None
    W((X0,CY0-.2),(HX,CY0-.2),[dr(-44.2-X0,-42.6-X0),dr(-34.2-X0,-32.9-X0)],S2,S1) # спортзал, лестница | коридор
    W((-40.5,Y1),(-40.5,-.2),[],S2,S2); W((HX-.2,Y1),(HX-.2,-.4),[],S2,S2); W((HX-.2,CY0),(HX-.2,Y0),[],S1,K); W((HX,2.5),(X1,2.5),[dr(-28.6-HX,-27.3-HX)],S1,S2); W((HX,-6.7),(X1,-6.7),[dr(-28.6-HX,-27.3-HX)],K,S1)
    two((HX-.2,-.4),(HX-.2,CY0),.2,[(0,f,3.2,c-.7)],'B',c-.7,c,hi,hi,sp=c-.7); two((HX,2.5),(HX,-.4),.0,[],'L'); two((HX,CY0),(HX,-6.5),.0,[],'L')
    W((GX+.2,Y0),(GX+.2,CY0-.2),[],S1,S2,g,.2)
    outer('e',2.7,Y1,f,c,*S2); outer('e',-6.5,2.5,f,c,*S1); outer('e',Y0,-6.7,f,c,*K); outer('n',X1,HX,f,c,*S2); outer('n',HX-.2,-40.3,f,c,*S2); outer('n',-40.5,X0,f,c,*S2); outer('w',Y1,-.2,f,c,*S2); outer('w',CY1,CY0,f,c,*S1); outer('w',CY0-.2,Y0,f,g,*S2); outer('s',X0,GX,f,g,*S2); outer('s',GX+.2,HX-.2,-3.2,c,*S1); outer('s',HX,X1,f,c,*K)
    # спортзал: высокий, крыша пробита — сквозь дыру светит океан
    plate(Z,M,X0,Y0,GX,CY0-.2,f,'parquet',seg=2.6,col=False); plate(Z,M,X0,Y0,GX,CY0-.2,g,'ceiling',up=False,seg=1.3,col=False,holes=((-45.0,-11.4,-41.4,-8.2),)); two((X0,CY0-.2),(GX,CY0-.2),.2,[],'R',c,g,hi,hi,sp=c); Z.col(O+X0,CY0-.2,c,O+GX,CY0,g,'concrete')
    [Z.box(O+x,Y0,g-.5,O+x+.22,CY0-.2,g-.02,'steel_grey',.01) for x in (-47.6,-40.4,-37.8)]; [Z.box(O+a,b,g-.02,O+c_,d,g+1.2,'conc_layers',.03) for a,b,c_,d in ((-45.4,-11.8,-45.0,-7.9),(-41.4,-11.8,-41.0,-7.9),(-45.0,-11.8,-41.4,-11.4),(-45.0,-8.2,-41.4,-7.8))]
    for j in range(15): a=r.uniform(0,6.28); q=r.uniform(.2,2.3); s=r.uniform(.2,.6); Z.box(-s,-s*.6,-.09,s,s*.6,.09,r.choice(('conc_layers','conc_dirty','roofing')),.02,M=Matrix.Translation((O-43.2+q*math.cos(a),-9.8+q*math.sin(a),f+.10+r.random()*.12))@Matrix.Rotation(r.uniform(-.3,.3),4,'X')@Rz(r.uniform(0,180)))
    Z.cyl((O-43.2,-9.8,f),(O-43.2,-9.8,f+.012),2.6,'water_black',24); q=(O-43.2,-9.8,g+.9); Z.light(*q,TEAL,900,3.0,2.8,(0,0,0),rng=11)
    for (x,s) in ((X0+.02,1),(GX-.02,-1)): # щиты с кольцами
        Z.box(*sorted((O+x+s*.5,O+x+s*.55))[:1],-10.6,3.3,sorted((O+x+s*.5,O+x+s*.55))[1],-8.8,4.4,'wood_w',.01); Z.tube([(O+x+s*(.78+.23*math.cos(a/12*6.283)),-9.7+.23*math.sin(a/12*6.283),3.45) for a in range(13)],.012,'toy_r',6); [Z.cyl((O+x,y,4.1),(O+x+s*.5,y,3.8),.025,'steel_dark',6) for y in (-10.2,-9.2)]
    [Z.box(O+GX-.16,y-.03,f,O+GX-.02,y+.03,3.4,'planks',M=None) for y in (-15.0,-14.0,-13.0)]; [Z.cyl((O+GX-.12,-15.0,f+.2+j*.2),(O+GX-.12,-13.0,f+.2+j*.2),.018,'door_br',6) for j in range(14)]; Z.col(O+GX-.2,-15.1,f,O+GX,-12.9,3.4,'wood')
    for (x,y,rr) in ((-48.4,-14.2,0),(-48.2,-12.6,8),(-38.0,-5.2,0)): [Z.box(O+x-.9,y-.6,f+j*.16,O+x+.9,y+.6,f+.15+j*.16,('toy_b','curt_g','toy_b')[j%3],.03,M=None) for j in range(3)]; Z.col(O+x-.9,y-.6,f,O+x+.9,y+.6,f+.48,'wood')
    [Z.prop('painted_wooden_bench',O+x,y,f,a,1.2) for x,y,a in ((-38.6,-15.0,180),(-41.0,-15.05,180),(-49.0,-7.4,90))]; [Z.box(O+a,b,f+.002,O+c_,d,f+.004,'wood_w') for a,b,c_,d in ((X0+.8,-15,X0+.86,-4.6),(GX-.9,-15,GX-.84,-4.6),(-42.85,-15,-42.79,-4.6))]
    # лестница в убежище
    LX0,LX1=-34.6,-32.0; wl(Z,(HX-.2-1.6*0,-6.0),(HX-.2,-6.0),0,[]) if False else None
    zb=-3.2; flight(Z,M,LX0,LX1,-6.0,-12.6,f,zb,22,1); rail(Z,M,[(LX0-.05,-6.0),(LX0-.05,-12.0)],f,1.0,'steel_dark') if False else None
    plate(Z,M,-35.8,Y0,HX-.2,-12.6,zb,'conc_floor'); two((HX-.2,-6.0),(HX-.2,Y0),.2,[],'R',zb,f,lo,lo,sp=9); two((GX+.2,Y0),(GX+.2,-6.0),.2,[(.75,zb,2.15,zb+2.2)],'R',zb,f,lo,lo,sp=9,col=True,rv=('steel_dark',)); Z.col(O+HX-.2,Y0,zb,O+HX,-6.0,f,'concrete'); wl(Z,(-35.8,-6.0),(HX-.2,-6.0),.2,[],mR='conc_dirty',z0=zb,z1=f,M=M) if False else None
    Z.box(O-35.8,-12.6,zb,O+LX0,-6.0,f-.0,'conc_wall',.0,col=True); Z.box(O+LX1,-12.6,zb,O+HX-.2,-6.0,f,'conc_wall',.0,col=True); rail(Z,M,[(LX0-.05,-6.1),(LX0-.05,-12.55)],f,1.0,'steel_yellow')
    [bulk(Z,M,-33.4,y,z,'em_cool',COLD,50,8) for y,z in ((-5.0,c),(-14.2,1.6))]; Z.decal('sign_shelter',(O-34.0,Y0+.01,-.9),(0,1,0),1.3,1.3,off=.02); Z.decal('sign_shelter',(O-33.55,CY0+.0,3.45),(0,1,0),.7,.7,off=.02); 
    # убежище
    ux0,uy0,ux1,uy1=X0,Y0,GX-.0,-4.2; uc=-.35; plate(Z,M,ux0,uy0,ux1,uy1,zb,'conc_floor',seg=2.4); plate(Z,M,ux0,uy0,ux1,uy1,uc,'conc_layers',up=False,seg=3.0); mu=('sc_lo','plaster'); two((ux1,uy0),(ux1,uy1),.2,[(.75,zb,2.15,zb+2.2)],'L',zb,uc,*mu,sp=zb+1.5); two((ux1,uy1),(ux0,uy1),.2,[],'L',zb,uc,*mu,sp=zb+1.5,col=True); two((ux0,uy1),(ux0,uy0),.2,[],'L',zb,uc,*mu,sp=zb+1.5,col=True); two((ux0,uy0),(ux1,uy0),.2,[],'L',zb,uc,*mu,sp=zb+1.5,col=True)
    Dg=M@Matrix.Translation((GX+.2,Y0,0))@Rz(90); frame(Z,Dg,(.75,zb,2.15,zb+2.2),.2,'steel_yellow',w=.14); leaf(Z,Dg,(.75,zb,2.15,zb+2.2),.2,100,'steel_green',True,1)
    [Z.box(O+x-.2,y-.2,zb,O+x+.2,y+.2,uc,'plaster',.02,col=True) for x in (-45.4,-40.6) for y in (-9.8,)]; [Z.box(O+ux0,y-.15,uc-.32,O+ux1,y+.15,uc,'plaster',.01) for y in (-9.8,)]
    for (x,y,a) in ((-48.9,-14.0,90),(-48.9,-11.7,90),(-48.9,-7.4,90),(-46.4,-5.0,0),(-43.9,-5.0,0),(-41.4,-5.0,0)): bunk(Z,M,x,y,zb,a)
    table(Z,M@Matrix.Translation((-43.4,-9.0,zb)),0,0,0,2.2,.9,.76,'planks'); [Z.prop('painted_wooden_stool',O+x,y,zb,a,.95) for x,y,a in ((-44.2,-8.2,10),(-42.8,-8.1,40),(-43.4,-9.9,70))]; Z.prop('vintage_electric_kettle',O-43.9,-9.1,zb+.76,20,1,None); Z.prop('russian_food_cans_01',O-43.0,-8.8,zb+.76,0,1.3,None); Z.prop('pot_enamel_01',O-42.6,-9.2,zb+.76,0,1,None)
    console(Z,O-39.4,uy0+.55,zb,180,2.6); Z.prop('vintage_radio_transceiver',O-37.6,uy0+.4,zb+.80,180,1.1,None); table(Z,M@Matrix.Translation((-37.6,uy0+.45,zb)),0,0,0,1.2,.7,.78,'steel_green'); Z.prop('SchoolChair_01',O-38.0,uy0+1.35,zb,-20); Z.decal('map1',(O-42.6,uy0,zb+1.75),(0,1,0),2.2,1.5,off=.02); Z.decal('poster2',(O-46.4,uy0,zb+1.65),(0,1,0),1.0,1.4,off=.02)
    [Z.prop(n,O+x,y,zb,a,k) for n,x,y,a,k in (('Barrel_02',-36.9,-5.0,0,1),('Barrel_02',-37.6,-4.9,40,1),('old_military_crate',-38.8,-5.0,0,1),('wooden_crate_01',-38.8,-5.9,20,1),('portable_generator',-37.0,-7.2,90,1),('medical_box',-42.0,-9.1,0,1),('metal_jerrycan',-37.0,-8.2,10,1),('old_military_crate',-47.0,-15.0,0,1),('rubber_duck_toy',-45.6,-7.0,30,1),('cassette_player',-46.8,-5.0,0,1))]
    [bulk(Z,M,x,y,uc,'em_warm',WARM,w,8) for x,y,w in ((-47.2,-12.4,64),(-43.2,-7.4,90),(-39.2,-12.6,90),(-38.4,-6.6,46))]; runs(Z,O+ux0+.3,uy0+.2,uy1,uc-.35) if False else [Z.pipe([(O+ux0+.1,y,uc-.18-.1*j),(O+ux1-.1,y,uc-.18-.1*j)],.05,m,9,2.6) for j,(y,m) in enumerate(((uy0+.2,'steel_blue'),(uy0+.34,'rust')))]
    # вестибюль
    [bulk(Z,M,x,y,c,m,cl,w,9) for x,y,m,cl,w in ((-26.6,-2.0,'em_warm',WARM,120),(-29.6,1.0,'em_warm',WARM,50),(-34.6,-2.0,'em_cool',COLD,70),(-41.5,-2.0,'em_cool',COLD,26),(-47.0,-2.0,'em_cool',COLD,60))]
    for y in (-5.6,1.7): Z.box(O-27.6,y-.04,f+1.55,O-23.4,y+.04,f+1.62,'door_br',.01); [Z.box(O-27.4+j*.42,y-.10,f+.75+(j%3)*.08,O-27.12+j*.42,y+.10,f+1.52,('suit','curt_g','glove','curt_r','steel_blue','shirt')[(j*7)%6],.04) for j in range(9) if (j*5)%7!=3]; [Z.cyl((O+x,y,f),(O+x,y,f+1.6),.03,'steel_dark',7) for x in (-27.6,-25.5,-23.4)]; Z.box(O-27.6,y-.2,f+.28,O-23.4,y+.2,f+.33,'planks',.01); Z.col(O-27.6,y-.2,f,O-23.4,y+.2,f+1.6,'wood')
    Z.decal('board1',(O-30.99,.9,2.3),(1,0,0),1.9,1.3,off=.03) if False else None; [Z.decal('poster%d'%k,(O+x,yy,2.35),n,.85,1.2,off=.02) for k,x,yy,n in ((1,-30.2,2.5,(0,-1,0)),(3,-26.4,2.5,(0,-1,0)),(4,-38.5,-.4,(0,-1,0)),(5,-41.0,-.4,(0,-1,0)),(6,-39.6,-3.6,(0,1,0)),(2,-46.8,-3.6,(0,1,0)))]; Z.prop('wall_clock',O-24.4,2.48,3.2,0,1.6,None); [Z.prop('painted_wooden_bench',O+x,y,f,a,1.1) for x,y,a in ((-36.9,-3.2,180),(-40.6,-.8,0),(-29.8,-6.1,180))]; Z.prop('potted_plant_01',O-30.4,1.9,f,0,1,None); Z.prop('potted_plant_02',O-22.9,-5.9,f,0,1,None)
    # класс 1
    [(Z.prop('SchoolDesk_01',O-33.4-i*2.1+.0,2.2+j*2.0,f,-90+r.uniform(-6,6)),Z.prop('SchoolChair_01',O-32.8-i*2.1,2.2+j*2.0,f,90+r.uniform(-25,25),.9)) for i in range(3) for j in range(4) if not (i==1 and j==1)]; Z.box(O-40.30,3.2,1.5,O-40.24,7.4,2.9,'steel_green',.01); Z.box(O-40.32,3.1,1.42,O-40.2,7.5,1.5,'planks',.01); Z.decal('board1',(O-40.24,5.3,2.2),(1,0,0),3.8,1.25,off=.012); Z.prop('metal_office_desk',O-38.9,8.4,f,90); Z.prop('wooden_bookshelf_worn',O-39.9,10.6,f,90); Z.decal('map1',(O-31.21,8.6,2.4),(-1,0,0),2.0,1.4,off=.02); Z.prop('standing_chalkboard_01',O-32.0,10.9,f,-60); [bulk(Z,M,x,5.8,c,'em_warm',WARM,70,8) for x in (-33.6,-37.8)]
    # класс 2: гнездо
    for i in range(3):
        for j in range(3): Z.prop('SchoolDesk_01',O-42.4-i*2.3+r.uniform(-.5,.5),2.0+j*2.6+r.uniform(-.6,.6),f+(0 if (i+j)%2 else .36),r.uniform(0,360),1,'box',(0,0) if (i+j)%2 else (90,0))
    Z.prop('SchoolChair_01',O-45,5,f+.3,40,1,'box',(90,0)); Z.prop('wooden_bookshelf_worn',O-46.0,9.6,f+.29,20,1,'box',(88,0)); Z.box(O-49.62,3.2,1.5,O-49.56,7.0,2.9,'steel_green',.01) if False else None
    for (x,y,z,n,rr) in ((-49.0,11.0,f,(.7,-.7,.4),1.2),(-41.0,11.2,f+1.2,(-.7,-.8,0),.9),(-46.6,11.4,3.2,(0,-1,-.4),1.0),(-49.3,1.4,2.6,(1,.2,0),.8)): growth(Z,O+x,y,z,n,rr,9); Z.light(O+x+n[0],y+n[1],z+.6,(.35,1,.55),20,.3,.3,rng=6)
    # учительская
    Z.prop('metal_office_desk',O-28.6,8.8,f,0); Z.prop('metal_office_desk',O-25.4,8.8,f,0); [Z.prop('SchoolChair_01',O+x,7.8,f,170) for x in (-28.6,-25.2)]; Z.prop('drawer_cabinet',O-30.6,9.4,f,90); Z.prop('wooden_bookshelf_worn',O-30.6,5.4,f,90); Z.prop('sofa_02',O-25.2,3.4,f,180); Z.prop('television_02',O-28.2,9.0,f+.79,10,1,None); Z.prop('potted_plant_02',O-22.9,11.1,f,0,1,None); bulk(Z,M,-26.8,7.4,c,'em_warm',WARM,60,8)
    # столовая
    for i in range(2):
        for j in range(3): table(Z,M@Matrix.Translation((-25.2-i*3.0,-14.2+j*2.6,f)),0,0,0,1.8,.8,.75,'wood_w'); [Z.prop('painted_wooden_stool',O-25.2-i*3.0+a,-14.2+j*2.6+b,f,40*j,.9) for a,b in ((-.5,.75),(.5,-.75)) if (i+j)%2 or b>0]
    Z.box(O-30.8,-12.6,f,O-30.2,-8.0,f+.95,'steel_plain',.02,col=True); Z.prop('electric_stove',O-30.6,-14.0,f,90,1.1); Z.prop('electric_stove',O-30.6,-14.8,f,90,1.1); [Z.prop('pot_enamel_01',O-30.5,y,f+.95,20,1.6,None) for y in (-11.8,-10.2,-9.0)]; bulk(Z,M,-26.6,-11.4,c,'em_cool',COLD,46,8,)
    # темнота коридора и класса с гнездом
    Z.dark(O-49.6,-.2,.4,O-40.5,11.6,4.25,(.1,.1,.1,.3),.75); Z.rooms.append((O+X0,Y0,-4,O+X1,Y1,8.4))
def runs(*a): pass
def boiler_in(Z,r):
    x0,y0,x1,y1=BOI; M=T(O,0,0); h=8.6; X0,Y0,X1,Y1=x0+.4,y0+.4,x1-.4,y1-.4
    E=dict(s=((x0,y0),(x1,y0),[(1.0,4.2,3.8,7.6),(5.0,.0,8.0,3.2),(8.6,4.2,11.4,7.6),(12.6,4.2,15.4,7.6),(16.6,4.2,19.4,7.6)]),e=((x1,y0),(x1,y1),[(2.6,.0,3.9,2.2),(8.6,4.2,11.4,7.6)]),n=((x1,y1),(x0,y1),[(4.6,4.2,7.4,7.6),(12.6,4.2,15.4,7.6)]),w=((x0,y1),(x0,y0),[(4.6,4.2,7.4,7.6)]))
    for k,(p,q,ops) in E.items():
        wl(Z,p,q,.4,ops,z0=0,z1=h,M=M,rv=('brick',.2,.4),surf='concrete')
        for (a,b,m) in ((0,1.6,'tw_pl'),(1.6,h,'brick')): wl(Z,p,q,.4,[(o[0],max(a,o[1]),o[2],min(b,o[3])) for o in ops if o[1]<b-.01 and o[3]>a+.01],mL=m,z0=a,z1=b,M=M,col=False)
    plate(Z,M,X0,Y0,X1,Y1,.02,'conc_floor',seg=2.4); plate(Z,M,x0+4.8,y0,x0+8.2,y0+.5,.021,'conc_floor',col=False); plate(Z,M,X0,Y0,X1,Y1,h,'conc_layers',up=False,seg=3.2); [Z.box(O+X0,y-.14,h-.55,O+X1,y+.14,h,'steel_dark',.01) for y in (55.6,59,62.4)]
    for i,x in enumerate((9.0,14.2,19.4)): # котлы
        c=Vector((O+x,60.2,2.15)); Z.box(O+x-1.75,57.7,0,O+x+1.75,62.4,.95,'brick',.03,col=True); Z.cyl((O+x,57.5,2.15),(O+x,62.4,2.15),1.55,'insul' if i!=1 else 'rust',28); Z.cyl((O+x,57.38,2.15),(O+x,57.5,2.15),1.62,'steel_dark',28); Z.col(O+x-1.4,57.4,.9,O+x+1.4,62.4,3.55,'metal'); [Z.cyl((O+x,y,2.15),(O+x,y+.08,2.15),1.59,'steel_plain',28) for y in (58.8,60.2,61.6)]
        for s in (-1,1): Z.box(O+x+s*.62-.40,57.22,1.35,O+x+s*.62+.40,57.40,2.0,'steel_dark',.03); Z.box(O+x+s*.62-.28,57.21,1.47,O+x+s*.62+.28,57.23,1.88,'em_fire' if i!=1 else 'black',.0); [Z.cyl((O+x+s*.62-.28+j*.093,57.175,1.45),(O+x+s*.62-.28+j*.093,57.175,1.90),.014,'steel_dark',8) for j in range(7)]; [Z.box(O+x+s*.62-.30,57.165,h,O+x+s*.62+.30,57.19,h+.03,'steel_dark',.004) for h in (1.47,1.66,1.85)]; [Z.rock((O+x+s*.62-.22+j*.075,57.20,1.505+.012*((j*7)%3)),(.045,.022,.034),'em_amber' if j%2 else 'black',seed=j+i*9+(s>0)*31,nu=9,nv=6) for j in range(7) if i!=1]; Z.cyl((O+x+s*.62-.40,57.2,1.4),(O+x+s*.62-.40,57.2,1.95),.03,'chrome',7)
        if i!=1: Z.light(O+x,56.7,1.6,(1,.45,.14),170,1.4,.4,(-70,0,0),rng=9)
        Z.cyl((O+x-.5,57.33,2.75),(O+x-.5,57.38,2.75),.17,'tw_w',16); Z.cyl((O+x+.5,57.33,2.75),(O+x+.5,57.38,2.75),.17,'tw_w',16); Z.cyl((O+x-.5,57.3,2.75),(O+x-.42,57.32,2.86),.012,'black',5)
        Z.pipe([(O+x,60.2,3.65),(O+x,60.2,5.6),(O+x,64.6,5.6)],.24,'insul',14,1.8); Z.pipe([(O+x-.9,59.0,3.4),(O+x-.9,59.0,6.6),(O+X1-.3,59.0,6.6)] if i<2 else [(O+x-.9,59.0,3.4),(O+x-.9,59.0,6.6)],.12,('steel_red','steel_blue','steel_red')[i],10,2.0)
    Z.pipe([(O+X0,64.6,5.6),(O+X1,64.6,5.6)],.42,'rust',18,1.8); Z.pipe([(O+X0+.3,55,4.0),(O+X0+.3,64.9,4.0),(O+X1-.3,64.9,4.0)],.16,'steel_green',12,2.2); Z.pipe([(O+X0+.3,55,0),(O+X0+.3,55,4.0)],.16,'steel_green',12,2.2)
    # мостик вдоль северной стены
    cw=2.9; Z.box(O+6.2,63.4,cw-.08,O+X1,65.6,cw,'grate',.0,col=True); rail(Z,M,[(7.7,63.4),(X1-1.6,63.4)],cw,1.0); [Z.cyl((O+x,63.5,0),(O+x,63.5,cw),.05,'steel_yellow',8) for x in (8,13,18,23)]
    flight(Z,M,4.9,6.2,57.6,63.2,0,cw,13,1,'checker'); Z.box(O+4.9,63.2,cw-.08,O+6.2,65.6,cw,'checker'); Z.col(4.9,63.2,cw-.12,6.3,65.6,cw,surf_of('checker'),M)
    # кладовая угля — логово; пульт; верстак
    Z.box(O+20.9,52.4,0,O+21.1,55.4,3.0,'conc_dirty',.02,col=True) if False else None
    for (x,y,s) in ((22.0,63.0,1.4),(21.2,64.4,1.1)): Z.rock((O+x,y,-.2),(s,s*.9,s*.75),'black',seed=int(s*9),nu=16,nv=7,amp=.25)
    Z.col(O+20.6,62.2,0,O+23.6,65.4,.8,'concrete') if False else None
    console(Z,O+6.0,53.1,.02,180,2.2); Z.prop('metal_tool_chest',O+16.4,53.0,.02,180); Z.prop('tool_cart',O+18.6,53.4,.02,160); Z.prop('old_military_compressor',O+21.6,54.6,.02,-90); [Z.prop('metal_jerrycan',O+x,53.0,.02,a) for x,a in ((14.6,10),(15.1,-20))]; Z.prop('ArmChair_01',O+8.0,53.4,.02,160); Z.prop('side_table_01',O+4.9,56.0,.02,90); Z.prop('hand_truck',O+13.0,53.2,.02,20); locker(Z,O+19.9,52.7,.02,180); locker(Z,O+20.5,52.7,.02,180,True); [Z.prop('Barrel_02',O+x,y,.02,a) for x,y,a in ((11.6,63.9,0),(12.3,64.3,30),(16.8,64.0,10))]
    for (i,x,y,z,n) in ((1,11.6,57.0,1.3,(0,-1,0)),(2,15.8,63.9,cw+1.1,(0,-1,0)),(3,22.9,57.6,1.4,(-1,0,0))): Z.ent('valve',O+x,y,z,rot_of(*n[:2]),id='kv%d'%i); Z.pipe([(O+x-n[0]*.3,y-n[1]*.3,.0 if i!=2 else cw),(O+x-n[0]*.3,y-n[1]*.3,z),(O+x-n[0]*.3-n[1]*.0,y-n[1]*.3+.0,z+1.9)],.11,'steel_red',12,1.6)
    [bulk(Z,M,x,y,h-.55,'em_warm',WARM,150,11) for x,y in ((8.0,55.6),(14.2,55.6),(20.4,55.6))]; [bulk(Z,M,x,62.9,h-.55,'em_cool',COLD,60,9) for x in (9,18)]; Z.rooms.append((O+X0,Y0,-.5,O+X1,Y1,h+.4)); Z.decal('poster6',(O+13.0,y0+.41,2.3),(0,1,0),1.0,1.4,off=.02); Z.decal('sign_eng',(O+17.8,y0+.41,3.0),(0,1,0),1.6,.4,off=.02) if False else None
    for (x,y,z) in ((14.2,57.2,3.4),(9.6,63.9,3.6),(22.6,59.4,5.8)): Z.ent('steam',O+x,y,z,dir=[r.uniform(-.4,.4),-.5,.6])
def ents_v(Z):
    """школа, убежище и котельная"""
    f=.6; zb=-3.2; E=lambda t,x,y,z,rot=0,**k:Z.ent(t,O+x,y,z,rot,**k); mk=lambda i,x,y,z:E('mark',x,y,z,id=i)
    mk('vera5',-39.4,-14.1,zb+.05); mk('shelter',-43.2,-11.4,zb+.05); mk('petr',10.2,55.2,.05); mk('gym',-43.2,-6.4,f+.05); mk('hall5',-26.6,-2,f+.05); mk('shdoor',-35.2,-14.9,zb+.05); mk('sres1',-47.2,-9.6,zb+.05); mk('sres2',-46.0,-7.6,zb+.05); mk('sres3',-41.4,-7.0,zb+.05); mk('sres4',-44.6,-13.2,zb+.05); mk('boilin',8.2,53.6,.05); mk('kpult',6.0,54.4,.05)
    for i,x,y,z,v in (('k2a',-48.3,10.4,f,'cave'),('k2b',-42.0,10.6,f,'cave'),('k2c',-48.6,2.4,f,'cave'),('ktr',-30.0,11.0,f,'cave'),('kcn',-24.0,-14.8,f,'cave'),('kcl',-39.6,1.2,f,'cave'),('bk1',22.8,62.6,.02,'cave'),('bk2',11.6,63.0,.02,'cave'),('bk3',16.8,63.0,.02,'cave'),('gymh',-43.4,-9.6,7.0,'drop'),('gymi',-42.4,-10.4,7.0,'drop')): Z.den(i,O+x,y,z+.03,via=v)
    for x,y,z,k,rs in ((-38.9,8.9,f+.80,'ammo_pistol',0),(-33.0,11.2,f+.05,'battery',0),(-25.4,8.9,f+.80,'medkit',0),(-29.0,3.4,f+.05,'grenade',0),(-30.5,-8.6,f+1.0,'medkit',0),(-23.4,-8.0,f+.05,'ammo_shotgun',0),(-37.0,-14.4,f+.05,'cells',0),(-49.0,-4.6,f+.05,'ammo_rifle',0),(-46.6,-13.9,zb+.05,'medkit',30),(-45.9,-14.3,zb+.05,'ammo_rifle',30),(-45.2,-13.9,zb+.05,'ammo_shotgun',30),(-37.4,-11.0,zb+.05,'cells',40),(-37.4,-10.2,zb+.05,'grenade',60),(12.6,53.6,.07,'ammo_rifle',40),(18.0,56.2,.07,'medkit',40),(22.9,64.8,2.95,'cells',40),(7.4,64.9,2.95,'battery',40)): E('pickup',x,y,z,0,kind=k,**({'respawn':rs} if rs else {}))
    E('charger',-40.0,-4.26,zb+1.25); E('charger',19.0,65.56,2.9+1.25); E('tape',-33.4,2.2,f+.76,0,id='log_kid') if False else E('tape',-37.55,4.25,f+.77,-60,id='log_kid')
    for i,x,y,z,sz in (('sch_in',-24.2,-2.0,f+1.2,(2.4,5.0,2.4)),('gym_in',-43.4,-5.2,f+1.2,(3.0,1.8,2.4)),('sh_in',-35.2,-13.6,zb+1.2,(1.4,1.6,2.4)),('boi_in',10.6,54.0,1.2,(4.0,1.8,2.4))): E('trigger',x,y,z,0,id=i,s=[sz[0],sz[2],sz[1]])
# ---------------------------------------------------------------- океанская сторона
SEA2=2*N-SEA # уровень воды в прямых осях этой стороны: 12
FLO=[] # контуры льдин: по ним floes.py считает карту мелкой воды
def floe(Z,x,y,rr,seed,h=.42,ridge=0,mat='snow'):
    """льдина: изрезанный край, снежные надувы сверху, голубой скол с подмытым низом"""
    r=random.Random(seed*13+7); z=SEA2+h; A=[]; m=r.randrange(6,9)+int(rr>4); K_=[]
    for i in range(m): a=2*math.pi*(i+r.uniform(-.24,.24))/m; q=rr*r.uniform(.90,1.15); K_.append((math.cos(a)*q,math.sin(a)*q))
    for (ax,ay),(bx,by) in zip(K_,K_[1:]+K_[:1]): # прямые сколы между углами, углы чуть скруглены
        L_=math.hypot(bx-ax,by-ay); e=max(2,int(L_/.75))
        for k in range(e):
            t=(k+.5)/e; px,py=ax+(bx-ax)*t,ay+(by-ay)*t; g=1+(.10*noise.noise(Vector((px*.9+seed*3.1,py*.9,seed)))+.05*noise.noise(Vector((px*2.6,py*2.6+seed,3))))/max(1,rr*.35); A.append((px*g,py*g))
    n=len(A)
    FLO.append([(round(x+a,2),round(y+b,2)) for a,b in A]); T_=[1.0,.965]+[.965*(1-k/max(2,int(rr/.9))) for k in range(1,max(2,int(rr/.9)))]
    def top(px,py,t): return z+.09*noise.noise(Vector((px*.5,py*.5,seed)))+.07*(1-t)+min(1,(1-t)*4)*min(1,rr/4)*.20*max(0,noise.noise(Vector((px*.34+seed,py*.9,seed*3.3))))
    G=[[Vector((O+x+a*t,y+b*t,top(x+a*t,y+b*t,t)-(.075 if k==0 else 0))) for a,b in A] for k,t in enumerate(T_)]; uv=lambda F:[(v.x/4,v.y/4) for v in F]
    for a,b in zip(G,G[1:]):
        for i in range(n): j=(i+1)%n; F=[a[i],a[j],b[j],b[i]]; Z.face(F,mat,uv=uv(F),smooth=True)
    c=Vector((O+x,y,top(x,y,0))); [Z.face([G[-1][i],G[-1][(i+1)%n],c],mat,uv=uv((G[-1][i],G[-1][(i+1)%n],c)),smooth=True) for i in range(n)]
    B=[G[0]]
    for zz,k in ((z-.17,1.012),(SEA2+.10,.985),(SEA2+.02,.955),(SEA2-.12,1.03)): B.append([Vector((O+x+a*k*(1+.02*noise.noise(Vector((a*2.3,b*2.3,zz*9)))),y+b*k*(1+.02*noise.noise(Vector((b*2.3,a*2.3,zz*7)))),zz+.03*noise.noise(Vector((a*1.7,b*1.7,zz)))) ) for a,b in A])
    for a,b in zip(B,B[1:]):
        for i in range(n): j=(i+1)%n; Z.face([b[i],b[j],a[j],a[i]],'ice_edge')
    for _ in range(ridge): # гряда торосов: вздыбленные плиты
        a=r.uniform(0,6.28); q=rr*r.uniform(.35,.6); w=r.uniform(0,3.14); cx,cy=x+math.cos(a)*q,y+math.sin(a)*q; m=r.randrange(4,8)
        for k in range(m):
            u=(k-(m-1)/2)*r.uniform(.42,.62); s=r.uniform(.45,.95)*(1.15-abs(k-(m-1)/2)/m); M=Matrix.Translation((O+cx+math.cos(w)*u,cy+math.sin(w)*u,z-.12))@Rz(math.degrees(w)+90+r.uniform(-28,28))@Matrix.Rotation(r.uniform(.45,1.15),4,'X')
            chunk(Z,M,[(s,s*1.15,r.uniform(.10,.17))],seed*31+k,n=5)
def chunk(Z,M,dims,seed,n=8,top=None,sub=0,snow=.70,tilt=(.10,.34)):
    """ледяная глыба: многогранник, отколотый плоскостями. dims=[(радиус x, радиус y, полувысота)], top — плоская площадка на мировой высоте"""
    import bmesh; r=random.Random(seed*17+3); (a,b,h)=dims[0]; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.scale(bm,vec=(a*1.25,b*1.25,h),verts=bm.verts)
    def cut(co,no): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    for i in range(n):
        t=2*math.pi*(i+r.uniform(-.3,.3))/n; d=Vector((math.cos(t),math.sin(t),r.uniform(*tilt))).normalized(); cut(Vector((math.cos(t)*a*r.uniform(.80,1.0),math.sin(t)*b*r.uniform(.80,1.0),0)),d)
    if top is None:
        for i in range(3): t=r.uniform(0,6.28); d=Vector((math.cos(t)*.8,math.sin(t)*.8,r.uniform(.5,1))).normalized(); cut(Vector((0,0,h*r.uniform(.62,.9)))+Vector((d.x*a,d.y*b,0))*.3,d)
    else:
        for i in range(4): t=2*math.pi*(i+r.uniform(-.3,.3))/4; d=Vector((math.cos(t),math.sin(t),.9)).normalized(); cut(Vector((math.cos(t)*a*.80,math.sin(t)*b*.80,h)),d)
    if sub: bmesh.ops.triangulate(bm,faces=bm.faces); [bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>sub],cuts=1,use_grid_fill=True) for _ in range(3)]; bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    W={v:M@v.co for v in bm.verts}
    if sub:
        for v in bm.verts: p=W[v]; k=noise.fractal(p*.9+Vector((seed,0,0)),.8,2.1,3); fl=top is not None and abs(p.z-top)<.02; W[v]=p+(M.to_3x3()@v.normal)*(.02 if fl else .11)*k
    for f in bm.faces:
        F=[W[v] for v in f.verts]; nn=(F[1]-F[0]).cross(F[2]-F[0]); up=nn.length>1e-9 and nn.normalized().z>snow; Z.face(F,'snow' if up else 'ice',uv=[(v.x/4,v.y/4) for v in F] if up else None,smooth=up)
    bm.free()
def berg(Z,x,y,q,z,sd,i):
    """айсберг: ледяная гора с площадкой наверху, короной пиков позади и ступенями-глыбами спереди"""
    floe(Z,x,y,q+1.6,40+i,.40); hh=(z-SEA2+1.2)/2; T0=lambda X,Y,Zc,r_=0:Matrix.Translation((O+X,Y,Zc))@Rz(r_); r=random.Random(sd*5+1)
    chunk(Z,T0(x,y,z-hh,r.uniform(0,90)),[(q*.66,q*.60,hh)],sd,n=10,top=z,sub=1.1)
    for k in range(6): # корона: со стороны, противоположной ступеням
        a=sd+.95+math.pi+(k-2.5)*.42; R_=q*(.60+.10*r.random()); H_=z+[.6,2.2,3.4,2.9,1.7,.4][k]*r.uniform(.8,1.1)-SEA2+1.0; chunk(Z,T0(x+math.cos(a)*R_,y+math.sin(a)*R_,SEA2-1.0+H_/2,math.degrees(a)),[(q*r.uniform(.20,.27),q*r.uniform(.24,.32),H_/2)],sd*7+k,n=7,sub=1.1,tilt=(.12,.30))
    for k,(h_,a) in enumerate(((1.05,0),(2.1,.54),(3.15,1.08),(4.2,1.62))): a+=sd; i or Z.ent('mark',O+x+math.cos(a)*(q*.90-k*.30),y+math.sin(a)*(q*.90-k*.30),SEA2+.45+h_,0,id=f'bs{k}'); R_=q*.90-k*.30; hz=(h_+1.4)/2; chunk(Z,T0(x+math.cos(a)*R_,y+math.sin(a)*R_,SEA2+.4+h_-hz,math.degrees(a)),[(2.15,2.0,hz)],sd+k*3+20,n=8,top=SEA2+.4+h_,sub=1.0,tilt=(.06,.20))
ROUTE=[(35.5,-14.5,6.4),(30.5,-3.2,4.0),(37.2,3.4,3.6),(31.4,10.4,3.5),(23.6,13.8,3.2),(26.4,22.0,3.6),(18.6,26.6,3.5),(10.5,31.2,3.8)]
BERG=[(9.5,40.5,6.2,17.5,3),(-25,-41,7.0,17.6,5),(43,-26,5.2,17.4,8)] # x,y,радиус,высота площадки
SUB=(-13,2)
def zo():
    Z=Zone('ZO'); r=random.Random(9); i0=0; taken=[]
    for i,(x,y,q) in enumerate(ROUTE): floe(Z,x,y,q,i+1,.44,1 if i in (0,5) else 0); taken.append((x,y,q))
    for i,(x,y,q,z,sd) in enumerate(BERG): # айсберг со ступенями
        berg(Z,x,y,q,z,sd,i); taken.append((x,y,q+1.6))
    big=[(-12,1,9.5),(-36,-40,6.2),(-10,-41,6.0),(41,-38,4.6),(20,41,4.6),(-4,42,5.2),(-16,38,4.8),(3,-18,5.5),(12,2,5.0),(-30,-18,6.0),(-34,14,6.4),(-22,26,5.0),(16,-34,5.6),(48,18,5.0),(0,16,4.4)]
    for i,(x,y,q) in enumerate(big):
        if any(math.hypot(x-a,y-b)<q+c_+.8 for a,b,c_ in taken): q=min([q]+[math.hypot(x-a,y-b)-c_-.9 for a,b,c_ in taken]); 
        if q<1.6: continue
        floe(Z,x,y,q,60+i,r.uniform(.36,.5),2 if q>4 else 0); taken.append((x,y,q))
    for i in range(1500): # мелкие льдины между большими
        x,y=r.uniform(-66,64),r.uniform(-70,64); q=min([math.hypot(x-a,y-b)-c_ for a,b,c_ in taken])-r.uniform(1.0,2.0); 
        if q<1.15: continue
        q=min(q,r.choice((1.6,2.2,3.0,3.8))); floe(Z,x,y,q,100+i,r.uniform(.28,.44)); taken.append((x,y,q))
        if len(taken)>120: break
    # рубка подводной лодки, пробившая лёд
    sx,sy=SUB; M=T(O+sx,sy,SEA2,24); L=[(-3.6,0),(-3.2,.62),(-1.6,1.02),(1.2,1.0),(2.8,.55),(3.3,0),(2.8,-.55),(1.2,-1.0),(-1.6,-1.02),(-3.2,-.62)]; H0=3.7
    for a,b in zip(L,L[1:]+L[:1]): Z.face([P(M,a[0],a[1],-1),P(M,a[0]*.93,a[1]*.9,H0),P(M,b[0]*.93,b[1]*.9,H0),P(M,b[0],b[1],-1)],'gun_black' if False else 'steel_dark',uv=[(a[0]/3,-.3),(a[0]/3,1.2),(b[0]/3,1.2),(b[0]/3,-.3)])
    Z.face([P(M,a*.93,b*.9,H0) for a,b in L][::-1],'steel_dark'); Z.box(-1.1,-2.6,1.9,.3,2.6,2.05,'steel_dark',.05,M=M,col=True); Z.col(-3.3,-.9,-1,3.0,.9,H0,'metal',M); [Z.cyl(P(M,x,0,H0),P(M,x,0,H0+hh),rr_,'steel_grey',12) for x,hh,rr_ in ((-1.4,2.4,.11),(-.6,1.7,.08),(.5,2.9,.05))]; Z.box(-1.7,-.18,H0+2.3,-1.1,.18,H0+2.6,'steel_dark',.04,M=M); [Z.box(1.0,-1.06,.3+j*.42,1.5,-.95,.36+j*.42,'steel_yellow',M=M) for j in range(8)]; snowcap(Z,M@Matrix.Translation((.9,0,0)),2.4,1.2,H0-.02,.22,3,.05); Z.decal('num_k',tuple(P(M,.0,-1.0,2.7)),tuple(M.to_3x3()@Vector((0,-1,0.03))),1.6,.8,off=.05)
    [chunk(Z,Matrix.Translation((O+sx+math.cos(a)*(4.2+.5*math.sin(a*5)),sy+math.sin(a)*2.5,SEA2+.38))@Rz(a*57+90)@Matrix.Rotation(.55+.35*math.sin(a*3),4,'X'),[(.8+.25*math.sin(a*7),.95,.14)],int(a*50),n=5) for a in [j*.52 for j in range(12)]] # плиты, вздыбленные лодкой
    [Z.prop('wooden_crate_01',O+sx+x,sy+y,SEA2+.42,a) for x,y,a in ((4.6,3.6,20),(5.6,3.0,-10))]; Z.prop('old_military_crate',O+sx+4.9,sy+4.9,SEA2+.42,70)
    # буй и вешки
    for (x,y) in ((22.6,3.4),(-24,8)): Z.cyl((O+x,y,SEA2-.4),(O+x,y,SEA2+.7),.55,'toy_r',16); Z.cyl((O+x,y,SEA2+.7),(O+x,y,SEA2+2.4),.42,'steel_yellow',12,r1=.08); Z.cyl((O+x,y,SEA2+2.4),(O+x,y,SEA2+2.62),.10,'em_red',10); Z.light(O+x,y,SEA2+2.9,(1,.2,.1),70,.2,.2,rng=9)
    for (x,y,q,z,sd) in BERG: Z.light(O+x,y,z+1.6,TEAL,130,1,1,(180,0,0),rng=9)
    for (x,y,q) in ROUTE[1::2]: q_=0; [growth(Z,O+x-q*.5,y+q*.4,SEA2+.4,(0,0,1),.55,7)]; Z.light(O+x-q*.5,y+q*.4,SEA2+1.4,TEAL,60,.3,.3,rng=7)
    Z.solid_from(i0,'snow')
    for x in (-34,6,44):
        for y in (-36,2,40): Z.light(O+x,y,22.6,(.66,.76,.90),1000,36,34,rng=1,dyn=False) # огни посёлка над головой
    json.dump(FLO,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../floes.json'),'w')); ents_o(Z); return over(Z)
def ents_o(Z):
    mk=lambda i,x,y,z:Z.ent('mark',O+x,y,z,0,id=i); mk('ice0',*ROUTE[0][:2],SEA2+.5); [mk('fl%d'%i,x,y,SEA2+.5) for i,(x,y,q) in enumerate(ROUTE)]; mk('berg',BERG[0][0],BERG[0][1],BERG[0][3]+.05); mk('sub',*SUB,SEA2+.5)
    for x,y,k,rs in ((30.5,-3.2,'ammo_rifle',40),(37.6,4.2,'medkit',40),(23.2,14.4,'cells',45),(18.0,27.4,'medkit',40),(38.0,-17.0,'battery',60),(-8.6,6.2,'ammo_rifle',30),(-7.6,5.4,'ammo_shotgun',30),(-9.6,7.2,'medkit',30),(-16.8,-2.6,'grenade',30),(-6.6,-1.6,'cells',40),(12.0,2.0,'battery',60)): Z.ent('pickup',O+x,y,SEA2+.52,0,kind=k,respawn=rs)
    Z.ent('crate',O-14.0,7.0,SEA2+.40,20); Z.ent('crate',O-5.4,2.2,SEA2+.40,-10); Z.ent('tape',O+SUB[0]+4.9,SUB[1]+4.9,SEA2+.42+.49,30,id='log_sub'); Z.ent('trigger',O+SUB[0]+3,SUB[1]+3,SEA2+1.4,0,id='sub_in',s=[9,3,7])
def over(Z): # поворот стороны на 180° вокруг оси X, лежащей в нейтральной плоскости
    R=Matrix.Translation((0,0,2*N))@Matrix.Rotation(math.pi,4,'X'); Q=R.to_quaternion(); f=lambda p:tuple(R@Vector(p)); Z.b.v=[f(v) for v in Z.b.v]; Z.glass.v=[f(v) for v in Z.glass.v]
    for c in Z.cols: c['c']=list(f(c['c'])); c['q']=list(Q@__import__('mathutils').Quaternion(c['q']))
    for p in Z.props: p['p']=f(p['p']); p['rot']=-p['rot']; p['tilt']=(180+p['tilt'][0],p['tilt'][1])
    for l in Z.lights: l['p']=list(f(l['p'])); a,b,c=l['rot']; l['rot']=[180+a,-b,-c]
    for e in Z.ents: e['p']=list(f(e['p'])); e['rot']=180-e['rot']; e['up']=1
    Z.decals=[(t,[R@Vector(v) for v in P_]) for t,P_ in Z.decals]; return Z
