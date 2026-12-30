"""Public checks: identities, not just comparison to one controller."""
import itertools
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from assemble import ROOT, assemble
sys.path.insert(0,str(ROOT/"common"))
import engine


def read(p):
    return json.loads(p.read_text())


class TestChain(unittest.TestCase):
    def test_isolated_replays(self):
        for n in "abc":
            with self.subTest(node=n), tempfile.TemporaryDirectory() as d:
                root = Path(d)/"public"
                assemble(n,root)
                self.assertEqual(read(root/"assets/data/inputs.json"),{"node":"node_"+n})
                self.assertEqual(read(root/"rubric.json")["weights"],
                                 {"starter":10,"successor":80,"process":10})
                policy = read(root/"assets/prior_code/policy.json")
                measure = runpy.run_path(str(root/"tools/engine.py"))["measure"]
                control = read(ROOT/f"calibration/node_{n}.json")["public_control_replay"]
                examples = read(root/"assets/data/examples.json")
                self.assertTrue(examples)
                for row in examples:
                    self.assertEqual(row["input"]["node"], "node_"+n)
                    self.assertEqual(len(row["output"]), 2 if n=="b" else 3)
                    self.assertTrue(np.isfinite(row["output"]).all())
                for split in ("train","validation"):
                    groups = read(root/f"assets/data/{split}.json")
                    self.assertEqual(sorted(map(int,groups)),[11,29,47])
                    for seed,cases in groups.items():
                        self.assertEqual(len(cases),6)
                        self.assertEqual(len(cases[0]["modes"]),dict(a=0,b=2,c=6)[n])
                        stats = measure(cases,policy)
                        self.assertEqual(stats["sweeps"],control[split][seed]["sweeps"])
                        batches = itertools.combinations(stats["sweeps"],3 if n=="a" else 2)
                        self.assertAlmostEqual(stats["work"],np.mean([max(b) for b in batches]))
                        self.assertLessEqual(stats["marginal"],3e-9)
                        self.assertLessEqual(stats["tangent"],2e-8)

    def test_sweep_against_explicit_plan_and_finite_differences(self):
        for n in "bc":
            c = read(ROOT/f"tasks/node_{n}/validation.json")["29"][0]
            data = engine.problem(c)
            kernel,a,b,sa,sb = data
            x = np.random.default_rng(19).normal(size=(len(sa)+1,64))
            f,p,t = engine.sweep(data,x)
            def direct(delta,k):
                left = a*np.exp(delta*sa[k])
                right = b*np.exp(delta*sb[k])
                right /= right.sum()
                plan = kernel*np.exp(x[0]+delta*x[k+1])
                plan *= (left/left.sum()/plan.sum(axis=1))[:,None]
                col = plan.sum(axis=0)
                residual = np.log(right/col)
                return residual-residual.mean(),col
            base,col = direct(0.,0)
            np.testing.assert_allclose(base,f[0],atol=1e-12)
            self.assertAlmostEqual(np.max(abs(col/b-1)),p,places=9)
            errors = []
            for k in range(len(sa)):
                h = 1.e-5
                plus,cp = direct(h,k)
                minus,cm = direct(-h,k)
                np.testing.assert_allclose((plus-minus)/(2*h),f[k+1],atol=2e-8)
                errors.append(np.max(abs((cp-cm)/(2*h)/b-sb[k])))
            np.testing.assert_allclose(max(errors),t,rtol=1e-7)

    def test_tangent_is_not_optional(self):
        c = read(ROOT/"tasks/node_b/train.json")["11"][0]
        data = engine.problem(c)
        x = np.zeros((3,64))
        for _ in range(1800):
            r,p,t = engine.sweep(data,x)
            if p <= 3e-9:
                break
            x[0] += r[0]
        self.assertLessEqual(p,3e-9)
        self.assertGreater(t,2e-8)

    def test_invalid_rules(self):
        for update in [[True,0,0],[0,0,1],[1,2,0],[1,0,float("nan")],[1,0]]:
            with self.assertRaises(ValueError):
                engine.validate([{"if":[],"update":update}])
        for cond in [[["step","==",2]],[["seed","<",3]],[]]:
            with self.assertRaises(ValueError):
                engine.validate([{"if":cond,"update":[1,0,0]},{"if":[],"update":[1,0,0]}])


if __name__ == "__main__":
    unittest.main()
