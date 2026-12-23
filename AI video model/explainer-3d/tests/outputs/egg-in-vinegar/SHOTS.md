# AI route shot plan

Short: 23.53 s, 7 shots, 4 frame dissolves, 22 captions.
Estimated video cost: about 448 credits at 64 per 4 s shot, plus re-rolls.
Check your own tool's price first; nothing here spends anything.

## Order of work
1. prompts/hero.txt in any image model. Save the one you like as keyframes/hero.png. Every later step uses it.
2. prompts/k1.txt ... k7.txt in the same image model, with hero.png attached each time.
   Save as keyframes/k1.png ... Check each one: the same egg, the same set, nothing extra in frame.
3. prompts/m1.txt ... in an image-to-video model: start frame = the keyframe, reference image = hero.png.
   Save as shots/s1.mp4 ... Watch each: it must move the whole time, and the set must not change.
4. python S/sound.py <job> --plan <job>/ai/plan.json --out mix-ai.wav
5. python S/compose.py <job> --shots <job>/ai/shots

| Shot | On the word | Seconds on screen | Clip to make | Line | Keyframe prompt | Motion prompt | Save as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | If | 2.9 | 4 s | If you leave an egg in vinegar for two days, | prompts/k1.txt | prompts/m1.txt | shots/s1.mp4 |
| 2 | its shell | 3.8 | 4 s | its shell disappears and the egg turns soft and see-through. | prompts/k2.txt | prompts/m2.txt | shots/s2.mp4 |
| 3 | Now | 3.9 | 4 s | Now, this is because the acid in vinegar dissolves the shell, | prompts/k3.txt | prompts/m3.txt | shots/s3.mp4 |
| 4 | fizzing | 3.3 | 4 s | fizzing it away as tiny bubbles of carbon dioxide. | prompts/k4.txt | prompts/m4.txt | shots/s4.mp4 |
| 5 | Then | 3.6 | 4 s | Then water slips in through the thin skin left behind, | prompts/k5.txt | prompts/m5.txt | shots/s5.mp4 |
| 6 | so the egg | 3.0 | 4 s | so the egg swells bigger than when it started. | prompts/k6.txt | prompts/m6.txt | shots/s6.mp4 |
| 7 | But | 3.0 | 4 s | But drop it from too high, and it bursts. | prompts/k7.txt | prompts/m7.txt | shots/s7.mp4 |

## Checks
- WARN pace: 7 shots, longest 3.9 s; split these into two angles: s2 3.8s, s3 3.9s, s4 3.3s, s5 3.6s, s6 3.0s (reviewers marked down a slow middle; the measured style changes angle every 1.5 to 2.8 s)
- PASS payoff: shot 1 shows "see-through"
