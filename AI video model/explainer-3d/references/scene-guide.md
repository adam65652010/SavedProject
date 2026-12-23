# Writing scene.json

One small file describes the Short. The Blender template (`blender/scene_template.py`) turns it into
a real 3D scene: the ground, the lights, ten or so moving cameras, the render settings and the bloom
are the same every time. You change the subject, the devices and the shot list; you keep the cameras.

```json
{
 "title": "What happens if you microwave a grape?",
 "ground": "#3CADC1",
 "alert": "#FF7A1A",
 "setting": "chamber",
 "subject": {"kind": "split-sphere", "color": "#5B1F6E", "inner_color": "#86B23E"},
 "hotspot": [0, 0, 1],
 "devices": {"rings": {"from": [80, 25]}, "flame": {"colors": "plasma"}},
 "sounds": [{"file": "sfx/zap.wav", "at": "plasma", "gain_db": -8}],
 "shots": [
  {"cue": "If", "view": "front-high", "move": "push", "lens": 50, "size": 0.6, "show": ["arcs", "flame"]},
  {"cue": "All", "view": "close-high", "move": "crash", "crash_on": "tiny", "show": ["beads", "glow"]}
 ]
}
```

## Top level

| Key | What it does |
| --- | --- |
| `ground` | The one saturated colour for the whole Short (hex). Teal #3CADC1 by default. |
| `alert` | The one hot accent, used by glow, beads, arrow and atoms. |
| `setting` | `studio`: the subject on an endless coloured floor. `chamber`: inside an open-fronted box (an oven, a tank, a room) with a plate under the subject. Its walls are one-sided, so a camera outside the box sees through them. |
| `subject` | What the Short is about (below). |
| `hotspot` | Where the action happens, in subject units: [0,0,0] is the centre, 1 is the edge of its box. [0,0,1] = top centre. `split-sphere` sets its own (the hinge). |
| `devices` | Settings for devices (optional). |
| `sounds` | Your own sound files, placed on a word (optional). |
| `shots` | One entry per angle, in spoken order. |

## The subject

| `kind` | What you get |
| --- | --- |
| `sphere`, `capsule`, `box`, `cylinder` | A glossy shape in `color`, with soft colour variation. Size about 2 units. |
| `split-sphere` | A round thing cut almost in half and opened in a V (fruit, a ball, a seed): skin `color`, cut face `inner_color`, `open_degrees`, `seeds`. |
| `glb` | Your own model: `"path": "model.glb"` (put it in the job folder), `size` (default 2.4), `turn` (degrees). It is centred, scaled and set on the ground or plate. |

A real model is the biggest single step up in how it looks, but one real model next to simple shapes
reads as mixed (a blind reviewer said exactly that). Use models whose licence lets you publish them
(CC0 libraries, your own scans, or image-to-3D you generated yourself).

## The device menu (pick 3 to 5)

Information is always an object in the scene, never an overlay.

| Device | Shows | Use it for |
| --- | --- | --- |
| `rings` | Gold rings travelling from a source into the hotspot. `"from": [azimuth, elevation]` | waves, signals, energy coming in |
| `beads` | Glowing beads running over the subject's bounding oval into the hotspot (on an irregular GLB some float off the surface) | flow, current, heat gathering in one place |
| `glow` | A pulsing hot spot that grows across its shots | the active or dangerous point |
| `xray` | The subject turns see-through, the hotspot glowing inside | what happens inside |
| `atoms` | A zoom inside: atoms with orbiting electrons that get thrown off | anything at the scale of molecules |
| `arrow` | A real 3D arrow that pops in and bobs over the hotspot | "right here" |

Effects (what the subject does, not counted as devices): `flame` (a glowing gas with no hard edge;
`"colors": "plasma"` or `"fire"`; rises in a shot whose move is `rise`) and `arcs` (flickering sparks).

## Shots

| Key | Values |
| --- | --- |
| `cue` | The word the shot starts on. Found in spoken order, so a repeated word is fine. The angle changes 2 frames before it. |
| `view` | `front`, `front-high`, `three-quarter`, `side`, `top`, `low`, `back`, `close-high`, or `[azimuth, elevation]` in degrees. |
| `move` | `push` (in), `pull` (out), `orbit` (35 degrees around), `drift` (slow), `crash` (an 8 frame rush to the hotspot on `crash_on`), `whip` (fast swing in for 10 frames), `rise` (tilts up and follows a rising flame). |
| `lens` | mm, 22 to 60. Wide for the set, long for close detail. |
| `size` | How much of the frame height the target fills at the start (0.3 to 0.8). |
| `target` | `subject` or `hotspot` (crash shots aim at the hotspot by themselves). |
| `show` | Which devices and effects are visible in this shot. `atoms` switches to the zoom-inside set. |
| `crash_on` | For `crash`: the word the rush lands on. |
| `fstop` | Depth of field, default 2.8. |

Rules of thumb from the measured style: a new angle every 1.5 to 2.8 s (`plan.py` warns outside 1 to
3 s), about half pushes and half pulls, one crash on the key word, the payoff visible in shot 1.

## Check your work cheaply

1. `python S/plan.py <job>` prints every shot's frames and the rule checks.
2. `python S/render.py <job> --frames s1:20,s5:220,s7:380 --scale 25 --samples 8` renders just those
   frames in under a minute. Look at them before a full render.
3. `--save-blend scene.blend` saves the scene so you can open it in Blender and look around.
