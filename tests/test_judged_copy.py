"""0.3.5 U3: examples/judged-copy, a judged (stochastic) score made usable by the keep law.
No engine change: evaluate.py asks a judge N times x K yes/no questions and prints the
share of YES. These tests hold the scorer to its contract and the README to the run it
quotes (the stub judge, replayed with KEEPLOOP_DEMO_SEED=1).

Run:  python -X utf8 -m unittest discover -s tests
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples" / "judged-copy"


def scorer_with_judge(tmp: Path, judge_src: str) -> Path:
    """A copy of evaluate.py whose JUDGE_CMD runs judge_src instead of the stub."""
    (tmp / "judge.py").write_text(judge_src, encoding="utf-8")
    text = (EX / "evaluate.py").read_text(encoding="utf-8")
    line = f"JUDGE_CMD = [sys.executable, {str(tmp / 'judge.py')!r}]"  # a function: no escape processing,
    text = re.sub(r"^JUDGE_CMD = .*$", lambda _: line, text, count=1, flags=re.M)  # so a Windows path survives
    (tmp / "evaluate.py").write_text(text, encoding="utf-8")
    (tmp / "ws").mkdir()
    shutil.copy(EX / "config.json", tmp / "ws" / "config.json")
    return tmp / "evaluate.py"


def score(evaluate: Path, ws: Path, env=None):
    return subprocess.run([sys.executable, str(evaluate), str(ws)], capture_output=True, text=True,
                          env={**os.environ, **(env or {})})


class TestScorer(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def test_all_yes_is_one_and_the_share_is_over_n_times_k(self):
        ev = scorer_with_judge(self.tmp, "import sys\nsys.stdin.read()\nfor i in range(1, 7): print(f'{i}: YES')\n")
        p = score(ev, self.tmp / "ws")
        self.assertEqual((p.returncode, p.stdout.strip()), (0, "1.000000"), p.stderr)

    def test_an_unreadable_judge_reply_is_a_crash_not_a_zero(self):
        ev = scorer_with_judge(self.tmp, "import sys\nsys.stdin.read()\nprint('looks great to me')\n")
        p = score(ev, self.tmp / "ws")
        self.assertEqual(p.returncode, 2)
        self.assertIn("judge reply has no YES/NO", p.stderr)
        self.assertEqual(p.stdout, "")

    def test_the_stub_is_noisy_and_seedable(self):
        ws = self.tmp / "ws"
        ws.mkdir()
        shutil.copy(EX / "config.json", ws / "config.json")
        runs = [score(EX / "evaluate.py", ws, {"KEEPLOOP_DEMO_SEED": "1", "KEEPLOOP_DEMO_STATE": str(self.tmp / f"s{i % 2}")})
                for i in range(4)]
        values = [float(r.stdout) for r in runs]
        self.assertEqual(values[0], values[1])  # same seed, same call counter: same answers
        for v in values:
            self.assertAlmostEqual(v * 18, round(v * 18), places=4)  # 3 samples x 6 questions
        state = self.tmp / "noisy"
        draws = {score(EX / "evaluate.py", ws, {"KEEPLOOP_DEMO_SEED": "1", "KEEPLOOP_DEMO_STATE": str(state)}).stdout
                 for _ in range(8)}
        self.assertGreater(len(draws), 1)  # the same copy does not always get the same score


class TestReadmeNumbers(unittest.TestCase):
    def test_the_quoted_run_replays(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "jc"
            subprocess.run([sys.executable, str(ROOT / "tools" / "make_sandbox.py"), str(EX), str(dest)],
                           check=True, capture_output=True)
            env = {**os.environ, "KEEPLOOP_DEMO_SEED": "1", "KEEPLOOP_DEMO_STATE": str(Path(d) / "calls")}
            kl_dir = dest / "kl"
            for argv in (["kl.py", "begin"], ["run.py", "--mock", "--iterations", "6"]):
                p = subprocess.run([sys.executable, *argv], cwd=kl_dir, env=env, capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            rows = (kl_dir / ".keeploop" / "results.tsv").read_text(encoding="utf-8").splitlines()[1:]
            ran = [(r.split("\t")[0], r.split("\t")[3], r.split("\t")[5]) for r in rows]
            calls = int((Path(d) / "calls").read_text())
            report = subprocess.run([sys.executable, "kl.py", "report"], cwd=kl_dir, env=env,
                                    capture_output=True, text=True).stdout
        readme = (EX / "README.md").read_text(encoding="utf-8")
        table = re.findall(r"^\| (\d) \| [^|]+ \| (\d\.\d{6})[^|]*\| \**(keep|discard)?[^|]*\|", readme, re.M)
        quoted = [(c, m, v or "keep") for c, m, v in table]  # the baseline row has no verdict
        self.assertEqual(quoted, ran)
        self.assertIn(f"**{calls} judge calls**", readme)
        mult = re.search(r"the gain is (\d+\.\d)x the noise -> likely real", report).group(1)
        self.assertIn(f"the gain is {mult}x the noise -> likely real", readme)


if __name__ == "__main__":
    unittest.main()
