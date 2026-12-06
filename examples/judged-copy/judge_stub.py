"""judge_stub.py - an offline stand-in for an AI judge (judged-copy example).

Reads evaluate.py's prompt on stdin and answers each question with simple text checks,
then flips each answer with probability FLIP, as a real judge sometimes answers the
same question differently on the same text. Stdlib only, no network, no key.
Replace it: evaluate.py's JUDGE_CMD names the command that judges.

KEEPLOOP_DEMO_SEED (optional) makes the flips repeatable: each call adds a counter
kept in KEEPLOOP_DEMO_STATE (a file path) to the seed.
"""

import os
import random
import re
import sys
from pathlib import Path

FLIP = 0.15
HYPE = ("amazing", "best ever", "revolutionary", "unbelievable", "incredible")
VERBS = ("order", "reply", "message", "buy", "book", "call", "dm", "text", "pick", "reserve", "visit")


def checks(copy: str) -> list[bool]:
    lines = copy.splitlines()
    headline = lines[0] if lines else ""
    cta = lines[-1] if len(lines) > 1 else ""
    words = len(copy.split())
    return [
        len(headline.split()) < 10,
        bool(re.search(r"[$€£]\s?\d|\d+\s?(dollars|usd|eur)", copy, re.I)),
        bool(re.search(r"\d", copy.replace(cta, ""))) and len(copy) > 40,
        bool(cta) and len(cta.split()) <= 8 and cta.split()[0].lower().strip(".,!") in VERBS,
        not any(h in copy.lower() for h in HYPE),
        words < 60,
    ]


def rng() -> random.Random:
    seed = os.environ.get("KEEPLOOP_DEMO_SEED")
    if seed is None:
        return random.Random()
    state = Path(os.environ.get("KEEPLOOP_DEMO_STATE") or Path(__file__).with_name(".judge_calls"))
    n = int(state.read_text()) if state.exists() else 0
    state.write_text(str(n + 1))
    return random.Random(f"{seed}:{n}")


def main() -> int:
    text = sys.stdin.read()
    m = re.search(r"--- COPY ---\n(.*?)\n--- END ---", text, re.S)
    if not m:
        print("no copy found", file=sys.stderr)
        return 2
    r = rng()
    for i, ok in enumerate(checks(m.group(1).strip()), 1):
        print(f"{i}: {'YES' if ok != (r.random() < FLIP) else 'NO'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
