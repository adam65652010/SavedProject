#!/usr/bin/env python3
"""Check (and with --fix, install) what the skill needs. Run it until it prints READY.

  python scripts/doctor.py          # check only, changes nothing
  python scripts/doctor.py --fix    # install Blender and ffmpeg the official way for your system

Needs: Python 3.8+, Blender 4.2 or newer (free, blender.org; tested on 5.2), ffmpeg and ffprobe with
the drawtext and xfade filters, and about 2 GB free disk. Optional: ELEVENLABS_API_KEY for a generated
voice, faster-whisper (pip) for measured word timings on your own recording.
--fix uses winget on Windows and Homebrew on macOS, and prints anything that needs your password
instead of running it. Standard library only.
"""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FONT, blender_version, find_blender  # noqa: E402

OS = platform.system()
RESULTS = []


def line(state, name, detail=""):
    RESULTS.append(state)
    print(f"  {state:5s} {name:16s} {detail}", flush=True)


def sh(cmd, timeout=1800):
    exe = shutil.which(cmd[0]) or cmd[0]
    try:
        r = subprocess.run([exe] + cmd[1:], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)


INSTALL = {
    "blender": {"Windows": ["winget", "install", "-e", "--id", "BlenderFoundation.Blender",
                            "--accept-package-agreements", "--accept-source-agreements"],
                "Darwin": ["brew", "install", "--cask", "blender"]},
    "ffmpeg": {"Windows": ["winget", "install", "-e", "--id", "Gyan.FFmpeg",
                           "--accept-package-agreements", "--accept-source-agreements"],
               "Darwin": ["brew", "install", "ffmpeg"]},
}


def install(what: str, fix: bool) -> None:
    cmd = INSTALL[what].get(OS)
    if not cmd:
        print(f"        install {what} with your package manager (for example: sudo apt install {what})")
        return
    if not fix:
        print(f"        to install: {' '.join(cmd)}   (or run doctor.py --fix)")
        return
    if not shutil.which(cmd[0]):
        print(f"        {cmd[0]} is not available; install {what} by hand from its website")
        return
    print(f"        installing {what}: {' '.join(cmd)}", flush=True)
    code, out = sh(cmd)
    print("        " + ("done; open a new terminal so PATH updates" if code == 0 else f"failed ({code}): {out[-300:]}"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args(argv)
    print(f"explainer-3d doctor on {OS} {platform.release()}")
    v = sys.version_info
    line("OK" if v >= (3, 8) else "NEED", "python", f"{v.major}.{v.minor}.{v.micro}")
    exe = find_blender()
    if exe:
        bv = blender_version(exe)
        if bv and bv >= (4, 2):
            line("OK", "blender", f"{bv[0]}.{bv[1]} at {exe}")
        else:
            line("NEED", "blender", f"found {bv} at {exe}; need 4.2 or newer")
            install("blender", a.fix)
    else:
        line("NEED", "blender", "not found (set BLENDER to blender.exe if it is installed somewhere unusual)")
        install("blender", a.fix)
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        code, out = sh(["ffmpeg", "-hide_banner", "-filters"], timeout=60)
        missing = [f for f in ("drawtext", "xfade", "loudnorm") if f" {f} " not in out]
        line("OK" if not missing else "NEED", "ffmpeg", "drawtext, xfade, loudnorm present" if not missing
             else f"missing filters: {missing} (install a full build)")
        if missing:
            install("ffmpeg", a.fix)
    else:
        line("NEED", "ffmpeg", "ffmpeg and ffprobe not on PATH")
        install("ffmpeg", a.fix)
    line("OK" if FONT.exists() else "NEED", "caption font", str(FONT.name))
    free = shutil.disk_usage(Path.cwd()).free / 1e9
    line("OK" if free > 2 else "WARN", "disk", f"{free:.1f} GB free here")
    line("OK" if os.environ.get("ELEVENLABS_API_KEY") else "INFO", "elevenlabs",
         "key set in the environment" if os.environ.get("ELEVENLABS_API_KEY")
         else "no key: use your own recording (--wav), or set ELEVENLABS_API_KEY")
    try:
        import faster_whisper  # noqa: F401
        line("OK", "word timings", "faster-whisper installed (measured timings)")
    except ImportError:
        line("INFO", "word timings", "estimated from pauses; pip install faster-whisper for measured ones")
    ready = "NEED" not in RESULTS
    print("READY" if ready else "NOT READY: fix the NEED lines (doctor.py --fix), then run doctor.py again")
    return 0 if ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
