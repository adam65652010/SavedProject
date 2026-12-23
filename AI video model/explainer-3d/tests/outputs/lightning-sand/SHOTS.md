# AI route shot plan

Short: 23.53 s, 7 shots, 4 frame dissolves, 21 captions.
Estimated video cost: about 480 credits at 64 per 4 s shot, plus re-rolls.
Check your own tool's price first; nothing here spends anything.

## Order of work
1. prompts/hero.txt in any image model. Save the one you like as keyframes/hero.png. Every later step uses it.
2. prompts/k1.txt ... k7.txt in the same image model, with hero.png attached each time.
   Save as keyframes/k1.png ... Check each one: the same glass tube, the same set, nothing extra in frame.
3. prompts/m1.txt ... in an image-to-video model: start frame = the keyframe, reference image = hero.png.
   Save as shots/s1.mp4 ... Watch each: it must move the whole time, and the set must not change.
4. python S/sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav
5. python S/compose.py <job> --shots <job>/ai/shots

| Shot | On the word | Seconds on screen | Clip to make | Line | Keyframe prompt | Motion prompt | Save as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | If | 4.2 | 4 s | If lightning hits sand, it turns the sand into a tube of glass | prompts/k1.txt | prompts/m1.txt | shots/s1.mp4 |
| 2 | buried | 1.2 | 4 s | buried underground. | prompts/k2.txt | prompts/m2.txt | shots/s2.mp4 |
| 3 | Now | 5.8 | 6 s | Now, this is because the bolt is about five times hotter than the surface of the sun, | prompts/k3.txt | prompts/m3.txt | shots/s3.mp4 |
| 4 | and it melts | 3.8 | 4 s | and it melts the sand along its path in a split second. | prompts/k4.txt | prompts/m4.txt | shots/s4.mp4 |
| 5 | The glass | 2.4 | 4 s | The glass cools around the hot gas, | prompts/k5.txt | prompts/m5.txt | shots/s5.mp4 |
| 6 | so the tube | 3.1 | 4 s | so the tube is hollow and branches like roots. | prompts/k6.txt | prompts/m6.txt | shots/s6.mp4 |
| 7 | But | 2.9 | 4 s | But dig one up, and it crumbles easily. | prompts/k7.txt | prompts/m7.txt | shots/s7.mp4 |

## Checks
- WARN pace: 7 shots, longest 5.8 s; split these into two angles: s1 4.2s, s3 5.8s, s4 3.8s, s6 3.1s (reviewers marked down a slow middle; the measured style changes angle every 1.5 to 2.8 s)
- PASS payoff: shot 1 shows "glass"
