#!/usr/bin/env python3
"""The AI route: write the shot plan and every prompt for an image model and an image-to-video model.
It makes no API calls and spends nothing. You paste the prompts into the tools you have (or run your
own), save the results with the names it gives, then compose.py --shots cuts them to the words.

  python scripts/ai_plan.py explainer-shorts/grape              # needs ai.json and audio/words.json
  python scripts/ai_plan.py explainer-shorts/grape --credits-per-shot 64

If the job has no ai.json yet it writes a starter (one shot per sentence) and stops: fill in the
subject, the set, and each shot's picture, motion and camera (references/ai-route.md), then run again.
Writes <job>/ai/: SHOTS.md (the checklist), plan.json (for sound.py and compose.py), prompts/hero.txt,
prompts/k1.txt ... (one keyframe per shot), prompts/m1.txt ... (one motion prompt per shot), and the empty
folders keyframes/ and shots/ for what you generate. Standard library only.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FPS, die, load_json, save_json, say, sentences  # noqa: E402
from plan import chunk_captions, resolve_shots, total_frames  # noqa: E402

DISSOLVE = 4                 # frames; what the AI route used (rule 2: 4 to 9)
CREDITS_PER_SHOT = 64        # what one 4 s, 1080p image-to-video shot cost us (2026-11-14); prices change
STILL_CAMERA = re.compile(r"\b(static|locked[- ]off|still|no camera move|tripod)\b", re.I)
ZOOM_ONLY = re.compile(r"^\s*(a\s+)?(very\s+)?(slow\s+|gentle\s+|subtle\s+)?(zoom|push)(\s*-?\s*(in|out))?\.?\s*$", re.I)

NO_TEXT = "No text, no captions, no labels, no people, no logos, no watermark."

HERO = """Make ONE image, portrait 9:16 (1080x1920, or the nearest tall size your image model offers).

{hero}

The subject: {subject}
The set: {set}
Look: {look}
Exactly one {name}, large and centred. Nothing else in frame except the set. {no_text}
"""

KEYFRAME = """Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot {n} of {total}, for the line: "{line}"
{picture}

Keep it exactly the same {name} as the attached picture: {subject}
Keep exactly the same set as the attached picture: {set}
Exactly one {name}. No extra copies of it and no objects this description does not name.
Look: {look} {no_text}
"""

MOTION = """Image-to-video, 9:16, 1080p, {clip} seconds.
Start frame: keyframes/k{n}.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the {name} the same.)

{motion}
Camera: {camera}.
The {name} and the set stay exactly as in the reference image for the whole clip: {set}
Exactly one {name}; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. {no_text}
"""


def starter(script: str, name: str = "subject") -> dict:
    """One shot per sentence, cue = its first two words. Claude fills in the rest."""
    shots = []
    for s in sentences(script):
        cue = " ".join(re.sub(r"[^\w' ]", "", s).split()[:2])
        shots.append({"cue": cue, "line": s, "picture": "", "motion": "", "camera": ""})
    return {"name": name, "subject": "", "set": "", "look": "", "payoff": "", "hero": "",
            "credits_per_shot": CREDITS_PER_SHOT, "shots": shots}


def line_for(words: list, a: int, b: int) -> str:
    """The words spoken while a shot is on screen (frames a to b)."""
    return " ".join(w["w"] for w in words if a <= round(float(w["s"]) * FPS) + 2 < b) or "(no words)"


def clip_seconds(span_s: float) -> int:
    """Most image-to-video models make 4, 5 or more seconds; ask for the shortest clip that covers the shot."""
    return max(4, min(10, int(math.ceil(span_s - 0.3))))


def checks(ai: dict, shots: list) -> list:
    res = []

    def add(level, name, msg):
        res.append([level, name, msg])
    for k in ("name", "subject", "set", "look"):
        if not str(ai.get(k, "")).strip():
            add("FAIL", "ai.json", f"\"{k}\" is empty; every prompt repeats it so the subject and set stay the same")
    lens = [(s["end"] - s["start"]) / FPS for s in shots]
    slow = [f"{s['name']} {L:.1f}s" for s, L in zip(shots, lens) if L > 3.0]
    add("WARN" if slow else "PASS", "pace",
        f"{len(shots)} shots, longest {max(lens):.1f} s" + (f"; split these into two angles: {', '.join(slow)} "
        "(reviewers marked down a slow middle; the measured style changes angle every 1.5 to 2.8 s)" if slow else ""))
    payoff = str(ai.get("payoff", "")).strip().lower()
    first = (ai["shots"][0].get("picture", "") + " " + ai["shots"][0].get("motion", "")).lower() if ai.get("shots") else ""
    if not payoff:
        add("WARN", "payoff", "no \"payoff\" word in ai.json, so the first shot cannot be checked")
    elif payoff not in first:
        add("WARN", "payoff", f"shot 1 never shows \"{payoff}\". Show the payoff in the first second, not at 4 s "
            "(a reviewer's top note on our first AI cut)")
    else:
        add("PASS", "payoff", f"shot 1 shows \"{payoff}\"")
    for i, sh in enumerate(ai.get("shots", []), 1):
        cam, mot = str(sh.get("camera", "")).strip(), str(sh.get("motion", "")).strip()
        if not str(sh.get("picture", "")).strip():
            add("FAIL", f"shot {i}", "no picture: describe what the keyframe shows")
        if not cam or STILL_CAMERA.search(cam):
            add("FAIL", f"shot {i}", f"camera \"{cam}\": the camera must move (rule 1: never still)")
        elif ZOOM_ONLY.match(cam):
            add("WARN", f"shot {i}", f"camera is only \"{cam}\": a still picture with a slow zoom was marked down. "
                "Travel, orbit, rise or drop, and give the subject its own action")
        if len(mot.split()) < 6:
            add("FAIL", f"shot {i}", "motion is too short: say what physically happens in the shot, start to end")
    return res


def build(ai: dict, words: list, credits_per_shot: float | None = None) -> dict:
    if not ai.get("shots"):
        raise ValueError("ai.json has no shots")
    shots = resolve_shots([{"cue": s["cue"]} for s in ai["shots"]], words)
    n = total_frames(words)
    cps = float(credits_per_shot if credits_per_shot is not None else ai.get("credits_per_shot", CREDITS_PER_SHOT))
    for i, s in enumerate(shots):
        s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else n
        src = ai["shots"][i]
        span = (s["end"] - s["start"]) / FPS
        s["line"] = line_for(words, s["start"], s["end"])
        s["clip"] = int(src.get("clip", clip_seconds(span)))
        s["skip"] = float(src.get("skip", 0.0))
        if src.get("zoom"):
            s["zoom"] = src["zoom"]
        s["credits"] = round(cps * s["clip"] / 4)
    caps = chunk_captions(words)
    return {"fps": FPS, "frames": n, "dissolve": DISSOLVE, "route": "ai", "shots": shots, "captions": caps,
            "credits": sum(s["credits"] for s in shots), "credits_per_shot": cps,
            "checks": checks(ai, shots)}


def prompts(ai: dict, plan: dict) -> dict:
    """{filename: text} for hero.txt, k1.txt..., m1.txt..."""
    base = {"name": ai["name"], "subject": ai["subject"].strip(), "set": ai["set"].strip(),
            "look": ai["look"].strip(), "no_text": NO_TEXT}
    hero = ai.get("hero") or (f"A {ai['name']} on its own in the set, the way the first shot sees it"
                              + (f", with the {ai['payoff']} visible." if ai.get("payoff") else "."))
    out = {"hero.txt": HERO.format(hero=hero.strip(), **base)}
    total = len(plan["shots"])
    for i, (s, src) in enumerate(zip(plan["shots"], ai["shots"]), 1):
        out[f"k{i}.txt"] = KEYFRAME.format(n=i, total=total, line=s["line"], picture=src["picture"].strip(), **base)
        out[f"m{i}.txt"] = MOTION.format(n=i, clip=s["clip"], motion=src["motion"].strip(),
                                         camera=src["camera"].strip().rstrip("."), **base)
    return out


def shots_md(ai: dict, plan: dict) -> str:
    rows = ["| Shot | On the word | Seconds on screen | Clip to make | Line | Keyframe prompt | Motion prompt | Save as |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for i, s in enumerate(plan["shots"], 1):
        rows.append(f"| {i} | {s['cue']} | {(s['end'] - s['start']) / FPS:.1f} | {s['clip']} s | {s['line']} | "
                    f"prompts/k{i}.txt | prompts/m{i}.txt | shots/s{i}.mp4 |")
    checks_ = "\n".join(f"- {c[0]} {c[1]}: {c[2]}" for c in plan["checks"])
    return f"""# AI route shot plan

Short: {plan['frames'] / FPS:.2f} s, {len(plan['shots'])} shots, {DISSOLVE} frame dissolves, {len(plan['captions'])} captions.
Estimated video cost: about {plan['credits']} credits at {plan['credits_per_shot']:.0f} per 4 s shot, plus re-rolls.
Check your own tool's price first; nothing here spends anything.

## Order of work
1. prompts/hero.txt in any image model. Save the one you like as keyframes/hero.png. Every later step uses it.
2. prompts/k1.txt ... k{len(plan['shots'])}.txt in the same image model, with hero.png attached each time.
   Save as keyframes/k1.png ... Check each one: the same {ai['name']}, the same set, nothing extra in frame.
3. prompts/m1.txt ... in an image-to-video model: start frame = the keyframe, reference image = hero.png.
   Save as shots/s1.mp4 ... Watch each: it must move the whole time, and the set must not change.
4. python S/sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav
5. python S/compose.py <job> --shots <job>/ai/shots

{chr(10).join(rows)}

## Checks
{checks_}
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--credits-per-shot", type=float, default=None, help="your model's price for a 4 s shot")
    a = ap.parse_args(argv)
    job = a.job
    words = load_json(job / "audio" / "words.json", [])
    if not words:
        die(f"no word timings at {job / 'audio' / 'words.json'}; run voice.py first")
    if not (job / "ai.json").exists():
        script = (job / "script.txt").read_text(encoding="utf-8") if (job / "script.txt").exists() else ""
        save_json(job / "ai.json", starter(script))
        say(f"wrote a starter {job / 'ai.json'} (one shot per sentence). Fill in name, subject, set, look, payoff and "
            "each shot's picture, motion and camera (references/ai-route.md), then run this again.")
        return 1
    ai = load_json(job / "ai.json")
    try:
        plan = build(ai, words, a.credits_per_shot)
    except ValueError as e:
        die(str(e))
    out = job / "ai"
    for sub in ("prompts", "keyframes", "shots"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    save_json(out / "plan.json", plan)
    fails = [c for c in plan["checks"] if c[0] == "FAIL"]
    if not fails:
        for name, text in prompts(ai, plan).items():
            (out / "prompts" / name).write_text(text, encoding="utf-8")
        (out / "SHOTS.md").write_text(shots_md(ai, plan), encoding="utf-8")
    for lvl, name, msg in plan["checks"]:
        say(f"{lvl:5s} {name:9s} {msg}")
    for s in plan["shots"]:
        say(f"  {s['name']:4s} frames {s['start']:4d}-{s['end']:4d}  clip {s['clip']} s  on \"{s['cue']}\"")
    if fails:
        say("fix the FAIL lines in ai.json; no prompts written")
        return 1
    say(f"about {plan['credits']} credits for {len(plan['shots'])} shots (an estimate; nothing was spent)")
    say(f"shot plan: {out / 'SHOTS.md'}  prompts: {out / 'prompts'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
