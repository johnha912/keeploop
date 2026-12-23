"""The AI CLI presets (Codex, Gemini, Copilot, Grok, Muse...): the exact command each one
gets, where its prompt goes, what it may see, and that a CLI works in the folder it was
given. The real binaries are not needed: a small Python script stands in for one. The
flags themselves were checked against the real CLIs (docs/SPEC.md section 6 lists the
versions); `kl doctor --ai` repeats that check on a user's machine.

Run:  python -X utf8 -m unittest discover -s tests
"""

import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import run as run_mod  # noqa: E402
import vendors  # noqa: E402
from test_kl import Project  # noqa: E402

# A stand-in CLI: creates hello.txt in $PWD (as OpenCode does) when told --edit, and prints.
FAKE = """import os, sys
prompt = sys.stdin.read()
if "--edit" in sys.argv:
    open(os.path.join(os.environ.get("PWD") or os.getcwd(), "hello.txt"), "w").write("hello")
if "--quiet-fail" in sys.argv:
    sys.stderr.write("\\x1b[31mlog in first\\x1b[0m\\n")
print("Please log in" if "--login" in sys.argv else "APPROVED")
"""


class Calls(unittest.TestCase):
    """complete() with subprocess.run replaced: what would have been started."""

    def call(self, name, role, prompt="do it", model=None, binary="/bin/x"):
        seen = {}

        def fake(argv, stdin, timeout_s, **kw):
            seen.update(argv=argv, input=stdin, **kw)
            return subprocess.CompletedProcess(argv, 0, "ok", "")
        with mock.patch.object(vendors.shutil, "which", lambda n: binary), \
                mock.patch.object(vendors, "run_tree", fake):
            vendors.get_vendor(name, model=model).complete(prompt, role=role, max_tokens=9, cwd=ROOT)
        return seen

    def test_only_the_engineer_gets_edit_flags(self):
        for name, (argv, edit) in vendors.CLI_VENDORS.items():
            with self.subTest(vendor=name):
                eng, aud = self.call(name, "engineer"), self.call(name, "auditor")
                read = vendors.READ_ARGS.get(name, [])
                self.assertEqual(eng["argv"][len(argv):], edit)
                self.assertEqual(aud["argv"][len(argv):], read)
                self.assertTrue(edit != read or name == "kimi-cli", "nothing tells the roles apart")
                self.assertIn("do it", " ".join(eng["argv"]) + eng["input"])
                self.assertIn(name, vendors.ENV_KEEP)
                self.assertEqual(eng["env"]["PWD"], str(ROOT))  # OpenCode edits $PWD, not the cwd

    def test_codex_and_gemini_use_flags_that_exist_today(self):
        self.assertEqual(self.call("codex-cli", "engineer")["argv"][1:], ["exec", "--sandbox", "workspace-write"])
        self.assertEqual(self.call("gemini-cli", "auditor")["env"]["GEMINI_CLI_TRUST_WORKSPACE"], "true")
        self.assertNotIn("GEMINI_CLI_TRUST_WORKSPACE", self.call("codex-cli", "engineer")["env"])

    def test_a_cli_that_reads_no_stdin_gets_the_prompt_as_one_argument(self):
        for name in ("kimi-cli", "muse-cli", "antigravity-cli"):
            with self.subTest(vendor=name):
                text = 'say "hi" & echo {x}\nline 2'
                got = self.call(name, "auditor", text, model="m1")
                self.assertEqual(sum(text in a for a in got["argv"]), 1)
                self.assertEqual(got["input"], "")
                self.assertEqual(got["argv"][-2:], ["--model", "m1"])
                self.assertNotIn("--yolo", self.call(name, "auditor", "--yolo")["argv"])

    def test_a_prompt_argument_is_refused_when_unsafe_or_too_long(self):
        with self.assertRaisesRegex(vendors.VendorUnavailable, "Windows"):
            self.call("kimi-cli", "auditor", binary="C:\\npm\\kimi.CMD")
        with self.assertRaisesRegex(vendors.VendorUnavailable, "over"):
            self.call("kimi-cli", "auditor", "x" * 120_001)
        self.call("codex-cli", "auditor", "x" * 200_000, binary="C:\\npm\\codex.CMD")  # stdin: no limit


class TestFamilies(unittest.TestCase):
    def test_every_preset_has_a_family_or_takes_it_from_the_model(self):
        for name in vendors.CLI_VENDORS:
            self.assertTrue(name in vendors.FAMILY or name in vendors.MULTI_MODEL, name)
        self.assertIsNone(vendors.family("copilot-cli"))
        self.assertEqual(vendors.family("copilot-cli", model="claude-sonnet"), "anthropic")
        self.assertEqual(vendors.family("opencode-cli", model="mistral/devstral"), "mistral")

    def test_the_cross_vendor_rule_sees_through_a_multi_model_cli(self):
        def problems(model):
            aud = {"vendor": "copilot-cli", **({"model": model} if model else {})}
            return vendors.audit_route_problems({"engineer": {"vendor": "claude-cli"}, "auditor": aud},
                                                None, lambda n: True)
        self.assertEqual(problems("gpt-x"), [])
        self.assertIn("same model family", problems("claude-x")[0])
        self.assertIn("set roles.auditor.model", problems(None)[0])
        self.assertIn("does not know whose model", problems("mystery-9")[0])

    def test_custom_vendors_state_their_family(self):
        mine = {"mine": {"cmd": "mine", "family": "Claude"}, "blank": {"cmd": "blank"}}

        def problems(eng, aud):
            return vendors.audit_route_problems({"engineer": {"vendor": eng}, "auditor": {"vendor": aud}},
                                                mine, lambda n: True)
        self.assertIn("same model family", problems("mine", "claude-cli")[0])
        self.assertIn("engineer vendor blank: unknown", problems("blank", "codex-cli")[0])


class TestVerdictsAndCards(unittest.TestCase):
    def test_a_bullet_in_front_is_read_through(self):
        # Kimi prints a bullet before its answer and indents the lines after it
        self.assertTrue(run_mod.approved("\u2022 APPROVED\n  fine"))
        self.assertFalse(run_mod.approved("\u2022 NOT APPROVED"))
        card = run_mod.parse_card("\u2022 HYPOTHESIS: a\n  CHANGE: b\n  REJECT IF: c < 1\n  MISSING: none")
        self.assertEqual((card["hypothesis"], card["change"]), ("a", "b"))


class TestDoctorAi(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.fake = Path(self._tmp.name) / "fake.py"
        self.fake.write_text(FAKE, encoding="utf-8")

    def vendor(self, edit="--edit", read=""):
        py = Path(sys.executable).as_posix()
        spec = {"cmd": f'"{py}" "{self.fake.as_posix()}"', "edit_args": edit, "read_args": read}
        return vendors.get_vendor("mine", custom={"mine": spec}, timeout_s=60)

    def test_probe_tells_a_working_cli_from_a_broken_one(self):
        with mock.patch.dict(os.environ, {"PWD": self._tmp.name}):  # must not be where it edits
            self.assertTrue(vendors.probe(self.vendor(), "engineer")[0])
        self.assertFalse((Path(self._tmp.name) / "hello.txt").exists())
        self.assertTrue(vendors.probe(self.vendor(), "auditor")[0])
        ok, why = vendors.probe(self.vendor(edit="--quiet-fail"), "engineer")
        self.assertFalse(ok)
        self.assertIn("log in first", why)
        self.assertNotIn("\x1b", why)
        ok, why = vendors.probe(self.vendor(read="--edit"), "auditor")
        self.assertIsNone(ok)  # usable: the loop checks after each call
        self.assertIn("read-only role", why)
        ok, why = vendors.probe(self.vendor(read="--login"), "auditor")  # exit 0, but no answer
        self.assertFalse(ok)
        self.assertIn("Please log in", why)

    def test_probe_accepts_a_cli_that_stops_at_a_refused_edit(self):
        """Grok ends a headless run at a blocked write: it works as an Auditor all the same."""
        class Stops(vendors.Vendor):
            name = "stops"

            def complete(self, prompt, *, role, max_tokens, cwd=None):
                said = "permission required: Write was not run" if "hello.txt" in prompt else "APPROVED"
                return vendors.VendorResult(said, 1, 1, "m", 0.0)
        self.assertEqual(vendors.probe(Stops(), "auditor")[0], True)
        self.assertFalse(vendors.probe(Stops(), "engineer")[0])

    def test_a_timeout_ends_the_whole_process_tree(self):
        mark = Path(self._tmp.name) / "late.txt"
        child = f"import time; time.sleep(2.5); open({mark.as_posix()!r}, 'w').write('x')"
        parent = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {child!r}])"
        with self.assertRaises(subprocess.TimeoutExpired):
            vendors.run_tree([sys.executable, "-c", parent], "", 1)
        time.sleep(2.5)
        self.assertFalse(mark.exists(), "a CLI kept working after its timeout")

    def test_a_failure_names_the_keys_that_were_hidden(self):
        self.fake.write_text("raise SystemExit('no credentials')", encoding="utf-8")
        with mock.patch.dict(os.environ, {"OTHER_API_KEY": "s3cret"}):
            ok, why = vendors.probe(self.vendor(), "engineer")
        self.assertFalse(ok)
        self.assertIn("OTHER_API_KEY", why)
        self.assertNotIn("s3cret", why)

    def test_the_command_needs_no_ai_and_reports_each_one(self):
        p = Project(self._tmp.name)
        self.assertEqual(p.kl("doctor", "--ai"), 0)
        self.assertIn("none is needed", p.out)
        self.assertEqual(p.kl("doctor", "--ai", "no-such-cli"), 1)
        self.assertIn("FAIL no-such-cli as engineer", p.out)


class TestKlUsesTheConfiguredModel(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def test_kl_audit_runs_the_auditors_model(self):
        def edit(t):
            return t.replace("  auditor:\n    vendor: mock", "  auditor:\n    vendor: codex-cli\n    model: m-7", 1)
        p = Project(self._tmp.name, edit_team=edit)
        self.assertEqual(p.kl("begin"), 0, p.out)
        self.assertEqual(p.card(), 0, p.out)
        p.edit(learning_rate=0.03)
        seen = []

        def fake(self, prompt, **kw):
            seen.append(self.model)
            return vendors.VendorResult("APPROVED", 1, 1, self.name, 0.1)
        with mock.patch.object(vendors.CliVendor, "available", lambda v: True), \
                mock.patch.object(vendors.CliVendor, "complete", fake):
            self.assertEqual(p.kl("audit", "--vendor", "codex-cli"), 0, p.out)
        self.assertEqual(seen, ["m-7"])

    def test_begin_refuses_a_run_that_belongs_to_another_workspace(self):
        p = Project(self._tmp.name)
        self.assertEqual(p.kl("begin"), 0, p.out)
        other = Path(self._tmp.name) / "other"
        other.mkdir()
        (other / "a.txt").write_text("a", encoding="utf-8")
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=a", "-c", "user.email=a@b", "commit", "-qm", "i"]):
            subprocess.run(["git", *args], cwd=other, check=True, capture_output=True)
        team = p.work / "team.yaml"
        team.write_text(re.sub(r"(?m)^workspace: .*$", lambda m: f"workspace: {other.as_posix()}",
                               team.read_text(encoding="utf-8")), encoding="utf-8")
        self.assertEqual(p.kl("begin"), 1)
        self.assertIn("belongs to another workspace", p.out)


class TestSkillFiles(unittest.TestCase):
    """A skill loads only if its header is valid YAML; Codex, Cursor, Gemini CLI, Kimi, Muse,
    Qwen and Vibe look for it in .agents/skills, Claude Code in .claude/skills."""

    def test_headers_are_valid_yaml(self):
        files = sorted([*ROOT.glob(".claude/**/*.md"), *ROOT.glob(".agents/**/*.md"), *ROOT.glob("lite/KEEPLOOP*.md")])
        files = [f for f in files if "worktrees" not in f.parts]
        self.assertGreater(len(files), 12)
        for f in files:
            head = re.match(r"---\n(.*?)\n---\n", f.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(head, f)
            for line in head.group(1).splitlines():
                key, _, value = line.partition(": ")
                with self.subTest(file=f.name, key=key):
                    self.assertRegex(key, r"^[a-z-]+$")
                    if not re.fullmatch(r'"[^"\\]*"', value):  # plain text may not hold `: ` or ` #`
                        self.assertNotRegex(value, r": | #|^[\"'\[{&*!|>%@`]")

    def test_both_skill_folders_hold_the_same_skill(self):
        a, b = (ROOT / d / "skills/keeploop/SKILL.md" for d in (".agents", ".claude"))
        self.assertEqual(a.read_bytes(), b.read_bytes(), "copy .claude/skills/keeploop to .agents/skills/keeploop")

    def test_kl_init_ships_both(self):
        import scaffold
        files = scaffold.framework_files(ROOT)
        self.assertIn(".agents/skills/keeploop/SKILL.md", files)
        self.assertIn(".claude/skills/keeploop/SKILL.md", files)

    def test_the_spec_and_team_yaml_name_every_preset(self):
        spec = (ROOT / "docs/SPEC.md").read_text(encoding="utf-8")
        team = (ROOT / "team.yaml").read_text(encoding="utf-8")
        for name, (argv, edit) in vendors.CLI_VENDORS.items():
            row = next((x for x in spec.splitlines() if x.startswith(f"| `{name}` |")), "")
            with self.subTest(vendor=name):
                self.assertIn(name, team)
                self.assertIn(f"`{' '.join(argv)}`", row)
                for flags in (edit, vendors.READ_ARGS.get(name, [])):
                    self.assertIn(" ".join(flags), row)
                for prefix in vendors.ENV_KEEP[name]:
                    self.assertIn(f"`{prefix}`", row)


if __name__ == "__main__":
    unittest.main()
