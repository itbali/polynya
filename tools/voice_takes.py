"""python3 tools/voice_takes.py <номера дублей через запятую> [реплика …] — недостающие дубли в work/voice_gem/takes/"""
import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gem; from voice_lines import L,CAT
from concurrent.futures import ThreadPoolExecutor as P
C={**json.load(open(gem.R+'cast.json')),**CAT}; T=gem.R+'takes/'; ks=[int(x) for x in sys.argv[1].split(',')]; ns=sys.argv[2:] or list(L); t0=time.time()
def one(j):
    n,k=j; w,t,st,_=L[n]
    for a in range(6): # у ключа 10 запросов в минуту: упёрлись — ждём и повторяем
        try: d=gem.tts(t,C[w],st,f'{n}_{k}'); open(f'{T}{n}_{k}.wav','wb').write(d); return None
        except Exception as e:
            if '429' not in str(e): break
            time.sleep(20+7*a)
    return f'{n}_{k}: не вышло'
J=[(n,k) for k in ks for n in ns if not os.path.exists(f'{T}{n}_{k}.wav')]
with P(4) as p: bad=[x for x in p.map(one,J) if x]
print(f'дублей {len(J)-len(bad)}/{len(J)} за {time.time()-t0:.0f} с, потрачено всего ${gem.spent():.4f}'); print('\n'.join(bad))
