"""Проекция дорисованных видов (work/detail/<вид>/*_x.png) на текстуру.  fit() — отдельным питоном с OpenCV: подгонка к исходному виду; project() — внутри Blender: сборка по нормалям и видимости."""
import numpy as np,json,os,sys
ROOT=(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+''
def fit(K):
    """оптический поток: дорисованный вид точно ложится на исходный; крупный тон — как у исходного"""
    import cv2; D=f'{ROOT}/work/detail/{K}/'; J=json.load(open(D+'views.json'))
    for n in J:
        if not os.path.exists(D+n+'_x.png'): print('нет',K,n); continue
        a=cv2.imread(D+n+'.png'); S=a.shape[0]; b=cv2.resize(cv2.imread(D+n+'_x.png'),(S,S),interpolation=cv2.INTER_LANCZOS4)
        ma=(np.abs(a.astype(int)-a[2,2]).max(-1)>9).astype('u1'); ma=cv2.morphologyEx(ma,cv2.MORPH_CLOSE,np.ones((5,5),'u1'))
        g=lambda i:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(cv2.GaussianBlur(i,(0,0),1.6),cv2.COLOR_BGR2GRAY)); f=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(2); fl=f.calc(g(a),g(b),None)
        w=cv2.GaussianBlur(ma.astype('f4'),(0,0),14)+1e-3; fl=np.stack([cv2.GaussianBlur(cv2.medianBlur(fl[...,i].astype('f4'),5)*ma,(0,0),14)/w for i in (0,1)],-1); q=float(np.percentile(np.linalg.norm(fl[ma>0],axis=1),95)); m=np.linalg.norm(fl,axis=-1,keepdims=True); fl*=np.minimum(1,14/np.maximum(m,1e-3))
        y,x=np.mgrid[0:S,0:S].astype('f4'); o=cv2.remap(b,x+fl[...,0],y+fl[...,1],cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        # тон: средняя яркость и цвет на пятнах ~40 px — от исходника (кроме дорисованных глаз, зубов и прочей мелочи)
        A=a.astype('f4')+2; O=o.astype('f4')+2; k=ma.astype('f4')[...,None]; bl=lambda z:np.dstack([cv2.GaussianBlur(z[...,i],(0,0),34) for i in range(z.shape[2])]); r=(bl(A*k)+1)/(bl(O*k)+1); O=np.clip(O*np.clip(r,.5,1.9)**.7,0,255)
        im=cv2.distanceTransform(ma,cv2.DIST_L2,5); cv2.imwrite(D+n+'_f.png',O.astype('u1')); np.save(D+n+'_e.npy',np.clip((im-2)/9,0,1).astype('f4')); print(K,n,'сдвиг p95 %.1f px'%q,flush=True)
def project(K,P,Nr,D,X,D_):
    """P,Nr — положение и нормаль на каждый тексель (sz,sz,3); D — старый цвет; X — точки подробной сетки; shade(n,xy) не нужен: тон уже подогнан"""
    from PIL import Image; d=f'{ROOT}/work/detail/{K}/'; J=json.load(open(d+'views.json')); sz=P.shape[0]; acc=np.zeros((sz,sz,3)); W=np.zeros((sz,sz)); H=float(np.ptp(X,0).max())
    for n,v in J.items():
        if not os.path.exists(d+n+'_f.png'): continue
        im=np.asarray(Image.open(d+n+'_f.png').convert('RGB')).astype('f4')/255; e=np.load(d+n+'_e.npy'); S=im.shape[0]; r,u,dr=(np.array(v[k]) for k in 'rud'); c=v['c']; s=v['s']
        px=lambda Q:((Q@r-c[0])/s+.5)*S-.5; py=lambda Q:(.5-(Q@u-c[1])/s)*S-.5
        # глубина: ближняя к камере поверхность, сетка вчетверо грубее
        q=S//3; zx=np.clip((px(X)/3).astype(int),0,q-1); zy=np.clip((py(X)/3).astype(int),0,q-1); zb=np.full(q*q,-1e9); np.maximum.at(zb,zy*q+zx,X@dr); zb=zb.reshape(q,q); nb=zb.copy()
        for ax in (0,1):
            for sh in (1,-1): nb=np.maximum(nb,np.roll(zb,sh,ax))
        zl=np.where(zb<-1e8,nb,zb)
        x=px(P); y=py(P); ok=(x>1)&(x<S-2)&(y>1)&(y<S-2); xi=np.clip(x,0,S-1.001); yi=np.clip(y,0,S-1.001); x0=xi.astype(int); y0=yi.astype(int); fx=(xi-x0)[...,None]; fy=(yi-y0)[...,None]; x1=np.minimum(x0+1,S-1); y1=np.minimum(y0+1,S-1)
        col=(im[y0,x0]*(1-fx)+im[y0,x1]*fx)*(1-fy)+(im[y1,x0]*(1-fx)+im[y1,x1]*fx)*fy; dep=P@dr; vis=dep>zl[np.clip(y0//3,0,q-1),np.clip(x0//3,0,q-1)]-H*.014-3*s/S*1.5/np.maximum(np.abs(Nr@dr),.2)
        w=np.clip((Nr@dr-.12)/.88,0,1)**4*ok*vis*e[y0,x0]*(4.0 if n in('face','bust') else 1.0); acc+=col*w[...,None]; W+=w
    from scipy import ndimage as nd
    W0=W; W=nd.gaussian_filter(W0,.8); a=np.clip(W/.06,0,1)[...,None]; Af=np.dstack([nd.gaussian_filter(acc[...,i],1.2) for i in range(3)])/np.maximum(nd.gaussian_filter(W0,1.2),1e-6)[...,None]; A=np.where((W0>3e-3)[...,None],acc/np.maximum(W0,1e-6)[...,None],Af); used=(np.abs(P).sum(-1)>1e-6)&(np.abs(Nr).sum(-1)>.1)&(D_.sum(-1)>0); print('покрыто видами %.2f'%float((W>.06)[used].mean()),flush=True); return np.clip(A,0,1), a
if __name__=='__main__':
    for k in sys.argv[1:]: fit(k)
