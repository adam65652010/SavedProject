#!/usr/bin/env python3
"""Start a Short from an example, then run every step in order.

  python scripts/make.py new microwave-grape --from grape       # copies the worked example to ./explainer-shorts/
  python scripts/make.py new my-short --from starter            # a blank-ish starting point
  python scripts/make.py new my-shrimp --from shrimp            # the AI route example (ai.json, no Blender scene)
  python scripts/make.py all explainer-shorts/my-short --wav my-take.wav
  python scripts/make.py all explainer-shorts/my-short --elevenlabs --voice-id <id>
  python scripts/make.py all explainer-shorts/microwave-grape --no-voice --scale 25 --samples 8   # quick look

"all" runs: script check, voice, plan, render (Blender, headless), sound, compose. It stops on any FAIL.
A 20 s Short is about 600 frames. Our test frames took 2 to 4 s each at --scale 25 --samples 8 on a
shared graphics card, so do a quick look first, then the real render. Renders are versioned, never
overwritten. Standard library only.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import PYTHON, SCENES_DIR, die, load_json, run, save_json, say  # noqa: E402

HERE = Path(__file__).resolve().parent


def new(slug: str, src: str, root: Path) -> Path:
    s = SCENES_DIR / src
    if not ((s / "scene.json").exists() or (s / "ai.json").exists()):
        die(f"no example called {src}; choose one of: {', '.join(p.name for p in SCENES_DIR.iterdir() if p.is_dir())}")
    if not (s / "scene.json").exists():
        say(f"{src} is an AI route example (ai.json, no scene.json): use ai_plan.py on it, not the Blender render")
    job = root / slug
    if job.exists():
        die(f"{job} already exists; pick another name (jobs are never overwritten)")
    (job / "audio").mkdir(parents=True)
    for f in ("scene.json", "script.txt", "ai.json"):
        if (s / f).exists():
            shutil.copy2(s / f, job / f)
    if (s / "words.json").exists():
        shutil.copy2(s / "words.json", job / "audio" / "words.json")
    for extra in s.iterdir():
        if extra.suffix.lower() in (".glb", ".gltf", ".bin", ".png", ".jpg"):
            shutil.copy2(extra, job / extra.name)
    say(f"new job: {job}  (from {src})")
    return job


def step(name, cmd) -> None:
    say(f"--- {name}")
    r = run(cmd, check=False)
    if r.returncode != 0:
        die(f"stopped at: {name}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new")
    p.add_argument("slug")
    p.add_argument("--from", dest="src", default="starter")
    p.add_argument("--root", type=Path, default=Path("explainer-shorts"))
    p = sub.add_parser("all")
    p.add_argument("job", type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--wav", type=Path)
    g.add_argument("--elevenlabs", action="store_true")
    g.add_argument("--no-voice", action="store_true")
    p.add_argument("--voice-id", default=None)
    p.add_argument("--scale", type=int, default=50)
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--skip-render", action="store_true", help="reuse the frames already rendered")
    a = ap.parse_args(argv)
    if a.cmd == "new":
        new(a.slug, a.src, a.root)
        return 0
    job, t0 = a.job, time.time()
    step("1/6 script check", [PYTHON, HERE / "check_script.py", job / "script.txt"])
    vcmd = [PYTHON, HERE / "voice.py", job]
    vcmd += ["--wav", a.wav] if a.wav else (["--elevenlabs", "--voice-id", a.voice_id or ""] if a.elevenlabs else ["--no-voice"])
    step("2/6 voice and word timings", vcmd)
    step("3/6 plan (shots, captions, rule checks)", [PYTHON, HERE / "plan.py", job])
    if not a.skip_render:
        step("4/6 render in Blender", [PYTHON, HERE / "render.py", job, "--scale", a.scale, "--samples", a.samples])
    step("5/6 sound", [PYTHON, HERE / "sound.py", job])
    step("6/6 compose", [PYTHON, HERE / "compose.py", job])
    plan = load_json(job / "plan.json")
    secs = round(time.time() - t0)
    save_json(job / "report.json", {"seconds": secs, "checks": plan["checks"], "frames": plan["frames"]})
    say(f"done in {secs} s. Next: look at the video, then run the blind review (review.py prep).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
