#!/bin/bash
# tools/export.sh — сборка в latest/ + правка движкового JS: не копировать звуковой буфер при каждом запуске
cd "$(dirname "$0")/.."
# export.sh 10 — выпуск без шестой главы: её файлы не попадают в сборку, а меню о ней не знает
if [ "${1:-}" = 10 ]; then
  cp game/scripts/level.gd work/level.gd.keep; cp game/export_presets.cfg work/presets.keep; trap 'cp work/level.gd.keep game/scripts/level.gd; cp work/presets.keep game/export_presets.cfg' EXIT
  sed -i '' '4s/, "ZG"\]/]/' game/scripts/level.gd; sed -i '' 's|^exclude_filter=.*|exclude_filter="level/ZG*,level/ZI*,level/ZH*,level/nav_ZG*,models/en_sedov*,models/tex/en_sedov*,audio/c6_*,audio/v_r6_*,audio/mus_keeper*,audio/mus_home*,audio/mus_stay*,audio/amb_keeper*,shaders/sky6*"|' game/export_presets.cfg; export LASTK=act5
fi
/Applications/Godot.app/Contents/MacOS/Godot --headless --path game --export-release Web ../latest/index.html 2>&1 | grep -iE "error|DONE" | head -8
python3 - <<'P'
p='latest/index.js'; s=open(p).read(); a='getAudioBuffer(){return this._duplicateAudioBuffer()}'; b='getAudioBuffer(){return this._audioBuffer}'
assert a in s; s=s.replace(a,b)
c='this._source.buffer=this.getSample().getAudioBuffer();'; assert s.count(c)==2; s=s.replace(c,c+'this._source.loop=this.getSample().loopMode!=="disabled";') # бесшовная петля вместо перезапуска
open(p,'w').write(s); print('js ok')
P
python3 tools/split.py latest
ls -la latest/*.pck | awk '{print $5,$9}'
