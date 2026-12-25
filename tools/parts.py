# tools/parts.py <версия>... — режет snapshots/<версия>/index.pck на куски, сжимает gzip, кладёт в work/parts/<sha>.bin
# Имя куска — хеш содержимого: старые куски не меняются никогда, одинаковые в разных версиях хранятся один раз. Список — work/parts/<версия>.json
import sys,os,json,zlib,hashlib,concurrent.futures as cf
C=16<<20; O='work/parts'; os.makedirs(O,exist_ok=True)
def part(d):
    h=hashlib.sha256(d).hexdigest()[:32]; f=f'{O}/{h}.bin'
    if not os.path.exists(f):
        c=zlib.compressobj(9,zlib.DEFLATED,31); z=c.compress(d)+c.flush(); open(f+'.tmp','wb').write(z); os.replace(f+'.tmp',f)
    return [h,len(d),os.path.getsize(f)]
for v in [x+k for x in sys.argv[1:] for k in ('','.acts','.act4','.act5','.act6')]: # .acts, .act4… — пакеты следующих глав
    p='snapshots/%s/%s.pck'%(v.split('.')[0],v.split('.')[1] if '.' in v else 'index'); j=f'{O}/{v}.json'
    if not os.path.exists(p): continue
    key=[os.path.getsize(p),int(os.path.getmtime(p)),C]
    if os.path.exists(j) and json.load(open(j))['key']==key and all(os.path.exists(f'{O}/{q[0]}.bin') for q in json.load(open(j))['parts']): continue
    f=open(p,'rb'); ds=iter(lambda:f.read(C),b'')
    with cf.ThreadPoolExecutor(5) as ex: r=list(ex.map(part,ds))
    json.dump({'key':key,'size':sum(q[1] for q in r),'gz':sum(q[2] for q in r),'parts':r},open(j,'w')); print(v,len(r),'кусков',round(sum(q[2] for q in r)/1e6,1),'МБ')
use={q[0]+'.bin' for n in os.listdir(O) if n.endswith('.json') for q in json.load(open(f'{O}/{n}'))['parts']}
for n in os.listdir(O):
    if n.endswith('.bin') and n not in use: os.remove(f'{O}/{n}')
print('всего',len(use),'кусков',round(sum(os.path.getsize(f'{O}/{n}') for n in use)/1e6),'МБ')
