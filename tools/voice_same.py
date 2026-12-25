"""work/ml/env/bin/python tools/voice_same.py — один ли голос у дублей разных моделей: высота и средний спектр одной и той же реплики, основная модель против lite"""
import json,sys,glob,os,numpy as np,soundfile as sf
sys.path.insert(0,'tools'); from voice_lines import L
W='work/voice_gem/'; T={}
for l in open(W+'ledger.jsonl'):
    q=json.loads(l)
    if q['kind']=='tts' and q.get('tag'): T[q['tag']]=q['t']
def feat(t):
    x,sr=sf.read(W+f'takes/{t}.wav'); n=1024; w=np.hanning(n); F=np.array([np.abs(np.fft.rfft(x[i:i+n]*w)) for i in range(0,len(x)-n,512)]); e=F.sum(1); F=F[e>np.percentile(e,40)]; f=np.fft.rfftfreq(n,1/sr); B=np.geomspace(100,8000,31); M=np.array([np.log(F[:,(f>=a)&(f<b)].mean()+1e-9) for a,b in zip(B,B[1:])]); M-=M.mean()
    p=[]
    for i in range(0,len(x)-2048,1024): # высота по автокорреляции
        s=x[i:i+2048]; s=s-s.mean()
        if np.sqrt((s**2).mean())<.02: continue
        a=np.fft.irfft(np.abs(np.fft.rfft(s,4096))**2)[:2048]; a/=a[0]+1e-9; lo,hi=int(sr/420),int(sr/70); k=lo+a[lo:hi].argmax()
        if a[k]>.45: p.append(sr/k)
    return M,np.median(p) if p else 0
lite=lambda t:'21:00'<T.get(t,'')<'23:59' and not os.environ.get('ALLMAIN')
D={}
for p in sorted(glob.glob(W+'takes/*.wav')):
    t=os.path.basename(p)[:-4]; n=t.rsplit('_',1)[0]
    if n in L: D.setdefault((L[n][0],n),[]).append(t)
R={}
for (w,n),ts in D.items():
    F={t:feat(t) for t in ts[:4]}
    for i,a in enumerate(F):
        for b in list(F)[i+1:]:
            k='осн-осн' if not lite(a) and not lite(b) else 'осн-lite' if lite(a)!=lite(b) else 'lite-lite'; R.setdefault(w,{}).setdefault(k,[]).append((np.sqrt(((F[a][0]-F[b][0])**2).mean()),abs(np.log2(F[a][1]/max(F[b][1],1)))*12 if F[a][1] and F[b][1] else 0))
for w,q in R.items(): print(w,{k:'спектр %.2f, высота %.1f полутона (%d)'%(np.median([v[0] for v in V]),np.median([v[1] for v in V]),len(V)) for k,V in q.items()})
