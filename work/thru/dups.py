# сколько двусторонних пар в каждой зоне: python внутри Blender
import sys; sys.path.insert(0,(__import__('os').environ.get('POLYNYA') or __import__('os').getcwd())+'/work/scripts'); sys.argv=['x','--','X']
import collections, level
for z in sys.stdin.read().split() if False else ['Z0','Z1','Z2','Z3','Z4','Z5','Z6','Z7','Z8','ZX','ZS','Z9','ZA','ZB','ZC','ZD','ZE','ZT','ZU','ZV','ZG','ZI','ZH']:
    try: Z=level.ALL[z]()
    except Exception as e: print('ПАРЫ',z,'ошибка',repr(e)[:80]); continue
    S={}; C=collections.Counter()
    for f,m in zip(Z.b.f,Z.b.m):
        k=frozenset(tuple(round(c,4) for c in Z.b.v[i]) for i in f)
        if k in S: C[m]+=1
        S[k]=1
    print('ПАРЫ',z,sum(C.values()),dict(C.most_common(6)),flush=True)
