# The blind review, with the control test

The part worth keeping even if you never touch 3D: put your Short next to the real thing and get a
harsh score before you post. And test the test first.

## Why blind

When the reviewer knows you made it, or knows how, it grades effort. When it only sees frames and one
question ("same studio?"), it grades what a viewer sees. Every version of our grape Short felt good to
us; the blind reviewers scored them 4, 4, 3 and 4 out of 10 for style match.

## Why the control test

On 2026-11-14 we gave the same review, with the same reference Shorts, two more of that channel's own
real Shorts, labelled only as "a candidate". It scored them 5 and 3 out of 10 for style match, and
called one of them a different, darker AI-generated account. Our AI-route grape Short scored 4.

So the review does not ask "is this good". It asks "does this look like the two or three Shorts I was
shown", and a channel's own Shorts vary more than that question allows. A 4 can be as good as the real
thing; a bar of 8 may be out of reach even for the channel itself. Without a control you cannot tell
which, and the score would have told us to quit.

The fix: the review scores one or more real Shorts first, in exactly the same way, and your score is
reported against theirs: "your Short 4, their real Shorts 3 to 5".

## You supply two folders

- **References** (`--refs`): two or three Shorts in the look you want (videos you saved, or
  screenshots). The reviewer compares every candidate against these.
- **Controls** (`--controls`): one or more OTHER real Shorts from the same channel or look, NOT in the
  references. `prep` refuses a control whose file is also in the references. Two controls give a range.
  A transcript next to a control (same name, `.txt`) is given to its reviewer as narration; if you have
  none, add `--no-narration` so no candidate gets one and clarity is not scored for anyone.

They stay on your computer and are used only to make contact sheets. Nothing is downloaded, and nothing
of theirs ends up in your video.

## Steps

1. `python S/review.py prep <job> --refs <folder> --controls <folder>` builds `review/rN/`:
   - `refs/`: a 1 frame a second sheet and the first frame of each reference;
   - `cand-A/`, `cand-B/` ...: one folder per candidate (the controls and your Short, shuffled), each with
     two 2 frames a second sheets, the first frame, six full-size frames and three every-frame strips
     across picture changes (so a dissolve is not mistaken for a cut);
   - `BRIEF-A.md`, `BRIEF-B.md` ...: the same question and answer format for each. No brief says which
     candidate is real. The key is kept outside the folder, in `review/rN-key.json`.
   It prints the order to review in: the real Shorts first, then yours.
2. Give each brief to its own FRESH reviewer that has not seen the build. In Claude Code: one subagent per
   brief, whose whole prompt is "Read <round>/BRIEF-B.md and every image in <round>/refs and
   <round>/cand-B, then answer exactly as the brief asks." On claude.ai: a new chat per brief.
3. Save each answer as `review/rN/answer-B.md` (the brief's letter), then
   `python S/review.py score <job> review/rN`. It refuses to report your Short until every control is
   scored, then prints each axis against the real range and one line: "your Short 4, their real Shorts
   3 to 5". Every round is kept in `review/scores.jsonl`.
4. Report that line, the four scores and your Short's five worst problems as written. Fix the top three
   that you can fix, make a new version, and review again with new reviewers. Stop after three rounds,
   or when your Short is inside the real range on style match and render quality.

## Scores

| Axis | Means |
| --- | --- |
| Style match | Would a regular viewer think it came from the same studio? 10 indistinguishable, 5 a cheaper imitation. |
| Survives the feed | Does frame 1 stop a thumb, and does it hold to the end? |
| Render quality | Models, materials, light. |
| Clarity | Does each picture show what its line says? Needs the narration. |

What we measured with this review (style, feed, render, clarity):

| Candidate | Scores |
| --- | --- |
| A real Short from the reference channel (a story) | 5, 5, 6, not scored |
| A real explainer from the same channel | 3, 4, 3, not scored |
| Our grape Short, AI route | 4, 5, 6, 6 |
| Our grape Short, Blender route (best of four rounds) | 4, 5, 3, 5 |

Reviewers also asked for hard cuts; the measured style uses short dissolves, so treat that note with care.
