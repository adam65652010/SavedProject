#!/usr/bin/env python3
"""Prove the install works without a long render (about a minute).

  python scripts/selftest.py                 # writes ./explainer-selftest/ and prints SELFTEST PASSED
  python scripts/selftest.py --out somewhere

Steps: the script check and the plan on the grape example; Blender builds the whole scene headless and
renders 3 frames at 25% scale (270x480); each frame is checked for being blank or burnt out; then a
4 second clip is composed from those 3 frames with dissolves, captions and the code-made sound, and
checked for size, length and audio; the AI route's shot plan and compose step run on three generated test
clips (no image or video model is called). Writes contact-sheet.jpg: open it and look before trusting this.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FPS, SCENES_DIR, find_blender, load_json, run, save_json, say  # noqa: E402
import ai_plan  # noqa: E402
import check_script  # noqa: E402
import plan as planmod  # noqa: E402
from compose import compose, compose_shots  # noqa: E402
from render import render  # noqa: E402

TEST_FRAMES = "s1:20,s7:380,s8:460"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("explainer-selftest"))
    a = ap.parse_args(argv)
    t0 = time.time()
    out = a.out.resolve()
    job = out / f"job-{time.strftime('%Y%m%d-%H%M%S')}"
    (job / "audio").mkdir(parents=True)
    ex = SCENES_DIR / "grape"
    for f in ("scene.json", "script.txt"):
        shutil.copy2(ex / f, job / f)
    shutil.copy2(ex / "words.json", job / "audio" / "words.json")
    fails = []

    say("--- 1/6 tools")
    exe = find_blender()
    if not exe or not shutil.which("ffmpeg"):
        say("SELFTEST FAILED: Blender or ffmpeg missing. Run: python scripts/doctor.py --fix")
        return 1
    say(f"  blender: {exe}")

    say("--- 2/6 script check and plan (grape example)")
    res = check_script.check((job / "script.txt").read_text(encoding="utf-8"))
    say(f"  script: {sum(r[0] == 'PASS' for r in res)} of {len(res)} checks pass")
    scene = load_json(job / "scene.json")
    words = load_json(job / "audio" / "words.json")
    plan = planmod.build_plan(scene, words)
    save_json(job / "plan.json", plan)
    say(f"  plan: {len(plan['shots'])} shots, {len(plan['captions'])} captions, {plan['frames']} frames")

    say(f"--- 3/6 Blender: build the full scene, render 3 frames at 25% ({TEST_FRAMES})")
    r = render(job, scale=25, frames=TEST_FRAMES, samples=8, stats=True, quiet=True)
    say(f"  rendered in {r['seconds']} s")
    for st in r["stats"]:
        ok = 0.04 < st["mean"] < 0.97 and st["sd"] > 0.03
        say(f"  {'PASS' if ok else 'FAIL'}  {st['shot']} frame {st['frame']}: brightness {st['mean']:.2f}, contrast {st['sd']:.2f}")
        if not ok:
            fails.append(f"{st['shot']} frame {st['frame']} looks blank or burnt out")
    if len(r["stats"]) != 3:
        fails.append(f"expected 3 frames, got {len(r['stats'])}")

    say("--- 4/6 compose a 4 s clip from those frames (dissolves, captions, sound)")
    mini_words = [w for w in words if w["e"] < 4.4]
    mini = planmod.build_plan({"shots": scene["shots"][:3]}, mini_words)
    stills = [job / "frames" / n / f"f{int(f):04d}.jpg" for n, f in (x.split(":") for x in TEST_FRAMES.split(","))]
    cj = job / "clip"
    (cj / "audio").mkdir(parents=True)
    save_json(cj / "plan.json", mini)
    save_json(cj / "scene.json", {"shots": scene["shots"][:3]})
    save_json(cj / "audio" / "words.json", mini_words)
    shutil.copy2(job / "script.txt", cj / "script.txt")
    hd = mini["dissolve"] // 2 + 2
    for i, s in enumerate(mini["shots"]):
        d = cj / "frames" / s["name"]
        d.mkdir(parents=True)
        for f in range(max(0, s["start"] - hd), min(mini["frames"], s["end"] + hd)):
            shutil.copyfile(stills[i % len(stills)], d / f"f{f:04d}.jpg")
    run([sys.executable, Path(__file__).resolve().parent / "sound.py", cj], capture=True)
    clip = compose(cj, out / "selftest.mp4")
    pr = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-show_entries",
              "format=duration", "-of", "default=nw=1", str(clip)], capture=True).stdout
    size_ok = "width=1080" in pr and "height=1920" in pr
    audio_ok = "codec_type=audio" in pr
    dur = float([l for l in pr.splitlines() if l.startswith("duration=")][0].split("=")[1])
    dur_ok = abs(dur - mini["frames"] / FPS) < 0.1
    for ok, name in ((size_ok, "size 1080x1920"), (audio_ok, "audio track"), (dur_ok, f"length {dur:.2f} s")):
        say(f"  {'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            fails.append(name)

    say("--- 5/6 AI route: shot plan and prompts, then compose 3 generated test clips")
    aj = job / "ai-route"
    (aj / "audio").mkdir(parents=True)
    ai = load_json(ex / "ai.json")
    ai["shots"] = ai["shots"][:3]
    ai_words = [w for w in words if w["e"] < 6.7]
    save_json(aj / "audio" / "words.json", ai_words)
    ap = ai_plan.build(ai, ai_words)
    save_json(aj / "ai" / "plan.json", ap)
    n_prompts = len(ai_plan.prompts(ai, ap))
    clips = []
    for i, col in enumerate(("teal", "orange", "purple"), 1):
        c = aj / "shots" / f"s{i}.mp4"
        c.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=270x480:r=30:d=4,hue=s=0.6,"
             f"drawbox=t=fill:c={col}@0.35", "-pix_fmt", "yuv420p", c])
        clips.append(c)
    ai_clip = compose_shots(aj, [aj / "shots"], out=out / "selftest-ai.mp4")
    pr = run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-show_entries", "format=duration",
              "-of", "default=nw=1", str(ai_clip)], capture=True).stdout
    adur = float([l for l in pr.splitlines() if l.startswith("duration=")][0].split("=")[1])
    for ok, name in ((n_prompts == 7, f"{n_prompts} prompts written (hero, 3 keyframes, 3 motion)"),
                     ("width=1080" in pr and "height=1920" in pr, "AI route size 1080x1920"),
                     (abs(adur - ap["frames"] / FPS) < 0.1, f"AI route length {adur:.2f} s")):
        say(f"  {'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            fails.append(name)

    say("--- 6/6 contact sheet")
    sheet = out / "contact-sheet.jpg"
    run(["ffmpeg", "-v", "error", "-y", "-i", stills[0], "-i", stills[1], "-i", stills[2], "-ss", "1.0", "-i", clip,
         "-filter_complex", "[3:v]scale=270:480[c];[0:v][1:v][2:v][c]hstack=4", "-frames:v", "1", sheet])
    secs = time.time() - t0
    save_json(out / "selftest.json", {"passed": not fails, "seconds": round(secs, 1), "fails": fails,
                                      "render_seconds": r["seconds"], "frame_stats": r["stats"], "job": str(job)})
    say(f"  video:         {clip}")
    say(f"  contact sheet: {sheet}  (open it and look before trusting this)")
    if fails:
        say("SELFTEST FAILED: " + "; ".join(fails))
        return 1
    say(f"SELFTEST PASSED in {secs:.0f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
