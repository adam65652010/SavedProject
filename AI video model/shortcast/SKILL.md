---
name: shortcast
description: Make viral animated story Shorts in the 2.5D style (flat cartoon characters living in a real 3D world with comic-book ink lines, painted textures, soft background blur and gliding cameras, one bold caption word at a time), from an idea to a finished 1080x1920 MP4 that renders in minutes, not hours. Everything is drawn and animated in code with three.js inside Remotion on the user's own computer; no AI video or image generator. Guides the user step by step and waits for their OK at every gate - install the tools, a researched story with titles and the hook, the fact-checked script in the proven Shorts formula (paradox first line, "You see,", the mockery, the turn, the twist), the voice (ElevenLabs with a second voice for character lines, or the user's own recording), the shots, music and sound, the render, captions and upload copy. Use it whenever the user asks for a shortcast short, an animated Short or Reel, "viral animated shorts", "cartoon shorts like Ricks Clips", 2.5D or "2D characters in a 3D world", a stickman or cartoon story Short, or a story explained as a 60-second cartoon.
---

# shortcast: 2.5D animated story Shorts, from idea to upload

shortcast turns one true story into a 45 to 65 second vertical Short: flat cartoon people with real faces who lean,
talk, eat and panic, standing in a 3D world with ink outlines and painted wood, stone and water; a camera that glides
and pushes in; light that turns from warm to deep blue when the story turns; one big caption word on every spoken
word. Nothing is generated as an image or video. Every frame is rendered from code on the user's computer, so a
60 second Short renders in about 2 to 4 minutes, it can be changed in seconds, and every story gets its own world.

Who does what: **you (Claude) run the whole pipeline; the user decides.** Never skip a gate. At each gate show the
result, ask one clear question, and wait. The user can say "do it all" to merge gates; respect that, but still stop
before anything that costs money (voice credits) unless they already said yes to the cost.

Talk to the user in plain, friendly language. Many users have never used a terminal or a video tool: explain each
step in one or two sentences the first time it comes up, and say what you are about to install or run before you do.

## The order

```
0. Setup     install the tools once, prove a 3D frame renders       gate: user OKs the install
1. Pitch     story, 3 titles, the hook line                          gate: user picks
2. Script    facts checked, the Shorts formula, ~150 to 230 words    gate: user approves the script
3. Voice     ElevenLabs (narrator + a character voice) or own audio  gate: user picks the route and the cost
4. Look      the first 3 shots as stills                             gate: user OKs the look
5. Shots     one shot per beat, every action on a spoken word       (contact sheets after each pass)
6. Sound     music under the voice, effects on the same words        gate: user provides or OKs the music
7. Render    1080x1920 MP4 (2160x3840 if they want), phone copy
8. Package   title, description, hashtags, pinned comment            gate: user uploads it themselves
```

Paths: `SKILL` = this skill's folder. Shorts live in `$SHORTCAST_HOME` (default `~/shortcast-videos`), one folder each,
`NNN-short-story`. Commands run from the short's folder unless they say `remotion/`. `./py` is the skill's own Python.

---

## Step 0. Setup (first time on a computer)

1. `bash SKILL/scripts/setup.sh check` and show the user the list.
2. If anything is missing, say what will be installed and why, then ask "Shall I install these?" and wait:
   - **Node.js 20+** runs Remotion (the video engine: React code rendered to frames) and three.js (the 3D engine).
   - **ffmpeg** cuts, mixes and encodes audio and video.
   - **Python 3.9 to 3.13** with numpy and **faster-whisper** (finds the time of every spoken word, free and offline).
   - **Remotion, three.js and the render browser**, installed once in `~/.shortcast/kit`, shared by every short.
   Then `bash SKILL/scripts/setup.sh install`. On a Mac without Homebrew the script prints the official command; it
   needs the user's password, so the user runs it in their own terminal. Linux: it prints the apt line. Windows: WSL.
3. Prove it: `bash SKILL/scripts/setup.sh demo` builds the demo short (The Cabbage Trick, a true 50 second story in 11
   shots, on an estimated timing, no voice needed) and a contact sheet. Show `remotion/out/demo/sheet-01.jpg`. For a
   moving preview: `cd remotion && NOFLASH=1 node render.mjs 0.5` (about a minute) and open `out/master-0.5x.mp4`.
4. If a render fails: `bash SKILL/scripts/setup.sh doctor`. It clears a stale bundle cache (the usual cause of
   "Waiting for root component to load") and tries software GL.

Works in Claude Code (the terminal, the desktop app's Code tab, or an IDE). It does **not** run in the claude.ai chat
or the phone app: those cannot install or run programs. Any paid Claude plan works; a short uses roughly one session
of work. The free plan can run out of usage mid-way; continue after the reset, nothing is lost (every step is a file).

## Step 1. Pitch (gate)

Read `references/story.md`. In short:
1. `bash SKILL/scripts/setup.sh new 001-short-story` makes the folder. Keep notes in `brief.md`.
2. Find a story with one strange true detail a person did that looked stupid and turned out brilliant (or the other
   way round). History, science, inventions, crime, business. `./py ytsearch.py "story topic"` shows whether big
   channels already told it; skip stories with a recent big video.
3. Show the user: the story in two lines, **3 titles** (searched for copies), and **the first line as it will be
   spoken**. Ask "Which story and title?" Wait.

## Step 2. Script (gate)

Read `references/script.md` (the formula measured on Shorts with tens of millions of views). In short:
- Line 1 is a paradox: what he did, said so it sounds wrong. No intro, no "did you know".
- "You see," then the setup in two or three sentences. Then the mockery (one short line a character says: mark that
  part `(voice: b)`). Then the strange move, the turn with small concrete numbers, the reason, and one last line where
  the twist lands. No outro, no "subscribe".
- 150 to 230 words, about 3.6 words a second, short sentences, numbers written as spoken, no questions.
- Every fact checked at a primary source and logged in brief.md (claim, source, link). Cut what cannot be confirmed.
Write `script.md` (`### NN Title` + one fenced block per part, a direction tag first), then `./py script2tts.py`
(words, length, credits) and `./py est-timeline.py` (an estimated timing to build shots before any voice exists).
Show the script and ask for the user's edits. YouTube wants a human pass on every script.

## Step 3. Voice (gate)

Say the cost first: `./py tts.py --estimate` (about 1 ElevenLabs credit per character; a short is ~900).
- **A. ElevenLabs.** Narrator in `project.json` `voice.voice_id`, the character voice in `voice.voice_b`. Use the
  ElevenLabs connector if this Claude has one (one generation per part, text exactly from voice/voice-tts.json), or the
  API: the user runs `export ELEVENLABS_API_KEY=...` in their own terminal (never in chat, never in a file), then
  `./py tts.py`. Generated files go to voice/orig/.
- **B. Own audio.** One file per part in voice/orig/, or one file of the whole script: `./py split-voice.py voice/full.mp3`.
Then:
```
bash pace.sh                 # pauses cut, 1.1x (the Shorts pace, ~200 wpm); prints words a minute per part
cp voice/[0-9]*.mp3 voice/raw/ && ./py transcribe.py voice/raw/[0-9]*.mp3 && ./py align.py && ./py timeline.py
cp voice/[0-9]*.mp3 remotion/public/voice/ && echo '{"voice": true, "mix": false}' > remotion/src/audio.json
```
Every cue now sits on the real spoken word. Re-render stills: shots move with the voice by themselves.

## Step 4 and 5. Look, then shots

Read `references/world.md` (the engine: framing, people, poses, sets, moods, the finishing pass) before writing a shot.
- The short is `remotion/src/shots.tsx`: one function per shot and the `SHOTS` list `[Shot, start second]`. The demo's
  11 shots are the worked example (a push-in hook, a wide crane, a barrel wall that grows on "eight thousand", a sniff
  and a recoil on the character's line, a low-angle threat, a cabin dinner, faces peeking through a door, a rush, a
  night journal, a sunset pull-back). Study them, then replace them with the story's own.
- Frame with `shot(at, h, yaw, pitch)`: `h` is how many metres of height the frame shows (2.4 a face and chest, 3.5 a
  full person, 6 a group, 15+ a wide). A 9:16 frame is narrow: a medium shot holds one person, so stage people in depth.
- A new shot every 3 to 6 seconds, something new inside every shot about every 1.5 seconds, on its word.
- Light follows the story: warm day or golden while it sets up, `storm` for the threat, `night` (deep blue) for the
  reveal, golden again for the last line.
- **Look gate:** build the first three shots, render stills, show them: "Is this the look?" Then build the rest.
Checks after every pass:
```
cd remotion && node stills.mjs Video 0.5 out/s2 $(seq 0.5 2 70) && cd .. && bash sheet.sh remotion/out/s2
```
Read every sheet at full size. Fix: a face under the caption, a person cut by the frame edge, someone hidden behind a
mast or table, an empty frame, a person floating or sunk in the floor, a caption over a face. Live preview:
`cd remotion && npx remotion studio`.

## Step 6. Sound (gate)

Read `references/sound.md`. One music track (playful or curious for setup, a darker turn is optional), far under the
voice, plus small effects on the same words as the action: a pop, a whoosh on a camera move, a splash, a gasp. No
audio ships with the skill; ask the user for tracks they have the rights to (YouTube Audio Library is free).
```
./py mix.py && ./py sfx.py      # -14 LUFS, music ducked under the voice, effects on cue words
echo '{"voice": false, "mix": true}' > remotion/src/audio.json   # the preview now plays the final mix
```

## Step 7. Render

```
cd remotion && node render.mjs 1     # 1080x1920 in 30 s segments, flash-checked, resumable (2 = 2160x3840)
cd .. && bash finish.sh              # out/<slug>.mp4 with the mix, and a phone copy
```
Run it in the background and tell the user how long (about 1 minute per 30 s at 1080x1920 on an Apple Silicon Mac;
about 4x that at 2x). Then take stills every 2 s from the final file and read them once more.

## Step 8. Package (gate)

Fill `upload.md`: 3 titles (under 60 characters, the paradox or the twist, never the answer), a two-line description
with 3 hashtags, a pinned comment that asks one easy question. The user watches the phone copy and uploads it
themselves. Shorts settings: not made for kids; altered or synthetic content: yes if the voice is AI.

---

## Rules that protect the channel

- YouTube does not pay for mass-produced, repetitive content. Every short gets its own story, script, world and shots,
  and the user's own human pass on the script. Never re-upload or copy another channel's video, script, characters,
  title or thumbnail. Study what works; make everything new.
- Facts from primary sources, logged in brief.md. Dramatised lines are fine for the genre, but never put invented
  words in a real person's mouth as a quote; a real quote is shown as said, from the source.
- Never store API keys or passwords in any file. Never sign in or upload for the user.

## Files

| File | Does |
|---|---|
| `scripts/setup.sh` | `check`, `install`, `new NNN-story`, `demo`, `doctor` |
| `scripts/ytsearch.py` | YouTube search results with views, age and length (no API key) |
| `scripts/script2tts.py`, `est-timeline.py` | script.md to voice/voice-tts.json (+ which voice speaks each part); an estimated timing |
| `scripts/tts.py`, `split-voice.py`, `pace.sh` | ElevenLabs by API, two voices (key from the environment only); one long take cut into parts; the Shorts pace |
| `scripts/transcribe.py`, `align.py`, `timeline.py` | word timings (Whisper) on the script's own words, into timeline.json |
| `scripts/mix.py`, `sfx.py`, `gap.py`, `voiceband.py` | the ducked -14 LUFS mix, effects on cue words, checks |
| `scripts/srt.py`, `flicker.py`, `finish.sh`, `sheet.sh` | captions file, one-frame flash check, final files, contact sheets |
| `templates/remotion/src/engine/` | the engine: `stage.tsx` (canvas, moods, camera, `shot()`, people, clouds, captions), `post.tsx` (ink lines, lens blur, grade), `ink.tsx` (materials, shapes), `paint.ts` (painted textures in code), `toon.ts` (the people: looks and poses), `props.tsx` (ground, houses, trees, rocks, barrels, crates, fences, lamps, tables, signs, sea, ship deck, cabin), `time.ts` (cue, kf, talking, blink, pop) |
| `templates/remotion/src/shots.tsx`, `Video.tsx`, `Root.tsx` | the demo's 11 shots and the shot list; the short with captions and audio; compositions |
| `templates/project/` | per-short files: script.md (the demo), brief.md (its facts and sources), project.json, upload.md |
| `references/` | story, script formula, world (the engine guide), sound, lessons |

Read `references/lessons.md` before the first render: every mistake already made with this pipeline.
