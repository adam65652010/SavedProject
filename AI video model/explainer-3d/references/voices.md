# The voice

Your choice. Everything is timed to the voice, so it comes before the render.

## Your own recording (free)

Read `script.txt` fast and flat, like a narrator, not a presenter: aim for 175 to 190 words a minute
(a 64 word script in about 20 to 22 seconds). Any format ffmpeg can read works.

    python S/voice.py <job> --wav my-take.wav

Pauses longer than 0.30 s are cut down (real silence only). Word timings are measured with
faster-whisper when it is installed (`pip install faster-whisper`), otherwise estimated from the pauses
and the length of each word. In our test on a 20 s narration the estimate was off by 0.25 s on average
(up to 1 s inside long sentences) and faster-whisper by 0.16 s (up to 0.5 s). Close enough for captions
and angle changes; edit `audio/words.json` by hand if a key moment drifts.

## ElevenLabs (your key, your credits)

    set ELEVENLABS_API_KEY=...        (Windows, this terminal only)    export ELEVENLABS_API_KEY=...   (Mac)
    python S/voice.py <job> --elevenlabs --voice-id <a voice id from your library> [--speed 1.1]

Uses the text-to-speech "with timestamps" endpoint, so word timings are exact. The key is read from
the environment and never written to a file. A 64 word script is a few hundred characters of your
quota. Claude asks before spending your credits. (This path was written from the public API docs and
the same call the author used; this package's copy of it has not been run against the live API.)

## No voice yet

The grape example ships with word timings, so you can render and compose the picture with
`--no-voice` and add a voice later. Re-run `plan.py` after any new voice, because the shots move with
the words.

## Sound under the voice

`sound.py` makes a whoosh on every angle change, a hit on every crash, and a quiet bed, all in code
with ffmpeg, then masters to about -12 LUFS. They are deliberately plain. Better: your own effects and
music (licensed for your use) listed under `"sounds"` in scene.json.
