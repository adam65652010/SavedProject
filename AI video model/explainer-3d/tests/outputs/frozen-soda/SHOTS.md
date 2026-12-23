# AI route shot plan

Short: 24.23 s, 7 shots, 4 frame dissolves, 23 captions.
Estimated video cost: about 480 credits at 64 per 4 s shot, plus re-rolls.
Check your own tool's price first; nothing here spends anything.

## Order of work
1. prompts/hero.txt in any image model. Save the one you like as keyframes/hero.png. Every later step uses it.
2. prompts/k1.txt ... k7.txt in the same image model, with hero.png attached each time.
   Save as keyframes/k1.png ... Check each one: the same soda can, the same set, nothing extra in frame.
3. prompts/m1.txt ... in an image-to-video model: start frame = the keyframe, reference image = hero.png.
   Save as shots/s1.mp4 ... Watch each: it must move the whole time, and the set must not change.
4. python S/sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav
5. python S/compose.py <job> --shots <job>/ai/shots

| Shot | On the word | Seconds on screen | Clip to make | Line | Keyframe prompt | Motion prompt | Save as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | If | 3.9 | 4 s | If you leave a can of soda in the freezer, it can burst | prompts/k1.txt | prompts/m1.txt | shots/s1.mp4 |
| 2 | and spray | 2.3 | 4 s | and spray frozen slush everywhere. | prompts/k2.txt | prompts/m2.txt | shots/s2.mp4 |
| 3 | Now | 6.2 | 6 s | Now, this is because the water in the soda takes up about a tenth more room as it freezes. | prompts/k3.txt | prompts/m3.txt | shots/s3.mp4 |
| 4 | That squeezes | 2.8 | 4 s | That squeezes the fizz out of the drink, | prompts/k4.txt | prompts/m4.txt | shots/s4.mp4 |
| 5 | and the gas | 3.0 | 4 s | and the gas pushes on the can from inside | prompts/k5.txt | prompts/m5.txt | shots/s5.mp4 |
| 6 | until | 2.3 | 4 s | until the metal bulges and splits. | prompts/k6.txt | prompts/m6.txt | shots/s6.mp4 |
| 7 | But | 3.8 | 4 s | But sugar slows the freezing, so it's easy to forget. | prompts/k7.txt | prompts/m7.txt | shots/s7.mp4 |

## Checks
- WARN pace: 7 shots, longest 6.2 s; split these into two angles: s1 3.9s, s3 6.2s, s7 3.8s (reviewers marked down a slow middle; the measured style changes angle every 1.5 to 2.8 s)
- PASS payoff: shot 1 shows "burst"
