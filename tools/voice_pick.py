"""python3 tools/voice_pick.py <глава> — по оценкам judge.json и check.json выбрать лучший дубль каждой реплики главы → pick.json"""
import json,sys,re; sys.path.insert(0,'tools'); from voice_lines import L
R='work/voice_gem/'; J=json.load(open(R+'judge.json')); D=json.load(open(R+'check.json')); P=json.load(open(R+'pick.json'))
b=open('tools/voice_lines.py').read().split(f'# глава {sys.argv[1]} ')[1]; N=re.findall(r"^'([a-z0-9_]+)':",re.split(r'\n# глава |\n\}',b)[0],re.M)
def sc(t): j=J.get(t); d=D[t]; return -9 if j is None else j['acting']+j['fits']-2.5*len(j['stress_errors'])-1.5*len(j['word_errors'])-2*j['foreign_accent']-(1.5 if j['artifacts'] else 0)+4*(d['m']-1)-.6*max(0,d['len']/L[t.rsplit('_',1)[0]][3]-1.25)
for n in N:
    T=sorted([(sc(t),t) for t in D if t.rsplit('_',1)[0]==n],reverse=True); s,t=T[0]; P[n]=int(t.rsplit('_',1)[1]); j=J.get(t,{}); print(f"{n:12}{t[-1]} {s:5.1f} {D[t]['len']}с",'' if s>7.5 else '← '+str(j.get('stress_errors'))+str(j.get('word_errors'))+str(j.get('foreign_accent'))+' '+str(j.get('artifacts'))+' '+str(j.get('note'))[:140])
json.dump(P,open(R+'pick.json','w'),indent=0)
