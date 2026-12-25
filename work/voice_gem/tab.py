import json,sys; sys.path.insert(0,'tools'); from voice_lines import L
D=json.load(open('work/voice_gem/check.json'))
for n in L:
    r=[(k,D[f'{n}_{k}']) for k in range(1,9) if f'{n}_{k}' in D]
    if r: print(f"{n:13}{L[n][0]:9}≤{L[n][3]:<5}",'  '.join(f"{k}:{d['m']:.2f}/{d['len']}с/{d['f0'][0]}Гц" for k,d in r), '' if max(d['m'] for k,d in r)>.9 else '   ← '+r[0][1]['hear'][:90])
