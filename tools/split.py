"""tools/split.py [папка] [--list] — делит index.pck по главам: станция остаётся в index.pck, дальше acts.pck (главы 2–3), act4.pck, act5.pck, act6.pck.
Файл принадлежит самой ранней главе, которой он нужен. Нужность видна по двум вещам: был ли он в выпуске, где эта глава появилась,
и просят ли его зоны главы (слова из json, материалы из glb, текстуры материалов)."""
import struct,sys,os,re,json,glob
D=sys.argv[1] if len(sys.argv)>1 else 'latest'; P=f'{D}/index.pck'
def read(p):
    f=open(p,'rb'); h=f.read(112); assert h[:4]==b'GDPC' and struct.unpack('<I',h[4:8])[0]==4 and struct.unpack('<I',h[20:24])[0]==2,'другой формат пакета'
    base,d=struct.unpack('<2Q',h[24:40]); f.seek(d); n,=struct.unpack('<I',f.read(4)); L=[]
    for _ in range(n):
        l,=struct.unpack('<I',f.read(4)); s=f.read(l); o,z=struct.unpack('<2Q',f.read(16)); m=f.read(16); fl,=struct.unpack('<I',f.read(4)); L.append((s,o+base,z,m,fl))
    return f,h,L
nm=lambda e:e[0].rstrip(b'\0').decode()
def write(p,f,h,L):
    g=open(p+'.tmp','wb'); g.write(h); T=[]
    for s,o,z,m,fl in L:
        g.write(b'\0'*(-g.tell()%32)); a=g.tell(); f.seek(o); r=z
        while r: b=f.read(min(r,8<<20)); g.write(b); r-=len(b)
        T.append(struct.pack('<I',len(s))+s+struct.pack('<2Q',a-112,z)+m+struct.pack('<I',fl))
    g.write(b'\0'*(-g.tell()%16)); d=g.tell(); g.write(struct.pack('<I',len(T))+b''.join(T)); g.seek(24); g.write(struct.pack('<2Q',112,d)); g.close()
f,h,L=read(P)
# пакет: выпуск, где глава появилась; её зоны; что ещё принадлежит ей по имени
PK=[('index','06_boss',['Z%d'%i for i in range(9)],None),('acts','08_rooms',['Z9','ZX','ZS'],r'rifle'),('act4','09_icebreaker',['ZA','ZB','ZC','ZD','ZE'],r'^mus_(kraken|stealth)$'),('act5','10_town',['ZT','ZU','ZV','ZO'],None),('act6','11_keeper',['ZG','ZI','ZH'],None)]
KEEP=re.compile(r'\.(gd|gdc|gdshader|gdshaderinc|gdextension|cfg|bin|binary)(\.remap|\.import)?$|^data/|global_script|uid_cache|\.godot/exported/')
src=lambda n: re.sub(r'\.(import|remap)$','',n)
raw=lambda n: re.sub(r'-[0-9a-f]{32}\..*$','',os.path.basename(n)) if '.godot/imported/' in n else None
G='game/level/'; mats=json.load(open('game/data/materials.json')); LAST=[p[0] for p in PK].index(os.environ['LASTK']) if os.environ.get('LASTK') else max(i for i,p in enumerate(PK) if os.path.exists(f'{G}{p[2][-1]}.glb'))
def words(o): return {o} if isinstance(o,str) else set().union(*map(words,o.values() if isinstance(o,dict) else o)) if isinstance(o,(dict,list)) and o else set()
class Pack: # что было в выпуске главы и чего просят её зоны
    def __init__(s,name,rel,zones,rx):
        s.name,s.rx=name,rx and re.compile(rx); s.old=set(); s.need=set()
        for q in glob.glob(f'snapshots/{rel}/*.pck'):
            if q.endswith('index.pck') or name!='index': s.old|={nm(e) for e in read(q)[2]}
        s.was={os.path.basename(n)[:-7] for n in s.old if n.endswith('.import')} # исходник был и раньше, сменился только формат
        for z in zones:
            if os.path.exists(f'{G}{z}.json'): s.need|=set(re.findall(r'"([A-Za-z0-9_]{4,})"',open(f'{G}{z}.json').read()))|{z}
            for g in glob.glob(f'{G}{z}.glb')+glob.glob(f'{G}{z}_*.glb'):
                b=open(g,'rb'); b.seek(12); n,=struct.unpack('<I',b.read(4)); b.read(4); j=json.loads(b.read(n)); s.need|={re.sub(r'\.\d+$','',m['name']) for m in j.get('materials',[])}
        for k in list(s.need):
            if k in mats: s.need|={os.path.splitext(os.path.basename(w))[0] for w in words(mats[k])}
    def has(s,n):
        q=raw(n) or os.path.basename(src(n)); q=re.sub(r'\.(glb|gltf|jpg|png|webp|exr|hdr|scn|res|tres|ogg|mp3|wav|json)$','',q)
        return n in s.old or raw(n) in s.was or q in s.need or re.sub(r'(_1k|_2k)?_(diff|nor_gl|nor|arm|rough|disp|ao|emit|alb|albedo|normal)(_1k|_2k)?$','',q) in s.need or bool(s.rx and s.rx.search(q))
K=[Pack(*p) for p in PK[:LAST+1]]
def owner(n): return 0 if KEEP.search(n) else next((i for i,k in enumerate(K) if k.has(n)),LAST)
B=[[] for _ in K]
for e in L: B[owner(nm(e))].append(e)
if '--list' in sys.argv:
    for k,b in list(zip(K,B))[1:]:
        print(f'== {k.name}: {len(b)} файлов, {sum(e[2] for e in b)/1e6:.0f} МБ')
        for z,n in sorted(((e[2],nm(e)) for e in b),reverse=True)[:60 if k is K[-1] else 12]: print(f'{z/1e6:7.2f}  {n}')
    print('станция: новое против 06:',[nm(e) for e in B[0] if nm(e) not in K[0].old and not KEEP.search(nm(e))]); sys.exit()
for k,b in zip(K,B): write(f'{D}/{k.name}.pck',f,h,b)
for k,b in zip(K,B): os.replace(f'{D}/{k.name}.pck.tmp',f'{D}/{k.name}.pck'); print(f'{k.name}: {len(b)} файлов, {os.path.getsize(f"{D}/{k.name}.pck")/1e6:.0f} МБ')
