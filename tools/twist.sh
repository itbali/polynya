#!/bin/bash
# замер скручивания предплечья в сцене костюма: tools/twist.sh <json раскадровки>; печатает скачки больше 25° за кадр и размах угла
cd "$(dirname "$0")/.."; n=$(basename $1 .json); mkdir -p work/shots/tw_$n
perl -e 'alarm shift; exec @ARGV' 45 godot --audio-driver Dummy --path game --resolution 640x360 -- mute=1 nolock=1 twlog=1 snap=$PWD/$1 out=$PWD/work/shots/tw_$n > work/logs/tw_$n.log 2>&1
python3 - work/logs/tw_$n.log <<'P'
import sys
R={0:[],1:[]}
for l in open(sys.argv[1]):
    if l.startswith('TW '):
        q=l.split(); R[int(q[1])].append(tuple(map(float,q[2:7]))+(q[7],))
for s in R:
    v=R[s]; print('правая' if s==0 else 'левая','кадров',len(v),'угол от %.0f до %.0f'%(min(x[1] for x in v),max(x[1] for x in v)),'макс. поворот за кадр: кисть %.0f°, предплечье %.0f°'%(max(x[2] for x in v),max(x[3] for x in v)))
    for i,x in enumerate(v):
        if x[3]>25 or x[2]>40: print('   t=%.2f dt=%.3f %s→%s угол %.0f → %.0f, кисть %.0f°, предплечье %.0f°'%(x[0],x[4],v[i-1][5],x[5],v[i-1][1],x[1],x[2],x[3]))
P
