"""BVH (CMU) → нормированный цикл шага. Оси результата как в риге: +X вправо, +Y вперёд, Z вверх; длины в долях ноги (бедро+голень)."""
import numpy as np,sys,json,os
R0=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/mocap/'
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); o=np.ones_like(a); z=np.zeros_like(a)
    m={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax]; return np.moveaxis(np.array(m),(0,1),(-2,-1))
class Bvh:
    def __init__(s,n):
        L=open(R0+n+'.bvh').read().split('\n'); s.J=[]; s.par={}; s.off={}; s.ch=[]; st=[]; i=0; cur=None
        for i,l in enumerate(L):
            w=l.split()
            if not w: continue
            if w[0] in('ROOT','JOINT'): cur=w[1]; s.J.append(cur); s.par[cur]=st[-1] if st else None
            elif w[0]=='End': cur=st[-1]+'_end'; s.J.append(cur); s.par[cur]=st[-1]
            elif w[0]=='{': st.append(cur)
            elif w[0]=='}': st.pop()
            elif w[0]=='OFFSET': s.off[cur]=np.array([float(x) for x in w[1:4]])
            elif w[0]=='CHANNELS': s.ch+= [(cur,c) for c in w[2:]]
            elif w[0]=='MOTION': break
        s.dt=float(L[i+2].split()[-1]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); s.n=len(D); s.P={}; s.R={}; k=0; T={}; Q={}
        for j,c in s.ch:
            a=D[:,k]; k+=1
            if c.endswith('position'): T.setdefault(j,np.zeros((s.n,3)))[:,'XYZ'.index(c[0])]=a
            else: Q[j]=Q.get(j,np.eye(3)[None])@rot(c[0],np.radians(a))
        for j in s.J:
            p=s.par[j]
            if p is None: s.P[j]=T[j]; s.R[j]=Q[j]
            else: s.P[j]=s.P[p]+np.einsum('nij,j->ni',s.R[p],s.off[j]); s.R[j]=s.R[p]@Q[j] if j in Q else s.R[p]
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # bvh (x вправо?, y вверх, z) → (x,-z,y)
def load(n):
    b=Bvh(n); P={j:(C@v.T).T for j,v in b.P.items()}; R={j:C@m@C.T for j,m in b.R.items()}; return b,P,R
def yawm(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def smooth(x,k):
    if k<2: return x
    w=np.hanning(k+2)[1:-1]; w/=w.sum(); p=k//2; y=np.pad(x,((p,p),(0,0)),'edge'); return np.stack([np.convolve(y[:,i],w,'valid')[:len(x)] for i in range(x.shape[1])],1)
def info(n):
    b,P,R=load(n); L=np.linalg.norm(b.off['LeftLeg'])+np.linalg.norm(b.off['LeftFoot']); h=P['Hips'][1:]; v=np.linalg.norm(np.diff(smooth(h[:,:2],25),axis=0),axis=1)/b.dt/L; print(n,'кадров',b.n,'дл',round(b.n*b.dt,1),'с; скорость (длин ноги/с) медиана',round(float(np.median(v)),2),'макс',round(float(v.max()),2),'→ м/с при ноге 0.86:',round(float(np.median(v))*.86,2),round(float(v.max())*.86,2))
N=48
MIR=np.diag([-1.,1,1])
def ortho(m): u,_,v=np.linalg.svd(m); return u@v
def cyc(n,sym=True,face=False,win=None,lead='Right'):
    """один цикл (от касания правой до касания правой); face — курс по лицу, а не по движению (шаги боком и спиной)"""
    b,P,R=load(n); L=np.linalg.norm(b.off['LeftLeg'])+np.linalg.norm(b.off['LeftFoot']); F=np.arange(3,b.n)
    pc=(P['LeftUpLeg']+P['RightUpLeg'])/2; hl=P['RightUpLeg']-P['LeftUpLeg']; hd=np.arctan2(hl[:,1],hl[:,0]) # курс: линия бёдер, вправо = +X
    hs=np.unwrap(hd); hs=smooth(hs[:,None],int(1.0/b.dt)|1)[:,0]; v=np.gradient(smooth(pc[:,:2],25),b.dt,axis=0)
    if not face: hs=np.unwrap(np.arctan2(v[:,1],v[:,0]))-np.pi/2; hs[:3]=hs[3]; hs=smooth(hs[:,None],int(.7/b.dt)|1)[:,0]
    f=np.stack([-np.sin(hs),np.cos(hs)],1); rel=np.einsum('ni,ni->n',(P['RightFoot']-pc)[:,:2],f)/L; sp=np.linalg.norm(v,axis=1)/L
    if face: r=np.stack([np.cos(hs),np.sin(hs)],1); mv=v-0; rel=np.einsum('ni,ni->n',(P['RightFoot']-pc)[:,:2],v/np.maximum(np.linalg.norm(v,axis=1),1e-6)[:,None])/L
    rel=smooth(rel[:,None],7)[:,0]; pk=[i for i in range(5,b.n-5) if rel[i]==rel[i-5:i+6].max() and rel[i]>.12]; J=['Hips','RightUpLeg','LeftUpLeg','RightLeg','LeftLeg','RightFoot','LeftFoot','RightToeBase','LeftToeBase','Neck','Head','RightArm','LeftArm','RightForeArm','LeftForeArm','RightHand','LeftHand']
    best=None
    for a,c in zip(pk,pk[1:]):
        T=(c-a)*b.dt
        if not .35<T<2.4 or (win and not(win[0]<=a*b.dt and c*b.dt<=win[1])): continue
        A=[(P[j][a]-pc[a])@yawm(-hs[a]).T for j in J]; B=[(P[j][c]-pc[c])@yawm(-hs[c]).T for j in J]; e=float(np.mean(np.linalg.norm(np.array(A)-np.array(B),axis=1)))/L+.6*abs(hs[c]-hs[a])+.15*float(sp[a:c].std()/sp[a:c].mean())
        if best is None or e<best[0]: best=(e,a,c)
    e,a,c=best; T=(c-a)*b.dt; ts=np.linspace(a,c,N+1); h=hs[a:c+1].mean(); Y=yawm(-h); fl=min(np.percentile(P['LeftFoot'][a:c+1,2],8),np.percentile(P['RightFoot'][a:c+1,2],8)); ft=min(np.percentile(P['LeftToeBase'][a:c+1,2],8),np.percentile(P['RightToeBase'][a:c+1,2],8))
    def at(x): i=np.clip(ts.astype(int),0,b.n-2); k=(ts-i).reshape((-1,)+(1,)*(x.ndim-1)); return x[i]*(1-k)+x[i+1]*k
    D=(pc[c]-pc[a])@Y.T; o={'T':T,'v':(D[:2]/L/T).tolist(),'L':L,'err':e,'t':[a*b.dt,c*b.dt]}
    tr=np.linspace(0,1,N+1)[:,None]*np.array([D[0],D[1],0]); base=pc[a]*[1,1,0]; W={j:(at(P[j])-base)@Y.T-tr for j in J+['LeftToeBase_end','RightToeBase_end'] if j in P}; W['pc']=(at(pc)-base)@Y.T-tr
    close=lambda x:x-np.linspace(-.5,.5,N+1).reshape((-1,)+(1,)*(x.ndim-1))*(x[-1]-x[0])
    W={j:close(x) for j,x in W.items()}; m=W['pc'].mean(0)*[1,1,0]; W={j:x-m for j,x in W.items()}
    h0=np.arctan2(hl[0,1],hl[0,0]); Q={}
    for k,j in (('hips','Hips'),('chest','Spine1'),('head','Head')): r0=yawm(-h0)@R[j][0]; q=np.array([ortho(x) for x in close(at(R[j]))]); Q[k]=np.array([ortho(Y@x@r0.T) for x in q])
    fz={'Foot':fl,'ToeBase':ft}; d={}
    for sd,S in (('R','Right'),('L','Left')):
        A=W[S+'Foot'].copy(); A[:,2]-=fl; B=W[S+'ToeBase'].copy(); B[:,2]-=ft; d['an'+sd]=A/L; d['to'+sd]=B/L; d['kn'+sd]=(W[S+'Leg']-W[S+'UpLeg'])/L; d['hp'+sd]=(W[S+'UpLeg']-[0,0,fl])/L
        u=W[S+'ForeArm']-W[S+'Arm']; w=W[S+'Hand']-W[S+'ForeArm']; d['ua'+sd]=u/np.linalg.norm(u,axis=1)[:,None]; d['fa'+sd]=w/np.linalg.norm(w,axis=1)[:,None]
    d['pc']=(W['pc']-[0,0,fl])/L; d.update({'q'+k:x for k,x in Q.items()})
    if sym: # среднее с зеркальным полуциклом: левая и правая половины одинаковы, хромоты нет
        roll=lambda x:np.concatenate([x[N//2:N],x[:N//2+1]]); o2={}
        for k,x in d.items():
            sw=k[:-1]+{'R':'L','L':'R'}[k[-1]] if k[-1] in 'RL' else k; y=roll(d[sw])
            o2[k]=(x+(y*[-1,1,1] if y.ndim==2 else np.einsum('ij,njk,kl->nil',MIR,y,MIR)))/2
            if x.ndim==3: o2[k]=np.array([ortho(m) for m in o2[k]])
        d=o2; o['v'][0]=0.0
    o['d']={k:np.round(x,5).tolist() for k,x in d.items()}; return o
SRC={'walk':('07_01',{}),'stroll':('16_15',{}),'brisk':('07_12',{}),'jog':('16_36',{}),'jog2':('35_17',{}),'run':('16_45',{}),'run2':('09_01',{}),'zomb':('104_41',dict(sym=False)),'zomb2':('104_42',dict(sym=False)),'mummy':('91_05',dict(sym=False)),'drag':('91_25',dict(sym=False)),'heavy':('17_08',{}),'gor':('120_02',dict(sym=False)),'crouch':('136_09',{}),'side':('141_33',dict(sym=False,face=True)),'side2':('143_40',dict(sym=False,face=True)),'back':('141_31',dict(face=True)),'z22':('120_22',dict(sym=False)),'wound':('139_19',dict(sym=False)),'sprint':('143_01',{})}
def duty(x): z=np.array(x['d']['toR'])[:,2]; a=np.array(x['d']['anR'])[:,2]; return float(np.mean(np.minimum(z,a)<.035))
if __name__=='__main__':
    if sys.argv[1:]==['--build']:
        O={}
        for k,(n,kw) in SRC.items():
            try: x=cyc(n,**kw); O[k]=x; print(f"{k:7s} {n} T {x['T']:.2f} v {x['v'][1]*.86:.2f} бок {x['v'][0]*.86:.2f} м/с при ноге .86, ошибка петли {x['err']:.3f}, опора {duty(x):.2f}, окно {x['t'][0]:.1f}–{x['t'][1]:.1f}")
            except Exception as e: print(k,n,'ОШИБКА',repr(e)[:160])
        json.dump(O,open(R0+'cycles.json','w')); print(os.path.getsize(R0+'cycles.json')//1024,'КБ')
    else:
        for n in sys.argv[1:]:
            try: info(n)
            except Exception as e: print(n,'ОШИБКА',repr(e)[:100])
