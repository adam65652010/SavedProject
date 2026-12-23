# The engine: building a shot

Everything lives in `remotion/src/engine/`. A shot is a React function that gets `t` (the absolute second) and
returns a `World` with a camera path, a mood and its contents. Units are metres; y is up; a person is 2.1 m tall
(head included) and stands on y = 0.

```tsx
export const Sniff: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(4), sn = cue(4, 'sniff'), we = ps(5);            // times from the voice
  return <W t={t} keys={[key(s, shot([0, 1.4, 2.4], 3.6, 0, 12)), key(we, shot([-0.4, 1.75, 2.5], 2.6, -10, 4))]} glide={0.5}>
    <Deck t={t} />
    <Barrel at={[0.45, 0, 2.4]} open />
    <Person look={S1} pose={{ expr: t < sn ? 'calm' : 'disgust', lean: kf(t, [[s, 0], [sn - 0.2, 18]]), talk: talking(t, [5]) }} at={[-0.5, 0, 2.5]} />
  </W>;
};
```
Then add it to `SHOTS` in shots.tsx with its start second (usually `ps(n) - 0.05`, so the cut lands just before the word).

## Timing (time.ts)

| Helper | Gives |
|---|---|
| `ps(n)`, `pe(n)` | start and end of part n (s) |
| `cue(n, 'word', k = 0)` | the second the k-th "word" of part n is said. Throws if the word is not in the part, so a changed script shows at once |
| `kf(t, [[t0, v0], [t1, v1]...], dur)` | a number that eases to each value at each time |
| `kfArm(t, [[t0, [shoulder, elbow]], ...])` | the same for an arm |
| `talking(t, [parts])` | mouth open amount while that character speaks those parts |
| `blink(t, seed)` | a blink every few seconds |
| `pop(t, at)` | 0 to 1 with a small overshoot: props that appear on a word |

## Camera (stage.tsx)

- `shot(at, h, yaw = 0, pitch = 8, fov = 36)` frames like a camera operator: look at `at`, show `h` metres of height,
  from `yaw` degrees around the subject (0 = from +z, 90 = from +x, -90 = from -x), `pitch` degrees above (negative
  = low angle, looking up: power, threat). The subject sits a little above centre so the caption fits under it.
- Sizes for 9:16: `h` 2.4 to 2.8 a face and chest, 3.5 a full person, 4.5 to 6 two or three people, 7 a crowd,
  12 to 25 a wide. A 9:16 frame is only 0.56 x as wide as it is tall: a medium shot holds ONE person. Stage people in
  depth (one behind the other), not side by side.
- `key(time, shot(...))` makes a camera key; the camera glides between keys over `glide` seconds (ease in and out),
  ending on the key's time, and always drifts in slightly. Reference glides are about 0.8 s; slow pushes 2 to 4 s.
- One cut per 3 to 6 s is plenty: the format mostly moves the camera instead of cutting.

## People (toon.ts + Person in stage.tsx)

`<Person look={...} pose={...} at={[x, 0, z]} h={2.1} />`. A person is a flat drawing that always faces the camera,
lit by the scene and casting a real shadow.

Look: `skin`, `hat` (none sailor tricorn bandana chef bowler cap top helmet crown beanie), `hatColor`,
`coat` (plain stripes vest jacket apron uniform robe), `coatColor`, `trim`, `pants`, `hair` (none tuft side long bun),
`hairColor`, `beard` (none stubble full moustache), `cheeks`, `scar`, `width`, `height`.
Pose: `expr` (calm smug happy shock angry sad disgust sick sly wink scared), `talk` (0 to 1), `blink`, `look` and
`lookY` (eyes), `armF` / `armB` ([shoulder, elbow] degrees: [0, 0] hangs down, [90, 0] points forward, [150, 10]
raised, [70, -10] holding a bowl out), `hold` (spoon bowl plate mug scope paper cane sword), `walk` (phase, use
`(t - s) * 2`), `step` (stride 0 to 1), `lean` (degrees), `bob`, `jump`, `squash` (0 to 1, a recoil), `sweat`,
`green` (sick tint), `face` (1 or -1: which way they look).

Define the cast once at the top of shots.tsx (`const COOK: Look = {...}`) and keep each person's look the same in
every shot. Give each person a different hat or coat colour so viewers can tell them apart at a glance.

## Sets (props.tsx) and new objects

Ready: `Ground` (grass gravel cobble planks rock flat), `Strip` (a road or path), `House`, `Tree` (round pine palm),
`Rock`, `Mountain`, `Barrel` (`open` shows its contents), `Crate`, `Fence`, `Lamp`, `Lantern`, `Table`, `Plate`,
`Sign` (painted words), `Sea`, `ShipDeck`, `CabinRoom`, `Cloud`.

Anything else is built from `Ink` + shapes: `box(w, h, d)`, `cyl(rTop, rBottom, h)`, `sph(r)`, `cone(r, h)`,
`ico(r)`, `prism(w, h, d)` (a roof), with `toon(color, paint(kind, { base }))`:
```tsx
<Ink geo={box(1.2, 0.8, 0.6)} mat={toon('#8a5330', paint('planks', { base: '#8a5330' }))} position={[0, 0.4, 0]} />
```
Painted textures (`paint.ts`): planks cobble gravel grass plaster bricks roof rock water kraut cloth flat. Add a new
painter to the `painters` table for a new surface; seed it so every frame is identical.

Ink lines come from the finishing pass by themselves: every edge where depth or surface direction changes gets a
black line. You do not draw outlines on 3D objects.

## Mood and the finishing pass

`MOODS`: `day`, `golden`, `storm`, `night` (deep blue), `inside` (warm lantern light). `mixMood(a, b, k)` blends two
(use it to turn the light on a word). The finishing pass (`post.tsx`) adds ink lines, lens blur (things far from the
camera's target go soft), saturation, contrast, warm highlights, cool shadows and a vignette. Per shot:
`post={{ aperture: 0.02 }}` for a sharp wide, 0.05 default, 0.08 for a dreamy close-up.

## Checks

- Stills every 2 s (SKILL.md step 5) and read them at full size.
- Persons are planes: a person exactly side-on to the light gets flat light, and a person behind a table or mast is
  hidden. Move the camera, not the story.
- If a shot shows nothing but sky or floor, the camera is inside an object or past the subject: print `shot()`'s
  output in a quick test composition (`Test.tsx`) and check the numbers.
