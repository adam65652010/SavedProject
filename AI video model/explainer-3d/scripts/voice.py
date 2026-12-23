#!/usr/bin/env python3
"""Make the narration and its word timings: your own recording, or ElevenLabs with your own key.

  python scripts/voice.py explainer-shorts/grape --wav my-take.wav       # your recording (any format ffmpeg reads)
  python scripts/voice.py explainer-shorts/grape --elevenlabs --voice-id <id>   # needs ELEVENLABS_API_KEY set
  python scripts/voice.py explainer-shorts/grape --no-voice              # picture only: keep the timings already there

Writes audio/voice.wav (pauses longer than 0.30 s cut down, the way the style runs) and
audio/words.json ([{"w": word, "s": start, "e": end}, ...] in seconds, in script spelling).

Word timings for a recording: if the faster-whisper or openai-whisper Python package is installed they
are measured; otherwise they are estimated from the pauses ffmpeg finds and the length of each word,
which is close enough for captions and angle changes but can drift a few frames inside long sentences.
ElevenLabs returns exact timings. The key is read from the environment only and never written to a file.
"""
from __future__ import annotations

import argparse
import base64
import difflib
import json
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, media_duration, norm, run, save_json, say, tokens  # noqa: E402

MAXGAP = 0.30


# ---------------------------------------------------------------- pure helpers (unit tested)
def tighten_segments(words: list, maxgap: float = MAXGAP, tail: float = 0.25):
    """Cut every pause longer than maxgap down to maxgap. Returns (keep segments, shifted words)."""
    segs, out, cur, shift = [], [], 0.0, 0.0
    for i, x in enumerate(words):
        if i > 0:
            gap = x["s"] - words[i - 1]["e"]
            if gap > maxgap:
                a = words[i - 1]["e"] + maxgap / 2
                b = a + (gap - maxgap)
                segs.append((cur, a))
                cur, shift = b, shift + (gap - maxgap)
        out.append({"w": x["w"], "s": round(x["s"] - shift, 3), "e": round(x["e"] - shift, 3)})
    segs.append((cur, words[-1]["e"] + tail))
    return segs, out


def align(script_words: list, heard: list) -> list:
    """Give each script word the timing of the heard word it matches; interpolate the rest.
    heard: [{"w","s","e"}] from a recogniser. Returns [{"w","s","e"}] in script spelling."""
    a = [norm(w) for w in script_words]
    b = [norm(h["w"]) for h in heard]
    times = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (heard[blk.b + k]["s"], heard[blk.b + k]["e"])
    start = heard[0]["s"] if heard else 0.0
    end = heard[-1]["e"] if heard else 1.0
    i = 0
    while i < len(a):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(a) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else start
        t1 = times[j][0] if j < len(a) else end
        step = max(0.0, t1 - t0) / (j - i)
        for k in range(i, j):
            times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
        i = j
    return [{"w": w, "s": round(s, 3), "e": round(e, 3)} for w, (s, e) in zip(script_words, times)]


def estimate(script_words: list, speech: list) -> list:
    """No recogniser: spread the words over the speech regions in proportion to their length."""
    weights = [len(norm(w)) + 2 for w in script_words]
    total_w = sum(weights)
    total_t = sum(e - s for s, e in speech)

    def at(t):  # speech-time -> real time
        for s, e in speech:
            if t <= e - s:
                return s + t
            t -= e - s
        return speech[-1][1]
    out, acc = [], 0.0
    for w, wt in zip(script_words, weights):
        d = total_t * wt / total_w
        out.append({"w": w, "s": round(at(acc), 3), "e": round(at(acc + d * 0.92), 3)})
        acc += d
    return out


def speech_regions(path: Path, dur: float) -> list:
    r = run(["ffmpeg", "-v", "info", "-i", str(path), "-af", "silencedetect=noise=-40dB:d=0.2", "-f", "null", "-"],
            capture=True, check=False)
    txt = r.stderr or ""
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", txt)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", txt)]
    regions, t = [], 0.0
    for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if s > t + 0.05:
            regions.append((t, s))
        t = e
    if dur > t + 0.05:
        regions.append((t, dur))
    return regions or [(0.0, dur)]


def recognise(path: Path):
    """Word timings from a local recogniser, if one is installed and runs. Returns None otherwise."""
    try:
        from faster_whisper import WhisperModel  # type: ignore
        model = WhisperModel("base.en", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(path), word_timestamps=True)
        return [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words], "faster-whisper"
    except ImportError:
        pass
    except Exception as e:  # installed but cannot run here: fall back, say why
        say(f"note: faster-whisper could not run ({str(e)[:120]}); trying the next option")
    try:
        import whisper  # type: ignore
        res = whisper.load_model("base.en").transcribe(str(path), word_timestamps=True)
        return [{"w": w["word"].strip(), "s": w["start"], "e": w["end"]} for s in res["segments"]
                for w in s.get("words", [])], "openai-whisper"
    except ImportError:
        return None
    except Exception as e:
        say(f"note: openai-whisper could not run ({str(e)[:120]}); estimating instead")
        return None


def elevenlabs(text: str, voice_id: str, out_mp3: Path, speed: float = 1.1):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        die("ELEVENLABS_API_KEY is not set. Set it in your environment (never in a file), or use --wav.")
    body = json.dumps({"text": text, "model_id": "eleven_v4",
                       "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.3, "speed": speed}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    out_mp3.write_bytes(base64.b64decode(d["audio_base64"]))
    al = d["alignment"]
    words, cur, s, e = [], "", None, 0.0
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur:
                words.append({"w": cur, "s": s, "e": e})
            cur, s = "", None
        else:
            s = a if s is None else s
            cur, e = cur + c, b
    if cur:
        words.append({"w": cur, "s": s, "e": e})
    return words


def cut_audio(src: Path, segs: list, dst: Path) -> None:
    parts = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,"
             f"afade=t=out:st={max(0.0, b - a - 0.008):.3f}:d=0.008[s{i}]" for i, (a, b) in enumerate(segs)]
    graph = ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[o]"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", graph, "-map", "[o]", "-ar", "48000",
         "-ac", "1", str(dst)])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--wav", type=Path, help="your own recording of script.txt")
    g.add_argument("--elevenlabs", action="store_true", help="generate with ElevenLabs (your key, your credits)")
    g.add_argument("--no-voice", action="store_true", help="keep audio/words.json as it is, no sound")
    ap.add_argument("--voice-id", default=None, help="ElevenLabs voice id (from your voice library)")
    ap.add_argument("--speed", type=float, default=1.1)
    ap.add_argument("--keep-pauses", action="store_true", help="do not shorten pauses")
    ap.add_argument("--timing", choices=["auto", "estimate"], default="auto",
                    help="auto = whisper if installed, else estimate; estimate = never load whisper")
    a = ap.parse_args(argv)
    job, ad = a.job, a.job / "audio"
    ad.mkdir(parents=True, exist_ok=True)
    if a.no_voice:
        if not (ad / "words.json").exists():
            die(f"no {ad / 'words.json'}; record or generate a voice first")
        say("voice: none (picture only, using the timings already in audio/words.json)")
        return 0
    script = (job / "script.txt").read_text(encoding="utf-8")
    sw = tokens(script)
    if a.elevenlabs:
        # ElevenLabs timings are exact per character, so pauses are cut between the words themselves
        if not a.voice_id:
            die("--voice-id is required with --elevenlabs")
        raw = ad / "voice-raw.mp3"
        heard = elevenlabs(script, a.voice_id, raw, a.speed)
        words, how = align(sw, heard), "elevenlabs timings"
        save_json(ad / "words-raw.json", words)
        if a.keep_pauses:
            run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ar", "48000", "-ac", "1", str(ad / "voice.wav")])
            out = words
        else:
            segs, out = tighten_segments(words)
            cut_audio(raw, segs, ad / "voice.wav")
    else:
        # a recording: cut only real silence (found by ffmpeg), then time the words on the result
        if not a.wav.exists():
            die(f"no such file: {a.wav}")
        raw = ad / "voice-raw.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(a.wav), "-ar", "48000", "-ac", "1", str(raw)])
        voice = ad / "voice.wav"
        if a.keep_pauses:
            shutil.copy2(raw, voice)
        else:
            regions = speech_regions(raw, media_duration(raw))
            segs, _ = tighten_segments([{"w": "", "s": s, "e": e} for s, e in regions], tail=0.15)
            segs[0] = (max(0.0, regions[0][0] - 0.05), segs[0][1])
            cut_audio(raw, segs, voice)
        rec = recognise(voice) if a.timing == "auto" else None
        if rec:
            out, how = align(sw, rec[0]), f"measured with {rec[1]}"
        else:
            out = estimate(sw, speech_regions(voice, media_duration(voice)))
            how = "estimated from pauses (install faster-whisper for measured timings)"
    save_json(ad / "words.json", out)
    span = out[-1]["e"] - out[0]["s"]
    say(f"voice: {ad / 'voice.wav'}  ({len(out)} words, {span:.2f} s, {len(out) / span * 60:.0f} words a minute, {how})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
