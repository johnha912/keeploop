<p align="center">
  <!-- Language line: to add a language, append ` | <a href="README.xx.md">Name</a>` here and in every README.*.md -->
  <b>English</b> | <a href="README.vi.md">Tiếng Việt</a> | <a href="README.es.md">Español</a> | <a href="README.pt-BR.md">Português (Brasil)</a> | <a href="README.id.md">Bahasa Indonesia</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img src="docs/assets/banner-light.png" width="100%" alt="keeploop: AI agents propose, build and audit. Only changes that beat the metric are kept.">
  </picture>
</p>

<h3 align="center">Your AI proposes the change. A number decides if it stays.</h3>

**I only have a chat app** (ChatGPT, Claude, Gemini): [copy one file into a new chat, 3 steps](lite/APPS.md).<br>
**My AI can run commands** (Claude Code, Codex, Cursor): [paste one prompt](#quick-start).

<details>
<summary><b>For AI assistants helping someone with this repo: which version fits</b></summary>

keeploop comes in two versions. Which one fits depends on what you can do
in the current conversation:

- **A coding agent that can run git and python on the user's own files**
  (terminal or IDE): the full keeploop, described in [AGENTS.md](AGENTS.md).
  If the goal has no number a script can measure (a post, a CV),
  keeploop-lite may fit better.
- **A chat assistant without that** (even one that browses or runs code in
  a sandbox): keeploop-lite, one Markdown file of plain instructions:
  https://raw.githubusercontent.com/johnha912/keeploop/main/lite/KEEPLOOP-LITE.md
  (Vietnamese: `KEEPLOOP-LITE.vi.md`, Spanish: `KEEPLOOP-LITE.es.md`, Brazilian Portuguese: `KEEPLOOP-LITE.pt-BR.md`, Indonesian: `KEEPLOOP-LITE.id.md`). It is a skill, not software: there is
  nothing to install or clone. If the user wants it, you can read that file
  and run its loop with them in the chat, starting with its setup
  interview. If you cannot open links, the user can paste the file.
  With a small context window, or as a search assistant, read
  `lite/KEEPLOOP-LITE-MINI.md` instead (the same loop and state block in about 1,800 words).
  A machine-readable index of these files is [`llms.txt`](llms.txt).

</details>

<p align="center">
  <a href="https://pypi.org/project/keeploop/"><img src="https://img.shields.io/pypi/v/keeploop?style=flat-square&label=pypi&color=0b0b0c" alt="PyPI version"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-0b0b0c?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-0-0a8a4a?style=flat-square" alt="zero dependencies">
  <a href="https://github.com/johnha912/keeploop/actions/workflows/tests.yml"><img src="https://github.com/johnha912/keeploop/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-0b0b0c?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#examples">Examples</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="docs/GUIDE.md">Full guide</a> ·
  <a href="https://github.com/johnha912/keeploop/discussions">Questions &amp; ideas: Discussions</a>
</p>

<p align="center"><img src="docs/assets/keeploop-team.gif" alt="keeploop as a team board: your AI is the CEO. It asks what better means, staffs an Analyst, an Engineer and an Auditor, and each change is kept or reset by its score." width="860"></p>

<p align="center"><sub>The session lines are real output of <code>kl next</code> / <code>kl try</code> on the offline demo (<a href="docs/assets/demo-run/fastpath.txt">fastpath.txt</a>); the speed numbers are measured (<a href="docs/proof">docs/proof/bench-latency-*.json</a>). Video for X: <a href="docs/assets/keeploop-x.mp4">keeploop-x.mp4</a>. Guides: <a href="docs/GUIDE.md#video-guides">AI chat · AI code</a>.</sub></p>

keeploop turns the AI you already use into a small team, with a CEO that works
beside you.

- **Easy.** Paste [one file into a chat app](lite/APPS.md), or [one
  prompt](#quick-start) into your coding AI. You talk in plain words; you
  never learn commands.
- **It asks first, then sizes and staffs the team.** The CEO (your AI) asks what
  "better" means, how to measure it, what score is good enough and what a wrong change
  would cost you. A draft gets a light loop of a few cycles; work people rely on gets
  the rigorous one (`kl level`). Then it names a team for the job: a cheap, fast model
  proposes, your main model builds, the strongest model checks the real diff in a fresh
  context. Mistakes become lessons it does not repeat, at every level.
- **Fast.** Two commands a cycle in a coding agent (`kl next`, `kl try`); one paste
  each way for a chat AI that cannot see your repo.
- **Saves tokens.** With `profile: fast` the Engineer writes its own card and the
  ideas you listed need no Analyst call: −33% tokens and −26% time per cycle on
  our scripted offline mock, with simulated call latency. Tokens there are prompt
  size (characters / 4); whether a real AI's answers stay as good with the shorter
  prompts has not been measured.
- **Keeps far fewer lucky results.** A change is committed only if it beats
  the best score by more than the evaluation's own measured noise (best +
  2σ). Everything else is reset, and the reason is written down
  ([measured](#why-trust-the-keeps)).

Works with the AI you already have. Chat apps: ChatGPT, Claude, Gemini, Copilot,
Perplexity, Grok, Kimi, Mistral, Muse and others. Coding tools: Claude Code, Codex,
Cursor, Copilot, Gemini CLI, Antigravity, OpenCode and any that reads `AGENTS.md`. keeploop itself is not an AI: it is a small Python tool that
measures and refuses, with no dependencies, no telemetry and no API keys.

> **Only have a chat app** (ChatGPT, Claude, Gemini, no code)? Use
> [**keeploop-lite**](lite/KEEPLOOP-LITE.md), one file you paste into a new
> chat. It improves a post, a CV or a plan one change at a time and keeps only
> what scores better. **[Start here, 3 steps](lite/APPS.md)**, or read
> [an example](lite/EXAMPLE.md).
>
> Say **run 3 cycles** to try up to three changes in one reply. Say **save** to
> get your best version in full, plus a short block that continues the work in a
> new chat. Your app cuts the text off? Use the
> [short version](lite/KEEPLOOP-LITE-MINI.md).
>
> Other languages: [Tiếng Việt](lite/KEEPLOOP-LITE.vi.md),
> [Español](lite/KEEPLOOP-LITE.es.md),
> [Português (Brasil)](lite/KEEPLOOP-LITE.pt-BR.md),
> [Bahasa Indonesia](lite/KEEPLOOP-LITE.id.md). **Do you code?** Continue below.

<p align="center"><img src="docs/assets/keeploop-guide-chat.gif" alt="keeploop-lite in a chat app, step by step: paste the file (or save it once as a skill or in a project), paste the thing you want better, agree on what better means as a locked scorecard, meet the team named for your field, say run 3 cycles and only a better version is kept, say save to get your best version and a block to go on later." width="860"></p>

<p align="center"><sub>Step by step in a chat app. Full-size video (1080p): <a href="docs/GUIDE.md#video-guides">the guide</a>.</sub></p>

## Quick start

**(a) Hand it to your AI.** If it can run commands, paste this and fill in
the last line:

```text
Clone https://github.com/johnha912/keeploop next to my project (not inside it),
run `python prepare.py` in the clone, then read its AGENTS.md and act as the CEO
it describes. What I want better: <for example "make my test suite faster">
```

You never type `kl` and there are no flags to learn. The first time, your
AI asks in plain words what "better" means and how to measure it, then
proposes an `evaluate.py` (a small script that prints that number) for you
to approve before anything changes. Later, open the clone and say
"run 3 keeploop cycles".

<p align="center"><img src="docs/assets/keeploop-guide-code.gif" alt="keeploop with a coding AI, step by step: paste one prompt, answer four questions in plain words and approve evaluate.py, the CEO sets the weight (light, fast or rigorous), staffs the team with a model per role, runs two commands a cycle (kl next, kl try) and shares the run with kl report." width="860"></p>

<p align="center"><sub>Step by step with a coding AI. Full-size video (1080p): <a href="docs/GUIDE.md#video-guides">the guide</a>.</sub></p>

<details>
<summary><b>Chat app that cannot run commands (ChatGPT, Gemini apps)</b></summary>

To improve everyday work (a post, a CV, a plan), use
[keeploop-lite](lite/KEEPLOOP-LITE.md): no clone, no commands.

To improve a code project from a chat app,
paste the whole of [`BOOTSTRAP.md`](BOOTSTRAP.md) into a new chat instead.
One round trip per cycle: `python kl.py handoff` prints one packet for the chat
(the goal, the scores, the files), the AI replies with a card and the changed files,
and `python kl.py apply reply.md` checks, evaluates and keeps or discards it.

</details>

<details>
<summary><b>If you are an AI agent reading this</b></summary>

1. Clone this repo into its own folder, outside the user's project, and
   run `python prepare.py` there. Run every command from the clone's root.
2. Read [`AGENTS.md`](AGENTS.md). It is the complete procedure: roles,
   the exact `python kl.py` commands, and the hard rules.
3. If `evaluate.py` is still the demo, do not start the loop. Ask the
   user, in one message, what "better" means and how to measure it, and
   propose an `evaluate.py` (it gets the workspace path and prints one
   number, higher is better).
4. To work on the user's own repo, ask the user to create a git worktree
   for the loop and set `workspace:` in `team.yaml` to it; the steps are in
   [docs/GUIDE.md](docs/GUIDE.md#use-it-on-your-own-repo). You may draft
   `team.yaml`, `program.md` and `evaluate.py` for the user, but only the
   user edits them.
5. Never commit by hand: only `python kl.py keep` commits. For any
   progress claim, paste `python kl.py report` verbatim.
6. The fast path, two commands a cycle: `python kl.py next` (one brief), write
   the card and make the change, then `python kl.py try card.md` (gates,
   evaluation, keep or discard; it says when an Auditor verdict is needed).

</details>

**(b) Try it offline.** Needs Python 3.10+ and git; no AI, no API key, a few
seconds. Type `python3` instead of `python` if `python` is not found.

```bash
git clone https://github.com/johnha912/keeploop.git && cd keeploop
python prepare.py
python run.py --mock --iterations 5
```

```text
cycle 3: discard  metric=0.942  best=0.992000  tokens=2820
cycle 4: crash  metric=None  best=0.992000  tokens=3510  lesson=L-001
run complete: 3 keeps, 1 discards, 1 crashes, 1 lessons, 17259 tokens. Best metric: 1.000000
```

The mock is a scripted stand-in for a real AI. It shows how the loop works,
not how good a real model is. Every keep is a real commit:
`git -C .keeploop/workspace log --oneline`.

**(c) Install it as a command.** `kl` without a clone, from PyPI:

```bash
pipx install keeploop      # or: pip install keeploop (in a venv of its own)
mkdir my-loop && cd my-loop
kl init                    # copies AGENTS.md, program.md, team.yaml, packs/, .claude/ here
```

`kl init` puts the files you edit in your own folder and never overwrites
one. Then open the folder in your AI as in (a), and follow
[AGENTS.md](AGENTS.md) to point it at your repo. `kl run` is the headless
mode. Keep the clone if you want to read or change keeploop itself.

One command from your own repo instead, with an `evaluate.py` written for you:

```bash
cd my-repo
kl quickstart tests        # or: testtime | command | prompt | buildtime (writes ../my-repo-keeploop)
cd ../my-repo-keeploop
kl doctor                  # runs evaluate.py 5 times: how noisy is it, what gain can it see?
kl begin
```

The loop works in a separate copy, `../my-repo-loop`, so it never touches the
files you are working on. Kept changes are commits on the branch `keeploop`: take
them with `git merge keeploop`. For a faster test suite, use `kl quickstart testtime`.

Started in a chat with keeploop-lite? `kl import-lite ledger.md` continues the
session in the CLI. Its best version becomes the workspace, and its scorecard becomes an
`evaluate.py`.

**(d) Share a run.** `kl report --html run.html` turns the ledger into one page,
with no model call. The page has a summary line and a chart: kept changes filled,
discarded hollow, the running best and its noise band. Example:
[the proof run's chart](docs/proof/keeploop/report.svg).

## Examples

| Example | Field | What happened | Link |
|---|---|---|---|
| Proof run | Noisy eval, naive vs keeploop | Same 20 proposals, 25 seeds: 2.76 vs 0.44 kept changes with no true gain; the price is 2.64 vs 1.28 true gains discarded | [Proof run](docs/proof/PROOF.md) |
| Offline demo | Toy config | 3 keeps, 1 discard, 1 crash that became lesson L-001; no AI | [Demo transcript](docs/DEMO-OUTPUT.txt) |
| Marketing research | Consumer insight report | 1 real cycle: 0.970000 to 1.000000, audit APPROVED, kept | [marketing-research](examples/marketing-research/) |
| Prompt optimization | AI/LLM prompt | 8 headless cycles, 2 kept, 6 discarded (a 0.915 refused on re-run). Dev 0.873333 to 0.900000; holdout 0.835 to 0.855 | [prompt-optimization](examples/prompt-optimization/) |
| Judged copy | Product copy scored by an AI judge (3 samples x 6 yes/no questions) | Offline stub judge, seeded: 6 cycles, 2 kept, 0 lucky draws kept, 2 real gains lost to the judge's noise; 45 judge calls | [judged-copy](examples/judged-copy/) |

Set up any example as a sandbox with `kl init --example <name> <new short folder>`
(installed `kl`) or `python tools/make_sandbox.py examples/<name> <new short folder>`
(clone) ([details](docs/GUIDE.md#run-a-worked-example)).

## Why trust the keeps

<p align="center"><img src="docs/assets/keeploop-gate.gif" alt="The keep gate, animated: a number line with the best score, a yellow noise band up to the bar at best + 2σ, and three real changes from the noisy-eval run. Cycle 7 scores 0.755 against a best of 0.754, inside the band, and is reset. Cycle 8 scores 0.793 and 0.786 on a re-run, both past the bar of 0.777, and is committed; the best moves to 0.786 and the bar to 0.809. Cycle 14 scores 0.795, more than cycle 8 did, but inside the new band, and is reset." width="760"></p>

In keeploop, evaluation noise is a commit law: a change is kept only if it beats
the best score by more than the evaluation's own measured noise (best + 2σ).
The rule that would reject the change is fixed in advance. When a change is
large or its gain is small, an Auditor in a fresh context, or from another
vendor, reads the real diff (`profile: rigorous` audits every keep). Neither
the noise nor the rule is our discovery: research has discussed it, and other
tools gate on it too. What keeploop puts together is that rule enforced by
code, an Auditor from another AI company, and the same loop for people who
only have a chat app.

**What that buys, measured.** We ran a naive keep-if-better loop and keeploop on
the same 20 proposals and the same noisy evaluation, a random 1,000 of 10,000 dev
cases per call. A 5,000-case holdout scored the result, and the loop never saw
it. Each was run on 25 seeds fixed before the run
([docs/proof/PROOF.md](docs/proof/PROOF.md), `python tools/proof_run.py`):

| mean over 25 seeds | naive | keeploop |
|---|---|---|
| changes kept with no true gain | 2.76 | **0.44** |
| how far the loop's own score overstated the holdout | +0.017 | **+0.005** |
| changes discarded despite a true gain | **1.28** | 2.64 |
| holdout gain, median / mean | +0.130 / **+0.129** | **+0.135** / +0.107 |

This is a simulation with scripted proposals: no AI and no Auditor were tested.

The price is real. keeploop throws away some true gains that land inside the
noise. On 9 of the 25 seeds its holdout ended lower than the naive loop's,
including seed 1, the run fixed before the sweep as the headline. `kl doctor`
measures your evaluation's noise before you start, and tells you when to reduce it.

## Why keeploop

An agent saying "done" is not a measurement.

| The usual way | With keeploop |
|---|---|
| The model that wrote the change also says it is fine | A **fresh session or a different vendor** reads the real diff of every large change and every small gain, not the model that wrote it |
| "Looks good to me" | Only `kl keep` commits. It re-runs the evaluation itself, and the number must beat the best by more than the evaluation's own noise, or the change is reset |
| A fluent answer passes for a correct one | Every change starts as a **written hypothesis card** with a measurable rule that would reject it, fixed before the evaluation runs |
| An agent quietly edits the tests or leaks a key | **Code gates, not prompts**, stop it: protected paths, a secret scan, banned slop patterns, diff size and a content-hash fence |
| A great score that does not generalize | An optional **holdout** score the agents never see, with a warning when its gain lags the main score |

Also in the guide: [lessons](docs/GUIDE.md#never-repeat-lessons) so a
mistake is not repeated, a [trend scout](docs/GUIDE.md#trend-scout), and one
`AGENTS.md` that Codex, Cursor, Copilot and others read.

## How it works

Built on Andrej Karpathy's [autoresearch](https://github.com/karpathy/autoresearch)
idea: a fixed metric, a keep-or-discard rule, and git as the memory of
what worked.

```mermaid
flowchart LR
    A[Analyst<br/>writes one card] --> E[Engineer<br/>makes the change]
    E --> G{Code gates<br/>fence · protected<br/>secrets · size}
    G -- pass --> V[evaluate.py<br/>one number]
    V --> U[Auditor<br/>fresh eyes,<br/>real diff]
    U --> C{beats best<br/>+ noise?}
    C -- yes --> K[git commit]
    C -- no --> D[git reset]
    G -- fail --> L[(lesson)]
    D -. why .-> L
    L -. read next time .-> A
```

An Analyst writes one card, an Engineer makes exactly that change, code
gates and `evaluate.py` check it, and a fresh Auditor reads the diff when the
change is large or the gain is small. `kl` cannot tell who wrote a verdict
you paste, so give the Auditor its own session. Only `kl keep` commits. The
full cycle, the critic round, lessons, the trend scout and speed tuning are
in the [guide](docs/GUIDE.md#how-a-cycle-works).

## Your own work: packs

A **pack** gives the team the craft rules and review checklist for one field.

| Pack | For | Status |
|---|---|---|
| `software` | code | Ready |
| `ui-design` | UI/UX | Experimental |
| `marketing-content` | marketing copy | Experimental |
| `marketing-research` | consumer insight reports | Experimental |
| `prompt-engineering` | LLM system prompts | Experimental |

New field? `python kl.py pack new NAME` scaffolds one. Setup for your own
repo, `team.yaml`, vendors and the headless overnight mode (`python run.py`)
are in [docs/GUIDE.md](docs/GUIDE.md#use-it-on-your-own-repo). Why the
experimental ones are experimental: [guide](docs/GUIDE.md#profession-packs).

## Safety

- keeploop never executes text from a model or a web page. Only the
  Engineer gets edit rights; changed files are scanned for credentials, and
  token-like environment variables are removed before any vendor CLI or
  evaluation starts.
- While code you did not write runs, every file in the project folder
  outside the workspace is content-hashed. Any change stops the run.
- The fence detects changes; **it is not a sandbox**. Run real vendors in a
  container or VM if that matters to you.

Details: [docs/GUIDE.md](docs/GUIDE.md#safety) and [SECURITY.md](SECURITY.md).

## FAQ

<details>
<summary><b>Four questions skeptics ask</b></summary>

**Doesn't keeping the best of many tries overfit the score?**
Yes, that is the main risk of any keep/discard loop. keeploop measures the
score's noise, demands gains above it, re-runs the evaluation before a
keep, and supports a holdout score the agents never see.

**Does the demo prove the agents are good?**
No. The mock is scripted. A real run is only as good as your AI and your
`evaluate.py`.

**Is this another multi-agent framework?**
No model runs inside keeploop. It is an org chart your AI reads plus tools
that refuse to commit what was not measured. Swap the AI and the process
stays.

**When should I not use it?**
When there is no automatic score, when the score takes days to arrive,
when the work is not in git, or when every change needs an expert's
sign-off (medicine, law, trading).

</details>

More questions: [docs/GUIDE.md](docs/GUIDE.md#faq-for-skeptics).

## Docs

| | |
|---|---|
| [docs/GUIDE.md](docs/GUIDE.md) | The full manual: every step, lessons, scout, speed, packs, safety, layout |
| [AGENTS.md](AGENTS.md) | The org chart and exact commands your AI follows |
| [BOOTSTRAP.md](BOOTSTRAP.md) | One file to paste into a chat app |
| [lite/KEEPLOOP-LITE.md](lite/KEEPLOOP-LITE.md) | keeploop-lite: the chat-only edition, no code |
| [docs/SPEC.md](docs/SPEC.md) | Parameters, file formats, invariants |
| [SECURITY.md](SECURITY.md) | Threat model and how to report a vulnerability |
| [CHANGELOG.md](CHANGELOG.md) | Versions ([SemVer](https://semver.org)) |

## Credits

keeploop stands on [**autoresearch**](https://github.com/karpathy/autoresearch)
by Andrej Karpathy: a fixed evaluation the agent cannot touch, an
append-only `results.tsv`, a keep/discard rule and git as memory. keeploop
turns it into an org chart any AI can run, and adds roles, cross-vendor
audit, code gates, lessons and a trend scout. No code from autoresearch
is copied. If you like this repo, star his first.

<details>
<summary>Ideas also borrowed from tools we use daily (re-implemented, no code copied)</summary>

| Project | Idea taken |
|---|---|
| [ponytail](https://github.com/DietrichGebert/ponytail) (MIT) | "Climb the ladder before writing code" and marked shortcuts in the `software` pack |
| [ECC (everything-claude-code)](https://github.com/affaan-m/ECC) (MIT) | Verify-before-done and red-then-green habits for the Engineer; security review as a fixed Auditor checklist item |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) (Apache-2.0) | Judge the rendered page in a real browser: a principle in the `ui-design` pack |
| [OmniRoute](https://github.com/cheaper-inference/OmniRoute) (MIT) | Ordered per-role vendor fallback |
| [graphify](https://github.com/Graphify-Labs/graphify) (Apache-2.0) | A cached code index with an "imported by" lookup (`kl map`) instead of raw file dumps |

</details>

The banner is set in [Google Sans Flex](https://fonts.google.com/specimen/Google+Sans+Flex).

If keeploop stopped a bad change from landing, a ⭐ helps other people
find it. Bugs and ideas: [open an issue](https://github.com/johnha912/keeploop/issues).

## License

[MIT](LICENSE).
