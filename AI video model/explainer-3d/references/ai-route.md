# The AI route

The Blender route is free and keeps every shot the same, but simple shapes look like toys. The AI route
looks real: Claude still writes the rules, the script, the shot plan, every prompt, the timing, the
captions, the edit and the review, and an image model plus an image-to-video model draw the pixels. It
costs video credits, and it only keeps the subject the same if every shot is made from one reference
picture. Neither route is a guaranteed match for a studio.

This skill never calls an image or video service and never spends anything. `ai_plan.py` writes the
prompts; you run them in the tools you already have (or your own scripts), save the results with the
names it gives, and `compose.py --shots` does the edit.

## The method (what worked for our grape Short)

1. **One hero picture.** A short prompt for the subject in its set, made once in any image model.
   Pick the one you like and save it as `ai/keyframes/hero.png`. This picture is the subject from now on.
2. **One keyframe per script line**, each made from the hero picture (attached as the reference image),
   so the subject and the set stay the same. Six keyframes for a 20 second, four sentence script.
3. **Each keyframe becomes a 4 to 5 second shot** in an image-to-video model, with the keyframe as the
   start frame and the hero picture as a separate reference image. We used Seedance 2.5 in its mode that
   takes a start frame plus reference images (called omni reference there), at 1080p.
4. **The edit.** Each shot is cut to its words with 4 frame dissolves, the same one-at-a-time captions
   and the same sound as the Blender route.

## Steps

```
python S/ai_plan.py <job>                  # first run writes a starter ai.json, then fill it in
python S/ai_plan.py <job>                  # writes ai/SHOTS.md, ai/plan.json, ai/prompts/*.txt
  ... make hero.png, k1.png ..., s1.mp4 ... in your own tools, following ai/SHOTS.md ...
python S/sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav
python S/compose.py <job> --shots <job>/ai/shots         # writes renders/aiN.mp4
```

`ai.json` holds what every prompt repeats, plus one entry per shot (`scenes/grape/ai.json` is the worked
example):

| Field | What to write |
| --- | --- |
| `name` | the subject in one word ("grape"). Every prompt says "exactly one grape". |
| `subject` | what it looks like, precisely enough to redraw: colour, skin, inside, size, what is cut or open. |
| `set` | where it sits, with three or four landmarks that must appear in every shot (the lamp, the back wall, the plate). |
| `look` | one line of style: light, colour, finish. |
| `payoff` | the word for the strange result ("plasma"). Shot 1 is checked for it. |
| `hero` | the hero picture in one or two sentences, payoff visible. |
| `shots[].cue` | the word the shot starts on (in spoken order, like `scene.json`). |
| `shots[].picture` | the keyframe: framing and what is in it. |
| `shots[].motion` | what physically happens from the first frame to the last. |
| `shots[].camera` | how the camera travels: rise, drop, orbit, fly through, push from far to close. |
| `shots[].skip`, `zoom` | optional, for the edit: start later in the clip; `[start, end, x, y]` crops in (to lose a stray object, or add a push). |

## Prompt templates

`ai_plan.py` fills these from `ai.json`. Shown here so you can use them by hand.

**Hero picture**
```
Make ONE image, portrait 9:16. <hero>. The subject: <subject>. The set: <set>. Look: <look>.
Exactly one <name>, large and centred. No text, no captions, no labels, no people, no logos, no watermark.
```

**Keyframe** (attach the hero picture)
```
Shot <n> of <total>, for the line: "<words spoken in this shot>". <picture>
Keep it exactly the same <name> as the attached picture: <subject>.
Keep exactly the same set as the attached picture: <set>.
Exactly one <name>. No extra copies of it and no objects this description does not name. Look: <look>.
```

**Motion** (start frame = the keyframe, reference image = the hero picture)
```
Image-to-video, 9:16, 1080p, <4 or 5> seconds. <motion>. Camera: <camera>.
The <name> and the set stay exactly as in the reference image for the whole clip: <set>.
Exactly one <name>; no new objects appear and the set never changes. Something visibly moves in every
frame, the camera keeps travelling to the last frame, no still or frozen moments.
```

## What it costs

Our pistol shrimp Short: seven shots at 1080p (six of 4 s, one of 5 s), about 464 credits: about $10 to
$20 on a yearly plan depending on the sale, more like $25 to $40 with credit packs. The per-shot receipt is
`scenes/shrimp/cost.md`. Our grape Short: six shots at 1080p, about 64 credits per 4 second shot, about 400
credits for 20 seconds: $9 to $17 on a yearly plan, $21 to $34 with packs. In short: under $20 a Short on a
yearly plan, more with credit packs. Prices read 2026-11-15; they change. The pictures cost nothing extra (we
made those with OpenAI's image model on a plan we already paid for). An
earlier attempt without one reference picture for every shot cost about 800 credits for 14 seconds and
the grape changed between shots. Prices differ between tools and change often; set yours with
`--credits-per-shot`. Budget for re-rolls: a shot that drifts has to be made again.

## Pitfalls a blind reviewer found in our first cut

| Fault | What happened | What the plan does about it |
| --- | --- | --- |
| Late payoff | The plasma only appeared at about 4 s; frame 1 was a calm grape. | `payoff` must appear in shot 1 (WARN if not). Open on the result already happening. |
| Slow middle shots | Two shots of 4 and 5 s barely moved; "a still picture with a slow zoom". | Every shot needs real motion and a travelling camera: a still camera FAILS, a slow zoom alone WARNS, shots over 3 s WARN (split them into two angles). |
| Stray object | A second grape floated in a corner of two shots. | Every prompt says "exactly one", and lists what may be in frame. Check each keyframe before animating it; a `zoom` in the edit can crop one out. |
| The set changed | The last shot had a different oven: new ceiling, no lamp. | The set's landmarks are repeated in every keyframe and motion prompt, and the hero picture is the reference for every shot. Compare each keyframe with the hero before you spend video credits. |
| Photoreal macro look | Shallow focus and bloom read as "generated photo", not clean 3D. | Say the look you want in `look`, and keep it the same in every prompt. |

The same reviewer gave this Short style match 4, survives the feed 5, render quality 6 and clarity 6:
the best render and clarity of anything we made. Then it gave one of the channel's own real Shorts 3
for style match. Read every score against the control test (`blind-review.md`).
