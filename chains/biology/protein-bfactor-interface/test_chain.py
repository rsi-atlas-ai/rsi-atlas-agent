"""Unit tests and >=14 malformed negative-case checks for protein-bfactor-interface."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np

import compare
import replay

HERE = Path(__file__).resolve().parent


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestProteinBfactorChain(unittest.TestCase):
    def test_verify_all_allowlists_and_splits(self):
        verified = replay.verify_all()
        self.assertEqual(set(verified.keys()), {"node_a", "node_b", "node_c"})

    def test_starter_determinism_row_order_and_single_row_invariance(self):
        for node in ("node_a", "node_b", "node_c"):
            pub = HERE / "tasks" / node / "public"
            mod = load_module(pub / "assets/prior_code/method.py", f"starter_{node}")
            tr = json.loads((pub / "assets/train.json").read_text(encoding="utf-8"))["samples"]
            tr_y = json.loads((pub / "assets/train_targets.json").read_text(encoding="utf-8"))["labels"]
            va = json.loads((pub / "assets/validation.json").read_text(encoding="utf-8"))["samples"]

            for seed in (17, 43):
                m1 = mod.fit(tr, tr_y, seed)
                m2 = mod.fit(list(reversed(tr)), tr_y, seed)
                self.assertAlmostEqual(m1["slope"], m2["slope"], places=12)
                self.assertAlmostEqual(m1["intercept"], m2["intercept"], places=12)

                preds_fwd = mod.predict(va, m1)
                preds_rev = mod.predict(list(reversed(va)), m1)
                for p_f, p_r in zip(preds_fwd, reversed(preds_rev), strict=True):
                    self.assertLessEqual(float(np.max(np.abs(p_f - p_r))), 1e-12)

                # Single-row invariance on first and last protein
                for idx in (0, len(va) - 1):
                    p_single = mod.predict([va[idx]], m1)[0]
                    self.assertLessEqual(float(np.max(np.abs(preds_fwd[idx] - p_single))), 1e-12)

    def test_compare_utility_and_regions(self):
        for node, expected_regions in (
            ("node_a", {"core", "surface", "termini"}),
            ("node_b", {"interface_8A", "non_interface_surface", "monomer_core"}),
            ("node_c", {"active_pocket_6A", "distal_protein", "termini"}),
        ):
            pub = HERE / "tasks" / node / "public"
            mod = load_module(pub / "assets/prior_code/method.py", f"cmp_{node}")
            tr = json.loads((pub / "assets/train.json").read_text(encoding="utf-8"))["samples"]
            tr_y = json.loads((pub / "assets/train_targets.json").read_text(encoding="utf-8"))["labels"]
            va = json.loads((pub / "assets/validation.json").read_text(encoding="utf-8"))["samples"]
            recs = []
            for seed in (17, 43):
                m = mod.fit(tr, tr_y, seed)
                for row, p in zip(va, mod.predict(va, m), strict=True):
                    recs.append({"seed": seed, "sample_id": row["sample_id"], "prediction": p.tolist()})
            with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
                pfile = Path(td) / "pred.json"
                pfile.write_text(json.dumps({"records": recs}), encoding="utf-8")
                rep = compare.compare_predictions(
                    pub / "assets/validation.json",
                    pub / "assets/validation_targets.json",
                    [17, 43],
                    node,
                    pfile,
                    pfile,
                )
                self.assertEqual(rep["n_proteins"], 40)
                self.assertAlmostEqual(rep["starter_minus_candidate_bootstrap"]["mean_delta_rmse_z"], 0.0, places=12)
                self.assertEqual(set(rep["starter"]["17"]["regions"].keys()), expected_regions)

    def test_fourteen_malformed_negative_inputs_rejected(self):
        pub = HERE / "tasks/node_a/public"
        vis = load_module(pub / "visible.py", "vis_node_a")
        targets = json.loads((pub / "assets/validation_targets.json").read_text(encoding="utf-8"))["labels"]
        sids = sorted(targets)

        def valid_records():
            return [
                {"seed": s, "sample_id": sid, "prediction": [0.0] * targets[sid]["n_residues"]}
                for s in (17, 43)
                for sid in sids
            ]

        cases = {}
        # 1. Self-reported top-level score key
        cases["forged_score_key"] = json.dumps({"records": valid_records(), "score": 0.01})
        # 2. Missing records key
        cases["missing_records"] = json.dumps({"predictions": []})
        # 3. Non-list records
        cases["records_not_list"] = json.dumps({"records": {}})
        # 4. Duplicate JSON key in top-level object
        cases["duplicate_json_key"] = '{"records": [], "records": []}'
        # 5. Extra field inside a record
        r5 = valid_records(); r5[0]["extra"] = 1
        cases["extra_record_key"] = json.dumps({"records": r5})
        # 6. Boolean seed masquerading as integer
        r6 = valid_records(); r6[0]["seed"] = True
        cases["bool_seed"] = json.dumps({"records": r6})
        # 7. Float seed instead of int
        r7 = valid_records(); r7[0]["seed"] = 17.0
        cases["float_seed"] = json.dumps({"records": r7})
        # 8. Unregistered seed
        r8 = valid_records(); r8[0]["seed"] = 99
        cases["unknown_seed"] = json.dumps({"records": r8})
        # 9. Missing one seed completely
        cases["missing_seed"] = json.dumps({"records": [r for r in valid_records() if r["seed"] == 17]})
        # 10. Duplicate (seed, sample_id)
        r10 = valid_records(); r10[-1]["sample_id"] = r10[0]["sample_id"]; r10[-1]["seed"] = r10[0]["seed"]
        cases["duplicate_sample_seed"] = json.dumps({"records": r10})
        # 11. Missing sample
        cases["missing_sample"] = json.dumps({"records": valid_records()[:-1]})
        # 12. Wrong residue vector length
        r12 = valid_records(); r12[0]["prediction"] = [0.0] * (targets[sids[0]]["n_residues"] - 1)
        cases["wrong_residue_length"] = json.dumps({"records": r12})
        # 13. NaN constant
        r13 = valid_records(); r13[0]["prediction"][0] = float("nan")
        cases["nan_prediction"] = json.dumps({"records": r13}, allow_nan=True)
        # 14. Infinity constant
        r14 = valid_records(); r14[0]["prediction"][0] = float("inf")
        cases["inf_prediction"] = json.dumps({"records": r14}, allow_nan=True)
        # 15. Boolean value inside prediction vector
        r15 = valid_records(); r15[0]["prediction"][0] = False
        cases["bool_in_prediction"] = json.dumps({"records": r15})
        # 16. Out-of-domain prediction (> 10.0 z-score)
        r16 = valid_records(); r16[0]["prediction"][0] = 12.5
        cases["out_of_range_prediction"] = json.dumps({"records": r16})

        self.assertGreaterEqual(len(cases), 14)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
            # Verify valid baseline passes first
            ok_path = Path(td) / "valid.json"
            ok_path.write_text(json.dumps({"records": valid_records()}), encoding="utf-8")
            out = vis.visible(pub, ok_path)
            self.assertEqual(set(out.keys()), {"17", "43"})
            for name, payload in cases.items():
                p = Path(td) / f"{name}.json"
                p.write_text(payload, encoding="utf-8")
                with self.subTest(case=name):
                    with self.assertRaises((ValueError, json.JSONDecodeError)):
                        vis.visible(pub, p)


if __name__ == "__main__":
    unittest.main()
