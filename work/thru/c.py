from mk import *
import sys
src,dst,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); D=json.load(open(src)); L=[]; seen={}
for q in D:
    k=(q['w'],q['z'],q['m']); seen[k]=seen.get(k,0)+1
    if seen[k]>int(sys.argv[4]) or len(L)>=N: continue
    e,h=q['eye'],q['h']; d=math.dist(e,h)
    if d<.05: continue
    # отойти на шаг назад не выйдет — берём точку, где дыра видна, как есть
    L.append(V('%02d_%s_%s'%(len(L),q['z'],q['m'][:12]),(e[0]-1700,e[1],e[2]),(h[0]-1700,h[1],h[2]),zone='ZU' if 'внутри' in q['w'] else 'ZT',force=['ZT','ZO','ZU','ZV']))
json.dump(L,open(dst,'w')); print(len(L))
