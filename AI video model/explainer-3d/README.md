# Explainer 3D

One Claude skill that turns a "what happens if" question into a vertical 3D explainer Short, by one of
two routes, then scores it blind against Shorts you want to match, after scoring real ones the same way.
It writes the script in a result-first formula, times every shot and caption to the words, adds
dissolves and sound, and runs the review. Free, MIT, no signup. Bring your own voice recording, or your
own ElevenLabs key.

**Two routes, said plainly:**

- **Blender route: free, and it looks like toys.** One real 3D scene built and rendered headless on your
  computer. Every shot shows the same subject, because it is the same scene. Simple shapes read as toys.
- **AI route: looks real, and costs video credits.** Claude writes the shot plan and every prompt: one
  hero picture of the subject, one keyframe per line made from that picture, and one moving shot per
  keyframe. You run them in the image and video models you already use, and the skill cuts the shots to
  the words. **Under $20 a Short on a yearly plan, more with credit packs; about 400 to 500 credits** (prices read
  2026-11-15; they change).
  The skill never calls those services itself.
- **Neither is a guaranteed match** for a studio. The review tells you where you stand.

**Claude never posts, uploads or spends anything. You get an mp4, the frames and a blind score.**

**Start it:** type `/explainer-3d` in Claude Code, then your "what happens if" question.

**Two example Shorts are in the pack, with every file:**

| | The pistol shrimp (AI route) | The grape (both routes) |
| --- | --- | --- |
| Preview | ![The pistol shrimp Short](examples/shrimp-preview.gif) | ![Our grape Short](examples/grape-preview.gif) |
| Files | `scenes/shrimp/`: the script, `ai.json`, word timings, every prompt that was run (`prompts-used.md`) and the cost per shot (`cost.md`) | `scenes/grape/`: the script, word timings, the Blender `scene.json`, `ai.json` and the six motion prompts that were run |
| Cost | 464 credits for 7 shots: about $10 to $20 on a yearly plan depending on the sale, more like $25 to $40 with credit packs | Blender: free. AI route: about 400 credits, $9 to $17 on a yearly plan, $21 to $34 with packs |

Prices read 2026-11-15; they change. A later version of the shrimp Short added four new shots (720 credits in all,
about $16 to $31 on a yearly plan); the files here are the seven-shot cut. The shrimp preview is the first 12 seconds of the real 24 second Short; `examples/shrimp-frames.jpg` shows
one frame from every shot. The grape preview is our Blender grape Short (version four): the same cameras,
captions and sound as this template, plus a 3D grape we generated from a photo and a free CC0 microwave
model from Poly Haven, neither of which is included. What the template renders by itself with simple
shapes looks like `examples/template-frames.jpg` (three test frames and one composed frame from the
selftest).

## Install

Paste this into Claude Code and it does the rest:

```
https://github.com/joshpocock/explainer-3d
Install this skill, run its doctor with --fix and its selftest, and ask me for a "what happens if" question. Open explainer-selftest/contact-sheet.jpg and look at it before you tell me it works.
```

### Or one line in a terminal

Windows (PowerShell):

```
git clone https://github.com/joshpocock/explainer-3d.git "$HOME\.claude\skills\explainer-3d"; if ($?) { python "$HOME\.claude\skills\explainer-3d\scripts\doctor.py" --fix; python "$HOME\.claude\skills\explainer-3d\scripts\selftest.py" }
```

Mac (Terminal):

```
git clone https://github.com/joshpocock/explainer-3d.git ~/.claude/skills/explainer-3d && python3 ~/.claude/skills/explainer-3d/scripts/doctor.py --fix && python3 ~/.claude/skills/explainer-3d/scripts/selftest.py
```

Then start a new Claude Code session so it sees the skill.

## Make a Short

Type this in Claude Code, with your own question:

```
/explainer-3d what happens if you leave an egg in vinegar?
```

Claude checks the answer in two sources, writes a 60 to 70 word script, shows you the first sentence
and waits for your yes. Then it asks which route and how you want the voice. Blender route: it writes
one `scene.json`, renders a quick low-resolution look, fixes what is off and renders the real one. AI
route: it writes `ai/SHOTS.md` and the prompts, you make the pictures and shots, and it does the edit.
Then it offers the blind review.

## What you need

Windows 11 or macOS, Python 3.8+, Blender 4.2 or newer (tested on 5.2), ffmpeg, git, about 2 GB free.
`doctor.py --fix` installs Blender and ffmpeg with winget or Homebrew. A graphics card helps: Blender's
Eevee renderer draws each frame on it. For the voice: your own recording, or `ELEVENLABS_API_KEY` set
in your environment. Optional: `pip install faster-whisper` for measured word timings.

## What is in it

| Part | What it does |
| --- | --- |
| The five rules | `references/five-rules.md`: measured frame by frame from public Shorts of the 3D explainer genre. The camera never stops (longest still 0.37 s), dissolve don't cut (4 to 9 frames, a new angle every 1.5 to 2.8 s), one subject on one strong colour, nothing drawn on top (one caption at 78% height), a fast voice (155 to 190 words a minute) with the payoff first. |
| The script formula | `references/script-formula.md` and `check_script.py`: result first, "Now, this is because", one escalation, one "But", stop. |
| The AI route | `references/ai-route.md` and `ai_plan.py`: the method, the prompt templates for the hero picture, the keyframes and the motion, the cost, and the faults a reviewer found in our first cut (late payoff, slow middle shots, a stray object, the set changing). It writes the shot plan and every prompt from your script and word timings, and checks them: payoff in shot 1, a camera that travels, no shot over 3 s without a warning. `compose.py --shots` cuts your generated shots to the words. |
| The scene template | `blender/scene_template.py`: you change the subject and the devices in `scene.json`, and keep the cameras. Subjects: sphere, capsule, box, cylinder, a cut-open split sphere, or your own GLB. Devices: rings, beads, glow, see-through, atoms, 3D arrow; effects: glowing gas, sparks. Every camera is keyed on every frame. |
| Captions and sound | `compose.py` (ffmpeg): linear dissolves, one white caption of 1 to 5 words at a time with hard swaps. `sound.py`: a whoosh on every angle change, a hit on the crash, a quiet bed, mastered loud. |
| The blind review | `review.py`: contact sheets of the references you supply, a brief per candidate that never says who made what, and a control test: one or more other real Shorts are scored exactly like yours, first, so the result reads "your Short 4, their real Shorts 3 to 5". Fresh Claude reviewers do the judging. Why: `references/blind-review.md`. |
| Worked examples | `scenes/shrimp/`: the pistol shrimp Short made by the AI route: script, word timings, `ai.json`, every hero, keyframe and motion prompt that was run, and the cost per shot. `python scripts/make.py new my-shrimp --from shrimp` then `ai_plan.py` rebuilds its shot plan. `scenes/grape/`: the 64 word grape script, its word timings, its Blender scene and its AI route plan (`ai.json`). `scenes/starter/` is an egg-in-vinegar starting point. |

## What it does not do

- **Neither route is a guaranteed match.** Blind style match was 4 out of 10 for both routes. Render
  quality was 3 for Blender and 6 for the AI route. The control test puts that in context: the same
  review scored two of the reference channel's own real Shorts 5 and 3.
- **The Blender route looks like toys.** Captions, camera moves, colour, pacing and the hook passed every
  review. Materials, light through the subject and realistic models failed every review.
- **The AI route costs credits and can drift.** It only keeps the subject the same if every shot is made
  from one reference picture, and a drifting shot has to be made again. The skill writes the prompts; it
  does not run your image or video model. The shrimp's prompts were written by `ai_plan.py` and run as
  written (`scenes/shrimp/prompts-used.md`); the grape's were earlier drafts of the same templates.
- **The Blender route cannot build people or animals.** The genre usually has one in frame; the template has none.
- **One real model is not a fix by itself.** A realistic model next to simple shapes reads as mixed.
- **The sound is plain.** The effects and bed are made in code; your own will be better.
- **Estimated word timings drift.** Without faster-whisper or ElevenLabs they were off by about a
  quarter second on average in our test.

## One example, start to finish

The selftest, on a Windows 11 PC with Blender 5.2 and a graphics card shared with other jobs:

```
--- 3/6 Blender: build the full scene, render 3 frames at 25% (s1:20,s7:380,s8:460)
  rendered in 26.8 s
  PASS  s1 frame 20: brightness 0.69, contrast 0.21
  PASS  s7 frame 380: brightness 0.76, contrast 0.15
  PASS  s8 frame 460: brightness 0.52, contrast 0.11
--- 4/6 compose a 4 s clip from those frames (dissolves, captions, sound)
  PASS  size 1080x1920
  PASS  audio track
  PASS  length 4.60 s
--- 5/6 AI route: shot plan and prompts, then compose 3 generated test clips
  PASS  7 prompts written (hero, 3 keyframes, 3 motion)
  PASS  AI route size 1080x1920
  PASS  AI route length 7.00 s
```

The grape scene plans to 603 frames (20.1 s), 10 shots, 21 captions. The 3 test frames took 26.8 s
including building the scene on a quiet card (whole selftest 33 s before the AI route step was added).
On a later run, with the graphics card busy with another render, the same 3 frames took 194 s and the
whole selftest 303 s, so expect a few minutes on a busy machine. A full 600 frame render of this
template has not been timed yet; the scene it was built from took about 5 minutes at 720x1280 on the
same PC, split across two Blender processes. The AI route's edit of six real 4 to 5 s shots took 25 s.

## The tools

Plain Python in `scripts/`, each with `--help`: `doctor`, `selftest`, `check_script`, `make`, `voice`,
`plan`, `render`, `ai_plan`, `sound`, `compose`, `review`. The Blender side is one file, `blender/scene_template.py`.
Unit tests: `python -m unittest discover -s tests`.
Saved runs on three new questions (an egg in vinegar, lightning hitting sand, a frozen soda can) are in
`tests/outputs/<slug>/`: the script, the checker's output, `ai.json`, the shot plan `ai_plan.py` wrote and the
facts each script relies on. No voice, render or paid call; word timings were estimated.

## The fine print

- Everything stays on your computer. Jobs live in `./explainer-shorts/`.
- The five rules are numbers measured from public Shorts. No footage, frames, audio, characters or
  scripts from any channel are included, and the skill tells Claude never to put any into a job.
- Reference Shorts for the review are yours to supply and stay on your machine.
- Caption font: Poppins ExtraBold (SIL Open Font License, `fonts/OFL.txt`). Blender and ffmpeg are
  installed separately under their own licences. The microwave in the grape preview is a CC0 model from
  Poly Haven (not included). The shrimp's voice, sound effects and music were made with ElevenLabs.
- Tested on Windows 11 with Blender 5.2: the selftest, test frames of both example scenes, a GLB
  subject with the see-through and arrow devices, the voice step on a recording, sound, compose and the
  review pack. The AI route's edit was run on our six real generated grape shots (20.1 s, 1080x1920,
  25 s to compose) and the control review on stand-in files; the selftest composes three generated test
  clips. The pistol shrimp's shot plan and prompts came from `ai_plan.py`; its final cut used our own
  edit script with the same dissolves and captions, not `compose.py` itself. Not yet run on a Mac. The ElevenLabs path is written but this
  package's copy has not been run against the live API.
- Not affiliated with Anthropic, the Blender Foundation, ElevenLabs, OpenAI, Poly Haven or any video model maker.

Made by Josh Pocock. The step-by-step page: https://strideaiacademy.com/r/explainer-3d
