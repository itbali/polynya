#!/usr/bin/env python3
"""Poly Haven CC0: ph.py tex 1k name... | ph.py model 1k name..."""
import sys,json,os,subprocess,concurrent.futures as cf
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work')
H={'User-Agent':'asset-fetch/1.0'}
def get(u): return subprocess.run(['curl','-sfL','--retry','3','-m','120','-A','asset-fetch/1.0',u],check=True,capture_output=True).stdout
def save(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p,'wb').write(d)
def tex(n,res):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); out=[]
    for k,s in (('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
        if k not in f: out.append('NO '+k); continue
        if s=='disp' : continue
        save(f[k][res]['jpg']['url'],f'{R}/tex/{n}/{s}.jpg')
    return n+' '+' '.join(out)
def model(n,res):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}'))['gltf'][res]['gltf']
    d=f'{R}/models/{n}'; save(f['url'],f'{d}/{n}.gltf')
    for k,v in f.get('include',{}).items(): save(v['url'],f'{d}/{k}')
    return n
fn={'tex':tex,'model':model}[sys.argv[1]]
with cf.ThreadPoolExecutor(6) as ex:
    fs={ex.submit(fn,n,sys.argv[2]):n for n in sys.argv[3:]}
    for f in cf.as_completed(fs):
        try: print('ok',f.result())
        except Exception as e: print('FAIL',fs[f],str(e)[:80])
