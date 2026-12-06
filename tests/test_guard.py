"""0.3.5 U1: the guard metric. evaluate.py may print `guard: <number>` next to its metric;
team.yaml says which way is better (loop.guard_direction). A change that wins the metric
but moves the guard the bad way by more than noise_z x the guard's sigma is discarded.
The guard's sigma comes from the same baseline runs as the metric's: no extra evaluation.
A loop without a guard line writes the 0.3.4 ledger and best.json, byte for byte.

Run:  python -X utf8 -m unittest discover -s tests
"""

import contextlib
import io
import json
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

# The guard wobbles through this cycle on successive runs; the metric does not move.
# pstdev([0, .02, -.02, .01, -.01]) = 0.014142, so 2 sigma = 0.028284.
SCORER = '''import json, sys
from pathlib import Path
cfg = json.loads((Path(sys.argv[1]) / "config.json").read_text())
c = Path({counter!r})
n = int(c.read_text()) if c.exists() else 0
c.write_text(str(n + 1))
wobble = [0.0, 0.02, -0.02, 0.01, -0.01][n % 5]
{guard_line}
print(f"{{1 - abs(cfg['learning_rate'] - 0.03) * 10:.6f}}")
'''
GUARD_LINE = 'print(f"guard: {cfg[\'batch_size\'] + wobble:.4f}")'


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def project(self, direction="lower", guard=True, begin=True):
        (self.tmp / "p").mkdir()
        edit = (lambda t: t.replace("\nloop:\n", f"\nloop:\n  guard_direction: {direction}\n", 1)) if direction else None
        p = Project(str(self.tmp / "p"), edit_team=edit)
        (p.work / "evaluate.py").write_text(SCORER.format(
            counter=str(self.tmp / "counter"), guard_line=GUARD_LINE if guard else ""), encoding="utf-8")
        (p.work / "holdout.py").unlink()  # the demo holdout imports the demo scorer
        if begin:
            self.assertEqual(p.kl("begin"), 0, p.out)
        return p

    def best(self, p):
        return json.loads((p.state / "best.json").read_text())


class TestGuardKeepRule(Base):
    def test_baseline_measures_the_guard_from_the_same_runs(self):
        p = self.project()
        best = self.best(p)
        self.assertAlmostEqual(best["guard"], 32.0)
        self.assertAlmostEqual(best["guard_sigma"], 0.014142, places=6)
        self.assertEqual(int((self.tmp / "counter").read_text()), best["noise_runs"])  # no extra run
        self.assertIn("guard = 32.000000", p.out)
        header = (p.state / "results.tsv").read_text().splitlines()[0].split("\t")
        self.assertEqual(header, ledger.FIELDS + ["guard"])

    def test_metric_win_that_breaks_the_guard_is_discarded(self):
        p = self.project()
        p.edit(learning_rate=0.03, batch_size=64)  # metric 1.0 > 0.8, guard 64 > 32 + 2 sigma
        cards = Path(tempfile.mkdtemp())
        (cards / "c.md").write_text("HYPOTHESIS: lr 0.03 and batch 64 help\nALTERNATIVES: noise\n"
                                    "CHANGE: config.json\nEXPECT: higher\nREJECT IF: metric <= the keep bar\n"
                                    "MISSING: none\n", encoding="utf-8")
        self.assertEqual(p.kl("try", str(cards / "c.md")), kl.EXIT_DISCARDED, p.out)
        row = p.rows()[-1]
        self.assertEqual(row["status"], "discard")
        self.assertIn("won the metric, broke the guard", row["description"])
        self.assertAlmostEqual(float(row["guard"]), 64.0, delta=0.03)
        self.assertAlmostEqual(self.best(p)["metric"], 0.8)  # the best did not move
        self.assertNotIn("WAIT audit", p.out)  # discarded before any audit was asked for

    def test_both_improve_is_kept_and_the_guard_moves(self):
        p = self.project()
        self.assertEqual(p.card(), 0)
        p.edit(learning_rate=0.03, batch_size=16)
        self.assertEqual(p.kl("eval"), 0, p.out)
        self.assertIn("-> holds", p.out)
        self.assertEqual(p.kl("keep"), 0, p.out)
        self.assertAlmostEqual(self.best(p)["guard"], 16.0, delta=0.03)  # as measured, wobble included
        self.assertAlmostEqual(float(p.rows()[-1]["guard"]), 16.0, delta=0.03)

    def test_a_guard_move_inside_its_noise_is_kept(self):
        p = self.project()
        self.assertEqual(p.card(), 0)
        p.edit(learning_rate=0.03, batch_size=32)
        (self.tmp / "counter").write_text("1")  # the next run wobbles +0.02: worse than best, inside 2 sigma
        self.assertEqual(p.kl("keep"), 0, p.out)
        self.assertAlmostEqual(self.best(p)["guard"], 32.02)

    def test_higher_direction(self):
        p = self.project(direction="higher")
        self.assertEqual(p.card(), 0)
        p.edit(learning_rate=0.03, batch_size=16)  # guard falls: bad when higher is better
        self.assertNotEqual(p.kl("keep"), 0)
        self.assertIn("won the metric, broke the guard", p.out)

    def test_guard_broken_reason_names_the_numbers(self):
        best = {"guard": 10.0, "guard_sigma": 0.5}
        cfg = {"guard_direction": "lower", "noise_z": 2.0}
        self.assertIsNone(run_mod.guard_broken(11.0, best, cfg))  # limit 11.0
        why = run_mod.guard_broken(11.5, best, cfg)
        self.assertIn("limit 11.000000 = best + 2σ, σ 0.500000", why)
        self.assertIsNone(run_mod.guard_broken(99.0, best, {"guard_direction": None, "noise_z": 2.0}))
        self.assertIsNone(run_mod.guard_broken(99.0, {}, cfg))  # no guard in the baseline: not enforced


class TestHeadlessRun(Base):
    def test_run_py_discards_the_guard_breaker_before_the_auditor(self):
        p = self.project(begin=False)
        (p.work / "mock_script.json").write_text(json.dumps([
            {"hypothesis": "Batch 64 with lr 0.03 is better.", "set": {"learning_rate": 0.03, "batch_size": 64}},
            {"hypothesis": "Batch 16 with lr 0.03 is better.", "set": {"learning_rate": 0.03, "batch_size": 16}},
        ]), encoding="utf-8")
        audits = []
        real = run_mod.audit_prompt

        def counted(*a, **k):
            audits.append(1)
            return real(*a, **k)
        run_mod.audit_prompt = counted
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                rc = run_mod.run(p.work, mock=True, iterations=2)
        finally:
            run_mod.audit_prompt = real
        self.assertEqual(rc, 0, out.getvalue())
        rows = [r for r in p.rows() if int(r["cycle"]) >= 1]
        self.assertEqual([r["status"] for r in rows], ["discard", "keep"])
        self.assertIn("won the metric, broke the guard", rows[0]["description"])
        self.assertEqual(len(audits), 1)  # only the keep was audited
        self.assertAlmostEqual(self.best(p)["guard"], 16.0, delta=0.03)


class TestNoGuardIsThe034Format(Base):
    def test_no_guard_line_no_direction_writes_the_old_files(self):
        p = self.project(direction=None, guard=False)
        self.assertEqual((p.state / "results.tsv").read_text().splitlines()[0].split("\t"), ledger.FIELDS)
        self.assertFalse({"guard", "guard_sigma"} & set(self.best(p)))
        self.assertEqual(p.card(), 0)
        p.edit(learning_rate=0.03, batch_size=64)
        self.assertEqual(p.kl("keep"), 0, p.out)  # no guard: the metric alone decides
        self.assertNotIn("guard", (p.state / "results.tsv").read_text())


class TestDoctor(Base):
    def test_guard_line_without_direction_is_a_config_error(self):
        p = self.project(direction=None, begin=False)
        self.assertEqual(p.kl("begin"), 0, p.out)
        self.assertIn("evaluate.py prints a `guard:` line but team.yaml declares no", p.out)
        self.assertEqual(p.kl("doctor"), 1, p.out)
        self.assertIn("CONFIG ERROR: evaluate.py prints a `guard:` line", p.out)
        self.assertIn("keeploop will not guess", p.out)

    def test_direction_without_guard_line_is_refused(self):
        p = self.project(guard=False, begin=False)
        self.assertNotEqual(p.kl("begin"), 0)
        self.assertIn("printed no `guard: <number>` line", p.out)
        self.assertEqual(p.kl("doctor"), 1, p.out)
        self.assertIn("CONFIG ERROR: loop.guard_direction is lower", p.out)

    def test_doctor_reports_the_guard_noise(self):
        p = self.project()
        self.assertEqual(p.kl("doctor"), 0, p.out)
        self.assertIn("guard (lower is better)", p.out)

    def test_unknown_direction_is_refused(self):
        p = self.project(direction="sideways", begin=False)
        self.assertNotEqual(p.kl("begin"), 0)
        self.assertIn("guard_direction", p.out)


if __name__ == "__main__":
    unittest.main()
