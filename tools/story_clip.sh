#!/bin/bash
# немой ролик сцены с костюмом для story.html: tools/story_clip.sh → shots/story/suit.mp4, suit.jpg
cd "$(dirname "$0")/.."; d=$(mktemp -d); O=shots/story
perl -e 'alarm shift; exec @ARGV' 110 godot --audio-driver Dummy --path game --resolution 1280x720 --write-movie $d/s.avi --fixed-fps 30 -- mute=1 nolock=1 snap=$PWD/work/site_mv.json out=$d > work/logs/site_mv.log 2>&1
ffmpeg -v error -y -ss 2.55 -t 11.5 -i $d/s.avi -an -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 23 -movflags +faststart $O/suit.mp4
ffmpeg -v error -y -ss 5.6 -i $d/s.avi -frames:v 1 -vf scale=1280:-1 -q:v 3 $O/suit.jpg; rm -f $d/*.avi $d/*.jpg; rmdir $d
