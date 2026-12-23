// The demo short, The Cabbage Trick: one function per shot. A shot gets t (the absolute second) and builds its
// world, its camera path and its people. Every move sits on a spoken word: cue(part, 'word').
// Replace these with your own story's shots; keep the pattern.
import React from 'react';
import { Barrel, CabinRoom, Crate, Lantern, Plate, Sea, ShipDeck, Sign, Table } from './engine/props';
import { CamKey, camAt, Cloud, key, mixMood, MOODS, Person, shot, World } from './engine/stage';
import { Look } from './engine/toon';
import { blink, cue, kf, kfArm, pe, pop, ps, talking } from './engine/time';

// ---- the cast ---------------------------------------------------------------------------------------------------
const COOK: Look = { hat: 'tricorn', hatColor: '#1c1d2b', coat: 'uniform', coatColor: '#20366e', trim: '#f2c14e', hair: 'side', hairColor: '#d9d4cc', pants: '#f1ece0' };
const OFFICER: Look = { hat: 'tricorn', hatColor: '#26262f', coat: 'uniform', coatColor: '#2c4a8a', trim: '#e9e2cf', hair: 'side', hairColor: '#6b4226', pants: '#f1ece0' };
const OFFICER2: Look = { ...OFFICER, coatColor: '#3a3f7a', hairColor: '#2b1d14', hair: 'tuft' };
const S1: Look = { hat: 'sailor', hatColor: '#24366b', coat: 'stripes', coatColor: '#2b4c9a', hair: 'side', hairColor: '#7a4a24' };            // the sniffer
const S2: Look = { hat: 'bandana', hatColor: '#c8323a', coat: 'vest', coatColor: '#2f7d6a', trim: '#e7c35a', hair: 'none', beard: 'stubble' };
const S3: Look = { hat: 'beanie', hatColor: '#4a6a3a', coat: 'stripes', coatColor: '#a33838', hair: 'tuft', beard: 'moustache', hairColor: '#3b2414' };
const S4: Look = { hat: 'sailor', hatColor: '#24366b', coat: 'plain', coatColor: '#d9a441', trim: '#5a3b1b', hair: 'side', hairColor: '#2b1b10', cheeks: true };
const S5: Look = { hat: 'bandana', hatColor: '#2b4c9a', coat: 'stripes', coatColor: '#6a3f8f', hair: 'side', hairColor: '#b8742a', beard: 'full' };

const sky = (t: number) => <><Cloud at={[-24, 22, -80]} s={24} seed={1} /><Cloud at={[26, 28, -95]} s={28} seed={2} /><Cloud at={[2, 34, -120]} s={30} seed={3} /></>;
const Deck: React.FC<{ t: number }> = ({ t }) => <><Sea t={t} y={-2.4} /><ShipDeck t={t} />{sky(t)}</>;
const W: React.FC<{ t: number; keys: CamKey[]; mood?: any; glide?: number; post?: any; children: React.ReactNode }> = ({ t, keys, mood = MOODS.day, glide = 0.8, post, children }) =>
  <World t={t} t0={keys[0][0]} mood={mood} cam={camAt(keys, t, glide)} post={post}>{children}</World>;

// 01 "He got his sailors to eat cabbage by letting them say no."
export const Hook: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(1), no = cue(1, 'no');
  return <W t={t} keys={[key(s, shot([0, 1.6, 2.2], 4.4, 10, 6)), key(s + 2.4, shot([0, 1.75, 2.7], 2.7, 4, 4))]} glide={2.0}>
    <Deck t={t} />
    <Barrel at={[1.8, 0, 2.0]} open /><Barrel at={[2.3, 0, 1.0]} /><Sign text="KRAUT" at={[1.8, 0.55, 2.52]} w={0.6} h={0.3} />
    <Person look={COOK} pose={{ expr: 'smug', armF: [62, -18], hold: 'bowl', blink: blink(t, 1), talk: 0 }} at={[0.05, 0, 2.7]} />
    <Person look={S2} pose={{ expr: t > no ? 'disgust' : 'sly', armF: [10, 20], armB: [12, 14], blink: blink(t, 2), face: -1 }} at={[-1.55, 0, 1.3]} />
    <Person look={S1} pose={{ expr: 'disgust', armF: [30, 80], face: t > no + 0.15 ? -1 : 1, blink: blink(t, 3) }} at={[1.25, 0, 0.9]} />
    <Person look={S3} pose={{ expr: 'angry', armF: [20, 90], armB: [20, 90], blink: blink(t, 4) }} at={[-0.9, 0, 0.2]} />
  </W>;
};

// 02 "You see, in 1768, a long voyage could wipe out a crew with scurvy."
export const Voyage: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(2), sc = cue(2, 'scurvy');
  const m = mixMood(MOODS.golden, MOODS.storm, Math.min(1, Math.max(0, (t - sc + 0.2) / 0.7)));
  return <W t={t} mood={m} keys={[key(s, shot([0, 3, 1], 17, 35, -3, 40)), key(s + 3.6, shot([0, 4, 1], 13, 22, 6, 40))]} glide={3.5} post={{ aperture: 0.02 }}>
    <Deck t={t} />
    {[-1.5, 0.3, 1.8].map((x, i) => <Person key={i} look={[S1, S2, S3][i]} pose={{ expr: t > sc ? 'scared' : 'calm', blink: blink(t, i) }} at={[x, 0, 3 + i * 0.6]} h={2.0} />)}
  </W>;
};

// 02b "Your gums rot, and wounds that healed years ago split open again."
export const Sick: React.FC<{ t: number }> = ({ t }) => {
  const s = cue(2, 'your'), w = cue(2, 'wounds');
  return <W t={t} mood={MOODS.storm} keys={[key(s, shot([0.2, 1.6, 2.0], 3.6, -15, 6)), key(s + 2.6, shot([-0.2, 1.75, 2.4], 2.6, -8, 4))]} glide={2.5}>
    <Deck t={t} />
    <Person look={S4} pose={{ expr: 'sick', green: kf(t, [[s, 0.2], [s + 0.8, 0.9]], 0.8), sweat: 1, armF: kfArm(t, [[s, [10, 10]], [w, [70, 40]]]), blink: blink(t, 5) }} at={[-0.35, 0, 2.6]} />
    <Person look={S5} pose={{ expr: t > w + 0.3 ? 'shock' : 'sad', blink: blink(t, 6), face: -1, armF: [15, 20] }} at={[0.95, 0, 1.8]} />
  </W>;
};

// 03 "So Captain James Cook loaded his ship with nearly eight thousand pounds of sour cabbage. Sauerkraut."
export const Barrels: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(3), eight = cue(3, 'eight'), kraut = cue(3, 'sauerkraut');
  const rows = [];
  for (let z = 0; z < 6; z++) for (let x = 0; x < 2; x++) for (let y = 0; y < (z < 4 ? 2 : 1); y++)
    rows.push({ at: [-2.1 + x * 1.05, y * 1.0, 3.6 - z * 1.0] as [number, number, number], k: z * 2 + x + y * 0.5 });
  return <W t={t} keys={[key(s, shot([0.4, 1.6, 2.6], 4.4, -12, 8)), key(eight - 0.1, shot([-1.4, 1.1, 1.2], 6.5, 50, 18)), key(kraut - 0.2, shot([0.5, 1.4, 3.0], 3.2, 0, 10))]} glide={1.0}>
    <Deck t={t} />
    {rows.map((r, i) => { const sc = Math.min(1, pop(t, eight - 0.4 + r.k * 0.05)); return sc > 0 ? <group key={i} position={r.at} scale={[1, sc, 1]}><Barrel /></group> : null; })}
    <Barrel at={[0.2, 0, 3.0]} open={t > kraut} />
    {t > kraut && <Sign text="SAUERKRAUT" at={[0.2, 0.6, 3.52]} w={0.78} h={0.28} s={pop(t, kraut)} />}
    <Person look={COOK} pose={{ expr: 'happy', armF: kfArm(t, [[s, [20, 10]], [kraut, [120, -10]]]), blink: blink(t, 1) }} at={[0.9, 0, 2.3]} />
  </W>;
};

// 04-05 "His crew took one sniff." / "We are not eating that."
export const Sniff: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(4), sn = cue(4, 'sniff'), we = ps(5);
  const lean = kf(t, [[s, 0], [sn - 0.2, 18], [we - 0.15, -8]], 0.3);
  return <W t={t} keys={[key(s, shot([0, 1.4, 2.4], 3.6, 0, 12)), key(we, shot([-0.4, 1.75, 2.5], 2.6, -10, 4))]} glide={0.5}>
    <Deck t={t} />
    <Barrel at={[0.45, 0, 2.4]} open />
    <Person look={S1} pose={{ expr: t < sn ? 'calm' : t < we ? 'sick' : 'disgust', lean, green: t > sn ? 0.5 : 0, talk: talking(t, [5]), armF: kfArm(t, [[s, [10, 10]], [we, [80, 50]]]), blink: blink(t, 3), squash: t > we - 0.15 && t < we + 0.2 ? 0.4 : 0 }} at={[-0.5, 0, 2.5]} />
    <Person look={S2} pose={{ expr: t > we ? 'disgust' : 'sly', face: -1, blink: blink(t, 2), armF: [20, 90] }} at={[0.9, 0, 0.9]} />
    <Person look={S3} pose={{ expr: t > we ? 'angry' : 'calm', blink: blink(t, 4), armF: [20, 90], armB: [20, 90] }} at={[-1.3, 0, 0.4]} />
  </W>;
};

// 06 "Cook could have flogged them. He had already whipped two men for refusing fresh beef."
export const Whip: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(6), two = cue(6, 'two');
  return <W t={t} mood={mixMood(MOODS.day, MOODS.storm, 0.55)} keys={[key(s, shot([0.3, 1.9, 2.6], 2.8, 15, -14)), key(two - 0.1, shot([-0.5, 1.5, 1.4], 4.8, -20, 6))]} glide={0.9}>
    <Deck t={t} />
    <Person look={COOK} pose={{ expr: 'angry', armF: kfArm(t, [[s, [20, 10]], [s + 0.6, [150, 10]]]), blink: blink(t, 1) }} at={[0.3, 0, 2.6]} />
    {t > two - 0.1 && [-1.5, -0.6].map((x, i) => <Person key={i} look={[S4, S5][i]} pose={{ expr: 'scared', sweat: 1, blink: blink(t, 5 + i), armF: [15, 30], squash: Math.max(0, Math.sin((t - two) * 8)) * 0.15 }} at={[x, 0, 0.8 - i * 0.3]} />)}
    <Crate at={[2.0, 0, 1.0]} /><Sign text="FRESH BEEF" at={[2.0, 0.5, 1.46]} w={0.7} h={0.26} />
  </W>;
};

// 07 "Instead, he had it served every day at his own table. The officers ate it. The sailors could take some, or none at all."
export const Table1: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(7), off = cue(7, 'officers'), sail = cue(7, 'sailors');
  const bite = (k: number) => kfArm(t, [[s, [40, 60]], ...Array.from({ length: 8 }, (_, i) => [s + 0.6 + i * 0.9 + k, (i % 2 ? [40, 60] : [95, 70]) as [number, number]] as [number, [number, number]])], 0.25);
  return <W t={t} mood={MOODS.inside} keys={[key(s, shot([0, 1.4, -0.4], 4.8, 0, 14)), key(off - 0.2, shot([0, 1.65, -0.7], 2.9, 18, 8)), key(sail - 0.3, shot([5.1, 1.6, 0.9], 3.4, -90, 4))]} glide={0.9} post={{ aperture: 0.04 }}>
    <CabinRoom />
    <Lantern at={[0, 2.6, 0.2]} />
    <Table at={[0, 0, 0]} w={3.4} d={1.4} cloth="#efe6d0" />
    {[-1, 0, 1].map((x) => <Plate key={x} at={[x * 1.0, 1.07, 0.35]} />)}
    <Person look={COOK} pose={{ expr: 'happy', armF: bite(0), hold: 'spoon', blink: blink(t, 1) }} at={[0, 0, -0.9]} h={2.0} />
    <Person look={OFFICER} pose={{ expr: 'happy', armF: bite(0.3), hold: 'spoon', blink: blink(t, 2), face: -1 }} at={[-1.3, 0, -0.85]} h={2.0} />
    <Person look={OFFICER2} pose={{ expr: 'happy', armF: bite(0.6), hold: 'spoon', blink: blink(t, 3) }} at={[1.3, 0, -0.85]} h={2.0} />
    {t > sail - 0.3 && <>
      <Person look={S1} pose={{ expr: 'sly', blink: blink(t, 4), face: -1, lean: -10 }} at={[4.9, 0, 0.6]} />
      <Person look={S2} pose={{ expr: 'calm', blink: blink(t, 5), face: -1 }} at={[5.6, 0, 1.3]} />
    </>}
  </W>;
};

// 08 "So every day, the sailors watched the officers eat it."
export const Watching: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(8), wa = cue(8, 'watched');
  const peek = (k: number) => kf(t, [[s, 0.8], [wa - 0.2 + k * 0.15, 1]], 0.35);
  return <W t={t} mood={MOODS.inside} keys={[key(s, shot([5.3, 1.5, 0.9], 3.8, -90, 2)), key(s + 2.2, shot([5.3, 1.6, 0.9], 3.0, -84, 2))]} glide={2} post={{ aperture: 0.03 }}>
    <CabinRoom />
    <Lantern at={[0, 2.6, 0.2]} />
    <Table at={[0, 0, 0]} w={3.4} d={1.4} cloth="#efe6d0" />
    {[S1, S3, S4, S5].map((l, i) => <Person key={i} look={l} pose={{ expr: i === 1 ? 'sad' : 'sly', look: -1, blink: blink(t, i), face: -1, lean: -6 }} at={[5.1 + (i % 2) * 0.6, -1.9 + peek(i) * (1.9 - (i > 1 ? 0.25 : 0)), 0.3 + i * 0.42]} />)}
  </W>;
};

// 09 "Within a week, the men wanted it so badly, Cook had to put the whole ship on a ration."
export const Rush: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(9), bad = cue(9, 'badly'), ra = cue(9, 'ration');
  const crowd = [S1, S2, S3, S4, S5, S2, S1];
  return <W t={t} keys={[key(s, shot([0, 1.3, -0.2], 3.2, 0, 32)), key(bad, shot([0, 1.2, 0], 7, 10, 24)), key(ra - 0.2, shot([1.3, 1.75, 2.6], 2.8, 15, 5))]} glide={0.8}>
    <Deck t={t} />
    <Barrel at={[0, 0, -0.4]} open />
    {crowd.map((l, i) => { const a = (i / crowd.length) * Math.PI * 1.1 + 0.9; const r = 1.6 - Math.min(1, Math.max(0, (t - s) / 2.2)) * 0.5;
      return <Person key={i} look={l} pose={{ expr: 'happy', hold: 'bowl', armF: [70, -10], walk: (t - s) * 2 + i, step: t < bad ? 1 : 0.3, blink: blink(t, i) }} at={[Math.cos(a) * r * 1.3, 0, -0.4 + Math.sin(a) * r]} h={2.0} />; })}
    {t > ra - 0.5 && <Person look={COOK} pose={{ expr: 'shock', hold: 'paper', armF: [100, 0], blink: blink(t, 1) }} at={[1.4, 0, 2.6]} />}
  </W>;
};

// 10 "He wrote down why. The moment sailors see their bosses value something, it becomes the finest stuff in the world."
export const Journal: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(10), fin = cue(10, 'finest');
  const write = kfArm(t, [[s, [70, 40]], ...Array.from({ length: 10 }, (_, i) => [s + 0.3 + i * 0.35, (i % 2 ? [75, 35] : [68, 48]) as [number, number]] as [number, [number, number]])], 0.15);
  return <W t={t} mood={MOODS.night} keys={[key(s, shot([0, 1.4, -0.4], 3.6, 0, 14)), key(fin - 0.4, shot([0, 1.75, -0.8], 2.4, -10, 4))]} glide={1.6}>
    <CabinRoom night />
    <Lantern at={[0.9, 2.4, 0.4]} />
    <Table at={[0, 0, 0]} w={2.2} d={1.2} />
    <Sign text="13 April 1769" at={[0.0, 1.08, 0.2]} w={0.5} h={0.34} tilt={-Math.PI / 2} bg="#f3e9cc" />
    <Person look={COOK} pose={{ expr: t > fin ? 'smug' : 'calm', armF: write, hold: 'none', look: 0.5, lookY: 1, blink: blink(t, 1) }} at={[0, 0, -0.8]} />
  </W>;
};

// 11 "And on the whole voyage, not one death was put down to scurvy."
export const Twist: React.FC<{ t: number }> = ({ t }) => {
  const s = ps(11);
  return <W t={t} mood={MOODS.golden} keys={[key(s, shot([0, 1.5, 1.0], 4.6, 0, 8)), key(s + 3.6, shot([0, 3, 0], 24, 30, 16, 40))]} glide={3.6} post={{ aperture: 0.02 }}>
    <Deck t={t} />
    <Barrel at={[1.9, 0, 1.4]} open />
    {[S1, S2, S3, S4].map((l, i) => <Person key={i} look={l} pose={{ expr: 'happy', hold: 'bowl', armF: [70, -10], blink: blink(t, i), bob: Math.abs(Math.sin(t * 3 + i)) * 8 }} at={[-1.6 + i * 1.0, 0, 1.6 - (i % 2) * 0.8]} />)}
    <Person look={COOK} pose={{ expr: 'wink', blink: 0 }} at={[0.4, 0, -1.2]} />
  </W>;
};

/** the shot list: [shot, start second]. A shot runs until the next one starts. */
export const SHOTS: [React.FC<{ t: number }>, number][] = [
  [Hook, 0], [Voyage, ps(2) - 0.05], [Sick, cue(2, 'your') - 0.08], [Barrels, ps(3) - 0.05], [Sniff, ps(4) - 0.05],
  [Whip, ps(6) - 0.05], [Table1, ps(7) - 0.05], [Watching, ps(8) - 0.05], [Rush, ps(9) - 0.05], [Journal, ps(10) - 0.05], [Twist, ps(11) - 0.05],
];
export const LAST = pe(11);
