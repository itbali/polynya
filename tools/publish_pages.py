# страницы сайта для сервера: python3 -I tools/publish_pages.py <папка> — копии с правками, исходники не меняются
import re,sys,os,shutil
O=sys.argv[1]; URL='https://polynya.dyuzhev.dev/'
def put(rel,data=None):
    d=f'{O}/{rel}'; os.makedirs(os.path.dirname(d) or '.',exist_ok=True)
    if data is None:
        if not os.path.exists(d) or os.path.getmtime(rel)>os.path.getmtime(d) or os.path.getsize(rel)!=os.path.getsize(d): shutil.copy2(rel,d)
    elif not os.path.exists(d) or open(d).read()!=data: open(d,'w').write(data)
desc='Шутер от первого лица про полярную станцию. Играется прямо в браузере. Всю игру сделал Claude.'
def og(s,page,title): return s.replace('</title>',f'</title><meta name="description" content="{desc}"><meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{URL}{page}"><meta property="og:image" content="{URL}shots/final2.jpg"><meta name="twitter:card" content="summary_large_image">',1)
i=open('index.html').read(); a='Лучше в наушниках.'; assert i.count(a)==1
i=i.replace(a,a+' <b>Нужен компьютер с мышью</b>, лучше всего в Chrome. При первом запуске загрузится около 320&nbsp;МБ. Ещё около 325&nbsp;МБ новых глав докачаются, пока вы играете.')
s=open('story.html').read(); v=open('voices.html').read(); b=' Если какая-то не нравится, назовите её код.'; assert v.count(b)==1; v=v.replace(b,'')
put('index.html',og(i,'','ПОЛЫНЬЯ')); put('story.html',og(s,'story.html','Как сделана «ПОЛЫНЬЯ»')); put('voices.html',v)
refs=set()
for t in(i,s,v): refs|=set(re.findall(r'''["'(]((?:shots|game/audio|work/voice_silero)/[^"'()\s]+)["')]''',t))
miss=[r for r in refs if not os.path.isfile(r)]; assert not miss,miss
for r in refs: put(r)
# телефон без мыши: игра там не управляется, а загрузка огромная — сразу на главную
g='''<script>if(matchMedia('(pointer:coarse)').matches&&!matchMedia('(any-pointer:fine)').matches){stop();location.replace('../../')}</script>'''
import json
L=open('tools/loader.js').read(); use=set()
for d in os.environ['VERS'].split():
    h=open(f'snapshots/{d}/index.html').read(); assert h.count('<head>')==1,d; h=h.replace('<head>','<head>'+g,1)
    # пакет игры приезжает кусками из R2 (tools/parts.py), запасной путь — parts/ на этом сервере
    m=json.load(open(f'work/parts/{d}.json')); k='new Engine(GODOT_CONFIG)'; e='<script src="index.js"></script>'; assert h.count(k)==1 and h.count(e)==1,d
    A={k+'.pck':json.load(open(f'work/parts/{d}.{k}.json')) for k in ('acts','act4','act5','act6') if os.path.exists(f'snapshots/{d}/{k}.pck')}
    M=json.dumps({**({'packs':{n:{k:a[k] for k in ('size','gz','parts')} for n,a in A.items()}} if A else {}),'size':m['size'],'gz':m['gz'],'wasm':os.path.getsize(f'{O}/snapshots/{d}/index.wasm.br') if os.path.exists(f'{O}/snapshots/{d}/index.wasm.br') else 7200000,'parts':m['parts']},separators=(',',':'))
    h=h.replace(e,e+'\n<script>'+L.replace('__PARTS__',M)+'</script>',1).replace(k,f'(window.PARTS_WRAP||(e=>e))({k})',1); put(f'snapshots/{d}/index.html',h); use|={p[0]+'.bin' for p in m['parts']+sum((a['parts'] for a in A.values()),[])}
os.makedirs(f'{O}/parts',exist_ok=True)
for n in use:
    if not os.path.exists(f'{O}/parts/{n}'): os.link(f'work/parts/{n}',f'{O}/parts/{n}')
for n in os.listdir(f'{O}/parts'):
    if n not in use: os.remove(f'{O}/parts/{n}')
print('страниц 8, файлов',len(refs),'кусков',len(use))
