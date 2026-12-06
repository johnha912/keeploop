"""evaluate.py - judged-copy example: a score from a judge, made usable by keeploop.

The workspace's config.json holds a short piece of product copy (headline, body,
call to action). A judge reads it and answers K yes/no questions (CRITERIA below).
One judge call is noisy: ask the same judge twice and some answers flip. So this
scorer asks it SAMPLES times and prints the share of YES answers over all
SAMPLES x K answers: one number from 0 to 1, higher is better.

The judge here is judge_stub.py, an offline stand-in with deliberate noise, so the
example runs with no AI and no key. REPLACE JUDGE_CMD with your own judge: any
command that reads the prompt on stdin and prints one line per criterion,
`<number>: YES` or `<number>: NO`. Prefer a model from a different family than
the one that writes the copy (a judge grading its own family's work is lenient).

keeploop adds no judge call of its own: every measurement is SAMPLES judge calls,
made by this file. Humans only: the loop may never edit this file.

Usage:  python evaluate.py <workspace-dir>
Exit:   0 and prints the score; 2 if the copy is missing or the judge's reply cannot be
        read (a crash the loop records, never a silent zero).
"""

import json
import re
import subprocess
import sys
from pathlib import Path

# REPLACE with your judge command (argv list, no shell). It gets the prompt on stdin.
JUDGE_CMD = [sys.executable, str(Path(__file__).with_name("judge_stub.py"))]
SAMPLES = 3          # N: judge calls per measurement. More samples, less noise, more cost.
TIMEOUT_S = 120      # per judge call

CRITERIA = [         # K binary questions; each must be answerable from the copy alone
    "The headline is under 10 words.",
    "The copy states a price.",
    "The copy gives one concrete, checkable detail (a number, a place, a material).",
    "The call to action is one short, clear instruction.",
    "The copy avoids hype words (amazing, best ever, revolutionary, unbelievable).",
    "The whole copy is under 60 words.",
]


def prompt(copy: dict) -> str:
    text = f"{copy.get('headline', '')}\n{copy.get('body', '')}\n{copy.get('cta', '')}".strip()
    questions = "\n".join(f"{i}. {q}" for i, q in enumerate(CRITERIA, 1))
    return ("You are a strict copy reviewer. Answer each question about the copy below with "
            "YES or NO only, one line each, as `<number>: YES` or `<number>: NO`.\n\n"
            f"Questions:\n{questions}\n\n--- COPY ---\n{text}\n--- END ---\n")


def judge_once(text: str) -> list[bool]:
    proc = subprocess.run(JUDGE_CMD, input=text, capture_output=True, text=True,
                          encoding="utf-8", timeout=TIMEOUT_S)
    if proc.returncode != 0:
        raise ValueError(f"judge exited {proc.returncode}: {proc.stderr.strip()[-200:]}")
    answers = dict(re.findall(r"^\s*(\d+)\s*[:.)]\s*(YES|NO)\b", proc.stdout, re.M | re.I))
    missing = [i for i in range(1, len(CRITERIA) + 1) if str(i) not in answers]
    if missing:
        raise ValueError(f"judge reply has no YES/NO for question(s) {missing}: {proc.stdout[:120]!r}")
    return [answers[str(i)].upper() == "YES" for i in range(1, len(CRITERIA) + 1)]


def score(workspace: Path) -> float:
    path = workspace / "config.json"
    if not path.is_file():
        raise ValueError(f"no copy to judge: {path} is missing")
    copy = json.loads(path.read_text(encoding="utf-8"))
    if not str(copy.get("headline", "")).strip() or not str(copy.get("body", "")).strip():
        raise ValueError("the copy needs a headline and a body")
    text = prompt(copy)
    yes = sum(sum(judge_once(text)) for _ in range(SAMPLES))
    return yes / (SAMPLES * len(CRITERIA))


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python evaluate.py <workspace-dir>", file=sys.stderr)
        return 2
    try:
        print(f"{score(Path(sys.argv[1])):.6f}")
    except (ValueError, OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        print(f"judged-copy: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
