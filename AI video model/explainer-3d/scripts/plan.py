#!/usr/bin/env python3
"""Turn the word timings and scene.json into plan.json: where every shot starts, every caption, and
the rule checks. Run it after the voice and before the render.

  python scripts/plan.py explainer-shorts/grape            # writes explainer-shorts/grape/plan.json

Each shot in scene.json names a "cue" (the word it starts on). The angle changes 2 frames before
that word, captions swap hard on phrase boundaries (1 to 5 words), and the Short ends 0.25 s after
the last word. Prints PASS / WARN / FAIL lines against the measured rules
(references/five-rules.md). Standard library only.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FPS, die, load_json, norm, save_json, say  # noqa: E402

LEAD = 2            # the angle change lands this many frames before its word
TAIL = 0.25         # seconds after the last word
EXPLAINERS = {"rings", "beads", "glow", "xray", "atoms", "arrow"}   # the explainer device menu
EFFECTS = {"flame", "arcs"}                                         # what the subject does
DEVICES = EXPLAINERS | EFFECTS
STOPWORDS = {"a", "an", "the", "of", "to", "in", "at", "on", "and", "or", "your", "its", "that", "for", "with"}
MOVES = {"push", "pull", "orbit", "crash", "rise", "whip", "drift"}


def word_frame(w: dict) -> int:
    return int(round(float(w["s"]) * FPS))


def find_phrase(words: list, phrase: str, start: int = 0):
    want = [norm(p) for p in phrase.split() if norm(p)]
    toks = [norm(w["w"]) for w in words]
    for i in range(start, len(toks) - len(want) + 1):
        if toks[i:i + len(want)] == want:
            return i
    return None


def resolve_shots(shots: list, words: list) -> list:
    """Each cue is searched after the previous one, so a repeated word resolves in spoken order."""
    out, pos, missing = [], 0, []
    for i, sh in enumerate(shots):
        cue = sh.get("cue", "")
        hit = find_phrase(words, cue, pos)
        if hit is None:
            missing.append(f"shot {i + 1}: \"{cue}\" (searched after word {pos + 1})")
            continue
        start = 0 if not out else max(out[-1]["start"] + 6, word_frame(words[hit]) - LEAD)
        item = {"name": f"s{len(out) + 1}", "cue": cue, "cue_word": hit, "start": start}
        if sh.get("crash_on"):
            ch = find_phrase(words, sh["crash_on"], hit)
            if ch is None:
                missing.append(f"shot {i + 1} crash_on: \"{sh['crash_on']}\"")
            else:
                item["crash_frame"] = word_frame(words[ch]) - LEAD
        out.append(item)
        pos = hit + 1
    if missing:
        raise ValueError("cue words not found in the narration, in spoken order:\n  " + "\n  ".join(missing))
    return out


def total_frames(words: list) -> int:
    return int(math.ceil((float(words[-1]["e"]) + TAIL) * FPS))


def chunk_captions(words: list, max_words: int = 5) -> list:
    """Phrase captions: break after punctuation, else after 3 words (4 when the 4th short word ends the
    sentence). Never more than max_words. Returns [[start_frame, text], ...]; the first starts at 0."""
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1]["w"] if i + 1 < len(words) else ""
        flush = w["w"][-1] in ",.!?;:" or len(cur) >= max_words
        if not flush and len(cur) >= 3:
            # keep "cut almost in half" together, and never end a caption on "a", "the", "of"...
            hold = (len(cur) < 4 and bool(nxt) and nxt[-1] in ",.!?") or norm(w["w"]) in STOPWORDS
            flush = not hold
        if flush:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    caps = []
    for c in chunks:
        text = " ".join(x["w"] for x in c).strip().rstrip(",.;:")
        caps.append([max(0, word_frame(c[0]) - 1), text])
    if caps:
        caps[0][0] = 0
    return caps


def segments(cuts: list, n: int, dissolve: int) -> list:
    """For the compose step: each shot's frame window including half a dissolve on each side, and the
    xfade offset (in output frames) where it starts blending in. Output length stays n frames."""
    half_a, half_b = dissolve // 2, dissolve - dissolve // 2
    out, cum = [], 0
    for i, c in enumerate(cuts):
        s = c["start"] - (half_a if i > 0 else 0)
        e = c["end"] + (half_b if i < len(cuts) - 1 else 0)
        s, e = max(0, s), min(n, e)
        seg = {"name": c["name"], "from": s, "length": e - s}
        if i == 0:
            cum = seg["length"]
        else:
            seg["offset"] = cum - dissolve
            cum = cum + seg["length"] - dissolve
        out.append(seg)
    return out


def checks(scene: dict, words: list, cuts: list, caps: list, n: int) -> list:
    res = []

    def add(level, name, msg):
        res.append((level, name, msg))
    span = float(words[-1]["e"]) - float(words[0]["s"])
    wpm = len(words) / span * 60 if span > 0 else 0
    add("PASS" if 150 <= wpm <= 200 else "WARN", "pace",
        f"{wpm:.0f} words a minute (measured 155 to 190; 150 to 200 passes)")
    gaps = [float(words[i]["s"]) - float(words[i - 1]["e"]) for i in range(1, len(words))]
    mg = max(gaps) if gaps else 0
    add("PASS" if mg <= 0.56 else "WARN", "pauses", f"longest pause {mg:.2f} s (rule: at most 0.56 s)")
    lens = [(c["end"] - c["start"]) / FPS for c in cuts]
    long_ = [f"{c['name']} {L:.1f}s" for c, L in zip(cuts, lens) if L > 3.0 and not c.get("crash_frame")]
    short = [f"{c['name']} {L:.1f}s" for c, L in zip(cuts, lens) if L < 1.0]
    avg = sum(lens) / len(lens) if lens else 0
    add("PASS" if not long_ and not short else "WARN", "angles",
        f"{len(cuts)} shots, one angle every {avg:.1f} s (rule: 1.5 to 2.8 s)"
        + (f"; long: {', '.join(long_)}" if long_ else "") + (f"; short: {', '.join(short)}" if short else ""))
    wc = max(len(t.split()) for _, t in caps) if caps else 0
    add("PASS" if wc <= 5 else "FAIL", "captions", f"{len(caps)} captions, longest {wc} words (rule: 1 to 5)")
    used = set()
    for sh in scene.get("shots", []):
        used.update(d for d in sh.get("show", []) if d in EXPLAINERS)
    add("PASS" if 3 <= len(used) <= 5 else "WARN", "devices",
        f"{len(used)} explainer devices used: {', '.join(sorted(used)) or 'none'} (3 to 5; effects not counted)")
    bad_moves = [sh.get("move") for sh in scene.get("shots", []) if sh.get("move", "push") not in MOVES]
    add("FAIL" if bad_moves else "PASS", "moves", f"unknown moves: {bad_moves}" if bad_moves else "every shot moves")
    bad_dev = sorted({d for sh in scene.get("shots", []) for d in sh.get("show", []) if d not in DEVICES})
    if bad_dev:
        add("FAIL", "show", f"unknown devices {bad_dev}; the menu is {sorted(DEVICES)}")
    add("PASS", "length", f"{n} frames, {n / FPS:.2f} s")
    return res


def build_plan(scene: dict, words: list, dissolve: int = 5) -> dict:
    if not words:
        raise ValueError("words.json is empty")
    shots = resolve_shots(scene.get("shots", []), words)
    n = total_frames(words)
    for i, s in enumerate(shots):
        s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else n
    caps = chunk_captions(words)
    return {"fps": FPS, "frames": n, "dissolve": dissolve, "shots": shots, "captions": caps,
            "checks": [list(c) for c in checks(scene, words, shots, caps, n)]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path, help="the job folder (has scene.json and audio/words.json)")
    ap.add_argument("--dissolve", type=int, default=5, help="dissolve length in frames (measured: 4 to 9)")
    a = ap.parse_args(argv)
    scene = load_json(a.job / "scene.json")
    words = load_json(a.job / "audio" / "words.json")
    try:
        plan = build_plan(scene, words, a.dissolve)
    except ValueError as e:
        die(str(e))
    save_json(a.job / "plan.json", plan)
    for lvl, name, msg in plan["checks"]:
        say(f"{lvl:5s} {name:9s} {msg}")
    for s in plan["shots"]:
        say(f"  {s['name']:4s} frames {s['start']:4d}-{s['end']:4d}  on \"{s['cue']}\"")
    say(f"plan: {a.job / 'plan.json'}")
    return 1 if any(c[0] == "FAIL" for c in plan["checks"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
