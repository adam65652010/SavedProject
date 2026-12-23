#!/bin/bash
# shortcast setup.
#   setup.sh check             what is installed and what is missing (changes nothing)
#   setup.sh install           installs what is missing: Node, ffmpeg, Python packages, Remotion + three.js and its browser
#   setup.sh new 001-my-story  a new short in the workspace, ready to work in (it starts as the demo, The Cabbage Trick)
#   setup.sh demo              the demo as a project, rendered as a contact sheet of stills (proves the install works)
#   setup.sh doctor            check, then a one-frame 3D test render (finds a broken GPU setting or a stale cache)
# Shared installs live in ~/.shortcast (Python venv and the Remotion kit, installed once for every short).
# Shorts live in $SHORTCAST_HOME (default ~/shortcast-videos), one folder each.
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${SHORTCAST_HOME:-$HOME/shortcast-videos}"
SHARED="${SHORTCAST_SHARED:-$HOME/.shortcast}"
VENV="$SHARED/venv"; KIT="$SHARED/kit"
ok() { printf "  \033[32mOK\033[0m       %s\n" "$1"; }
no() { printf "  \033[31mMISSING\033[0m  %s\n" "$1"; MISSING=1; }
have() { command -v "$1" >/dev/null 2>&1; }
OS="$(uname -s)"

pybin() {
  for p in python3.12 python3.11 python3.10 python3.13 python3; do
    if have $p && $p -c 'import sys; exit(0 if (3,9) <= sys.version_info[:2] <= (3,13) else 1)' 2>/dev/null; then echo $p; return; fi
  done
}

check() {
  MISSING=0
  echo "shortcast check ($OS)"
  if have node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ]; then ok "node $(node -v)"; else no "node 20 or newer"; fi
  have npm && ok "npm $(npm -v)" || no "npm"
  have ffmpeg && ok "ffmpeg" || no "ffmpeg"
  have ffprobe && ok "ffprobe" || no "ffprobe (comes with ffmpeg)"
  PY=$(pybin); [ -n "$PY" ] && ok "python $($PY -V 2>&1 | cut -d' ' -f2)" || no "python 3.9 to 3.13"
  if [ -x "$VENV/bin/python" ] && "$VENV/bin/python" -c "import numpy, faster_whisper" 2>/dev/null; then ok "python packages (numpy, faster-whisper)"; else no "python packages in $VENV"; fi
  [ -d "$KIT/node_modules/remotion" ] && ok "remotion $(node -p "require('$KIT/node_modules/remotion/package.json').version")" || no "remotion in $KIT"
  [ -d "$KIT/node_modules/three" ] && ok "three.js $(node -p "require('$KIT/node_modules/three/package.json').version")" || no "three.js in $KIT"
  ls -d "$KIT"/node_modules/.remotion/chrome-headless-shell >/dev/null 2>&1 && ok "render browser" || no "render browser (remotion browser ensure)"
  echo "  workspace: $HOME_DIR"
  [ -f "$HOME_DIR/channel.json" ] && ok "channel profile ($HOME_DIR/channel.json)" || echo "  (no channel profile yet: the skill asks for it on the first short)"
  [ "$MISSING" = 0 ] && echo "Everything is ready." || echo "Run: setup.sh install"
}

install() {
  mkdir -p "$SHARED"
  if [ "$OS" = Darwin ]; then
    if ! have brew; then
      echo "Homebrew is needed to install Node, ffmpeg and Python on a Mac. It asks for your Mac password, so run it yourself:"
      echo '  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
      echo "then run setup.sh install again."; exit 1
    fi
    have node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ] || brew install node
    have ffmpeg || brew install ffmpeg
    [ -n "$(pybin)" ] || brew install python@3.12
  else
    NEED=""
    have node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ] || NEED="$NEED nodejs npm"
    have ffmpeg || NEED="$NEED ffmpeg"
    [ -n "$(pybin)" ] || NEED="$NEED python3 python3-venv"
    if [ -n "$NEED" ]; then
      echo "Install these with your package manager (needs your password), then run setup.sh install again:"
      echo "  sudo apt-get update && sudo apt-get install -y$NEED   (Node must be 20 or newer: https://nodejs.org)"; exit 1
    fi
  fi
  PY=$(pybin)
  if ! [ -x "$VENV/bin/python" ]; then echo "creating the Python environment in $VENV"; $PY -m venv "$VENV"; fi
  "$VENV/bin/python" -m pip install -q --upgrade pip
  "$VENV/bin/python" -m pip install -q numpy faster-whisper
  mkdir -p "$KIT"; cp "$SKILL/templates/remotion/package.json" "$KIT/package.json"
  echo "installing Remotion and three.js (a few minutes the first time)"
  (cd "$KIT" && npm install --no-fund --no-audit --loglevel=error)
  (cd "$KIT" && npx --yes remotion browser ensure >/dev/null 2>&1 || true)
  check
}

new() {
  NAME="$1"; [ -n "$NAME" ] || { echo "usage: setup.sh new 001-short-story"; exit 1; }
  D="$HOME_DIR/$NAME"; [ -e "$D" ] && { echo "$D already exists"; exit 1; }
  [ -d "$KIT/node_modules/three" ] || { echo "The kit is not installed yet: run setup.sh install"; exit 1; }
  mkdir -p "$D"/{voice/raw,voice/orig,music,sfx,out}
  cp -R "$SKILL/templates/project/." "$D/"
  cp "$SKILL"/scripts/*.py "$SKILL"/scripts/finish.sh "$SKILL"/scripts/sheet.sh "$SKILL"/scripts/pace.sh "$D/"
  mkdir -p "$D/remotion"; (cd "$SKILL/templates/remotion" && tar cf - --exclude node_modules --exclude out --exclude .remotion --exclude .cache --exclude package-lock.json .) | (cd "$D/remotion" && tar xf -)
  ln -s "$KIT/node_modules" "$D/remotion/node_modules"
  mkdir -p "$D/remotion/public/voice"
  printf '#!/bin/sh\nexec "%s" "$@"\n' "$VENV/bin/python" > "$D/py"; chmod +x "$D/py" "$D"/*.sh
  "$VENV/bin/python" - "$D" "$NAME" "$HOME_DIR/channel.json" <<'PY'
import json, sys, os
d, name, ch = sys.argv[1:4]
p = json.load(open(f'{d}/project.json')); p['slug'] = name
if os.path.exists(ch):
    c = json.load(open(ch))
    if c.get('voice'): p['voice'].update(c['voice'])
    if c.get('wpm'): p['wpm'] = c['wpm']
json.dump(p, open(f'{d}/project.json', 'w'), indent=1)
PY
  (cd "$D" && ./py script2tts.py >/dev/null && ./py est-timeline.py >/dev/null)
  echo "$D"
}

demo() {
  D=$(new "${1:-000-demo}" | tail -1)
  cd "$D/remotion" && rm -rf node_modules/.cache
  node stills.mjs Video 0.5 out/demo $(seq 0.5 2 50) && cd .. && bash sheet.sh remotion/out/demo
  echo "demo ready: $D (contact sheet in remotion/out/demo/sheet-01.jpg; a moving preview: cd remotion && NOFLASH=1 node render.mjs 0.5)"
}

doctor() {
  check || true
  T="$SHARED/doctor"; rm -rf "$T"; D=$(SHORTCAST_HOME="$SHARED" new doctor | tail -1)
  cd "$D/remotion"
  if node stills.mjs Test 0.5 out/doc 0 2>&1 | grep -q '^stills 1'; then echo "3D render: OK"; else
    echo "3D render failed once; clearing the bundle cache and trying again"; rm -rf node_modules/.cache
    if node stills.mjs Test 0.5 out/doc 0 2>&1 | grep -q '^stills 1'; then echo "3D render: OK after clearing the cache"
    elif GL=swangle node stills.mjs Test 0.5 out/doc 0 2>&1 | grep -q '^stills 1'; then echo "3D render works only with software GL: export GL=swangle (slower)"
    else echo "3D render failed. Open the project in Remotion Studio (npx remotion studio) and read the browser console."; fi
  fi
  rm -rf "$D"
}

case "$1" in
  check) check ;; install) install ;; new) new "$2" ;; demo) demo "$2" ;; doctor) doctor ;;
  *) echo "usage: setup.sh check | install | new 001-story | demo | doctor"; exit 1 ;;
esac
