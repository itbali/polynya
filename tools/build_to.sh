#!/bin/bash
# tools/build_to.sh <папка> — сборка веб-версии в отдельную папку (latest/ не трогает: там может идти игра); потом файлы переносятся через mv
cd "$(dirname "$0")/.."; mkdir -p "$1"; D=$1
/Applications/Godot.app/Contents/MacOS/Godot --headless --path game --export-release Web ../$D/index.html 2>&1 | grep -E "ERROR|SCRIPT" | head -6
python3 - "$D" <<'P'
import sys
p=sys.argv[1]+'/index.js'; s=open(p).read(); a='getAudioBuffer(){return this._duplicateAudioBuffer()}'; b='getAudioBuffer(){return this._audioBuffer}'
assert a in s; s=s.replace(a,b)
c='this._source.buffer=this.getSample().getAudioBuffer();'; assert s.count(c)==2; s=s.replace(c,c+'this._source.loop=this.getSample().loopMode!=="disabled";')
open(p,'w').write(s); print('js ok')
P
python3 tools/split.py $D; echo BUILD OK
