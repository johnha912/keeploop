"""0.3.5 U4: an opt-in cross-vendor Auditor (loop.cross_vendor_audit). When on, every
vendor the auditor lists must be installed and of another model family than every
engineer vendor; run.py refuses before the first cycle instead of falling back, kl
doctor reports it as a configuration error, kl audit refuses a same-family vendor, and
kl try names the auditor CLI to use. Off (the default), nothing changes.

Run:  python -X utf8 -m unittest discover -s tests
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import kl  # noqa: E402
import run as run_mod  # noqa: E402
import vendors  # noqa: E402
from test_kl import Project  # noqa: E402


def roles(engineer, auditor):
    return {"engineer": {"vendor": engineer}, "auditor": {"vendor": auditor}}


def only(*names):
    return lambda n: n in names


class TestRouting(unittest.TestCase):
    def test_another_family_that_is_installed_passes(self):
        self.assertEqual(vendors.audit_route_problems(roles("claude-cli", "codex-cli"), None,
                                                      only("codex-cli")), [])
        self.assertEqual(vendors.audit_route_problems(roles("codex-cli", "gemini-cli, claude-cli"), None,
                                                      only("gemini-cli", "claude-cli")), [])

    def test_same_family_unavailable_and_unknown_are_named(self):
        same = vendors.audit_route_problems(roles("claude-cli", "claude-cli"), None, only("claude-cli"))
        self.assertIn("same model family (anthropic)", same[0])
        gone = vendors.audit_route_problems(roles("claude-cli", "codex-cli"), None, only())
        self.assertIn("not available", gone[0])
        self.assertIn("will not fall back", gone[0])
        # a fallback list may not end on the engineer's family
        mixed = vendors.audit_route_problems(roles("claude-cli", "codex-cli, claude-cli"), None,
                                             only("codex-cli", "claude-cli"))
        self.assertEqual(len(mixed), 1)
        self.assertIn("auditor vendor claude-cli is the same model family", mixed[0])
        custom = {"myjudge": {"cmd": "myjudge -p"}}
        self.assertIn("unknown model family", vendors.audit_route_problems(
            roles("claude-cli", "myjudge"), custom, only("myjudge"))[0])
        custom["myjudge"]["family"] = "Mistral"
        self.assertEqual(vendors.audit_route_problems(roles("claude-cli", "myjudge"), custom, only("myjudge")), [])


def team_edit(auditor="codex-cli", on=True, extra=""):
    def edit(t):
        t = t.replace("  engineer:\n    vendor: mock", "  engineer:\n    vendor: claude-cli", 1)
        t = t.replace("  auditor:\n    vendor: mock", f"  auditor:\n    vendor: {auditor}", 1)
        return t.replace("\nloop:\n", "\nloop:\n  cross_vendor_audit: true\n" + extra, 1) if on else t
    return edit


class TestRunRefuses(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def run_loop(self, installed, auditor="codex-cli", on=True, mock_mode=False):
        p = Project(self._tmp.name, edit_team=team_edit(auditor, on))
        with mock.patch.object(vendors.CliVendor, "available", lambda v: v.name in installed), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            rc = run_mod.run(p.work, mock=mock_mode, iterations=1)
        return rc, out.getvalue(), p

    def test_missing_cross_vendor_auditor_refuses_before_any_cycle(self):
        rc, out, p = self.run_loop({"claude-cli"})
        self.assertEqual(rc, 1)
        self.assertIn("loop.cross_vendor_audit: auditor vendor codex-cli is not available", out)
        self.assertEqual([r for r in p.rows() if int(r["cycle"]) >= 1], [])

    def test_same_family_auditor_refuses(self):
        rc, out, _ = self.run_loop({"claude-cli"}, auditor="claude-cli")
        self.assertEqual(rc, 1)
        self.assertIn("same model family (anthropic)", out)

    def test_off_by_default_keeps_the_old_preflight(self):
        rc, out, _ = self.run_loop({"claude-cli"}, on=False)
        self.assertNotIn("cross_vendor_audit", out)
        self.assertIn("auditor: none of ['codex-cli'] is available", out)  # the 0.3.4 message

    def test_mock_runs_skip_the_check(self):
        rc, out, _ = self.run_loop(set(), mock_mode=True)
        self.assertEqual(rc, 0, out)


class TestKl(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def project(self, **kw):
        p = Project(self._tmp.name, edit_team=team_edit(**kw))
        self.assertEqual(p.kl("begin"), 0, p.out)
        return p

    def test_doctor_reports_an_unavailable_auditor_as_a_config_error(self):
        p = self.project()
        with mock.patch.object(vendors.CliVendor, "available", lambda v: v.name == "claude-cli"):
            self.assertEqual(p.kl("doctor"), 1, p.out)
        self.assertIn("CONFIG ERROR: loop.cross_vendor_audit: auditor vendor codex-cli is not available", p.out)
        with mock.patch.object(vendors.CliVendor, "available", lambda v: True):
            self.assertEqual(p.kl("doctor"), 0, p.out)
        self.assertIn("cross-vendor audit: auditor codex-cli (openai), engineer claude-cli (anthropic)", p.out)

    def test_doctor_is_silent_when_off(self):
        p = self.project(on=False)
        self.assertEqual(p.kl("doctor"), 0, p.out)
        self.assertNotIn("cross-vendor", p.out)

    def test_kl_audit_refuses_a_same_family_vendor(self):
        p = self.project()
        self.assertEqual(p.card(), 0)
        p.edit(learning_rate=0.03)
        self.assertNotEqual(p.kl("audit", "--vendor", "claude-cli"), 0)
        self.assertIn("is not another model family than the engineer", p.out)

    def test_kl_try_names_the_auditor_cli(self):
        p = self.project(extra="  audit_every_keep: true\n")  # kl try waits for an audit
        p.edit(learning_rate=0.03)
        cards = Path(tempfile.mkdtemp())
        (cards / "c.md").write_text("HYPOTHESIS: lr 0.012 helps a little\nALTERNATIVES: noise\nCHANGE: config.json\n"
                                    "EXPECT: higher\nREJECT IF: metric <= the keep bar\nMISSING: none\n")
        rc = p.kl("try", str(cards / "c.md"))
        self.assertEqual(rc, kl.EXIT_WAIT, p.out)
        self.assertIn("cross-vendor audit is on: the verdict must come from codex-cli", p.out)


if __name__ == "__main__":
    unittest.main()
