"""python3 tools/dedup.py — одинаковые файлы проекта заменить клонами APFS: содержимое то же, место занимает один"""
import os,hashlib,collections,subprocess,filecmp,shutil
S=collections.defaultdict(list); seen=set(); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for top in ('snapshots','latest','work/site','work/bak_07','work/anim_bak','game/level','game/models'):
    for r,d,f in os.walk(top):
        for n in f:
            p=os.path.join(r,n); s=os.lstat(p)
            if s.st_size>2e6 and not os.path.islink(p) and s.st_ino not in seen: seen.add(s.st_ino); S[s.st_size].append(p)
tot=0
for z,P in S.items():
    if len(P)<2: continue
    H=collections.defaultdict(list)
    for p in P: H[hashlib.md5(open(p,'rb').read()).hexdigest()].append(p)
    for Q in H.values():
        for p in Q[1:]:
            t=p+'.clone'; st=os.stat(p); subprocess.run(['cp','-c',Q[0],t],check=True)
            if not filecmp.cmp(t,p,shallow=False): raise SystemExit('не совпало '+p)
            os.utime(t,ns=(st.st_atime_ns,st.st_mtime_ns)); os.chmod(t,st.st_mode&0o777); os.replace(t,p); tot+=z
print('сжато',round(tot/1e9,2),'ГБ')
