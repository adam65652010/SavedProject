---
name: explainer-3d
description: Make a vertical 3D explainer Short from one "what happens if" question, by one of two routes. The Blender route (free, looks like toys) builds and renders one real Blender scene headless on the person's computer. The AI route (looks real, costs video credits) writes the shot plan and every prompt for one hero picture, one keyframe per line and one moving shot each, for the person to run in their own image and video models, then cuts the shots to the word timings. Both get a 60 to 70 word result-first script, one caption at a time, short dissolves and sound, then a blind review that first scores real Shorts the person supplies as a control. Use when someone types /explainer-3d or says "make a 3D explainer short", "what happens if short", "3D explainer in Blender", "AI video explainer", "write the keyframe prompts", "make the grape short", "make the shrimp short", "blind review my short", "score my short against these", "test the test", "run the explainer-3d selftest".
---

# Explainer 3D

Turns one "what happens if" question into a 20 second vertical 3D explainer, then scores it blind
against real Shorts, after scoring some real ones the same way. It follows five measured rules
(`references/five-rules.md`). Neither route is a guaranteed match for a studio; say so when it matters.
Claude never posts, uploads or spends anything, and never calls an image or video service.

The tools actually run: `scripts/*.py` are standard-library Python that drive Blender (headless,
`blender -b --factory-startup`) and ffmpeg. `S` means this skill's `scripts` folder (usually
`~/.claude/skills/explainer-3d/scripts`). Run them from the person's working folder so jobs land in
`./explainer-shorts/`. If code execution is off (claude.ai), write the script, scene.json or ai.json and
the prompts only, and say the edit needs Claude Code.

## Steps

1. **First run on this computer.** `python S/doctor.py` (add `--fix` to install Blender and ffmpeg)
   until READY, then `python S/selftest.py`. Open `explainer-selftest/contact-sheet.jpg` with the Read
   tool before saying it works. Expect SELFTEST PASSED in about a minute (a few on a busy graphics card).
2. **The question.** One "what happens if" or "how does" question with a real answer. Check it in two
   independent sources and say what is solid. Pick one the big channels in this genre have not made.
   Prefer subjects that are one object, not people or animals.
3. **The script.** Write it with `references/script-formula.md`: the result first, "Now, this is
   because", one escalation, one "But", stop. 60 to 70 words, numbers as words. Save it as the job's
   `script.txt` (step 5 makes the job) and run `python S/check_script.py <job>/script.txt`; fix every
   FAIL. Show the first sentence on its own line, then the script, then ask **"Happy with this first
   sentence?"** Build nothing until the person says yes.
4. **The route.** Ask which: **Blender** (free, runs here, every shot the same, looks like toys) or
   **AI** (looks real, costs video credits in their own image and video tools: about 400 to 500 credits,
   under $20 a Short on a yearly plan and more with credit packs, prices read 2026-11-15; `scenes/shrimp/cost.md` has a real
   per-shot receipt). Never spend credits or run a paid tool for them.
5. **The voice.** `python S/make.py new <slug> --from grape` (or `starter`). Ask which voice: their own
   recording (`voice.py --wav`) or ElevenLabs with their own key (`--elevenlabs --voice-id`). Never spend
   credits without a yes. See `references/voices.md`.
6. **Blender route.** Rewrite `scene.json` with `references/scene-guide.md`: the subject, 3 to 5 devices,
   one shot per 1.5 to 2.8 s with its cue word, a crash on the key word, the payoff in shot 1. Quick look:
   `python S/make.py all <job> --wav take.wav --scale 25 --samples 8`; open frames from five shots, fix,
   then render at `--scale 50 --samples 16`.
7. **AI route.** Follow `references/ai-route.md`. Worked example: `scenes/shrimp/` (`make.py new <slug>
   --from shrimp`), with every prompt that was run in `prompts-used.md`. Fill `ai.json` (subject, set landmarks, look, payoff,
   and per shot the picture, the motion and a travelling camera), run `python S/ai_plan.py <job>` until
   no FAIL, and hand over `ai/SHOTS.md` and `ai/prompts/`. When they bring back `keyframes/` and `shots/`,
   open every keyframe and a frame from every shot: same subject, same set, nothing extra. Then
   `sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav` and `compose.py <job> --shots <job>/ai/shots`.
8. **Blind review with the control test.** Ask for two or three reference Shorts AND one or more other
   real Shorts in that look that are not among the references (`references/blind-review.md`). Run
   `python S/review.py prep <job> --refs <folder> --controls <folder>`. In the printed order (real Shorts
   first), give each `BRIEF-X.md` to its own fresh subagent whose only prompt is to read that brief and
   the images in `refs/` and `cand-X/` and answer as it asks. Save each as `answer-X.md`, run
   `review.py score <job> review/rN`, and report its RESULT line ("your Short 4, their real Shorts 3 to
   5") and your Short's five worst problems word for word. At most three rounds.
9. **Hand over.**

## Hard rules

- Never put any channel's footage, frames, audio, characters, logo or script into a job, a prompt or a
  reference image for a model. References and controls are for the private review only.
- Never claim the Short matches a studio. Quote the scores against the control instead.
- Never write an API key into a file. Keys live in the environment.
- Never overwrite a render or the person's files. Never post, upload, publish or spend.
- A passing check is not a good Short. Never say "looks good" without opening frames.
- Only use 3D models and pictures whose licence allows the person to publish them.

## What to hand back

The video path (or, mid AI route, `ai/SHOTS.md` and the prompts folder with the credit estimate), the
first sentence and full script, the plan checks, the voice used, the review RESULT line with every score
and the reviewer's five worst problems, and a short honest list of what is still weak. End with one
question: **"Want me to fix the top three review notes and make a new version?"**
