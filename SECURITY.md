# Security

keeploop is a **reference implementation** you copy and run on your own
machine. It ships with no warranty (see `LICENSE`). You are responsible for
which vendors you connect, which workspace you point it at, and what you let
those tools do. Read this page before you run it with a real AI vendor.

## What keeploop does on your machine

| It does | It does not |
|---|---|
| Run the vendor CLIs you name in `team.yaml` (a built-in preset such as `claude-cli` or `codex-cli`, or any CLI you declare under `vendors:`) as subprocesses, prompt on stdin (as one argument for the three CLIs that read none: `kimi`, `muse`, `agy`), never through a shell. `kl` runs one only for `kl audit --vendor` and `kl doctor --ai` | Install anything, phone home, or collect telemetry |
| Run `evaluate.py`, `holdout.py` and lesson check commands. These are your files, but they execute code the Engineer wrote in the workspace | Execute any text that came from a vendor reply or a web page |
| Edit, commit, reset, and `git clean -fd` inside the **workspace** you configure | Delete an ignored file (such as `.env`) that was there before the cycle. Headless `run.py` deletes the ignored files a discarded cycle created |
| Fetch `api.github.com`, `hn.algolia.com` and `export.arxiv.org` when you run `scout.py` / `kl scout`, and the https links in a file you pass to `kl cite`. Every fetch and redirect must stay https and resolve to a public address (no loopback, private, link-local or reserved hosts), with a 2 MB cap and a 10 s timeout. DNS rebinding between the check and the connection is not handled | Run anything it fetches; proposals and pages are only read as text |
| Send prompts, and the workspace diff, to the vendors you configured | Store or read API keys; each CLI keeps its own login |

It has zero third-party Python dependencies, so there is no package supply
chain to compromise.

## Guards built into the loop

1. **Fence.** Before and after every phase that runs code you did not
   write (vendor calls, the evaluation, the holdout, lesson checks), keeploop
   takes a SHA-256 of every file in the project folder outside the
   workspace (the evaluation, the charter, `team.yaml`, the state in
   `.keeploop/`, the project's own `.git` and `__pycache__`), plus the
   workspace's `.git/config`, `.git/info/` and `.git/hooks/`, and checks the
   workspace index for hidden-file flags (`skip-worktree`,
   `assume-unchanged`). Any difference stops the run with exit code 2, and
   no further git command runs in that workspace.
2. **Protected paths.** `protect:` in `team.yaml` lists workspace paths or
   globs (your tests, your eval data) that no change may touch. They are
   checked by content against the last commit, not only through the diff.
   The files that steer the next AI session are always protected: `AGENTS.md`,
   `CLAUDE.md`, `GEMINI.md`, `.mcp.json`, `.claude`, `.gemini`, `.codex`,
   `.cursor`, `.agents` (`protect: !CLAUDE.md` frees one, if that file is what
   you want improved).
3. **Secret gate.** The full content of every added or modified file,
   binary files included, is scanned for common credential formats (AWS,
   GitHub, OpenAI/Anthropic, Google, Slack keys, private keys) and key file
   names (`.env`, `*.pem`, `*.key`, `id_rsa`, `.npmrc`, and others). A hit
   is a crash; the change is never evaluated or sent to another vendor, and
   the ledger records the kind of match and the file, never the value.
   Encoded or split secrets are not detected.
4. **Scrubbed environment.** Variables whose names look like tokens,
   secrets, passwords or keys (and `DATABASE_URL`) are removed before a vendor CLI, the
   evaluation or a check starts. Each CLI keeps only its own vendor's
   variables (`ANTHROPIC_*` for claude, `OPENAI_*` for codex; the full list
   is in docs/SPEC.md §6). A custom vendor sees only the `env_keep`
   prefixes you declare, and even under those prefixes a secret-looking
   name is dropped unless you list its exact name under `env_allow`. The
   scout sends `GITHUB_TOKEN` to `api.github.com` only.
5. **Git hardening.** Every git call the loop makes disables hooks and
   fsmonitor; the diffs it reads disable external diff drivers and
   textconv.
6. **Edit rights only for the Engineer.** Analyst and Auditor CLIs run
   without edit flags, and with a read-only flag where the CLI has one.
   Kimi has none: a check after each read-only call throws the reply away
   if the CLI changed a file.
7. **Clean start, clean revert.** The loop refuses a workspace with
   uncommitted changes, and discarded work is removed with
   `git reset --hard` + `git clean -fd`.

## What the guards do not cover

**Interactive mode.** When your own AI drives `kl`, it has the same file
rights as `kl`. `kl keep` re-runs every gate before it commits, but the
fence snapshot in `.keeploop/` is tamper-evident, not tamper-proof. Your
AI tool's permission prompts are the outer wall; keep them on. Review any
lesson check command your AI proposes, because it runs on every keep. `kl`
cannot tell who wrote a pasted audit verdict; `kl audit --vendor` asks another
CLI itself. An ignored file that a discarded change left in the workspace (a
cache, a build) stays there in this mode: look with `git status --ignored`.

They detect; they do not contain. A vendor CLI with edit or command rights
runs with your user account's permissions, so it can **read** any file you
can and, if its mode allows network access, send it somewhere. The fence
watches the project folder only: if `workspace:` points outside it, the
rest of your disk is not watched. `evaluate.py`, `holdout.py` and lesson
checks run the Engineer's code, so treat a run like running an untrusted
pull request.

## Your side of the deal

- **Use a dedicated workspace.** Point `workspace:` at a separate clone or
  `git worktree` (`git worktree add ../myrepo-loop -b keeploop`), never
  at a checkout holding work you have not committed. `kl quickstart` makes
  that worktree for you.
- **Keep secrets out of the workspace.** Anything in it can be read by the
  vendor CLIs and appears in diffs sent to the Auditor's vendor. Keep
  credentials in your environment or a secret manager.
- **Review each CLI's permission mode.** The Engineer runs with
  `--permission-mode acceptEdits` (claude), `--sandbox workspace-write`
  (codex) or `--approval-mode auto_edit` (gemini); docs/SPEC.md §6 lists
  every preset. Read what those modes allow in the version you have
  installed; flags change between releases, and `kl doctor --ai` tests them.
  For Gemini CLI, keeploop also sets `GEMINI_CLI_TRUST_WORKSPACE=true`,
  because it refuses to run in a new folder: a `.gemini/` settings folder
  inside your workspace is then trusted too.
- **Know what others on the machine can see.** Kimi, Muse and Antigravity
  read no stdin, so their prompt (your card, the diff) is a command-line
  argument: on a shared machine, other users can read it in the process list.
  Cursor's CLI runs with `--trust`, so it uses the settings in your workspace.
- **Run real vendors in a container or VM** when the machine holds anything
  you would not hand to a stranger's pull request.
- **Treat scout proposals as untrusted text.** They are titles and links
  from public sites. Read them yourself before acting on one.
- **Only add lesson checks you understand.** `python lessons.py check`
  stores a command that runs before every keep.

## For your company

keeploop has no server and sends nothing itself, but the AI you connect does.

| Question | Answer |
|---|---|
| What leaves the machine? | The prompts: your goal, the cards, parts of the files and the diffs. An AI CLI can also read any file your user account can |
| Who receives it? | The company behind each AI you name, under the terms of the account you log in with. With keeploop-lite, the chat app you paste into |
| What is fine to use? | Text and code your company already allows in that AI, on a company account |
| What is not? | Personal data, client contracts, credentials, unreleased results. And no decision about a person's health, rights, job or money: a score is no substitute for an expert |
| What does a lite score prove? | Nothing outside the chat. It is one AI's opinion against a scorecard, useful to compare two versions, never evidence |

A setup that is easy to defend: a container, a worktree, `profile: rigorous`, a
pinned version (`pip install keeploop==X.Y.Z`), one named person who approves
`evaluate.py`, and a normal code review before `git merge keeploop`.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private vulnerability
reporting on this repository (Security tab → "Report a vulnerability") with
steps to reproduce.
