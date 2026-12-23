#!/bin/bash
# finish.sh: mux the render with out/mix.wav -> out/<slug>.mp4 (upload this: 1080x1920, or 2160x3840 when the 2x
# render exists) and a small phone copy, then flicker.py on both.
set -e
cd "$(dirname "$0")"
SLUG=$(./py -c "import json;print(json.load(open('project.json'))['slug'])")
mux() { ffmpeg -v error -y -i "$1" -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$2"; }
if [ -f remotion/out/master-2x.mp4 ]; then mux remotion/out/master-2x.mp4 "out/$SLUG-4k.mp4"; MAIN="out/$SLUG-4k.mp4"
else mux remotion/out/master-1x.mp4 "out/$SLUG.mp4"; MAIN="out/$SLUG.mp4"; fi
ffmpeg -v error -y -i "$MAIN" -vf scale=720:1280:flags=lanczos -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "out/$SLUG-phone.mp4"
for f in out/$SLUG*.mp4; do echo "$f: $(./py flicker.py "$f" | head -1)"; done
ls -la out/*.mp4
