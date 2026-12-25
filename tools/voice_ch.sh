#!/bin/bash
# tools/voice_ch.sh <глава> <дубли> — озвучить реплики главы (блок после «# глава N» в voice_lines.py) и сразу проверить слова
cd "$(dirname "$0")/.."; N=$(python3 - "$1" <<'P'
import sys,re; s=open('tools/voice_lines.py').read(); b=s.split(f'# глава {sys.argv[1]} ')[1]; b=re.split(r'\n# глава |\n\}',b)[0]; print(' '.join(re.findall(r"^'([a-z0-9_]+)':",b,re.M)))
P
); python3 tools/voice_takes.py $2 $N | tail -4; /usr/bin/python3 tools/voice_check.py; python3 - $N <<'P'
import json,sys; sys.path.insert(0,'tools'); from voice_lines import L
D=json.load(open('work/voice_gem/check.json'))
for n in sys.argv[1:]:
    for b,d in D.items():
        if b.rsplit('_',1)[0]==n and (d['m']<.88 or d['len']>L[n][3]*1.3): print(b,d['m'],d['len'],'/',L[n][3],d['hear'][:120])
P
