#!/bin/bash
# звуки главы 5: ждёт, пока освободится 3D-генератор
cd "$(dirname "$0")/.."; while pgrep -f "tools/act9.sh\|tools/gen3d.sh\|mlx-spatial" >/dev/null; do sleep 5; done
python3 tools/sfx_gen.py amb_boiler amb_shelter wheel_turn rocket shield_up drone_alert 2>&1 | tail -12
~/Projects/YT/music-models/ACE-Step-1.5/.venv/bin/python tools/sfx_mix.py amb_boiler amb_shelter wheel_turn rocket shield_up drone_alert 2>&1 | tail -8; echo ЗВУКИ
