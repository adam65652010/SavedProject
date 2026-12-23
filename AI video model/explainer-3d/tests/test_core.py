"""Unit tests for the parts that do not need Blender: planning, captions, dissolve maths, voice timing,
the script checker, the AI route shot plan and prompts, the review (score parser, control test,
baseline) and the compose filter. Run: python -m unittest discover -s tests"""
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import ai_plan  # noqa: E402
import check_script  # noqa: E402
import compose  # noqa: E402
import plan  # noqa: E402
import review  # noqa: E402
import sound  # noqa: E402
import voice  # noqa: E402

GRAPE = ROOT / "scenes" / "grape"


def words_of(text, wps=3.2):
    out, t = [], 0.0
    for w in text.split():
        out.append({"w": w, "s": round(t, 3), "e": round(t + 0.8 / wps, 3)})
        t += 1 / wps
    return out


class TestPlan(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((GRAPE / "scene.json").read_text(encoding="utf-8"))
        self.words = json.loads((GRAPE / "words.json").read_text(encoding="utf-8"))
        self.plan = plan.build_plan(self.scene, self.words)

    def test_grape_plan(self):
        self.assertEqual(self.plan["frames"], 603)
        self.assertEqual(len(self.plan["shots"]), 10)
        self.assertEqual(self.plan["shots"][0]["start"], 0)
        starts = [s["start"] for s in self.plan["shots"]]
        self.assertEqual(starts, sorted(starts))
        self.assertFalse([c for c in self.plan["checks"] if c[0] == "FAIL"])

    def test_repeated_cue_resolves_in_order(self):
        # "grape" is said twice; the 5th shot must land on the second one (after "Now")
        s5 = self.plan["shots"][4]
        self.assertEqual(s5["cue"], "grape")
        self.assertGreater(s5["start"], self.plan["shots"][3]["start"])
        self.assertEqual(s5["start"], round(self.words[s5["cue_word"]]["s"] * 30) - plan.LEAD)

    def test_crash_frame(self):
        s7 = self.plan["shots"][6]
        self.assertIn("crash_frame", s7)
        self.assertTrue(s7["start"] < s7["crash_frame"] < s7["end"])

    def test_missing_cue_raises(self):
        with self.assertRaises(ValueError):
            plan.resolve_shots([{"cue": "If"}, {"cue": "banana"}], self.words)

    def test_captions(self):
        caps = self.plan["captions"]
        self.assertEqual(caps[0][0], 0)
        self.assertTrue(all(1 <= len(t.split()) <= 5 for _, t in caps))
        self.assertFalse(any(t.split()[-1].lower() in ("a", "the", "of") for _, t in caps))
        self.assertIn("cut almost in half", [t for _, t in caps])

    def test_segments_keep_length(self):
        for d in (4, 5, 9):
            segs = plan.segments(self.plan["shots"], self.plan["frames"], d)
            total = sum(s["length"] for s in segs) - d * (len(segs) - 1)
            self.assertEqual(total, self.plan["frames"])
            # each dissolve is centred on the cut
            for prev, s, cut in zip(segs, segs[1:], self.plan["shots"][1:]):
                self.assertEqual(s["offset"], cut["start"] - d // 2)

    def test_unknown_device_fails(self):
        bad = dict(self.scene, shots=[dict(self.scene["shots"][0], show=["laser"])] + self.scene["shots"][1:])
        p = plan.build_plan(bad, self.words)
        self.assertTrue(any(c[0] == "FAIL" and c[1] == "show" for c in p["checks"]))


class TestVoice(unittest.TestCase):
    def test_tighten(self):
        w = [{"w": "a", "s": 0.0, "e": 0.3}, {"w": "b", "s": 1.3, "e": 1.6}, {"w": "c", "s": 1.7, "e": 2.0}]
        segs, out = voice.tighten_segments(w, 0.3)
        self.assertAlmostEqual(out[1]["s"] - out[0]["e"], 0.3, places=3)
        self.assertAlmostEqual(out[2]["s"] - out[1]["e"], 0.1, places=3)
        self.assertEqual(len(segs), 2)

    def test_align_uses_script_spelling(self):
        heard = [{"w": "If", "s": 0.0, "e": 0.1}, {"w": "you", "s": 0.15, "e": 0.25},
                 {"w": "microwave", "s": 0.3, "e": 0.8}, {"w": "grape", "s": 1.0, "e": 1.3}]
        out = voice.align(["If", "you", "microwave", "a", "grape"], heard)
        self.assertEqual([w["w"] for w in out], ["If", "you", "microwave", "a", "grape"])
        self.assertTrue(0.8 <= out[3]["s"] <= out[3]["e"] <= 1.0)
        self.assertEqual(out[4]["s"], 1.0)

    def test_estimate_spans_speech(self):
        out = voice.estimate(["one", "two", "three"], [(0.0, 1.0), (1.5, 2.5)])
        self.assertEqual(out[0]["s"], 0.0)
        self.assertLessEqual(out[-1]["e"], 2.5)
        self.assertTrue(all(a["s"] <= b["s"] for a, b in zip(out, out[1:])))


class TestScript(unittest.TestCase):
    def test_grape_passes(self):
        res = check_script.check((GRAPE / "script.txt").read_text(encoding="utf-8"))
        self.assertFalse([r for r in res if r[0] == "FAIL"])

    def test_question_hook_fails(self):
        res = check_script.check("What happens if you microwave a grape? " + "word " * 60)
        self.assertTrue(any(r[0] == "FAIL" and r[1] == "result first" for r in res))

    def test_long_dash_fails(self):
        res = check_script.check("A grape turns into plasma \u2014 fast. " + "word " * 60)
        self.assertTrue(any(r[0] == "FAIL" and r[1] == "dashes" for r in res))

    def test_cta_fails(self):
        res = check_script.check("A grape turns into plasma. " + "word " * 55 + "Subscribe for more.")
        self.assertTrue(any(r[0] == "FAIL" and r[1] == "no CTA" for r in res))


class TestReviewAndCompose(unittest.TestCase):
    def test_parse_scores(self):
        txt = ("1. STYLE MATCH (0 to 10): 4\n2. SURVIVES THE FEED (0 to 10): **5**\n3. RENDER QUALITY: 3/10\n"
               "4. CLARITY (0 to 10): 5\n...\n8. No, it reads as a cheaper imitation.")
        s = review.parse_scores(txt)
        self.assertEqual((s["style_match"], s["survives_the_feed"], s["render_quality"], s["clarity"]), (4, 5, 3, 5))
        self.assertEqual(s["verdict"], "no")

    def test_caption_windows_and_filter(self):
        caps = compose.caption_windows([[0, "If you"], [10, "microwave"], [25, "a grape"]], 40)
        self.assertEqual(caps, [(0, 10, "If you"), (10, 25, "microwave"), (25, 40, "a grape")])
        shots = [{"name": "s1", "start": 0, "end": 20}, {"name": "s2", "start": 20, "end": 40}]
        segs = plan.segments(shots, 40, 5)
        g = compose.build_filter(segs, caps, 5, "f.ttf", "captions")
        self.assertEqual(g.count("xfade="), 1)
        self.assertEqual(g.count("drawtext="), 3)
        self.assertIn("h*0.78", g)

    def test_sound_events(self):
        scene = json.loads((GRAPE / "scene.json").read_text(encoding="utf-8"))
        words = json.loads((GRAPE / "words.json").read_text(encoding="utf-8"))
        p = plan.build_plan(scene, words)
        ev = sound.events(p, scene, words)
        self.assertEqual(sum(1 for e in ev if e[0] == "hit"), 1)
        self.assertGreaterEqual(sum(1 for e in ev if e[0] == "whoosh"), 9)


class TestAIRoute(unittest.TestCase):
    def setUp(self):
        self.ai = json.loads((GRAPE / "ai.json").read_text(encoding="utf-8"))
        self.words = json.loads((GRAPE / "words.json").read_text(encoding="utf-8"))
        self.plan = ai_plan.build(self.ai, self.words)

    def test_grape_shot_plan(self):
        p = self.plan
        self.assertEqual(len(p["shots"]), 6)
        self.assertEqual([s["start"] for s in p["shots"]], [0, 94, 160, 315, 426, 501])
        self.assertEqual(p["shots"][-1]["end"], p["frames"])
        self.assertEqual(p["dissolve"], 4)
        self.assertTrue(380 <= p["credits"] <= 420)          # we spent about 400
        self.assertFalse([c for c in p["checks"] if c[0] == "FAIL"])
        self.assertTrue(any(c[1] == "payoff" and c[0] == "PASS" for c in p["checks"]))
        self.assertTrue(p["shots"][1]["line"].startswith("it spits out"))

    def test_shrimp_example_plans_and_documents_its_cost(self):
        shrimp = ROOT / "scenes" / "shrimp"
        ai = json.loads((shrimp / "ai.json").read_text(encoding="utf-8"))
        words = json.loads((shrimp / "words.json").read_text(encoding="utf-8"))
        p = ai_plan.build(ai, words)
        self.assertEqual(len(p["shots"]), 7)
        self.assertFalse([c for c in p["checks"] if c[0] == "FAIL"])
        self.assertTrue(any(c[1] == "payoff" and c[0] == "PASS" for c in p["checks"]))
        self.assertEqual(p["credits"], 464)                   # the same as the real spend in cost.md
        pr = ai_plan.prompts(ai, p)
        self.assertIn("Exactly one shrimp", pr["k1.txt"])
        for f in ("script.txt", "prompts-used.md", "cost.md"):
            self.assertTrue((shrimp / f).exists(), f)
        self.assertIn("464", (shrimp / "cost.md").read_text(encoding="utf-8"))

    def test_prompts_lock_subject_and_set(self):
        pr = ai_plan.prompts(self.ai, self.plan)
        self.assertEqual(len(pr), 1 + 2 * 6)
        for i in range(1, 7):
            self.assertIn("keyframes/hero.png", pr[f"k{i}.txt"])
            self.assertIn("Exactly one grape", pr[f"k{i}.txt"])
            self.assertIn("perforated dot grille", pr[f"m{i}.txt"])
            self.assertIn(f"keyframes/k{i}.png", pr[f"m{i}.txt"])
            self.assertIn("Camera:", pr[f"m{i}.txt"])
        self.assertNotIn("—", "".join(pr.values()))

    def test_still_camera_fails_and_zoom_only_warns(self):
        ai = json.loads(json.dumps(self.ai))
        ai["shots"][2]["camera"] = "static"
        ai["shots"][3]["camera"] = "slow zoom in"
        c = ai_plan.build(ai, self.words)["checks"]
        self.assertTrue(any(x[0] == "FAIL" and x[1] == "shot 3" for x in c))
        self.assertTrue(any(x[0] == "WARN" and x[1] == "shot 4" for x in c))

    def test_late_payoff_warns(self):
        ai = json.loads(json.dumps(self.ai))
        ai["shots"][0]["picture"] = "A grape on a plate in a teal microwave."
        ai["shots"][0]["motion"] = "The turntable carries the grape slowly round the plate."
        c = ai_plan.build(ai, self.words)["checks"]
        self.assertTrue(any(x[0] == "WARN" and x[1] == "payoff" for x in c))

    def test_starter_one_shot_per_sentence(self):
        st = ai_plan.starter((GRAPE / "script.txt").read_text(encoding="utf-8"))
        self.assertEqual(len(st["shots"]), 4)
        self.assertEqual(st["shots"][1]["cue"], "Now this")

    def test_shot_head_stretches_and_zooms(self):
        h = compose.shot_head(0, {"length": 155}, clip_s=5.0)
        self.assertIn("setpts=1.0333*(PTS-STARTPTS)", h)       # 5.17 s needed from a 5 s clip
        h = compose.shot_head(1, {"length": 60}, clip_s=4.0, skip=1.6, zoom=[1.12, 1.12, 0.85, 0.9])
        self.assertIn("trim=start=1.600", h)
        self.assertIn("setpts=1.0000*", h)
        self.assertIn("zoompan=", h)
        self.assertTrue(h.startswith("[1:v]") and h.endswith("[v1]"))
        segs = plan.segments(self.plan["shots"], self.plan["frames"], 4)
        heads = [compose.shot_head(i, sg, 4.0) for i, sg in enumerate(segs)]
        g = compose.build_filter(segs, [(0, 10, "If you")], 4, "f.ttf", "captions", heads=heads)
        self.assertEqual(g.count("xfade="), 5)
        self.assertIn("duration=0.1333", g)


class TestControlReview(unittest.TestCase):
    def test_assign_puts_controls_first_and_hides_order(self):
        seen = set()
        for seed in range(20):
            a = review.assign(2, random.Random(seed))
            self.assertEqual(sorted(k for _, k, _ in a), ["control", "control", "yours"])
            self.assertEqual([l for l, _, _ in a], ["A", "B", "C"])
            seen.add([l for l, k, _ in a if k == "yours"][0])
        self.assertGreater(len(seen), 1)          # your Short is not always the same letter

    def test_overlap_by_contents(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a.mp4").write_bytes(b"same bytes")
            (d / "b.mp4").write_bytes(b"same bytes")
            (d / "c.mp4").write_bytes(b"other")
            self.assertEqual([p.name for p in review.overlap([d / "a.mp4"], [d / "b.mp4", d / "c.mp4"])], ["b.mp4"])

    def test_baseline_and_headline(self):
        yours = {"style_match": 4, "survives_the_feed": 5, "render_quality": 6, "clarity": 6}
        ctrl = [{"style_match": 5, "survives_the_feed": 5, "render_quality": 6},
                {"style_match": 3, "survives_the_feed": 4, "render_quality": 3}]
        b = review.baseline(yours, ctrl)
        self.assertEqual(b["style_match"]["where"], "inside the real range")
        self.assertNotIn("clarity", b)            # no control scored clarity
        self.assertEqual(review.headline(b), "your Short 4, their real Shorts 3 to 5")
        b = review.baseline({"style_match": 2}, [{"style_match": 5}])
        self.assertEqual(b["style_match"]["where"], "below every real Short")
        self.assertEqual(review.headline(b), "your Short 2, their real Short 5")

    def _round(self, d, answers):
        job = Path(d)
        rnd = job / "review" / "r1"
        rnd.mkdir(parents=True)
        key = {"round": "r1", "candidates": {"A": {"kind": "yours", "file": "v1.mp4"},
                                             "B": {"kind": "control", "file": "real.mp4"}}, "order": ["B", "A"]}
        (job / "review" / "r1-key.json").write_text(json.dumps(key), encoding="utf-8")
        for letter, text in answers.items():
            (rnd / f"answer-{letter}.md").write_text(text, encoding="utf-8")
        return job, rnd

    def test_score_refuses_without_control(self):
        with tempfile.TemporaryDirectory() as d:
            job, rnd = self._round(d, {"A": "1. STYLE MATCH: 4\n8. No."})
            with self.assertRaises(SystemExit):
                review.score(job, rnd)

    def test_score_refuses_round_without_key(self):
        with tempfile.TemporaryDirectory() as d:
            rnd = Path(d) / "review" / "r1"
            rnd.mkdir(parents=True)
            (rnd / "answer.md").write_text("1. STYLE MATCH: 4", encoding="utf-8")
            with self.assertRaises(SystemExit):
                review.score(Path(d), rnd / "answer.md")

    def test_score_reports_against_baseline(self):
        with tempfile.TemporaryDirectory() as d:
            job, rnd = self._round(d, {"A": "1. STYLE MATCH: 4\n3. RENDER QUALITY: 6\n8. No.",
                                       "B": "1. STYLE MATCH: 3\n3. RENDER QUALITY: 3\n8. No."})
            rec = review.score(job, rnd)
            self.assertEqual(rec["headline"], "your Short 4, their real Short 3")
            self.assertEqual(rec["baseline"]["render_quality"]["where"], "above every real Short")
            self.assertTrue((job / "review" / "scores.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
