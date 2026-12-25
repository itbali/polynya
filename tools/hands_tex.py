"""карты кисти: en_hand (кожа) и en_glove (перчатка «Панцирь») — всё считается от координат кисти в покое"""
import numpy as np,sys
from PIL import Image
R=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/'; Z=np.load(R+'work/hands/rest.npz'); N=1024; F=['thumb','index','middle','ring','pinky']
co,no,tv,tuv=Z['co'],Z['no'],Z['tv'],Z['tuv']
# --- растр: координата и нормаль на каждый тексель
def raster(n):
    P=np.zeros((n,n,3)); Q=np.zeros((n,n,3)); M=np.zeros((n,n),bool)
    for t,u in zip(tv,tuv):
        p=np.stack([u[:,0]*n,(1-u[:,1])*n],1); a=np.floor(p.min(0)-1).astype(int).clip(0,n-1); b=np.ceil(p.max(0)+1).astype(int).clip(0,n-1); X,Y=np.meshgrid(np.arange(a[0],b[0]+1)+.5,np.arange(a[1],b[1]+1)+.5)
        d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9: continue
        w0=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d; w1=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d; w2=1-w0-w1; k=(w0>-.02)&(w1>-.02)&(w2>-.02)
        W=np.stack([w0,w1,w2],-1)[k]; yy,xx=np.nonzero(k); P[yy+a[1],xx+a[0]]=W@co[t]; Q[yy+a[1],xx+a[0]]=W@no[t]; M[yy+a[1],xx+a[0]]=True
    return P,Q/np.maximum(np.linalg.norm(Q,axis=-1),1e-6)[...,None],M
P,Q,M=raster(N); M0=M.copy()
def grow(A,m): # расширение за край развёртки на тексель
    A2=A.copy(); m2=m.copy()
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)): r=np.roll(A,(dy,dx),(0,1)); q=np.roll(m,(dy,dx),(0,1)); k=q&~m2; A2[k]=r[k]; m2|=k
    return A2,m2
Mx=M.copy()
for _ in range(16): (P,Mn),(Q,_n)=grow(P,Mx),grow(Q,Mx); Mx=Mn
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); g=lambda x,s: np.exp(-(x/s)**2)
def vnoise(p,f,seed=0): # трёхмерный шум −1…1
    q=p*f+seed*17.3; i=np.floor(q).astype(np.int64); t=q-i; t=t*t*(3-2*t); r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                h=((i[...,0]+dx)*73856093^(i[...,1]+dy)*19349663^(i[...,2]+dz)*83492791^seed*9176)&0xffffff; h=(h*1103515245+12345)&0x7fffffff; h=((h>>8)^h)*2654435761&0xffffffff
                r=r+(h/2**31-1)*(t[...,0] if dx else 1-t[...,0])*(t[...,1] if dy else 1-t[...,1])*(t[...,2] if dz else 1-t[...,2])
    return r
fbm=lambda p,f,s=0,o=4: sum(vnoise(p,f*2**k,s+k)*.5**k for k in range(o))/1.9
def cell(p,f,seed=0): # расстояние до границы ячеек (зерно кожи)
    q=p*f; i=np.floor(q).astype(np.int64); d1=np.full(q.shape[:-1],9.); d2=d1.copy()
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                j=i+np.array([dx,dy,dz]); h=(j[...,0]*73856093^j[...,1]*19349663^j[...,2]*83492791^seed)&0xffffff; o=np.stack([((h*k)&0xffff)/65535. for k in(40503,30011,52711)],-1); d=np.linalg.norm(j+o-q,axis=-1); n1=np.minimum(d1,d); d2=np.where(d<d1,d1,np.minimum(d2,d)); d1=n1
    return d2-d1
# --- координаты вдоль пальцев
S={}
best=np.full((N,N),9.); lab=np.zeros((N,N),int); al=np.zeros((N,N)); ang=np.zeros((N,N)); seg=np.zeros((N,N),int); arc=np.zeros((N,N)); tt=np.zeros((N,N))
for fi,f in enumerate(F):
    J=Z['J_'+f]; ac=0
    for i in range(3):
        a,b=J[i],J[i+1]; d=b-a; L=np.linalg.norm(d); d=d/L; w=P-a; t=w@d; tc=np.clip(t,(-.02 if i==0 else 0),L if i<2 else 9); l=np.linalg.norm(w-tc[...,None]*d,axis=-1); D=Z[f'D_{f}{i+1}']; D=D-d*(D@d); D/=np.linalg.norm(D); Sd=np.cross(d,D); an=np.arctan2(w@Sd,w@D); k=l<best
        best=np.where(k,l,best); lab=np.where(k,fi,lab); ang=np.where(k,an,ang); seg=np.where(k,i,seg); tt=np.where(k,t/L,tt); arc=np.where(k,ac+t,arc); ac+=L
x,y,z=P[...,0],P[...,1],P[...,2]; digit=np.where(lab==0,ss(-.004,.010,(P-Z['J_thumb'][1])@((Z['J_thumb'][3]-Z['J_thumb'][1])/np.linalg.norm(Z['J_thumb'][3]-Z['J_thumb'][1])))*(best<.02),ss(-.112,-.124,z)) # 1 — палец
dors=np.where(digit>.5,np.cos(ang),-Q[...,1]) # +1 тыл, −1 ладонь
Jl={f:[np.linalg.norm(Z['J_'+f][i+1]-Z['J_'+f][i]) for i in range(3)] for f in F}
def at(j): # расстояние вдоль пальца до сустава j (1 — средний, 2 — концевой, 3 — кончик)
    r=np.zeros((N,N))
    for fi,f in enumerate(F): r=np.where(lab==fi,arc-sum(Jl[f][:j]),r)
    return r
d1,d2,d3=at(1),at(2),at(3)
def mcp(): # расстояние до костяшек
    return np.min([np.linalg.norm(P-(Z['J_'+f][0]+np.array([0,-.012,0])),axis=-1) for f in F[1:]],0)
def line(pts,w): # линии на ладони/тыле по (x,z)
    r=np.full((N,N),9.)
    for a,b in zip(pts,pts[1:]): a,b=np.array(a),np.array(b); d=b-a; q=np.stack([x,z],-1)-a; t=np.clip(q@d/(d@d),0,1); r=np.minimum(r,np.linalg.norm(q-t[...,None]*d,axis=-1))
    return g(r,w)
dPx=np.maximum(np.linalg.norm(np.gradient(P,axis=1),axis=-1),1e-5); dPy=np.maximum(np.linalg.norm(np.gradient(P,axis=0),axis=-1),1e-5); md=float(np.median(dPx[M])); dPx=np.where(M,np.clip(dPx,md*.4,md*2.5),md); dPy=np.where(M,np.clip(dPy,md*.4,md*2.5),md)
def normal(h,k=1.):
    gx=np.gradient(h,axis=1)/dPx*k; gy=np.gradient(h,axis=0)/dPy*k; n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1)[...,None]; return n*.5+.5
def save(name,diff,nor,arm):
    for n,a,q in(('diff',diff,90),('nor',nor,92),('arm',arm,88)): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{R}game/models/tex/{name}_{n}.jpg',quality=q,subsampling=0)
mix=lambda a,b,t: a*(1-t[...,None])+np.array(b)*t[...,None] if np.ndim(b)==1 else a*(1-t[...,None])+b*t[...,None]
def nb_(q):
    for _ in range(5): q=(q+np.roll(q,1,0)+np.roll(q,-1,0)+np.roll(q,1,1)+np.roll(q,-1,1))/3.2
    return q
def skin():
    up=ss(-.75,.75,dors+.25*vnoise(P,70,9)); pal=1-up; n1=fbm(P,60,1); n2=fbm(P,220,2); pores=cell(P,1150,3); grain=cell(P*np.array([1,1,.62]),620,5)
    h=-.00010*np.exp(-pores*7)-.00016*np.exp(-grain*9)*(.4+.6*up)+.00005*n2
    # складки над суставами: несколько неровных поперечных линий
    wob=.0011*vnoise(P,260,7)+.0006*vnoise(P,700,8); cr=np.zeros((N,N))
    for c,wd,o in((d1,.0075,(-.0052,-.0031,-.0012,.0008,.0027,.0049)),(d2,.0045,(-.0024,-.0006,.0014))):
        for q in o: cr=cr+g(c+wob-q,.00042)*g(c,wd)*ss(.25,.8,dors)*digit
    kn=np.zeros((N,N)); m=mcp()
    for q in(-.006,-.003,0,.003,.006): kn=kn+.55*g(z+.099+.004*np.abs(x)+wob*1.6-q,.0005)*ss(.013,.004,m)*up*(1-digit)
    pc=np.zeros((N,N)) # ладонные складки пальцев
    for c in(d1,d2): pc=pc+(g(c+wob*.7-.0008,.00055)+.8*g(c+wob*.7+.0013,.0005))*ss(-.1,-.55,dors)*digit
    pc=pc+(g(z+.1225+wob,.0006)+.7*g(z+.1255+wob,.0005))*ss(-.1,-.5,dors)*(lab>0)
    pm=(line([(.047,-.083),(.034,-.070),(.022,-.050),(.013,-.028),(.010,-.006)],.0009)+line([(.045,-.086),(.022,-.079),(-.002,-.070),(-.024,-.056)],.0008)+line([(-.045,-.092),(-.022,-.094),(.002,-.100),(.017,-.112)],.0008)+.6*line([(.004,-.092),(.0,-.060),(.003,-.02)],.0006))*pal*(1-digit)
    wr=(g(z-.004+wob,.0006)+.8*g(z-.010+wob,.0005))*pal
    fold=np.clip(cr*.75+kn*.4+pc+pm+wr,0,1.3); h=h-.00042*fold
    vn=(line([(.018,.05),(.012,.0),(.020,-.035),(.004,-.075)],.0021)+line([(-.012,.05),(-.018,-.01),(-.010,-.045),(-.022,-.082)],.0019)+line([(.020,-.035),(.030,-.060),(.024,-.085)],.0016)+line([(-.010,-.045),(.006,-.058),(.004,-.075)],.0015))*up*(1-digit); vn=np.clip(vn,0,1); h=h+.00045*vn
    # ногти
    fr=np.zeros((N,N)); nl=fr.copy(); lun=fr.copy(); edge=fr.copy()
    for fi,f in enumerate(F):
        L=Jl[f][2]; wd=.0064 if f!='thumb' else .0082; wd=.0054 if f=='pinky' else wd; ln=.0130 if f!='pinky' else .0108; ln=.0152 if f=='thumb' else ln; r=best; s=np.sin(ang)*r; c0=-d3-.0008-ln/2 # вдоль: от кончика
        q=(np.abs(s)/wd)**3.2+(np.abs(c0)/(ln/2))**3.6; k=(lab==fi)&(dors>.1)&(digit>.5); nl=np.where(k,ss(1.05,.88,q),nl); edge=np.where(k,g(q-1.12,.22),edge); fr=np.where(k,ss(ln*.40,ln*.46,-c0),fr); lun=np.where(k,ss(.0030,.0018,np.hypot(s*.75,c0-ln*.52)),lun)
    h=h*(1-nl)+nl*(.00030+.00002*vnoise(P*np.array([1,1,.05]),2600,4))-edge*.00030*(1-nl)
    base=np.array([.770,.565,.462]); a=np.ones((N,N,3))*base; a=mix(a,[.800,.590,.505],pal*.9); a=a*(1+.09*n1[...,None]+.05*n2[...,None])
    red=np.clip(.45*g(d1,.008)*up*digit+.30*g(d2,.006)*up*digit+.55*ss(-.012,-.002,d3)+.36*ss(.017,.003,m)*up*(1-digit)+.28*pal*ss(.012,.030,np.hypot(x-.002,z+.055))*(1-digit)+.18*pal*digit+.30*np.clip(fbm(P,38,9),0,1),0,1)
    a=mix(a,a*np.array([1.02,.80,.76]),red); a=mix(a,a*np.array([.86,.93,.98]),vn*.55); a=mix(a,a*np.array([.80,.62,.57]),np.clip(fold,0,1)*.75); a=a*(1-.10*np.exp(-pores*8))[...,None]
    na=np.ones((N,N,3))*np.array([.835,.635,.575]); na=mix(na,[.880,.760,.710],lun*.6); na=mix(na,[.86,.82,.74],fr*.8); a=mix(a,na,nl); a=mix(a,a*np.array([.72,.52,.48]),edge*(1-nl)*.7)
    # копоть и ссадины после взрыва
    dirt=np.clip(ss(-.05,.80,fbm(P,45,20)+.35*fbm(P,260,21))*.50+edge*.35+np.clip(fold,0,1)*.28,0,1); a=mix(a,a*np.array([.50,.46,.43]),dirt*.75)
    sc=(line([(.004,-.052),(.009,-.0562),(.014,-.0575),(.018,-.061)],.00055)+line([(.0085,-.0475),(.013,-.0495),(.0185,-.0545)],.0004)+line([(-.021,-.079),(-.0175,-.0745),(-.013,-.0725)],.0006))*up*ss(-.55,.25,vnoise(P,900,60)); a=mix(a,a*np.array([.95,.72,.68]),np.clip(nb_(sc),0,1)*.5); a=mix(a,[.40,.12,.09],np.clip(sc,0,1)*.75)
    ro=.56+.05*n1-.10*nl*2+.10*dirt-.05*red+.05*np.clip(fold,0,1); ao=1-.45*np.clip(fold,0,1)-.35*edge*(1-nl)
    save('en_hand',a,normal(h),np.stack([ao,np.clip(ro,.25,.9),np.zeros_like(ro)],-1))
def glove():
    X,Y=np.meshgrid(np.arange(N),np.arange(N)); n1=fbm(P,55,31); n2=fbm(P,240,32)
    # плетение ткани: полотняная вязка шагом ~5 текселей
    k=2*np.pi/6.; wv=np.sin(X*k+np.pi*(np.floor(Y/3)%2))*np.cos(Y*k*.5)**2; wv=wv*.5+.5
    bord=np.where(digit>.5,dors+.18,dors+.10-.25*ss(-.02,.02,z)) # граница тыл/ладонь
    sd=bord*np.where(digit>.5,.0078,.016); palm=ss(.05,-.05,bord); seam=g(sd,.0008); st=g(sd-.0019,.00042); along=np.where(digit>.5,arc,z); dash=ss(-.2,.35,np.sin(along*2*np.pi/.0032)); st=st*dash
    # усиление кончиков и подушечек, рельефный протектор
    tip=ss(-.0135,-.0115,d3)*digit; tipl=g(d3+.0125,.0007)*digit; pad=palm*(digit*np.clip(g(tt-.5,.36)*1.2,0,1)+(1-digit)*ss(.030,.024,np.hypot((x-.0)*.62,z+.092))+(1-digit)*ss(.021,.016,np.hypot(x+.026,(z+.045)*.62))+(1-digit)*ss(.020,.015,np.hypot(x-.030,(z+.043)*.70))); pad=np.clip(pad,0,1)
    hx=cell(P,430,41); grip=ss(.06,.24,hx)*pad; leather=cell(P,900,42)
    rib=np.zeros((N,N)); ribm=np.zeros((N,N))
    for c,wd in((d1,.0085),(d2,.0058)): m_=ss(wd,wd*.75,np.abs(c))*ss(-.05,.2,bord)*digit; rib=rib+m_*(np.sin(c*2*np.pi/.0030)*.5+.5); ribm=np.maximum(ribm,m_)
    wob=.0012*vnoise(P,200,44); crs=np.zeros((N,N))
    for c in(d1,d2): crs=crs+g(c+wob,.0010)*palm*digit
    crs=crs+(g(z+.1235+wob,.0010)*(lab>0)+line([(.047,-.083),(.030,-.068),(.017,-.045),(.010,-.012)],.0013)+line([(-.045,-.090),(-.018,-.090),(.012,-.104)],.0012))*palm; crs=np.clip(crs,0,1)
    strap=ss(.0015,.0035,z)*ss(.0215,.0195,z); stl=(g(z-.0045,.0004)+g(z-.0185,.0004))*ss(-.2,.35,np.sin(np.arctan2(y,x)*34)) # застёжка на запястье
    fab=(1-palm)*(1-tip)*(1-strap)
    h=.00016*wv*fab*(1-ribm)+.00075*rib*(1-tip)*(1-palm)+.00035*palm*(1-seam)-.00055*seam*(1-strap)+.00022*st-.00010*np.exp(-leather*7)*palm*(1-pad)+.00055*grip+.00030*tip-.0005*tipl-.00060*crs+.00070*strap+.00018*stl-.00005*np.exp(-leather*6)*tip+.00006*n2
    a=np.ones((N,N,3))*np.array([.330,.340,.355]); a=a*(.80+.30*wv)[...,None]; a=mix(a,np.array([.255,.262,.275]),ribm*.8); a=a*(1-.42*ribm*(1-rib))[...,None]
    a=mix(a,[.225,.222,.225],palm); a=mix(a,np.array([.165,.167,.172]),pad*.8); a=mix(a,[.185,.186,.190],tip); a=mix(a,[.17,.172,.178],strap)
    a=mix(a,[.80,.36,.10],np.clip(st,0,1)*.85*(1-tip)*(1-strap)); a=mix(a,[.62,.60,.55],np.clip(stl,0,1)*.6); a=a*(1-.50*np.clip(seam,0,1)*(1-strap)-.40*crs-.45*tipl)[...,None]
    wear=np.clip(ss(.05,.55,fbm(P,150,51)+.3*n1)*(.5*pad+.65*tip+.35*palm)+.5*rib*ribm*ss(-.2,.5,n2),0,1); a=mix(a,a*1.55+.02,wear*.7)
    dust=np.clip(ss(-.05,.65,fbm(P,48,52)+.4*n2)*.55+.4*seam*(1-strap)*ss(0,.5,n1+.3),0,1); a=mix(a,[.40,.365,.32],dust*.42)
    ro=.88-.10*palm-.16*pad+.02*n1-.12*tip-.10*wear+.08*dust; ao=1-.55*np.clip(seam,0,1)*(1-strap)-.45*ribm*(1-rib)-.4*crs-.4*tipl-.22*fab*(1-wv)
    save('en_glove',a,normal(h),np.stack([np.clip(ao,.2,1),np.clip(ro,.35,.97),np.zeros_like(ro)],-1))
for n in sys.argv[1:] or ['skin','glove']: globals()[n]()
print('карты готовы, тексель, мм:',round(float(np.median(dPx[M]))*1000,3))
