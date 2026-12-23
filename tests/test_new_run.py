"""A saved best never judges scores from another evaluation, and `kl` never litters.

Run:  python -X utf8 -m unittest tests.test_new_run
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import kl  # noqa: E402
import ledger  # noqa: E402
import run as run_mod  # noqa: E402
from test_kl import Project  # noqa: E402

FIFTY = "print(50.0)\n"


class TestNewRun(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.p = Project(t.name)
        self.assertEqual(self.p.kl("begin"), 0, self.p.out)

    def test_a_new_evaluate_py_gets_a_new_baseline(self):
        """The demo's best (0.83) used to stay the bar, so any score of 50 was a keep."""
        (self.p.work / "holdout.py").unlink()
        (self.p.work / "evaluate.py").write_text(FIFTY, encoding="utf-8")
        self.assertEqual(self.p.kl("begin"), 1)  # a human decides
        self.assertEqual(self.p.kl("begin", "--accept-changes"), 0, self.p.out)
        self.assertIn("evaluate.py (or eval_cmd) changed", self.p.out)
        self.assertIn("best 50.000000", self.p.out)
        self.assertEqual([r["metric"] for r in self.p.rows()], ["50.000000"])  # one scale per ledger
        old = ledger.read_rows(self.p.state / "runs" / "001")
        self.assertEqual(old[0]["metric"][:4], "0.82")  # nothing was deleted
        self.p.kl("report")
        self.assertIn("baseline: 50.000000  best: 50.000000", self.p.out)

    def test_accept_changes_alone_keeps_the_run(self):
        with (self.p.work / "program.md").open("a", encoding="utf-8") as f:
            f.write("\nmore\n")
        self.assertEqual(self.p.kl("begin", "--accept-changes"), 0, self.p.out)
        self.assertFalse((self.p.state / "runs").exists())

    def test_the_headless_loop_stops_on_a_stale_best(self):
        (self.p.work / "evaluate.py").write_text(FIFTY, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(run_mod.run(self.p.work, mock=True, iterations=1), 1)
        self.assertIn("begin --accept-changes", out.getvalue())

    def test_a_folder_that_is_no_project_stays_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(kl.main(["--root", tmp, "status"]), 1)
            self.assertIn("no team.yaml in", out.getvalue())
            self.assertEqual(os.listdir(tmp), [])


if __name__ == "__main__":
    unittest.main()
