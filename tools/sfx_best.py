"""лучший дубль каждого звука среди всех work/sfx/takes → raw + pick.json"""
import json,glob,os,re,sys,shutil
sys.argv=['x']; src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx_gen.py')).read().split("PK=R+")[0].replace("__file__","'"+os.path.join(os.path.dirname(os.path.abspath(__file__)),'sfx_gen.py')+"'"); exec(src)
PK=R+'/work/sfx/pick.json'; pick=json.load(open(PK)); ch=0
for k,(pr,s,exp) in J.items():
    ps=[p for p in glob.glob(TK+k+'.*.wav') if re.fullmatch(re.escape(k)+r'\.\d+\.wav',os.path.basename(p))]
    if not ps: continue
    c=classify(ps); b=None
    for p in ps:
        d=c.get(os.path.basename(p),{}); sc=max([d.get(x,0) for x in exp]+[0])-.6*max([d.get(x,0) for x in BAD]+[0])-min(1,clip(p)*200)
        if b is None or sc>b[0]: b=(sc,p,d)
    pick.setdefault(k,{}); ch+=os.path.basename(b[1])!=pick[k].get('take')
    shutil.copy(b[1],RAW+k+'.wav'); pick[k].update(score=round(b[0],2),take=os.path.basename(b[1]),top=b[2])
json.dump(pick,open(PK,'w'),ensure_ascii=False,indent=0); print('заменено',ch); print('слабые',[(k,v['score'],list(v['top'])[:2]) for k,v in pick.items() if v['score']<.35])
