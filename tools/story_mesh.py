"""work/ml/rb/bin/python tools/story_mesh.py — Привратник для story.html: до упрощения (work/ml/hi/boss.npz) и сетка из игры (en_boss.glb) → work/shots/boss_raw.png, boss_wire.png"""
import numpy as np,json,struct
from PIL import Image,ImageDraw
from scipy import ndimage as nd
W=1800; BG=64; Lt=np.array([.35,.65,-.68])  # x вправо, y вверх, смотрим вдоль +z
def frame(v): k=W*.93/(v[:,0].max()-v[:,0].min()); k=min(k,W*.92/(v[:,1].max()-v[:,1].min())); return W/2-(v[:,0]-(v[:,0].max()+v[:,0].min())/2)*k, W*.965-(v[:,1]-v[:,1].min())*k
# до упрощения: миллион точек с цветом, буфер глубины
z=np.load('work/ml/hi/boss.npz'); p,f,c=z['v'].astype('f8'),z['f'],z['c'].astype('f8'); v=np.stack([-p[:,0],p[:,2],p[:,1]],1)
n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); N=np.zeros_like(v)
for i in range(3):
    for a in range(3): N[:,a]+=np.bincount(f[:,i],n[:,a],len(v))
N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
X,Y=frame(v); xi,yi=X.astype(int).clip(1,W-2),Y.astype(int).clip(1,W-2); o=np.flatnonzero(N[:,2]<.15); r=[(a,b) for a in(-1,0,1) for b in(-1,0,1)]; id=np.concatenate([(yi[o]+a)*W+xi[o]+b for a,b in r]); o=np.tile(o,9); t=np.argsort(-v[o,2],kind='stable'); o,id=o[t],id[t]
col=c*(np.clip(N@Lt,0,1)*1.15+.3)[:,None]; col=np.clip(col,0,1)**(1/2.2) if c.mean()<.2 else np.clip(col,0,1)
im=np.zeros((W*W,3)); m=np.zeros(W*W,bool); im[id]=col[o]*255; m[id]=True; im=im.reshape(W,W,3); m=m.reshape(W,W)
full=nd.binary_closing(m,iterations=3); ix=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); im=im[ix[0],ix[1]]; im[~full]=BG
Image.fromarray(im.astype('u1')).resize((900,900),Image.LANCZOS).save('work/shots/boss_raw.png'); print('до упрощения',len(f),'цвет',c.mean(0))
# сетка из игры
d=open('game/models/en_boss.glb','rb').read(); q=struct.unpack('<I',d[12:16])[0]; J=json.loads(d[20:20+q]); B=d[28+q:]; T={5123:np.uint16,5125:np.uint32,5126:np.float32}
def acc(i): a=J['accessors'][i]; b=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3}[a['type']]; return np.frombuffer(B,T[a['componentType']],a['count']*k,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
V,F,k=[],[],0
for g in J['meshes']:
    for r in g['primitives']: a=acc(r['attributes']['POSITION']); V.append(a); F.append(acc(r['indices']).reshape(-1,3).astype(int)+k); k+=len(a)
v=np.concatenate(V).astype(float); f=np.concatenate(F); print('в игре',len(f)); X,Y=frame(v); n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
t=n[:,2]<0; f,n=f[t],n[t]; o=np.argsort(-v[f][:,:,2].mean(1)); f,n=f[o],n[o]; s=np.clip(n@Lt,0,1)*.62+.2; im=Image.new('RGB',(W,W),(BG,)*3); D=ImageDraw.Draw(im)
for t,q in zip(f,s): P=[(X[i],Y[i]) for i in t]; D.polygon(P,fill=tuple(int(x*q*1.15) for x in(64,96,116))); D.line(P+[P[0]],fill=(150,216,238) if q>.4 else (92,146,168),width=1)
im.resize((900,900),Image.LANCZOS).save('work/shots/boss_wire.png')
