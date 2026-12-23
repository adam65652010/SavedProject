#!/usr/bin/env python3
"""Build the Blender scene from scene.json + plan.json and render the shot frames, headless.

  python scripts/render.py explainer-shorts/grape                    # every shot at 50% (540x960)
  python scripts/render.py explainer-shorts/grape --scale 100        # full 1080x1920
  python scripts/render.py explainer-shorts/grape --shots s1,s7      # only these shots
  python scripts/render.py explainer-shorts/grape --frames s1:12,s7:370 --scale 25   # a few test frames
  python scripts/render.py explainer-shorts/grape --save-blend scene.blend --frames s1:0   # also save the .blend

Runs one Blender process: blender -b --factory-startup -P blender/scene_template.py. Blender is found
through the BLENDER environment variable, then PATH, then the usual install folders. Frames go to
<job>/frames/<shot>/f0000.jpg with handle frames either side for the dissolves. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import BLENDER_SCRIPT, die, find_blender, say  # noqa: E402


def render(job: Path, scale=50, shots="all", frames=None, samples=16, out=None, stats=False, save_blend=None,
           quiet=False, _retry=True) -> dict:
    exe = find_blender()
    if not exe:
        die("Blender not found. Install it (free, blender.org) or set BLENDER to blender.exe. Run doctor.py.")
    if not (job / "plan.json").exists():
        die(f"no plan.json in {job}. Run: python scripts/plan.py {job}")
    cmd = [exe, "-b", "--factory-startup", "-noaudio", "-P", str(BLENDER_SCRIPT), "--",
           "--job", str(job.resolve()), "--scale", str(scale), "--shots", shots, "--samples", str(samples)]
    if frames:
        cmd += ["--frames", frames]
    if out:
        cmd += ["--out", str(Path(out).resolve())]
    if stats:
        cmd.append("--stats")
    if save_blend:
        cmd += ["--save-blend", str(Path(save_blend).resolve())]
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                         errors="replace")
    log, st = [], []
    for line in p.stdout:
        log.append(line.rstrip())
        if line.startswith(("DONE", "ALL DONE", "STATS", "SAVED", "NOTE", "Error", "Traceback")) or "Error:" in line:
            if not quiet or line.startswith(("STATS", "Error", "Traceback")):
                say("  " + line.rstrip())
        m = re.match(r"STATS (\S+) f(\d+) mean=([\d.]+) sd=([\d.]+)", line)
        if m:
            st.append({"shot": m.group(1), "frame": int(m.group(2)), "mean": float(m.group(3)), "sd": float(m.group(4))})
    p.wait()
    secs = time.time() - t0
    (job / "render.log").write_text("\n".join(log) + "\n", encoding="utf-8")
    ok = p.returncode == 0 and any(l.startswith("ALL DONE") for l in log)
    if not ok and _retry and any("EXCEPTION_ACCESS_VIOLATION" in l or "Segmentation fault" in l for l in log):
        # a busy or sleeping graphics driver can crash Blender once; one retry, then a real error
        say("  Blender crashed in the graphics driver; trying once more")
        return render(job, scale, shots, frames, samples, out, stats, save_blend, quiet, _retry=False)
    if not ok:
        tail = "\n".join(log[-25:])
        die(f"Blender failed (exit {p.returncode}). Last lines:\n{tail}\nFull log: {job / 'render.log'}")
    return {"seconds": round(secs, 1), "stats": st, "blender": exe}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--scale", type=int, default=50, help="percent of 1080x1920 (default 50)")
    ap.add_argument("--shots", default="all")
    ap.add_argument("--frames", default=None, help="only these frames, e.g. s1:12,s4:170")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--out", default=None)
    ap.add_argument("--stats", action="store_true", help="print brightness stats per frame (blank check)")
    ap.add_argument("--save-blend", default=None)
    a = ap.parse_args(argv)
    r = render(a.job, a.scale, a.shots, a.frames, a.samples, a.out, a.stats, a.save_blend)
    say(f"render: {a.job / 'frames'}  ({r['seconds']} s, {r['blender']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
