#!/usr/bin/env python3
"""Check a script against the result-first formula before anything is voiced or built.

  python scripts/check_script.py explainer-shorts/grape/script.txt

The formula (references/script-formula.md): the strange result first, stated as fact; "Now, this is
because" and the mechanism; one escalation; one "But" turn near the end; a flat last line. 60 to 70
words, no question, no "I", no call to action. Prints PASS / WARN / FAIL lines and exits 1 on any FAIL.
Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import norm, say, sentences, tokens  # noqa: E402

CTA = re.compile(r"\b(subscribe|follow (me|for)|comment|like (and|this)|link in|check out|smash|hit the)\b", re.I)


def check(text: str) -> list:
    res = []

    def add(level, name, msg):
        res.append((level, name, msg))
    words = tokens(text)
    n = len(words)
    sents = sentences(text)
    lvl = "PASS" if 60 <= n <= 70 else ("WARN" if 50 <= n <= 80 else "FAIL")
    add(lvl, "length", f"{n} words, about {n / 190 * 60:.0f} s at 190 words a minute (target 60 to 70 words)")
    if not sents:
        add("FAIL", "sentences", "no sentences found")
        return res
    first = sents[0]
    fw = len(tokens(first))
    add("FAIL" if first.rstrip().endswith("?") else "PASS", "result first",
        "the first sentence is a question; state the result as fact" if first.rstrip().endswith("?")
        else f"first sentence states the result ({fw} words)")
    add("PASS" if 10 <= fw <= 20 else "WARN", "first length", f"{fw} words (measured 13 to 15; 10 to 20 passes)")
    me = [w for w in tokens(first) if norm(w) in ("i", "im", "my", "me", "ive")]
    add("WARN" if me else "PASS", "narrator", "first sentence uses I or my; the narrator never appears" if me
        else "no I or my in the opening")
    second = sents[1] if len(sents) > 1 else ""
    add("PASS" if re.match(r"\s*now,?\s+this is because", second, re.I) else "WARN", "because",
        "second sentence opens \"Now, this is because\"" if re.match(r"\s*now,?\s+this is because", second, re.I)
        else "second sentence should open \"Now, this is because\" (or another plain why)")
    buts = [i for i, s in enumerate(sents) if re.match(r"\s*but\b", s, re.I)]
    ok_but = len(buts) == 1 and buts[0] >= len(sents) // 2
    add("PASS" if ok_but else "WARN", "but turn",
        "one \"But\" turn in the back half" if ok_but else f"found {len(buts)} sentences starting with But; want one, late")
    qs = [s for s in sents if s.rstrip().endswith("?")]
    add("WARN" if qs else "PASS", "questions", f"{len(qs)} questions (the style uses none)")
    cta = CTA.search(text)
    add("FAIL" if cta else "PASS", "no CTA", f"call to action found: \"{cta.group(0)}\"" if cta else "no call to action")
    digits = re.findall(r"\d", text)
    add("WARN" if digits else "PASS", "numbers", "write numbers as words so the voice reads them right" if digits
        else "numbers written as words")
    dash = "\u2014" in text or "\u2013" in text
    add("FAIL" if dash else "PASS", "dashes", "remove the long dash" if dash else "no long dashes")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", type=Path)
    a = ap.parse_args(argv)
    text = a.script.read_text(encoding="utf-8")
    res = check(text)
    say("First sentence: " + (sentences(text)[0] if sentences(text) else ""))
    for lvl, name, msg in res:
        say(f"{lvl:5s} {name:13s} {msg}")
    bad = any(r[0] == "FAIL" for r in res)
    say("VERDICT: " + ("FAIL, fix the FAIL lines" if bad else "ready to voice"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
