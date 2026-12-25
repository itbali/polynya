"""Машинный слушатель: python3 tools/voice_judge.py <модель> [дубль …] — ударения, акцент, подача → work/voice_gem/judge.json"""
import sys,os,json,base64,re,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gem; from voice_lines import L
from concurrent.futures import ThreadPoolExecutor as P
F=gem.R+'judge.json'; J=json.load(open(F)) if os.path.exists(F) else {}; M=sys.argv[1]; ts=[t for t in sys.argv[2:] if t not in J]; t0=time.time()
Q='''You are a strict Russian voice director. Listen to this single game line. Script: «%s». Intended delivery: %s.
Judge ONLY what you hear. Return JSON: {"stress_errors":[Russian words pronounced with wrong lexical stress, written with the stressed vowel in CAPITALS as you heard it],"word_errors":[words missing, added or garbled],"foreign_accent":0-3 (0 = fully native Russian),"acting":1-5 (5 = convincing live actor),"fits":1-5 (matches the intended delivery),"artifacts":"short note or empty","note":"max 12 words"}'''
def one(t):
    n=t.rsplit('_',1)[0]; w=base64.b64encode(open(f'{gem.R}takes/{t}.wav','rb').read()).decode(); x=re.sub(r'<[^>]*>\s*','',L[n][1])
    try:
        d=gem.call(f'models/{M}:generateContent',{'contents':[{'parts':[{'inlineData':{'mimeType':'audio/wav','data':w}},{'text':Q%(x,L[n][2] or 'neutral, even computer voice')}]}],'generationConfig':{'responseMimeType':'application/json','temperature':0}})
        u=d.get('usageMetadata',{}); gem.log('judge',0,(u.get('promptTokenCount',0)*1.5+(u.get('candidatesTokenCount',0)+u.get('thoughtsTokenCount',0))*9)*1e-6,tag=t); return t,json.loads(''.join(p.get('text','') for p in d['candidates'][0]['content']['parts']))
    except Exception as e: return t,{'error':str(e)[:200]}
with P(8) as p:
    for t,r in p.map(one,ts):
        if 'error' in r: print(t,r['error'][:160]); continue
        J[t]=r
json.dump(J,open(F,'w'),ensure_ascii=False,indent=0); print('готово',len(ts),'за %.0f с'%(time.time()-t0),'всего потрачено $%.4f'%gem.spent())
