#!/usr/bin/env python3
"""Make the sound under the voice and mix it: a whoosh on every angle change, a hit on every crash
move, a quiet bed the whole way, and any sound files you add, mastered loud like the style.

  python scripts/sound.py explainer-shorts/grape          # writes audio/mix.wav
  python scripts/sound.py explainer-shorts/grape --no-bed
  python scripts/sound.py explainer-shorts/grape --plan explainer-shorts/grape/ai/plan.json --out mix-ai.wav   # AI route

The whoosh, hit and bed are made in code with ffmpeg (nothing downloaded, nothing to license). They
are plain on purpose; swap in better ones by listing your own files in scene.json:
  "sounds": [{"file": "sfx/zap.wav", "at": "plasma", "gain_db": -8}]      (at = a word in the script)
Measured targets: bed 8 to 10 dB under the voice, master about -12 LUFS, peaks under -1.5 dBTP.
Standard library only; needs ffmpeg.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FPS, die, load_json, run, save_json, say  # noqa: E402
from plan import find_phrase  # noqa: E402

GEN = {
    "whoosh": "anoisesrc=d=0.5:c=pink:a=0.9:r=48000,highpass=f=350,lowpass=f=5000,"
              "afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.2,volume=0.7",
    "hit": "aevalsrc=exprs='0.9*sin(2*PI*(55+140*exp(-28*t))*t)*exp(-7*t)':d=0.6:s=48000",
    "bed": "aevalsrc=exprs='0.05*(sin(2*PI*220*t)+0.8*sin(2*PI*277.18*t)+0.7*sin(2*PI*329.63*t)"
           "+0.4*sin(2*PI*440*t))*(0.65+0.35*sin(2*PI*0.25*t))':d={dur}:s=48000,lowpass=f=1400",
}


def loudness(path: Path) -> float:
    r = run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture=True, check=False)
    vals = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr or "")
    return float(vals[-1]) if vals else -99.0


def events(plan: dict, scene: dict, words: list) -> list:
    """(kind or file, start seconds, gain dB): whoosh 3 frames before each angle change, hit on crashes."""
    ev = []
    for s in plan["shots"][1:]:
        ev.append(("whoosh", max(0.0, (s["start"] - 3) / FPS), -11.0))
    for s in plan["shots"]:
        if "crash_frame" in s:
            ev.append(("whoosh", max(0.0, (s["crash_frame"] - 4) / FPS), -8.0))
            ev.append(("hit", (s["crash_frame"] + 6) / FPS, -10.0))
    for snd in scene.get("sounds", []):
        i = find_phrase(words, snd.get("at", ""), 0) if snd.get("at") else None
        t = float(snd.get("time", words[i]["s"] if i is not None else 0.0))
        ev.append((snd["file"], t + float(snd.get("offset", 0.0)), float(snd.get("gain_db", -8.0))))
    return ev


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    ap.add_argument("--no-bed", action="store_true")
    ap.add_argument("--lufs", type=float, default=-12.0)
    ap.add_argument("--plan", type=Path, default=None, help="shot plan (default plan.json; AI route: ai/plan.json)")
    ap.add_argument("--out", default="mix.wav", help="file name inside audio/ (AI route: mix-ai.wav)")
    a = ap.parse_args(argv)
    job, ad = a.job, a.job / "audio"
    plan = load_json(a.plan or job / "plan.json")
    scene = load_json(job / "scene.json", {})
    words = load_json(ad / "words.json")
    dur = plan["frames"] / FPS
    voice = ad / "voice.wav"
    sfx = ad / "made"
    sfx.mkdir(parents=True, exist_ok=True)
    for name, src in GEN.items():
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src.format(dur=dur + 0.5), "-ac", "1",
             str(sfx / f"{name}.wav")])
    ev = events(plan, scene, words)
    inputs, parts, labels = [], [], []
    if voice.exists():
        inputs.append(str(voice.resolve()))
        parts.append("[0:a]aresample=48000,volume=1.0[vo]")
        labels.append("[vo]")
    else:
        say("note: no audio/voice.wav, mixing the sound without a voice")
    if not a.no_bed:
        k = len(inputs)
        inputs.append(str((sfx / "bed.wav").resolve()))
        parts.append(f"[{k}:a]atrim=0:{dur:.3f},afade=t=out:st={max(0, dur - 0.4):.3f}:d=0.4,volume=-9dB[bed]")
        labels.append("[bed]")
    for j, (kind, t, gain) in enumerate(ev):
        path = sfx / f"{kind}.wav" if kind in GEN else (job / kind)
        if not path.exists():
            die(f"sound file not found: {path}")
        k = len(inputs)
        inputs.append(str(path.resolve()))
        parts.append(f"[{k}:a]aresample=48000,volume={gain}dB,adelay={int(t * 1000)}:all=1[e{j}]")
        labels.append(f"[e{j}]")
    if not labels:
        die("nothing to mix")
    graph = ";".join(parts) + ";" + "".join(labels) + (
        f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{dur:.3f},"
        f"loudnorm=I={a.lufs}:TP=-1.5:LRA=7[o]")
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i in inputs:
        cmd += ["-i", i]
    cmd += ["-filter_complex", graph, "-map", "[o]", "-ar", "48000", "-ac", "2", str(sfx / "mix-pre.wav")]
    run(cmd)
    # second pass: measure, correct the gain, limit the peaks
    gain = a.lufs - loudness(sfx / "mix-pre.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(sfx / "mix-pre.wav"), "-af",
         f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", str(ad / a.out)])
    final = loudness(ad / a.out)
    save_json(ad / "sound-events.json", [{"sound": k, "at": round(t, 3), "gain_db": g} for k, t, g in ev])
    say(f"sound: {ad / a.out}  ({len(ev)} effects, bed {'off' if a.no_bed else 'on'}, {final:.1f} LUFS)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
