"""Оценка дублей: /usr/bin/python3 tools/voice_check.py → work/voice_gem/check.json (кеш по файлу). Слова, длина речи, высота."""
import os,sys,json,glob,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import voice_asr as A; from voice_lines import L
from concurrent.futures import ProcessPoolExecutor as P
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/voice_gem/'; F=R+'check.json'
def one(p):
    b=os.path.basename(p)[:-4]; n=b.rsplit('_',1)[0]; x=A.pk.decode(p); e=np.sqrt(np.convolve(x**2,np.ones(320)/320,'same')); on=np.where(e>max(.004,e.max()*.03))[0]; a,z=float(on[0]/16000),float(on[-1]/16000)
    h=A.hear(p); f=A.f0(p); return b,{'hear':h,'m':round(float(A.match(L[n][1],h)),3),'len':round(z-a,2),'a':round(a,3),'z':round(z,3),'f0':[int(v) for v in f],'db':round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1)}
if __name__=='__main__':
    D=json.load(open(F)) if os.path.exists(F) else {}; J=[p for p in sorted(glob.glob(R+'takes/*.wav')) if os.path.basename(p)[:-4] not in D]
    with P(3) as p:
        for b,d in p.map(one,J,chunksize=4): D[b]=d
    json.dump(D,open(F,'w'),ensure_ascii=False,indent=0); print('новых',len(J),'всего',len(D))
