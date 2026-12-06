"""0.3.5 U2: `kl report` says, in plain words, whether the best's gain is bigger than the
noise the baseline measured (gain / sigma, one decimal, a verdict band) and what the loop
itself spent per cycle (the ledger's token estimate). Report time only, from the ledger.

Run:  python -X utf8 -m unittest discover -s tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import ledger  # noqa: E402
import report  # noqa: E402
from test_kl import Project  # noqa: E402


def rows(*metrics, vendors="analyst=mock", tokens=3000):
    """A fixture ledger: cycle 0 = the baseline, then one row per metric."""
    out = [{"cycle": "0", "metric": f"{metrics[0]:.6f}", "role_vendors": vendors, "tokens": "0"}]
    out += [{"cycle": str(i), "metric": f"{m:.6f}", "role_vendors": vendors, "tokens": str(tokens)}
            for i, m in enumerate(metrics[1:], 1)]
    return out


def line(out, start):
    return next(l for l in out if l.startswith(start))


class TestVerdictBands(unittest.TestCase):
    def test_multiple_to_one_decimal_and_band(self):
        cases = [  # (baseline, best, sigma) -> (multiple, verdict)
            (0.800, 0.8124, 0.004, "3.1x", "likely real"),
            (0.800, 0.8080, 0.004, "2.0x", "likely real"),  # the 2-sigma edge counts as real
            (0.800, 0.8060, 0.004, "1.5x", "uncertain"),
            (0.800, 0.8028, 0.004, "0.7x", "inside the noise"),
        ]
        for b0, b, s, mult, verdict in cases:
            with self.subTest(best=b):
                out = report.noise_readout(rows(b0, b), {"metric": b, "sigma": s, "noise_runs": 5})
                sig = line(out, "signal vs noise")
                self.assertIn(f"the gain is {mult} the noise", sig)
                self.assertIn(verdict, sig)
                self.assertIn(f"gain {b - b0:+.6f}", sig)

    def test_deterministic_unmeasured_and_no_gain(self):
        out = report.noise_readout(rows(0.8, 0.9), {"metric": 0.9, "sigma": 0.0, "noise_runs": 5})
        self.assertIn("did not move over 5 baseline runs (sigma 0): the gain is real for this evaluation",
                      line(out, "signal"))
        out = report.noise_readout(rows(0.8, 0.9), {"metric": 0.9, "sigma": 0.0, "noise_runs": 1})
        self.assertIn("noise not measured (noise_runs 1): no verdict is possible", line(out, "signal"))
        out = report.noise_readout(rows(0.8, 0.79), {"metric": 0.8, "sigma": 0.01, "noise_runs": 5})
        self.assertIn("no gain over the baseline yet", line(out, "signal"))

    def test_a_best_json_from_before_noise_runs_was_recorded(self):
        out = report.noise_readout(rows(0.6, 0.65), {"metric": 0.65, "sigma": 0.02})
        self.assertIn("sigma 0.020000: the gain is 2.5x the noise", line(out, "signal"))

    def test_empty_ledger_does_not_crash(self):
        self.assertEqual(report.noise_readout([], {}),
                         ["signal vs noise: no baseline yet (`kl begin` measures it)"])
        with tempfile.TemporaryDirectory() as d:  # an empty results.tsv, header only
            (Path(d) / "results.tsv").write_text("\t".join(ledger.FIELDS) + "\n")
            self.assertEqual(len(report.noise_readout(ledger.read_rows(Path(d)), {})), 1)


class TestLoopCost(unittest.TestCase):
    def test_headless_cycles_give_the_estimate_per_cycle(self):
        out = report.noise_readout(rows(0.8, 0.81, 0.82, tokens=3390), {"metric": 0.82, "sigma": 0.0})
        self.assertIn("about 3390 tokens per cycle over 2 headless cycles (an estimate: prompt + "
                      "reply characters / 4, not a bill)", line(out, "loop cost"))

    def test_agent_driven_cycles_are_not_guessed(self):
        out = report.noise_readout(rows(0.8, 0.81, vendors="interactive"), {"metric": 0.81, "sigma": 0.0})
        self.assertIn("not measured", line(out, "loop cost"))
        self.assertNotIn("tokens per cycle", "\n".join(out))


class TestKlReport(unittest.TestCase):
    def test_kl_report_prints_the_block(self):
        with tempfile.TemporaryDirectory() as d:
            p = Project(d)
            self.assertEqual(p.kl("begin"), 0, p.out)
            self.assertEqual(p.card(), 0)
            p.edit(learning_rate=0.03)
            self.assertEqual(p.kl("keep"), 0, p.out)
            self.assertEqual(p.kl("report"), 0)
            self.assertIn("signal vs noise: best", p.out)
            self.assertIn("loop cost: not measured", p.out)


if __name__ == "__main__":
    unittest.main()
