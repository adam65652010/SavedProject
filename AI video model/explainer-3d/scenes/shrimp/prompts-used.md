# The prompts that made the pistol shrimp Short (2026-11-14)

This is the Short at the top of the video. Every prompt below is the exact text that was run, copied from the
job's `ai/prompts/` folder. `ai_plan.py` wrote them from an earlier draft of `ai.json` and the first voice take,
which is why the keyframe prompts quote the first draft's lines ("If a pistol shrimp snaps its claw, ...").
The script was then rewritten, to the one in `script.txt`, and the same seven shots were re-cut to each new
voice; no shot was made again. `ai.json` in this folder is the final re-cut plan (7 shots).

**The final cut.** The keyframe and shot numbers below are the order they were made in. The final Short uses
each of the seven shots once, in this order:

| Final shot | On the words | Made as |
| --- | --- | --- |
| 1 | "This pistol shrimp snaps a bubble nearly as hot as the sun's surface." | shot 2 (the glowing bubble) |
| 2 | "Now, this is because its claw snaps shut like a mousetrap, so fast" | shot 3 (the claw slamming shut) |
| 3 | "it shoots a jet of water at sixty miles an hour." | shot 4 (the jet) |
| 4 | "When that bubble collapses, it flashes with light" | shot 5 (the collapse) |
| 5 | "and stuns nearby fish." | shot 6 (the stunned fish) |
| 6 | "But in World War Two, the noise from whole colonies snapping interfered with navy sonar." | shot 7 (the colonies and the submarine) |
| 7 | "All from a shrimp smaller than your finger." | shot 1 (the flash at the claw) |

How they were run:

- **Pictures:** a ChatGPT image model, portrait 1024x1536, one image per prompt. The keyframes were made with
  the hero picture attached as the reference image.
- **Moving shots:** Seedance 2.5 in its mode that takes a start frame plus separate reference images (omni
  reference), 1080p, 9:16. Start frame = that shot's keyframe, reference image = the hero picture, every time.
  One take of each shot, no re-rolls. Shots 1 to 6 are 4 s, shot 7 is 5 s.
- **Voice, sound and music:** ElevenLabs (a stock voice, then sped up 8%; custom sound effects; a music bed).

## The hero picture

Two hero prompts were tried. The second one made the picture every keyframe and shot was built from: it
asks for the whole shrimp sharp and readable, with a small glowing bubble in place of a big flash.

**Used:**

```
Make ONE image, portrait 9:16 (1080x1920, or the nearest tall size your image model offers).

The shrimp sits on the sand in the middle of frame, seen from sand level, its big claw aimed at the camera. A small glowing white-orange bubble floats just in front of the big claw tip, softly lighting it. The whole shrimp is sharp, fully visible and clearly readable: every leg, both claws, the antennae.

The subject: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
The set: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze.
Exactly one shrimp, large and centred. Nothing else in frame except the set. No text, no captions, no labels, no people, no logos, no watermark.
```

**First try (not used):**

```
Make ONE image, portrait 9:16 (1080x1920, or the nearest tall size your image model offers).

The shrimp sits on the sand in the middle of frame, seen from sand level, its big claw aimed at the camera. A blinding white-orange flash of light bursts from a small bubble just in front of the big claw, lighting the shrimp and the sand.

The subject: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
The set: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze.
Exactly one shrimp, large and centred. Nothing else in frame except the set. No text, no captions, no labels, no people, no logos, no watermark.
```

## The seven keyframes (hero picture attached to each)

### Keyframe 1, on "If a pistol shrimp snaps its claw,"

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 1 of 7, for the line: "If a pistol shrimp snaps its claw,"
Medium close-up at sand level: the shrimp on the sand, big claw forward, and a brilliant white-orange flash of light bursting from a small glowing bubble right in front of the big claw, rays of light cutting through the turquoise water, sand grains lit up.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 2, on "it fires a bubble as hot as the surface of the sun."

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 2 of 7, for the line: "it fires a bubble as hot as the surface of the sun."
Extreme close-up of the small round bubble floating just in front of the shrimp's big claw tip, glowing white-hot at its core with an orange corona around it like a tiny sun, the claw tip out of focus at the edge of frame.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 3, on "Now, this is because the claw slams shut so fast"

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 3 of 7, for the line: "Now, this is because the claw slams shut so fast"
Side view close-up of the shrimp's big snapping claw held wide open and cocked back, the hinge visible, the shrimp crouched on the sand, everything crisp and readable.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 4, on "it shoots a jet of water at sixty miles an hour."

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 4 of 7, for the line: "it shoots a jet of water at sixty miles an hour."
Low front three-quarter view: a fast straight jet of water shooting out of the closed big claw toward the camera, a clear streak of water with speed lines of tiny bubbles behind it, the shrimp braced on the sand.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 5, on "That jet rips open a bubble that collapses with a flash of light"

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 5 of 7, for the line: "That jet rips open a bubble that collapses with a flash of light"
Close-up in the water just in front of the big claw: the jet of water has torn open a round empty bubble, glassy and silver, about the size of a pea, the claw tip just behind it.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 6, on "and stuns nearby fish."

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 6 of 7, for the line: "and stuns nearby fish."
Medium shot on the seabed: a small silver fish with yellow fins hanging stunned and tilted on its side in the water a short way in front of the shrimp, a fading shockwave ring around it, the shrimp and its big claw in the foreground.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp. No extra copies of it and no objects this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

### Keyframe 7, on "But in World War Two, whole colonies snapping at once jammed navy sonar."

```
Make ONE image, portrait 9:16 (same size as the hero picture). Attach the hero picture (keyframes/hero.png) as the reference image.

Shot 7 of 7, for the line: "But in World War Two, whole colonies snapping at once jammed navy sonar."
Wide shot of the same seabed now covered with dozens of the same pistol shrimp on the sand and rocks, tiny white flashes popping all over them, and far above in the turquoise water the dark grey silhouette of an old World War Two submarine passing overhead.

Keep it exactly the same shrimp as the attached picture: one pistol shrimp (snapping shrimp), about the size of a finger: glossy translucent orange-red body with thin white bands, long fine antennae, black beady eyes, and ONE oversized snapping claw on its right side, far bigger than its small left claw, the big claw orange with a darker red tip.
Keep exactly the same set as the attached picture: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Dozens of copies of this same shrimp species on the seabed, plus the one submarine; nothing else this description does not name.
Look: a premium near-photoreal 3D CGI science explainer frame: clean bright key light, one strong turquoise colour, crisp detail, soft contact shadows, light depth of field, no murky haze. No text, no captions, no labels, no people, no logos, no watermark.
```

## The seven moving shots (start frame = keyframe, reference image = hero picture)

### Shot 1, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k1.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The flash flares from the bubble in front of the claw and pulses, a shockwave ring ripples out through the water and kicks up sand, the shrimp's antennae whip back.
Camera: the camera rushes in low over the sand toward the claw and the flash, ending close.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 2, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k2.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The bubble glows hotter and hotter, its surface churning like the surface of the sun, flares licking off it, light rippling across the claw tip.
Camera: the camera orbits halfway round the glowing bubble while pushing closer.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 3, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k3.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The big claw stays cocked open for a moment, then slams shut in an instant, the whole shrimp jolting with the force, a burst of water and sand blasting forward from the claw.
Camera: the camera slides sideways along the claw from the hinge to the tip, then whips forward with the snap.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 4, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k4.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The jet of water blasts forward out of the claw and keeps streaking past, tiny bubbles stretching into lines behind it, sand grains blown away from its path.
Camera: the camera flies backwards fast in front of the jet, keeping pace with it, then lets it overtake.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 5, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k5.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The bubble swells open behind the jet, wobbles, then collapses in on itself and vanishes in a blinding white flash of light and a shockwave ring that spreads through the water.
Camera: the camera pushes in on the bubble and shakes hard at the flash.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 6, 4 s

```
Image-to-video, 9:16, 1080p, 4 seconds.
Start frame: keyframes/k6.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

The fish jerks from the shockwave, goes stiff and slowly tips over on its side, sinking toward the sand, while the shrimp creeps forward toward it.
Camera: the camera drifts over the shrimp's back toward the stunned fish and drops to its level.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

### Shot 7, 5 s

```
Image-to-video, 9:16, 1080p, 5 seconds.
Start frame: keyframes/k7.png   Reference image: keyframes/hero.png
(In a model with a start frame plus a separate reference image, use both. That pairing is what keeps the shrimp the same.)

Dozens of shrimp snap at once, tiny flashes popping across the whole reef, rings of sound rising up through the water and hitting the submarine's hull, which glides slowly overhead.
Camera: the camera rises from the snapping shrimp on the sand up toward the submarine above, tilting up as it climbs.
The shrimp and the set stay exactly as in the reference image for the whole clip: a shallow tropical seabed: pale rippled sand, two rounded coral rocks with small purple and yellow coral, clear saturated turquoise water, soft sunbeams from the surface above. The same seabed in every shot.
Exactly one shrimp; no new objects appear and the set never changes. Something visibly moves in every frame,
the camera keeps travelling to the last frame, and there are no still or frozen moments. No text, no captions, no labels, no people, no logos, no watermark.
```

## The edit

The seven clips were cut to the final voice (24.2 s) with 4 frame dissolves and one caption at a time, in the
order in the table above; each caption is shrunk to fit inside 88% of the frame width. Final shot 3 starts 26
frames into its clip and final shot 4 starts 18 frames in, to line their action up with the words. Three punch-in
cuts (a 1.25 times crop) break up the long final shots 1, 3 and 6, and final shot 5 has a slow push from 1.0 to
1.12. In `ai.json`, `skip` and `zoom` on a shot do the same kind of trim and crop with `compose.py --shots`.
