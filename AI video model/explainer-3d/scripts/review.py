#!/usr/bin/env python3
"""The blind review, with a control test built in: before your Short is scored, the same review scores
one or more REAL Shorts in the look you want, so you know what a good score actually is.

  python scripts/review.py prep explainer-shorts/grape --refs my-refs/ --controls my-controls/
  python scripts/review.py score explainer-shorts/grape explainer-shorts/grape/review/r1

You supply two folders of Shorts (your own saved files; nothing is downloaded):
  --refs      two or three Shorts in the look you want. The reviewer compares against these.
  --controls  one or more OTHER real Shorts from the same channel or look, NOT in --refs. They are
              scored exactly like your Short. A transcript beside a control (same name, .txt) is used as
              its narration; otherwise add --no-narration so no candidate gets one.

prep makes review/rN/ with refs/, one folder per candidate (cand-A/, cand-B/ ...) in a shuffled order,
and one brief per candidate (BRIEF-A.md ...). No brief says which candidate is real. Which letter is
which is kept outside the folder, in review/rN-key.json, and prep prints the order to review in: the
real Shorts first. Give each brief to its own FRESH reviewer, save each answer as answer-A.md ... in the
round folder, then run score. score refuses to report your Short until every control has been scored,
then reports your Short against the real ones ("your Short 4, their real Shorts 3 to 5").
Standard library only; needs ffmpeg.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import string
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, latest_version, load_json, media_duration, run, say, tokens  # noqa: E402

VIDEO = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
AXES = ["STYLE MATCH", "SURVIVES THE FEED", "RENDER QUALITY", "CLARITY"]
KEYS = [a.lower().replace(" ", "_") for a in AXES]

BRIEF = """# Blind review brief, candidate {letter}

You are a harsh, experienced Shorts editor. You are given frames from two things:

- REFERENCE: {nref} real Short(s) in the look to match (`refs/`). Video references come as
  `ref-N-sheet.jpg` (1 frame per second, read left to right, top to bottom) and `ref-N-f0.jpg` (first frame).
  Image references are single frames.
- CANDIDATE {letter}: one Short that claims to be in the same style, on a different topic (`cand-{letter}/sheet-1.jpg`,
  `cand-{letter}/sheet-2.jpg`: 2 frames per second, read left to right, top to bottom; `cand-{letter}/f0.jpg` the
  first frame at full size; `cand-{letter}/big-*.jpg` full-size frames; `cand-{letter}/burst-*.jpg` every frame
  across a change of picture, so you can see whether a change is a cut or a short dissolve).

Look only at `refs/` and `cand-{letter}/`. Ignore any other folder.

{narration}

You do not know who made the candidate or how. Judge only what you see. Do not be kind.

Read every image. Then answer in this exact structure:

1. STYLE MATCH (0 to 10): would a regular viewer of the reference think the candidate is from the same
   channel or the same kind of studio? 10 = indistinguishable in look and grammar, 5 = same idea but clearly
   a cheaper imitation, 2 = different style.
2. SURVIVES THE FEED (0 to 10): shown cold in a Shorts feed, does the first second stop a thumb and does it
   hold to the end?
3. RENDER QUALITY (0 to 10): models, materials, lighting, compared with the reference.
4. CLARITY (0 to 10): with the narration above, does each picture show what the line says? If no narration
   is given, write "CLARITY: not scored".
5. FIRST FRAME: what it shows, and whether it is the strongest possible opening image.
6. THE FIVE WORST PROBLEMS, most damaging first. Name the tile or file for each and say exactly what to change.
7. WHAT ALREADY WORKS (max three points).
8. One sentence: is this good enough to be shown as "a Short in that style", yes or no.
"""


def next_round(folder: Path) -> Path:
    n = 1
    while (folder / f"r{n}").exists():
        n += 1
    return folder / f"r{n}"


def ff(*args):
    run(["ffmpeg", "-v", "error", "-y", *map(str, args)])


def fingerprint(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        h.update(fh.read(4 << 20))
    return f"{p.stat().st_size}:{h.hexdigest()}"


def media_in(folder: Path, kinds: set) -> list:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in kinds) if folder and folder.exists() else []


def overlap(refs: list, controls: list) -> list:
    """Controls that are also in the reference set (same file contents). Those would test nothing."""
    seen = {fingerprint(p) for p in refs}
    return [c for c in controls if fingerprint(c) in seen]


def assign(n_controls: int, rng=None) -> list:
    """Shuffled letters: [(letter, "control" | "yours", index)]. Order of review: controls first."""
    rng = rng or random.SystemRandom()
    items = [("control", i) for i in range(n_controls)] + [("yours", 0)]
    rng.shuffle(items)
    return [(string.ascii_uppercase[k], kind, i) for k, (kind, i) in enumerate(items)]


def scene_changes(video: Path, limit: int = 3) -> list:
    """Times (s) where the picture changes a lot, for the every-frame strips; evenly spaced if none."""
    dur = media_duration(video)
    r = run(["ffmpeg", "-v", "info", "-i", str(video), "-vf", "select='gt(scene,0.25)',showinfo", "-an", "-f", "null", "-"],
            capture=True, check=False)
    ts = [float(t) for t in re.findall(r"pts_time:([\d.]+)", r.stderr or "")]
    ts = [t for t in ts if 1.0 < t < dur - 0.5]
    picks = []
    for t in ts:
        if all(abs(t - p) > 2.0 for p in picks):
            picks.append(t)
        if len(picks) == limit:
            break
    return picks or [dur * f for f in (0.25, 0.5, 0.75)]


def cand_pack(video: Path, out: Path, cut_times: list) -> float:
    out.mkdir(parents=True)
    dur = media_duration(video)
    half = dur / 2
    ff("-i", video, "-t", f"{half:.2f}", "-vf", "fps=2,scale=216:-2,tile=10x2", "-frames:v", 1, out / "sheet-1.jpg")
    ff("-ss", f"{half:.2f}", "-i", video, "-vf", "fps=2,scale=216:-2,tile=10x2", "-frames:v", 1, out / "sheet-2.jpg")
    ff("-i", video, "-frames:v", 1, "-vf", "scale=720:-2", out / "f0.jpg")
    for k in range(6):
        t = dur * (k + 0.5) / 6
        ff("-ss", f"{t:.2f}", "-i", video, "-frames:v", 1, "-vf", "scale=540:-2", out / f"big-{k + 1}.jpg")
    for k, t in enumerate(cut_times[:3], 1):
        ff("-ss", f"{max(0.0, t - 0.2):.3f}", "-i", video, "-vf", "fps=30,scale=160:-2,tile=12x1", "-frames:v", 1,
           out / f"burst-{k}.jpg")
    return dur


def plan_cut_times(job: Path, video: Path) -> list:
    """Your Short's own angle changes from its plan (a scene detector misses dissolves)."""
    p = job / "ai" / "plan.json" if video.name.startswith("ai") else job / "plan.json"
    plan = load_json(p, {})
    fps = plan.get("fps", 30)
    picks = [s["start"] / fps for s in plan.get("shots", [])[1:3]]
    picks += [s["crash_frame"] / fps for s in plan.get("shots", []) if "crash_frame" in s][:1]
    # always three strips, like every other candidate, so the pack shape gives nothing away
    for t in [s["start"] / fps for s in plan.get("shots", [])[3:]] + scene_changes(video):
        if len(picks) >= 3:
            break
        if all(abs(t - p) > 0.5 for p in picks):
            picks.append(t)
    return picks[:3]


def latest_render(job: Path):
    found = [p for p in (latest_version(job / "renders"), latest_version(job / "renders", "ai")) if p]
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def narration_block(text: str, dur: float) -> str:
    if not text:
        return "No narration is given for this candidate."
    wpm = len(tokens(text)) / dur * 60 if dur else 0
    return f"The candidate's narration ({dur:.0f} s, about {wpm:.0f} words a minute):\n\"{text}\""


def prep(job: Path, refs: Path, controls: Path, video: Path | None, no_narration: bool = False) -> Path:
    video = Path(video) if video else latest_render(job)
    if not video or not video.exists():
        die("no render found; run compose first or pass --video")
    rfiles = media_in(refs, VIDEO | IMAGE)
    if not rfiles:
        die(f"no reference videos or images in {refs}. Add two or three Shorts in the look you want "
            "(your own downloads or screenshots); the review needs something real to compare against.")
    cfiles = media_in(controls, VIDEO)
    if not cfiles:
        die(f"no control videos in {controls}. Add one or more OTHER real Shorts in that look, not in {refs}. "
            "Without them a score means nothing: on 2026-11-14 this same review scored a channel's own real "
            "Shorts 5 and 3 out of 10 (references/blind-review.md).")
    dup = overlap(rfiles, cfiles)
    if dup:
        die("these controls are also in the reference set, so they would test nothing: "
            + ", ".join(p.name for p in dup) + ". Use different Shorts.")
    out = next_round(job / "review")
    (out / "refs").mkdir(parents=True)
    for i, p in enumerate(rfiles, 1):
        if p.suffix.lower() in VIDEO:
            ff("-i", p, "-vf", "fps=1,scale=216:-2,tile=10x3", "-frames:v", 1, out / "refs" / f"ref-{i}-sheet.jpg")
            ff("-i", p, "-frames:v", 1, "-vf", "scale=720:-2", out / "refs" / f"ref-{i}-f0.jpg")
        else:
            ff("-i", p, "-vf", "scale='min(720,iw)':-2", out / "refs" / f"ref-{i}.jpg")
    script = job / "script.txt"
    mine = " ".join(script.read_text(encoding="utf-8").split()) if script.exists() and not no_narration else ""
    key = {"round": out.name, "video": str(video.resolve()), "candidates": {}, "order": []}
    letters = assign(len(cfiles))
    for letter, kind, i in letters:
        src = video if kind == "yours" else cfiles[i]
        if kind == "yours":
            text, cuts = mine, plan_cut_times(job, video)
        else:
            tx = src.with_suffix(".txt")
            text = " ".join(tx.read_text(encoding="utf-8").split()) if tx.exists() and not no_narration else ""
            cuts = scene_changes(src)
        dur = cand_pack(src, out / f"cand-{letter}", cuts)
        (out / f"BRIEF-{letter}.md").write_text(BRIEF.format(letter=letter, nref=len(rfiles),
                                                narration=narration_block(text, dur)), encoding="utf-8")
        key["candidates"][letter] = {"kind": kind, "file": src.name}
    key["order"] = [l for l, k, _ in letters if k == "control"] + [l for l, k, _ in letters if k == "yours"]
    (job / "review" / f"{out.name}-key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    if not mine and any(c.with_suffix(".txt").exists() for c in cfiles):
        say("note: your Short has no script.txt, so only the controls get narration")
    say(f"review pack: {out}  ({len(rfiles)} reference(s), {len(cfiles)} control(s), 1 candidate of yours)")
    say("review in this order, each brief by its own FRESH reviewer that has not seen the build:")
    for l in key["order"]:
        say(f"  {out / f'BRIEF-{l}.md'}  ->  save the answer as {out / f'answer-{l}.md'}")
    say(f"then run: review.py score {job} {out}")
    return out


def parse_scores(text: str) -> dict:
    s = {}
    for ax in AXES:
        # skip the "(0 to 10)" scale note, then take the first number after the colon
        m = re.search(re.escape(ax) + r"\s*(?:\([^)]*\))?[\s:*=\-]*(\d+(?:\.\d+)?)", text, re.I)
        if m:
            s[ax.lower().replace(" ", "_")] = float(m.group(1))
    m = re.search(r"\b(yes|no)\b[^\n]*$", text.strip().splitlines()[-1], re.I) if text.strip() else None
    if m:
        s["verdict"] = m.group(1).lower()
    return s


def fmt(x) -> str:
    return "-" if x is None else (f"{x:.0f}" if float(x).is_integer() else f"{x:.1f}")


def baseline(yours: dict, controls: list) -> dict:
    """Per axis: your score against the real Shorts' range. Axes no control scored are left out."""
    out = {}
    for k in KEYS:
        vals = [c[k] for c in controls if k in c]
        if k not in yours or not vals:
            continue
        lo, hi, y = min(vals), max(vals), yours[k]
        where = "below every real Short" if y < lo else "above every real Short" if y > hi else "inside the real range"
        out[k] = {"yours": y, "low": lo, "high": hi, "where": where}
    return out


def headline(b: dict) -> str:
    if "style_match" not in b:
        return "no style match score to compare"
    s = b["style_match"]
    rng = fmt(s["low"]) if s["low"] == s["high"] else f"{fmt(s['low'])} to {fmt(s['high'])}"
    noun = "real Short" if s["low"] == s["high"] else "real Shorts"
    return f"your Short {fmt(s['yours'])}, their {noun} {rng}"


def score(job: Path, rnd: Path) -> dict:
    if rnd.is_file():
        rnd = rnd.parent
    keyf = job / "review" / f"{rnd.name}-key.json"
    if not keyf.exists():
        die(f"no key for {rnd.name} ({keyf}). This round has no control test; run prep with --controls.")
    key = json.loads(keyf.read_text(encoding="utf-8"))
    controls, yours, missing = [], None, []
    for letter in key["order"]:
        f = rnd / f"answer-{letter}.md"
        if not f.exists():
            missing.append(f.name)
            continue
        s = parse_scores(f.read_text(encoding="utf-8"))
        if "style_match" not in s:
            die(f"could not find STYLE MATCH in {f}; the reviewer must answer in the brief's format")
        if key["candidates"][letter]["kind"] == "control":
            controls.append(dict(s, letter=letter, file=key["candidates"][letter]["file"]))
        else:
            yours = dict(s, letter=letter)
    ctrl_missing = [m for m in missing if key["candidates"][m[7:-3]]["kind"] == "control"]
    if ctrl_missing:
        die("score the real Shorts first: missing " + ", ".join(ctrl_missing)
            + ". Without them there is no baseline for your score.")
    if yours is None:
        die("missing the answer for your Short: " + ", ".join(missing))
    b = baseline(yours, controls)
    rec = {"time": time.strftime("%Y-%m-%d %H:%M"), "round": rnd.name, **{k: yours[k] for k in KEYS if k in yours},
           "verdict": yours.get("verdict"), "controls": controls, "baseline": b, "headline": headline(b)}
    log = job / "review" / "scores.jsonl"
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    say("candidate          style  feed  render  clarity")
    for c in controls:
        say(f"real Short {c['letter']}       " + "  ".join(f"{fmt(c.get(k)):>5}" for k in KEYS))
    say(f"your Short {yours['letter']}       " + "  ".join(f"{fmt(yours.get(k)):>5}" for k in KEYS))
    for k, v in b.items():
        say(f"  {k.replace('_', ' ')}: {fmt(v['yours'])}, {v['where']} ({fmt(v['low'])} to {fmt(v['high'])})")
    say("RESULT: " + rec["headline"])
    rows = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(rows) > 1:
        say("rounds so far: " + "; ".join(f"{r.get('round', i + 1)}: {r.get('headline', fmt(r.get('style_match')))}"
                                          for i, r in enumerate(rows)))
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.add_argument("job", type=Path)
    p.add_argument("--refs", type=Path, required=True, help="folder of reference Shorts (videos or frames)")
    p.add_argument("--controls", type=Path, required=True, help="folder of OTHER real Shorts, not in --refs")
    p.add_argument("--video", type=Path, default=None, help="your Short (default: the newest render)")
    p.add_argument("--no-narration", action="store_true", help="give no candidate its narration")
    p = sub.add_parser("score")
    p.add_argument("job", type=Path)
    p.add_argument("round", type=Path, help="the round folder, e.g. review/r1")
    a = ap.parse_args(argv)
    if a.cmd == "prep":
        prep(a.job, a.refs, a.controls, a.video, a.no_narration)
    else:
        score(a.job, a.round)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
