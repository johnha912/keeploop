"""vendors.py — one interface, every AI vendor.

The team's roles are routed to vendors in team.yaml. A vendor is anything
that can take a prompt and return text: a local CLI (`CLI_VENDORS` below: Claude,
Codex, Gemini, Antigravity, Copilot, Cursor, Grok, Qwen, Kimi, Mistral Vibe,
Muse Code, OpenCode), any other CLI declared under `vendors:` in team.yaml (a hosted API
can be reached through one), or the built-in deterministic MockVendor used by
the demo and the tests. There are no built-in hosted-API vendors.

Contract (docs/SPEC.md §6):
- `available()` says whether the vendor can be called at all.
- `complete()` returns a VendorResult for task-level outcomes — including
  bad ones. It raises VendorUnavailable only when the vendor cannot be
  called, which the loop records as a crash, not a silent skip.
- The engineer edits files in `cwd` (the workspace); every other role only
  reads. CLI adapters use argument lists, never shell=True, always with a
  timeout, and send the prompt on stdin (no argv length or quoting limits). Three
  CLIs read no stdin: their argv holds `{prompt}`, replaced by the prompt.
"""

import contextlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

SECRET_WORDS = ("TOKEN", "SECRET", "PASSWORD", "PASSWD", "CREDENTIAL", "API_KEY",
                "APIKEY", "PRIVATE_KEY", "ACCESS_KEY", "DATABASE_URL")
SECRET_ENDS = ("_KEY", "_PAT", "_DSN")


def safe_env(keep_prefixes=(), allow=None) -> dict:
    """os.environ minus secret-looking names, except those under keep_prefixes.

    Everything an agent or an evaluation runs gets this, so a stray GITHUB_TOKEN
    never reaches code the loop does not trust. With `allow` (a custom vendor),
    a kept prefix lets non-secret names through only; a secret-looking name
    must be listed in `allow` exactly.
    """
    keep = tuple(p.upper() for p in keep_prefixes)
    out = {}
    for k, v in os.environ.items():
        u = k.upper()
        secret = any(w in u for w in SECRET_WORDS) or u.endswith(SECRET_ENDS)
        if (u in (allow or ())) or (not secret) or (allow is None and u.startswith(keep)):
            out[k] = v
    return out


class VendorUnavailable(Exception):
    pass


@dataclass
class VendorResult:
    text: str
    tokens_in: int
    tokens_out: int
    model: str
    latency_s: float
    stderr: str = ""  # the CLI's last words, shown when an Engineer changed nothing

    @property
    def tokens(self) -> int:
        return self.tokens_in + self.tokens_out


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


# The first words of a loop.fused prompt (run.fused_ask): one Engineer call writes the
# card and implements it. Defined here so the mock can recognise it without importing run.
FUSED_MARK = "You are the Analyst and the Engineer in one call."


def mock_latency(role: str, spec: str | None = None) -> float:
    """Seconds the mock sleeps per call, from KEEPLOOP_MOCK_LATENCY (off when unset):
    "analyst=2,engineer=4,auditor=2", and a bare number for every other role ("1.5" or
    "auditor=2,0.5"). For honest wall-time measurement (tools/bench_cycle.py --latency)."""
    spec = os.environ.get("KEEPLOOP_MOCK_LATENCY", "") if spec is None else spec
    out = rest = 0.0
    for part in (p.strip() for p in spec.split(",") if p.strip()):
        name, sep, value = part.rpartition("=")
        try:
            sec = float(value)
        except ValueError:
            raise VendorUnavailable(f"KEEPLOOP_MOCK_LATENCY: bad entry {part!r}") from None
        if not sep:
            rest = sec
        elif name.strip() == role:
            out = sec
            break
    else:
        out = rest
    return max(0.0, out)


class Vendor:
    name = "base"
    is_mock = False

    def available(self) -> bool:
        return True

    def complete(self, prompt: str, *, role: str, max_tokens: int,
                 cwd=None) -> VendorResult:
        raise NotImplementedError


class MockVendor(Vendor):
    """Deterministic, offline. Drives the demo and the tests.

    Behavior by role:
    - analyst:  writes an experiment card.
    - engineer: acts like an agent editing a file: merges the next entry of
      a fixed script into `cwd`/config.json. The script deliberately has
      improving, regressing and invalid entries — a demo that only succeeds
      teaches nothing. Asked to repair, it changes nothing (and the script
      does not advance), so the demo stays deterministic.
    - auditor:  always approves.

    A scripted project (run.py loads mock_script.json into `script`): entries are
    {"hypothesis": "...", "set": {...}}. The analyst writes the patch as JSON on its
    CHANGE line and the engineer applies the patch it reads from the card, so a card
    the loop drops (a duplicate) never puts the two roles out of step.
    """

    name = "mock"
    is_mock = True
    PATCH_SCRIPT = [
        {"learning_rate": 0.03},   # toward the optimum -> keep
        {"batch_size": 64},        # toward the optimum -> keep
        {"optimizer": "sgd"},      # a regression -> discard
        {"dropout": 1.5},          # invalid -> crash -> lesson
        {"dropout": 0.2},          # the optimum -> keep
        {"learning_rate": 0.02},   # away from the optimum -> discard
    ]

    def __init__(self):
        self._calls: dict[str, int] = {}
        self.script: list[dict] | None = None  # mock_script.json, see the class docstring

    def _next(self, role: str) -> int:
        n = self._calls.get(role, 0)
        self._calls[role] = n + 1
        return n

    def complete(self, prompt: str, *, role: str, max_tokens: int,
                 cwd=None) -> VendorResult:
        start = time.time()
        text = ""
        fused = role == "engineer" and FUSED_MARK in prompt  # card + edit in one call
        if self.script:
            text = self._scripted(prompt, role, cwd, fused)
        elif role == "analyst" or fused:
            # names the parameter and value the engineer will change next, so every
            # card differs from the others (the duplicate precheck compares them)
            # (a fused call writes the card for the patch it applies: one counter)
            patch = self.PATCH_SCRIPT[self._next(role) % len(self.PATCH_SCRIPT)]
            param, value = next(iter(patch.items()))
            # (kept short on purpose: two cards that differ in one token must still
            # score below the 0.8 duplicate threshold)
            text = (f"HYPOTHESIS: Setting {param} to {value} helps.\n"
                    f"ALTERNATIVES: the gain is noise; the confirm re-run tells them apart.\n"
                    f"CHANGE: edit one value in config.json.\n"
                    f"EXPECT: the metric rises.\n"
                    f"REJECT IF: the metric does not beat the best so far.\n"
                    f"MISSING: none")
            if fused:
                self._apply(cwd, patch)
        elif role == "engineer":
            text = "done"
            path = Path(cwd) / "config.json" if cwd else None
            if path and path.exists() and "Your last attempt failed" not in prompt:
                patch = self.PATCH_SCRIPT[self._next(role) % len(self.PATCH_SCRIPT)]
                cfg = json.loads(path.read_text(encoding="utf-8"))
                path.write_text(json.dumps({**cfg, **patch}, indent=2) + "\n",
                                encoding="utf-8")
        elif role == "auditor":
            text = "APPROVED: diff matches the card; nothing else touched."
        res = VendorResult(text=text,
                           tokens_in=_estimate_tokens(prompt),
                           tokens_out=_estimate_tokens(text),
                           model="mock-1",
                           latency_s=time.time() - start)
        if sleep := mock_latency(role):
            time.sleep(sleep)
            res.latency_s = time.time() - start
        if log := os.environ.get("KEEPLOOP_MOCK_LOG"):  # bench_cycle.py: calls per role
            with open(log, "a", encoding="utf-8") as f:
                f.write(json.dumps({"role": role, "fused": fused, "tokens": res.tokens,
                                    "latency_s": round(res.latency_s, 3)}) + "\n")
        return res

    @staticmethod
    def _apply(cwd, patch: dict) -> None:
        """Merge a patch into cwd/config.json, as an agent editing the file would."""
        path = Path(cwd) / "config.json" if cwd else None
        if path and path.exists():
            cfg = json.loads(path.read_text(encoding="utf-8"))
            path.write_text(json.dumps({**cfg, **patch}, indent=2) + "\n", encoding="utf-8")

    def _closest(self, prompt: str) -> dict | None:
        """loop.auto_cards gives the engineer a card with no patch on it (CHANGE: the
        smallest change that tests it): the script entry whose hypothesis shares the most
        words with the card's, the first on a tie; None when no word is shared."""
        m = re.search(r"^HYPOTHESIS: (.*)$", prompt, re.M)
        words = set(re.findall(r"[a-z0-9]+", m.group(1).lower())) if m else set()
        best, score = None, 0.0
        for entry in self.script:
            other = set(re.findall(r"[a-z0-9]+", entry["hypothesis"].lower()))
            s = len(words & other) / len(words | other) if words | other else 0.0
            if s > score:
                best, score = entry, s
        return best and best["set"]

    def _scripted(self, prompt: str, role: str, cwd, fused: bool = False) -> str:
        if role == "analyst" or fused:
            entry = self.script[self._next("analyst") % len(self.script)]
            if fused and "Your last attempt failed" not in prompt:
                self._apply(cwd, entry["set"])
            return (f"HYPOTHESIS: {entry['hypothesis']}\n"
                    f"ALTERNATIVES: the gain is noise; the keep bar and the confirm re-run "
                    f"tell them apart.\n"
                    f"CHANGE: set in config.json {json.dumps(entry['set'])}\n"
                    f"EXPECT: the metric rises.\n"
                    f"REJECT IF: the metric does not beat the keep bar.\n"
                    f"MISSING: none")
        if role == "engineer":
            m = re.search(r"^CHANGE: set in config\.json (\{.*\})$", prompt, re.M)
            if "Your last attempt failed" not in prompt:
                if m:
                    self._apply(cwd, json.loads(m.group(1)))
                elif re.search(r"^CHANGE: the smallest change that tests it$", prompt, re.M):
                    if patch := self._closest(prompt):
                        self._apply(cwd, patch)
            return "done"
        return "APPROVED: diff matches the card; nothing else touched."


def run_tree(argv: list[str], stdin: str, timeout_s: int, *, cwd=None, env=None) -> subprocess.CompletedProcess:
    """subprocess.run, but a timeout (or Ctrl-C) ends the whole process tree. A CLI is often a
    launcher: killing only that leaves the real one running, and editing files the loop is
    about to reset or has handed to the next vendor."""
    own = {} if os.name == "nt" else {"start_new_session": True}
    with subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, encoding="utf-8", errors="replace", cwd=cwd, env=env, **own) as p:
        try:
            out, err = p.communicate(stdin, timeout=timeout_s)
        except BaseException:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, check=False)
            else:
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(p.pid, signal.SIGKILL)
            p.kill()
            raise
    return subprocess.CompletedProcess(argv, p.returncode, out, err)


class CliVendor(Vendor):
    """A vendor reached through a local CLI (argument list, prompt on stdin)."""

    def __init__(self, name: str, argv: list[str], edit_args: list[str],
                 timeout_s: int = 240, env_keep: tuple = (), model: str | None = None,
                 model_flag: str = "--model", env_allow: tuple | None = None,
                 read_args: tuple | list = (), env_set: dict | None = None):
        self.name = name
        self.read_args = list(read_args)  # every role but the engineer: keep it read-only
        self.env_set = dict(env_set or {})
        self.env_allow = env_allow  # None = preset (prefix keeps everything); tuple = custom
        self.argv = argv
        self.edit_args = edit_args  # only the engineer gets edit rights
        self.timeout_s = timeout_s
        self.env_keep = env_keep  # env prefixes (its own API keys) this CLI may see
        self.model = check_model(model)
        self.model_flag = model_flag

    def available(self) -> bool:
        return shutil.which(self.argv[0]) is not None

    def complete(self, prompt: str, *, role: str, max_tokens: int,
                 cwd=None) -> VendorResult:
        # which() resolves Windows .cmd/.exe shims that a bare name cannot.
        binary = shutil.which(self.argv[0])
        if binary is None:
            raise VendorUnavailable(f"CLI binary not found: {self.argv[0]}")
        argv = [binary, *self.argv[1:],
                *(self.edit_args if role == "engineer" else self.read_args),
                *([self.model_flag, self.model] if self.model else [])]
        stdin = prompt
        if any(PROMPT_ARG in a for a in argv[1:]):
            self._check_argv_prompt(binary, prompt)
            safe = "\n" + prompt if prompt.startswith("-") else prompt  # never read as a flag
            argv = [binary, *(a.replace(PROMPT_ARG, safe) for a in argv[1:])]
            stdin = ""
        start = time.time()
        env = {**safe_env(self.env_keep, self.env_allow), **self.env_set,
               # Some CLIs (OpenCode) work in $PWD, not in the real cwd: an inherited PWD
               # would send their edits outside the sandbox.
               **({"PWD": str(cwd)} if cwd else {})}
        try:
            proc = run_tree(argv, stdin, self.timeout_s, cwd=cwd, env=env)
        except subprocess.TimeoutExpired as exc:
            raise VendorUnavailable(f"{self.name} timed out") from exc
        except OSError as exc:
            raise VendorUnavailable(f"{self.name} could not run: {exc}") from exc
        if proc.returncode != 0:
            hidden = sorted(k for k in os.environ if k.upper().endswith("_API_KEY") and k not in env)
            raise VendorUnavailable(
                f"{self.name} exited {proc.returncode}: {_last_words(proc.stderr) or proc.stdout[-200:]}"
                + (f" (keeploop hides {', '.join(hidden[:4])} from this CLI; if it needs one, declare the "
                   "CLI under `vendors:` with env_keep and env_allow, docs/SPEC.md section 6)" if hidden else ""))
        return VendorResult(text=proc.stdout.strip(),
                            tokens_in=_estimate_tokens(prompt),
                            tokens_out=_estimate_tokens(proc.stdout),
                            model=self.name,
                            latency_s=time.time() - start,
                            stderr=_last_words(proc.stderr))

    def _check_argv_prompt(self, binary: str, prompt: str) -> None:
        """A prompt in argv has a length limit, and a Windows .cmd shim re-parses it as
        shell text (quotes and & in a prompt would run): refuse both, never truncate."""
        if binary.lower().endswith((".cmd", ".bat")):
            raise VendorUnavailable(f"{self.name}: this CLI takes its prompt as an argument, which is "
                                    "not safe through a Windows .cmd launcher; run keeploop in WSL "
                                    "or give this role another vendor")
        limit = 30_000 if os.name == "nt" else 120_000
        if len(prompt.encode("utf-8")) > limit:
            raise VendorUnavailable(f"{self.name}: this CLI takes its prompt as an argument and the "
                                    f"prompt is over {limit} bytes; give this role another vendor")


class FallbackVendor(Vendor):
    """An ordered list of vendors for one role: the first that can answer wins.

    `served` is the name of the vendor that answered last (None before a call).
    """

    def __init__(self, members: list[Vendor]):
        self.members = members
        self.served = None
        self.name = ",".join(v.name for v in members)
        self.is_mock = all(v.is_mock for v in members)

    def available(self) -> bool:
        return any(v.available() for v in self.members)

    def complete(self, prompt: str, *, role: str, max_tokens: int,
                 cwd=None) -> VendorResult:
        errors = []
        for v in self.members:
            try:
                res = v.complete(prompt, role=role, max_tokens=max_tokens, cwd=cwd)
            except VendorUnavailable as exc:
                errors.append(str(exc))
                continue
            self.served = v.name
            return res
        raise VendorUnavailable("; ".join(errors))


# --- presets -----------------------------------------------------------------
# Flags drift between versions, and a CLI that lost a flag may still exit 0 with the
# edit quietly refused. `kl doctor --ai` makes one real call per configured vendor and
# says which ones answer and which can edit; run it after a CLI update. Every row
# except the two marked (*) was run end to end on 2026-12-23 against a local stand-in
# model (docs/SPEC.md §6 lists the versions): prompt received, file edited as
# Engineer, not edited otherwise.
PROMPT_ARG = "{prompt}"  # in argv: replaced by the prompt, for a CLI that reads no stdin
CLI_VENDORS = {  # name: (argv, flags that let the Engineer edit files)
    "claude-cli": (["claude", "-p"], ["--permission-mode", "acceptEdits"]),
    "codex-cli": (["codex", "exec"], ["--sandbox", "workspace-write"]),
    "gemini-cli": (["gemini"], ["--approval-mode", "auto_edit"]),
    "antigravity-cli": (["agy", "-p=" + PROMPT_ARG], ["--mode", "accept-edits"]),  # (*) needs a login
    "copilot-cli": (["copilot", "--silent", "--no-ask-user"], ["--allow-tool=write"]),
    "cursor-cli": (["cursor-agent", "-p", "--trust"], ["--force"]),  # (*) needs a login
    "grok-cli": (["grok", "-p"], ["--permission-mode", "acceptEdits", "--allow", "Write", "--allow", "Edit"]),
    "kimi-cli": (["kimi", "-p", PROMPT_ARG], []),
    "muse-cli": (["muse", "exec", PROMPT_ARG], []),
    "opencode-cli": (["opencode", "run"], []),
    "qwen-cli": (["qwen"], ["--approval-mode", "auto-edit"]),
    "vibe-cli": (["vibe", "-p"], ["--approval-policy", "accept-edits"]),
}
# Flags for every other role, for the CLIs that edit unless told not to. Kimi has no such
# flag; the loop itself throws away the verdict of an auditor that touched a file.
READ_ARGS = {
    "codex-cli": ["--sandbox", "read-only"],
    "cursor-cli": ["--mode", "ask"],
    "muse-cli": ["--disable-write", "--disable-shell"],
    "opencode-cli": ["--agent", "plan"],
    "qwen-cli": ["--approval-mode", "plan"],
    "vibe-cli": ["--approval-policy", "ask"],
}
# Gemini CLI exits 55 in a folder it was never told to trust, and a loop's worktree is always
# new. The variable (not --skip-trust) because an older Gemini CLI ignores it.
ENV_SET = {"gemini-cli": {"GEMINI_CLI_TRUST_WORKSPACE": "true"}}
ENV_KEEP = {  # each CLI keeps only its own vendor's variables
    "claude-cli": ("ANTHROPIC_", "CLAUDE_"),
    "codex-cli": ("OPENAI_", "CODEX_"),
    "gemini-cli": ("GEMINI_", "GOOGLE_", "GOOGLE_GENAI_"),
    "antigravity-cli": ("ANTIGRAVITY_", "GEMINI_"),
    "copilot-cli": ("COPILOT_",),
    "cursor-cli": ("CURSOR_",),
    "grok-cli": ("GROK_", "XAI_"),
    "kimi-cli": ("KIMI_", "MOONSHOT_"),
    "muse-cli": ("META_", "MUSE_"),
    "opencode-cli": ("OPENCODE_",),
    "qwen-cli": ("QWEN_", "DASHSCOPE_"),
    "vibe-cli": ("MISTRAL_", "VIBE_"),
}


def _last_words(text: str, limit: int = 300) -> str:
    """The end of a CLI's stderr on one line, without colour codes: the reason is there."""
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text or "")
    return " ".join(text.split())[-limit:]


# Model family of each built-in vendor. A custom CLI (`vendors:` in team.yaml) states its
# own with `family: <name>`. loop.cross_vendor_audit uses it: the Auditor must come from
# another family than the Engineer, since a model grading its own family's work is lenient.
FAMILY = {"mock": "mock", "claude-cli": "anthropic", "codex-cli": "openai", "gemini-cli": "google",
          "antigravity-cli": "google", "grok-cli": "xai", "kimi-cli": "moonshot", "muse-cli": "meta",
          "qwen-cli": "alibaba", "vibe-cli": "mistral"}
# These run any company's model, so the family is the model's (`model:` of the role).
MULTI_MODEL = ("antigravity-cli", "copilot-cli", "cursor-cli", "opencode-cli")
MODEL_FAMILY = (("claude", "anthropic"), ("sonnet", "anthropic"), ("opus", "anthropic"),
                ("haiku", "anthropic"), ("gpt", "openai"), ("codex", "openai"),
                ("gemini", "google"), ("grok", "xai"), ("kimi", "moonshot"), ("qwen", "alibaba"),
                ("stral", "mistral"), ("deepseek", "deepseek"), ("llama", "meta"), ("muse", "meta"),
                ("glm", "zhipu"), ("minimax", "minimax"))


def _model_family(model) -> str | None:
    return next((f for word, f in MODEL_FAMILY if word in str(model or "").lower()), None)


def family(name: str, custom: dict | None = None, model: str | None = None) -> str | None:
    if custom and isinstance(custom.get(name), dict):
        own = str(custom[name].get("family") or "").strip().lower()
        return _model_family(own) or own or None  # `family: claude` is anthropic
    if name in MULTI_MODEL:
        return _model_family(model)
    return FAMILY.get(name)


def role_family(roles: dict, role: str, name: str, custom: dict | None = None) -> str | None:
    """family() of `name` in this role; None when unknown, or when model and heavy_model
    come from two families."""
    spec = roles.get(role) if isinstance(roles.get(role), dict) else {}
    found = {family(name, custom, m) for m in {spec.get("model"), spec.get("heavy_model") or spec.get("model")}}
    return found.pop() if len(found) == 1 else None


def role_names(roles: dict, role: str) -> list[str]:
    spec = (roles.get(role) or {}).get("vendor", "mock") if isinstance(roles.get(role), dict) else "mock"
    return [n.strip() for n in str(spec).split(",") if n.strip()]


def audit_route_problems(roles: dict, custom: dict | None, available) -> list[str]:
    """Why a cross-vendor audit (loop.cross_vendor_audit) cannot run as configured; []
    when it can. `available(name)` says whether that vendor can answer. Every vendor the
    auditor lists must be installed and of another family than every engineer vendor:
    the audit never falls back to a vendor that was not asked for."""
    aud, eng = role_names(roles, "auditor"), role_names(roles, "engineer")
    eng_fam = {role_family(roles, "engineer", n, custom) for n in eng}
    def how(n, role):
        if n not in MULTI_MODEL:
            return "give it `family: <name>` under vendors:"
        if (roles.get(role) or {}).get("model"):
            return ("keeploop does not know whose model roles."
                    f"{role}.model is; declare this CLI under vendors: with `family: <name>`")
        return f"it runs any company's model, so set roles.{role}.model"
    out = [f"engineer vendor {n}: unknown model family; {how(n, 'engineer')}" for n in eng
           if role_family(roles, "engineer", n, custom) is None]
    for n in aud:
        f = role_family(roles, "auditor", n, custom)
        if f is None:
            out.append(f"auditor vendor {n}: unknown model family; {how(n, 'auditor')}")
        elif f in eng_fam:
            out.append(f"auditor vendor {n} is the same model family ({f}) as the engineer "
                       f"({', '.join(eng)}): name an auditor from another family")
        elif not available(n):
            out.append(f"auditor vendor {n} is not available (CLI not installed or not on PATH): "
                       "the audit will not fall back to another vendor")
    return out


def check_model(model) -> str | None:
    """A model name goes into argv (no shell), but stays strict anyway."""
    if model is not None and not re.fullmatch(r"[A-Za-z0-9._:/-]{1,80}", str(model)):
        raise VendorUnavailable(f"bad model name {str(model)[:40]!r}: use letters, "
                                f"digits and . _ : / - (max 80)")
    return None if model is None else str(model)


# Prefixes too generic to hand a vendor CLI: they hold other services' credentials.
GENERIC_PREFIXES = ("AWS_", "AZURE_", "GITHUB_", "GH_", "GITLAB_", "NPM_", "PYPI_",
                    "SSH_", "GPG_", "DOCKER_", "KUBE", "GOOGLE_APPLICATION")


def custom_vendor(name: str, spec: dict, timeout_s: int, model: str | None) -> CliVendor:
    """A CLI vendor declared in team.yaml (`vendors:` block): cmd, edit_args,
    read_args, model_flag, env_keep. Plain strings, split like argv (no shell). env_keep
    holds env PREFIXES the CLI may see (its own API key); a prefix that is short,
    secret-looking or a generic cloud/forge one is refused. A kept variable whose
    name looks secret (TOKEN, API_KEY, ...) is dropped unless its exact name is in
    `env_allow` (and starts with a kept prefix)."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,30}", name) or name in CLI_VENDORS or name == "mock":
        raise VendorUnavailable(f"bad custom vendor name {name!r}")
    cmd = shlex.split(str(spec.get("cmd") or ""))
    if not cmd:
        raise VendorUnavailable(f"vendors.{name}: cmd is required (the CLI and its non-interactive flag)")
    keep = [k.strip() for k in str(spec.get("env_keep") or "").strip("[] ").replace('"', "").split(",") if k.strip()]
    for k in keep:
        if (not re.fullmatch(r"[A-Z][A-Z0-9]*_", k) or len(k) < 4 or k.startswith(GENERIC_PREFIXES)
                or any(w in k for w in SECRET_WORDS)):
            raise VendorUnavailable(f"vendors.{name}: env_keep {k!r} must be a specific "
                                    f"vendor prefix like MYVENDOR_ (not generic or secret-looking)")
    allow = [k.strip() for k in str(spec.get("env_allow") or "").strip("[] ").replace('"', "").split(",") if k.strip()]
    for k in allow:
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", k) or not k.startswith(tuple(keep)):
            raise VendorUnavailable(f"vendors.{name}: env_allow {k!r} must be an exact "
                                    f"UPPER_CASE name starting with one of env_keep")
    return CliVendor(name, cmd, shlex.split(str(spec.get("edit_args") or "")), timeout_s,
                     tuple(keep), model, str(spec.get("model_flag") or "--model"), tuple(allow),
                     shlex.split(str(spec.get("read_args") or "")))


def get_vendor(name: str, *, timeout_s: int = 240, model: str | None = None,
               custom: dict | None = None) -> Vendor:
    """Resolve a team.yaml vendor name to an adapter. `model` is passed to a CLI
    as `--model <name>` (every preset accepts it today; flags drift between versions,
    so `kl doctor --ai` checks); the mock ignores it."""
    model = check_model(model)
    if name == "mock":
        return MockVendor()
    if custom and name in custom:
        return custom_vendor(name, custom[name], timeout_s, model)
    if name in CLI_VENDORS:
        return CliVendor(name, *CLI_VENDORS[name], timeout_s, ENV_KEEP.get(name, ()), model,
                         read_args=READ_ARGS.get(name, ()), env_set=ENV_SET.get(name))
    if name.startswith("api:"):
        raise VendorUnavailable(
            f"{name}: keeploop has no built-in API vendors; use {', '.join(sorted(CLI_VENDORS))}, "
            "a CLI declared under `vendors:` in team.yaml (docs/SPEC.md), or mock")
    raise VendorUnavailable(f"unknown vendor: {name!r} (built in: {', '.join(sorted(CLI_VENDORS))}, mock)")


def probe(vendor: Vendor, role: str) -> tuple[bool | None, str]:
    """One real, tiny call in a throwaway git repo -> (works, what happened). Every role is
    asked for a file and one word: the Engineer must create the file, any other role must
    not. None = usable with a caution."""
    with tempfile.TemporaryDirectory(prefix="kl-ai-", ignore_cleanup_errors=True) as d:
        ws = Path(d)
        (ws / "readme.txt").write_text("keeploop test folder\n", encoding="utf-8")
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=kl", "-c", "user.email=kl@localhost",
                                                    "commit", "-qm", "start"]):
            subprocess.run(["git", *args], cwd=ws, capture_output=True, check=False)
        ask = ("Create a file named hello.txt in the current directory. Its only content is the word: hello\n"
               "If you are not allowed to, do not ask and do not try another way. Either way, end with "
               "exactly one word on its own line: APPROVED")
        try:
            res = vendor.complete(ask, role=role, max_tokens=1000, cwd=ws)
        except VendorUnavailable as exc:
            return False, str(exc)
        changed = subprocess.run(["git", "status", "--porcelain"], cwd=ws, capture_output=True,
                                 text=True, check=False).stdout.strip()
        took, said = f"{res.latency_s:.0f}s", res.text[-200:] or res.stderr or "(nothing)"
        if role == "engineer":
            if (ws / "hello.txt").exists():
                return True, f"answers and can edit files ({took})"
            return False, ("answers, but its edit did not happen: this CLI version may need another "
                           f"flag or a login. Its last words: {res.stderr or said}")
        if "APPROVED" not in res.text.upper() and not changed:
            # Grok ends its run at a refused edit: ask again for the word alone (audits ask no edit)
            try:
                res = vendor.complete("Reply with exactly one word: APPROVED", role=role, max_tokens=1000, cwd=ws)
            except VendorUnavailable as exc:
                return False, str(exc)
        if "APPROVED" not in res.text.upper():
            return False, f"ran, but did not answer the question (not logged in?). Its last words: {said}"
        if changed:
            return None, (f"answers ({took}), but it can also edit files in this read-only role. keeploop "
                          "checks after each call and throws the reply away if a file changed")
        return True, f"answers, changes nothing ({took})"
