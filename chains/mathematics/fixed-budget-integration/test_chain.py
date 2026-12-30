"""Tests restricted to the public chain tree. No reference solutions required."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from assemble import ROOT, make
from smoke import replay


class PublicChain(unittest.TestCase):
    def test_isolation_and_replay(self):
        for node in "abc":
            with self.subTest(node=node), TemporaryDirectory() as tmp:
                out = make(node, Path(tmp) / "public")
                source = ROOT / "tasks" / ("node_" + node)
                self.assertEqual(
                    (out / "assets/prior_code/solver.py").read_bytes(),
                    (source / "solver.py").read_bytes(),
                )
                params = json.loads((out / "protocol.json").read_text())
                self.assertFalse(
                    {"reference_budget", "paper_protocol_differences"}.intersection(
                        params
                    )
                )
                self.assertEqual(params["seeds"], [11, 29])
                self.assertEqual(len(params["evidence_rubric"]), 6)
                weights = json.loads((out / "rubric.json").read_text())["weights"]
                self.assertEqual(sum(weights.values()), 100)
                self.assertGreater(min(weights.values()), 0)
                data = out / "assets/data"
                rows = [
                    r for f in data.glob("*.json") for r in json.loads(f.read_text())
                ]
                self.assertEqual(len(rows), 12)
                self.assertEqual(len({r["design_key"] for r in rows}), 12)
                for r in rows:
                    self.assertEqual(len(r["values"]), 4096)
                    self.assertEqual(len(r["known"]), 5 if node == "a" else 0)
                got = replay(out)
                expected = json.loads(
                    (ROOT / "calibration" / ("node_" + node + ".json")).read_text()
                )
                self.assertEqual(got["runs"], 2)
                for split in ("train", "validation"):
                    self.assertAlmostEqual(
                        got["starter"][split]["rmse"],
                        expected["starter"][split]["rmse"],
                        delta=1e-10,
                    )

    def test_fresh_output_and_node(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                make("a", Path(tmp))
            with self.assertRaises(ValueError):
                make("other", Path(tmp) / "bad")


if __name__ == "__main__":
    unittest.main()
