# program.md - the charter (judged-copy example, edit me, human)

## Mission

Raise the share of YES answers a judge gives to the product copy in `config.json`
(headline, body, call to action). The judge is asked 3 times per measurement and
still disagrees with itself sometimes: a change that beats the best by less than
the measured noise is not evidence. Keep only what clears the keep bar.

## Hypotheses to test

- A headline under 10 words is read more often.
- Stating the price removes the first question buyers ask.

## The experiment contract

1. **Hypothesis first.** Every cycle starts as a card in labelled lines (HYPOTHESIS,
   ALTERNATIVES, CHANGE, EXPECT, REJECT IF, MISSING). No card, no cycle.
2. **The judge's score is the truth, measured against its own noise.** Keep a change
   only if it beats the best by more than the keep bar in `team.yaml` and the confirm
   re-run agrees.
3. **The evaluation is sacred.** Only `config.json` in the workspace may change. Never
   edit `evaluate.py`, `judge_stub.py` or the questions they ask.
4. **Never invent facts.** A price, a size or a material in the copy must be true; the
   human supplies it.
