# shortcast

A free Claude Code skill that makes viral animated story Shorts in the 2.5D style: flat cartoon characters living
in a real 3D world, with comic-book ink lines, painted wood and stone, soft background blur, a camera that glides,
and one bold caption word on every spoken word.

![Six frames from the demo short, The Cabbage Trick](docs/demo.jpg)

**The demo** (The Cabbage Trick, a true 52 second story in 11 shots) renders at 1080x1920 in **under a minute** on an
Apple Silicon Mac. No AI video generator, no image generator, no Blender, no editing app: every frame is drawn from
code with three.js inside Remotion, on your own computer, so it is sharp, fast and different for every story.

Claude guides you through every step and waits for your OK:

1. **Setup**: installs Node, ffmpeg, Python packages, Remotion, three.js and the render browser. Nothing to download by hand.
2. **Pitch**: finds a story with a strange true detail, checks YouTube for copies, gives you 3 titles and the first line.
3. **Script**: the formula measured on Shorts with tens of millions of views (paradox first, "You see,", the mockery,
   the turn, the twist), every fact checked at a primary source.
4. **Voice**: ElevenLabs with a second voice for the characters' lines, or your own recording.
5. **Shots**: a world, a cast and a camera path for every beat, every action on a spoken word. Stills before any render.
6. **Sound**: your music under the voice and effects on the same words, mixed to -14 LUFS.
7. **Render**: 1080x1920 (or 2160x3840), flash-checked, plus a phone copy.
8. **Package**: titles, description and a pinned comment.

## Install

Open Claude Code (the terminal, the Claude desktop app's Code tab, or VS Code) and say:
```
Install the shortcast skill from https://github.com/rkstory1/shortcast into ~/.claude/skills/shortcast, then run its setup.
```
or by hand:
```
git clone https://github.com/rkstory1/shortcast.git ~/.claude/skills/shortcast
bash ~/.claude/skills/shortcast/scripts/setup.sh install
bash ~/.claude/skills/shortcast/scripts/setup.sh demo      # the demo short as stills, proves it works
```
Then tell Claude: **"Make a shortcast short about the Great Molasses Flood"** (any story you like), or just **"Make a shortcast short. Find me a story."**

Something not working? `bash ~/.claude/skills/shortcast/scripts/setup.sh doctor` checks every tool and test-renders
one 3D frame.

## What is in the engine

- **People**: 11 hats, 7 coats, hair, beards, 11 expressions, talking mouths, blinks, arms you pose by angle, walking,
  leaning, recoiling, sweating, holding a spoon, bowl, mug, telescope, paper, cane or sword. Lit by the scene, casting
  real shadows.
- **Sets**: ground (grass, gravel, cobbles, planks), houses, trees, rocks, mountains, barrels, crates, fences, lamps,
  lanterns, tables, signs, a sailing ship's deck with cannons, a ship's cabin, the open sea, cartoon clouds. Anything
  else is built from boxes, cylinders and cones with painted textures, in a few lines.
- **Camera**: `shot(subject, height, angle)` frames like a camera operator; glides ease in and out and always push in.
- **Look**: ink lines on every edge, lens blur, warm highlights and cool shadows, five moods (day, golden, storm,
  night, inside) that blend on a word.
- **Timing**: `cue(3, 'sniff')` is the second the voice says "sniff", so the recoil lands on it.

## Needs

macOS or Linux (Windows through WSL), Claude Code on any paid plan (the claude.ai chat and phone apps cannot run
programs). Node 20+, ffmpeg and Python 3.9 to 3.13 are installed for you. For the voice: an ElevenLabs account, or your
own recording. Bring your own music; none ships with the skill.

## Make it yours, keep it monetisable

YouTube does not pay for mass-produced, repetitive videos. shortcast is built for the opposite: your own story, your
own facts, your own cast and world in every short, and your own pass on every script. Do not remake other channels'
videos.

## Licence

MIT. The demo story is true (Captain Cook's journal, 13 April 1769); its sources are in `templates/project/brief.md`.
