"""Shared helpers for the explainer-3d scripts. Standard library only. Not a command.

SKILL_DIR is the installed skill folder. A job is one Short's folder, usually
./explainer-shorts/<name>/ inside the person's own working folder.
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCENES_DIR = SKILL_DIR / "scenes"
BLENDER_SCRIPT = SKILL_DIR / "blender" / "scene_template.py"
FONT = SKILL_DIR / "fonts" / "Poppins-ExtraBold.ttf"
FPS = 30
WIDTH, HEIGHT = 1080, 1920
PYTHON = sys.executable if os.path.exists(sys.executable) else getattr(sys, "_base_executable", sys.executable)


def say(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str, code: int = 1) -> None:
    print(f"STOP: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(code)


def load_json(path, default=None):
    p = Path(path)
    if not p.exists():
        if default is not None:
            return default
        die(f"missing file: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(path, data) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def run(cmd, cwd=None, capture=False, check=True, env=None, timeout=None):
    """Run a command list. Resolves ffmpeg.exe and friends on Windows through shutil.which."""
    exe = shutil.which(str(cmd[0])) or str(cmd[0])
    full = [exe] + [str(c) for c in cmd[1:]]
    try:
        r = subprocess.run(full, cwd=str(cwd) if cwd else None, env=env, timeout=timeout,
                           capture_output=capture, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        die(f"{cmd[0]} is not installed or not on PATH. Run: python scripts/doctor.py")
    if check and r.returncode != 0:
        tail = ((r.stderr or "") + (r.stdout or "")).strip()[-1500:] if capture else ""
        die(f"command failed ({r.returncode}): {' '.join(str(c) for c in cmd[:6])} ...\n{tail}")
    return r


def find_blender() -> str | None:
    """BLENDER env var first, then PATH, then the usual install folders (newest version first)."""
    env = os.environ.get("BLENDER")
    if env and Path(env).exists():
        return env
    hit = shutil.which("blender")
    if hit:
        return hit
    cands = []
    if platform.system() == "Windows":
        for root in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("LOCALAPPDATA", "")):
            base = Path(root) / "Blender Foundation"
            if base.exists():
                cands += sorted(base.glob("Blender*/blender.exe"), reverse=True)
    elif platform.system() == "Darwin":
        cands = [Path("/Applications/Blender.app/Contents/MacOS/Blender"),
                 Path.home() / "Applications/Blender.app/Contents/MacOS/Blender"]
    else:
        cands = [Path("/usr/bin/blender"), Path("/snap/bin/blender")]
    for c in cands:
        if Path(c).exists():
            return str(c)
    return None


def blender_version(exe: str):
    r = subprocess.run([exe, "-b", "--factory-startup", "--version"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    m = re.search(r"Blender (\d+)\.(\d+)", r.stdout or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


def media_duration(path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture=True)
    try:
        return float((r.stdout or "0").strip().splitlines()[0])
    except (ValueError, IndexError):
        return 0.0


def norm(word: str) -> str:
    """Lowercase letters and digits only: "That's" -> "thats", "half," -> "half"."""
    return re.sub(r"[^a-z0-9]", "", word.lower())


def tokens(text: str) -> list:
    return [w for w in re.split(r"\s+", text.strip()) if w and norm(w)]


def sentences(text: str) -> list:
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p for p in parts if p.strip()]


def next_version(folder: Path, stem: str = "v", ext: str = ".mp4") -> Path:
    """renders/v1.mp4, v2.mp4 ... never overwrites an earlier version."""
    folder.mkdir(parents=True, exist_ok=True)
    n = 1
    for p in folder.glob(f"{stem}*{ext}"):
        m = re.fullmatch(re.escape(stem) + r"(\d+)" + re.escape(ext), p.name)
        if m:
            n = max(n, int(m.group(1)) + 1)
    return folder / f"{stem}{n}{ext}"


def latest_version(folder: Path, stem: str = "v", ext: str = ".mp4"):
    best, best_n = None, 0
    for p in folder.glob(f"{stem}*{ext}") if folder.exists() else []:
        m = re.fullmatch(re.escape(stem) + r"(\d+)" + re.escape(ext), p.name)
        if m and int(m.group(1)) > best_n:
            best, best_n = p, int(m.group(1))
    return best
