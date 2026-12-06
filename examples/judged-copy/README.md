# Example: a score from an AI judge (judged-copy)

Some things you want to improve have no test suite: product copy, an email, a
summary. The usual answer is to let an AI judge score them. That works, with one
catch: **a judge is noisy.** Ask the same judge about the same text twice and some
answers flip. A loop that keeps every version that scored higher will keep lucky
draws, not better copy.

This example shows how keeploop makes a judged score usable, with nothing new in
the engine: the same keep law (the noise measured once at the baseline, a keep must
beat best + 2σ, a confirm re-run before a keep) does the work.

## How the score is built: N samples x K yes/no questions

[`evaluate.py`](evaluate.py) sends the copy in `config.json` (headline, body, call
to action) to a judge and asks **K = 6 yes/no questions** (is the headline under
10 words? is there a price? one concrete detail? one clear call to action? no hype
words? under 60 words?). It asks **N = 3 times** (`SAMPLES`) and prints the share
of YES answers over all 18: one number from 0 to 1.

- Yes/no questions are easier for a judge to answer the same way twice than a
  score out of 10, and each one is something you can check yourself.
- More samples, less noise: σ falls roughly as 1/√N. They also cost more (below).

The judge here is [`judge_stub.py`](judge_stub.py), an offline stand-in: simple
text checks, then each answer flipped with probability 0.15, the way a real judge
sometimes changes its mind. **Replace `JUDGE_CMD` in `evaluate.py` with your own
judge**: any command that reads the prompt on stdin and prints `<n>: YES` or
`<n>: NO` per question. Pick a model from a **different family** than the one that
writes the copy; a judge grading its own family's work tends to be lenient. The
same goes for the Auditor (`roles.auditor.vendor`).

## Run it (offline, seconds)

```bash
kl init --example judged-copy /tmp/jc && cd /tmp/jc/kl   # or: python tools/make_sandbox.py examples/judged-copy /tmp/jc
kl doctor                    # how noisy is the judge? (5 measurements, nothing logged)
kl begin                     # the baseline: 5 measurements, sigma from them
kl run --mock --iterations 6 # 6 scripted proposals (mock_script.json)
kl report                    # ends with: is the gain bigger than the noise?
```

## What happened in one run (stub numbers)

These numbers are from the **stub judge**, run in this repo with
`KEEPLOOP_DEMO_SEED=1` (and `KEEPLOOP_DEMO_STATE` pointing at a scratch file), so
they replay exactly; twice from fresh sandboxes, same result. Without the seed the
stub's flips are random and your numbers will differ. They say nothing about any
real judge.

| Cycle | Proposal | Judged | Verdict | Without the stub's noise |
|---|---|---|---|---|
| 0 | baseline | 0.200000 (σ 0.056656, 5 measurements) | | 0.167 |
| 1 | headline under 10 words | 0.388889 | **keep** | 0.167 -> 0.333 |
| 2 | remove the hype words | 0.555556, re-run 0.444444 | discard (re-run below the bar) | 0.333 -> 0.500 |
| 3 | one clear call to action | 0.555556, re-run 0.444444 | discard (re-run below the bar) | 0.333 -> 0.500 |
| 4 | state the price | 0.777778 | **keep** | 0.333 -> 0.833 |
| 5 | exclamation in the headline | 0.666667 | discard (not above the bar) | no change |
| 6 | a concrete detail (size, kiln) | 0.777778 | discard (not above the bar) | no change |

`kl report` ended with: *the gain is 10.2x the noise -> likely real*.

The last column is the stub's own checks with the flips turned off, which a real
judge never gives you; it is here to show what the loop got right and wrong.

- **No lucky draw was kept.** Both keeps were real gains.
- **Two real gains were thrown away** (cycles 2 and 3): each beat the bar once and
  then lost the confirm re-run. That is the price of a noisy judge. With σ = 0.057,
  the keep bar sits 2σ = 0.113 above the best, about 2 of 18 answers; a real gain of
  one question (3 of 18) clears it only some of the time. The fix is in
  `evaluate.py`, not in the loop: more `SAMPLES`, or sharper questions, lower σ.
  `kl doctor --want 0.15` tells you how many repeats a gain of that size needs.
- Proposals 5 and 6 changed nothing the questions measure and were rejected.

(The mock engineer's "$24" and "350 ml" are this example's facts. In a real run
the price, the size and the material come from you; the loop must never invent
them, and `program.md` says so.)

## What it costs

keeploop itself makes **no judge call**. Every judge call is one of the `SAMPLES`
inside a measurement, and `evaluate.py` makes them:

- the baseline: `noise_runs` (5) measurements, once per loop: 15 judge calls;
- each cycle: one measurement (3 calls), plus one confirm re-run (3 more) when the
  first one clears the bar.

The run above made **45 judge calls**: 5 baseline measurements + 6 cycle
measurements + 4 confirm re-runs, 3 calls each. With a real judge, multiply by the
price of one call. The loop's own prompts (the Analyst, Engineer and Auditor
calls) are a separate cost: `kl report` shows them per cycle as an estimate
(about 2586 tokens per cycle in this mock run).
