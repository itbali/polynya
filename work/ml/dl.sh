#!/bin/bash
cd "$(dirname "$0")"; export R=https://huggingface.co/appautomaton/trellis2-mlx-8bit/resolve/main
grep -v enc_next files.txt | xargs -P 4 -n1 bash -c 'mkdir -p "w/$(dirname "$0")"; curl -sSfL -C - --retry 8 --retry-delay 3 -o "w/$0" "$R/$0" && echo ok $0 || echo FAIL $0'
echo DONE
