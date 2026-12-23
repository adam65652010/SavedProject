#!/usr/bin/env python3
"""Join the rendered shots into the finished Short with ffmpeg: short linear dissolves between angles,
one white caption at a time at 78% height (hard swaps, no animation), and the sound.

  python scripts/compose.py explainer-shorts/grape                 # writes renders/vN.mp4 (never overwrites)
  python scripts/compose.py explainer-shorts/grape --no-audio      # picture only
  python scripts/compose.py explainer-shorts/grape --out test.mp4
  python scripts/compose.py explainer-shorts/grape --shots explainer-shorts/grape/ai/shots    # the AI route
  python scripts/compose.py explainer-shorts/grape --shots s1.mp4 s2.mp4 s3.mp4 --words audio/words.json

The AI route (--shots): a folder of s1.mp4, s2.mp4 ... or a list of shot files in order, plus the word
timings (default audio/words.json) and the shot plan from ai_plan.py (default ai/plan.json). Each shot is
cut to its words, stretched evenly if the clip is shorter than its span, cropped to fill 9:16, optionally
zoomed (a "zoom" of [start, end, x, y] in ai.json crops out a stray object or adds a push), and joined
with 4 frame dissolves, the same captions and audio/mix-ai.wav (else voice.wav). Writes renders/aiN.mp4.

Blender route: reads plan.json (shots, captions, dissolve length), frames/<shot>/f0000.jpg and audio/mix.wav (or
audio/voice.wav, or silence). Output: 1080x1920, 30 fps, H.264, AAC. The caption font is Poppins
ExtraBold (OFL, in fonts/). Standard library only; needs ffmpeg with drawtext (most builds have it).
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FONT, FPS, HEIGHT, WIDTH, die, load_json, media_duration, next_version, run, say  # noqa: E402
from plan import chunk_captions, segments, total_frames  # noqa: E402

CAPTION_Y = 0.78
FONT_SIZE = 74


def caption_windows(captions: list, n: int) -> list:
    """[[start, text], ...] -> [(start, end_exclusive, text), ...] covering 0..n with hard swaps."""
    out = []
    for i, (s, t) in enumerate(captions):
        e = captions[i + 1][0] if i + 1 < len(captions) else n
        if e > s:
            out.append((s, min(e, n), t))
    return out


def shot_head(i: int, sg: dict, clip_s: float, skip: float = 0.0, zoom=None, w=WIDTH, h=HEIGHT) -> str:
    """Filter for one AI shot: start `skip` s into the clip, stretch evenly if it is shorter than the shot
    needs, fill 9:16, optional zoom [start, end, anchor x, anchor y], trim to the segment length."""
    need = sg["length"] / FPS
    avail = max(0.05, clip_s - skip)
    k = max(1.0, need / avail)
    z = ""
    if zoom:
        z0, z1, ax, ay = (list(zoom) + [0.5, 0.5])[:4]
        z = (f",zoompan=z='{z0}+({z1}-{z0})*on/{max(1, sg['length'] - 1)}':x='(iw-iw/zoom)*{ax}'"
             f":y='(ih-ih/zoom)*{ay}':d=1:s={w}x{h}:fps={FPS}")
    return (f"[{i}:v]trim=start={skip:.3f},setpts={k:.4f}*(PTS-STARTPTS),fps={FPS},"
            f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}{z},"
            f"trim=start_frame=0:end_frame={sg['length']},setpts=PTS-STARTPTS,format=yuv420p,settb=AVTB[v{i}]")


def build_filter(segs: list, caps: list, dissolve: int, font_rel: str, cap_dir_rel: str, w=WIDTH, h=HEIGHT,
                 heads: list | None = None) -> str:
    parts = []
    for i, sg in enumerate(segs):
        if heads:
            parts.append(heads[i])
            continue
        parts.append(f"[{i}:v]trim=start_frame=0:end_frame={sg['length']},setpts=PTS-STARTPTS,"
                     f"scale={w}:{h}:flags=lanczos,fps={FPS},format=yuv420p,settb=AVTB[v{i}]")
    last = "v0"
    for i in range(1, len(segs)):
        off = segs[i]["offset"] / FPS
        parts.append(f"[{last}][v{i}]xfade=transition=fade:duration={dissolve / FPS:.4f}:offset={off:.4f}[x{i}]")
        last = f"x{i}"
    fs = round(FONT_SIZE * w / 1080)
    draws = []
    for k, (s, e, _t) in enumerate(caps):
        draws.append(f"drawtext=fontfile={font_rel}:textfile={cap_dir_rel}/c{k:03d}.txt:fontsize={fs}:fontcolor=white"
                     f":borderw={max(2, round(5 * w / 1080))}:bordercolor=0x111111"
                     f":shadowx=0:shadowy={max(1, round(6 * w / 1080))}:shadowcolor=black@0.45"
                     f":x=(w-text_w)/2:y=h*{CAPTION_Y}-{round(fs * 0.62)}:enable='between(n\\,{s}\\,{e - 1})'")
    chain = ",".join(draws) if draws else "null"
    parts.append(f"[{last}]{chain}[vout]")
    return ";\n".join(parts)


def write_captions(job: Path, caps: list) -> None:
    cap_dir = job / "captions"
    if cap_dir.exists():
        shutil.rmtree(cap_dir)
    cap_dir.mkdir(parents=True)
    for k, (_s, _e, t) in enumerate(caps):
        (cap_dir / f"c{k:03d}.txt").write_text(t, encoding="utf-8")
    shutil.copy2(FONT, job / "_caption_font.ttf")


def encode(job: Path, inputs: list, graph: str, n: int, out: Path, sound: Path | None) -> None:
    (job / "compose-filter.txt").write_text(graph, encoding="utf-8")
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs]
    if sound:
        cmd += ["-i", str(sound.resolve())]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    nin = sum(1 for x in inputs if x == "-i")
    cmd += ["-filter_complex", graph, "-map", "[vout]", "-map", f"{nin}:a",
            "-af", "apad", "-t", f"{n / FPS:.4f}", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    r = run(cmd, cwd=job, capture=True, check=False)
    if r.returncode != 0:
        die(f"ffmpeg failed:\n{(r.stderr or '')[-1500:]}")


def find_sound(job: Path, audio: bool, names=("mix.wav", "voice.wav")):
    if audio:
        for name in names:
            if (job / "audio" / name).exists():
                return job / "audio" / name
    return None


def resolve_out(job: Path, out: Path | None, stem: str) -> Path:
    out = out or next_version(job / "renders", stem)
    out = out if out.is_absolute() else (Path.cwd() / out)
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def compose(job: Path, out: Path | None = None, audio=True, frames_dir: Path | None = None) -> Path:
    plan = load_json(job / "plan.json")
    n, dis = plan["frames"], plan.get("dissolve", 5)
    frames_dir = frames_dir or job / "frames"
    segs = segments(plan["shots"], n, dis)
    for sg in segs:
        first = frames_dir / sg["name"] / f"f{sg['from']:04d}.jpg"
        lastf = frames_dir / sg["name"] / f"f{sg['from'] + sg['length'] - 1:04d}.jpg"
        if not first.exists() or not lastf.exists():
            die(f"missing frames for {sg['name']}: need {first.name} to {lastf.name} in {first.parent}. Render first.")
    caps = caption_windows(plan["captions"], n)
    write_captions(job, caps)
    out = resolve_out(job, out, "v")
    graph = build_filter(segs, caps, dis, "_caption_font.ttf", "captions")
    inputs = []
    for sg in segs:
        inputs += ["-framerate", str(FPS), "-start_number", str(sg["from"]), "-i",
                   str((frames_dir / sg["name"] / "f%04d.jpg").resolve())]
    sound = find_sound(job, audio)
    encode(job, inputs, graph, n, out, sound)
    say(f"video: {out}  ({n} frames, {len(segs)} shots, {len(caps)} captions, sound: {sound.name if sound else 'none'})")
    return out


def shot_files(given: list) -> list:
    """A folder (s1.mp4, s2.mp4 ... in number order) or the files themselves, in order."""
    if len(given) == 1 and Path(given[0]).is_dir():
        found = [p for p in Path(given[0]).iterdir() if re.fullmatch(r"s(\d+)\.(mp4|mov|webm|mkv)", p.name, re.I)]
        return sorted(found, key=lambda p: int(re.match(r"s(\d+)", p.name, re.I).group(1)))
    return [Path(g) for g in given]


def compose_shots(job: Path, shots: list, words_path: Path | None = None, plan_path: Path | None = None,
                  out: Path | None = None, audio=True) -> Path:
    """The AI route: generated shot files cut to the word timings with dissolves, captions and sound."""
    plan = load_json(plan_path or job / "ai" / "plan.json")
    words = load_json(words_path or job / "audio" / "words.json")
    files = shot_files(shots)
    if not files:
        die(f"no shot files found in {shots}; save them as s1.mp4, s2.mp4 ... (ai/SHOTS.md)")
    if len(files) != len(plan["shots"]):
        die(f"{len(files)} shot files but the shot plan has {len(plan['shots'])} shots")
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        die("missing shot files: " + ", ".join(missing))
    n = total_frames(words)           # length and captions follow the word file given; cuts follow the plan
    cuts = [dict(s) for s in plan["shots"]]
    cuts[-1]["end"] = n
    dis = plan.get("dissolve", 4)
    segs = segments(cuts, n, dis)
    caps = caption_windows(chunk_captions(words), n)
    write_captions(job, caps)
    heads, inputs = [], []
    for i, (sg, f, c) in enumerate(zip(segs, files, cuts)):
        heads.append(shot_head(i, sg, media_duration(f), float(c.get("skip", 0.0)), c.get("zoom")))
        inputs += ["-i", str(f.resolve())]
    graph = build_filter(segs, caps, dis, "_caption_font.ttf", "captions", heads=heads)
    out = resolve_out(job, out, "ai")
    sound = find_sound(job, audio, ("mix-ai.wav", "voice.wav"))
    encode(job, inputs, graph, n, out, sound)
    say(f"video: {out}  ({n} frames, {len(segs)} AI shots, {len(caps)} captions, "
        f"sound: {sound.name if sound else 'none'})")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--frames-dir", type=Path, default=None)
    ap.add_argument("--shots", nargs="+", default=None, help="AI route: a folder of s1.mp4 ... or the shot files in order")
    ap.add_argument("--words", type=Path, default=None, help="AI route: word timings (default audio/words.json)")
    ap.add_argument("--plan", type=Path, default=None, help="AI route: shot plan (default ai/plan.json)")
    a = ap.parse_args(argv)
    if a.shots:
        compose_shots(a.job, a.shots, a.words, a.plan, a.out, not a.no_audio)
    else:
        compose(a.job, a.out, not a.no_audio, a.frames_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
