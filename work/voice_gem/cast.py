import sys,json,os; sys.path.insert(0,'tools'); import gem
from concurrent.futures import ThreadPoolExecutor as P
F='work/voice_gem/cast.json'; C=json.load(open(F)) if os.path.exists(F) else {}
C.setdefault('vera',__import__('os').environ.get('VOICE_VERA',''))
D={
'sedov':('male','A native Russian man of about 60, a physics professor running an experiment. Dry, slightly raspy baritone, precise diction, restrained excitement. Natural Russian with no foreign accent.'),
'observer':('male','A native Russian man in his 50s, a secret service officer. Very low, quiet, velvety, unhurried voice, cold and polite, quietly threatening. Natural Russian with no foreign accent.'),
'suit':('female','The onboard computer of a Russian protective suit: a female announcer voice, crisp, neutral, even, emotionless and slightly synthetic, perfect Russian diction.'),
'misha':('male','A native Russian man of about 25, a laboratory assistant. Light, thin, nervous tenor that easily breaks when he is scared. Natural Russian with no foreign accent.'),
'gavrilov':('male','A native Russian man of about 52, a night shift mechanic. Tired, hoarse smoker voice, plain working-class manner of speech, grumbling. Natural Russian with no foreign accent.'),
'rudneva':('female','A native Russian woman of about 28, a field expedition scientist. Clear, firm, higher-pitched voice, tough and direct, a little out of breath. Natural Russian with no foreign accent.'),
'sold_a':('male','A native Russian man of about 38, a special forces squad leader. Rough, loud, commanding deep voice, clipped barking phrases. Natural Russian with no foreign accent.'),
'sold_b':('male','A native Russian man of about 27, a special forces soldier. Hard, tense, higher male voice, fast clipped phrases. Natural Russian with no foreign accent.'),
'captain':('male','A native Russian man of about 62, an icebreaker captain. Deep, hoarse, weathered bass voice, slow and heavy, dignified, tired. Natural Russian with no foreign accent.'),
'doc':('male','A native Russian man of about 45, a naval laboratory biologist. Slightly nasal, dry, pedantic mid-range voice, ironic intonation. Natural Russian with no foreign accent.'),
'zina':('female','A native Russian woman of about 68, a school teacher in a northern settlement. Warm, slightly cracked elderly voice, stubborn and kind, clear diction. Natural Russian with no foreign accent.'),
'sergei':('male','A native Russian man of about 36, a port crane operator and a father. Medium warm baritone, simple sincere manner of speech, slightly hoarse from the cold. Natural Russian with no foreign accent.'),
'petrovich':('male','A native Russian man of about 58, a boiler house stoker. Coarse, cheerful, booming raspy voice, folksy manner of speech. Natural Russian with no foreign accent.'),
}
have={v.get('display_name'):v['id'] for v in gem.call('voices?type=prompted&page_size=200').get('voices',[])}
for k in D:
    if k not in C and f'polynya-{k}-1' in have: C[k]=have[f'polynya-{k}-1']; print('уже создан',k)
json.dump(C,open(F,'w'),indent=1)
def one(k):
    try: v,w=gem.design(f'polynya-{k}-1',D[k][1],D[k][0]); open(f'work/voice_gem/cast_{k}.wav','wb').write(w); return k,v,'%.1f c'%gem.dur(w)
    except RuntimeError as e: return k,None,str(e).replace('\n',' ')[:200]
FLAG=set(json.load(open('work/voice_gem/flagged.json'))) if os.path.exists('work/voice_gem/flagged.json') else set()
with P(6) as p:
    for k,v,s in p.map(one,[k for k in D if k not in C and k not in FLAG and k!='observer']):
        print(k,v,s)
        if v: C[k]=v; json.dump(C,open(F,'w'),indent=1)
        elif 'safety' in s: FLAG.add(k)
json.dump(sorted(FLAG|{'observer'}),open('work/voice_gem/flagged.json','w')); print(C); print('потрачено $%.4f'%gem.spent())
