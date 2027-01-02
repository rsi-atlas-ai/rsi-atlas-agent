"""Unit tests for public verification, unequal cluster weighting, compare.py, and 14 malformed negative cases."""

import importlib.util
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True

import compare
import replay

HERE = Path(__file__).resolve().parent


def load_visible(node_letter):
    public = HERE / "tasks" / f"node_{node_letter}" / "public"
    spec = importlib.util.spec_from_file_location(f"visible_{node_letter}", public / "visible.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return public, mod


def make_valid_records(public, value=-3.0):
    targets = json.loads((public / "assets/validation_targets.json").read_text(encoding="utf-8"))["labels"]
    seeds = json.loads((public / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    return [
        {"seed": s, "sample_id": sid, "prediction": float(value)}
        for s in seeds
        for sid in sorted(targets)
    ]


class TestChainPublicIntegrity(unittest.TestCase):
    def test_verify_all_nodes_allowlists_and_splits(self):
        for letter in ("a", "b", "c"):
            public = replay.verify(HERE / "tasks" / f"node_{letter}")
            self.assertTrue((public / "visible.py").is_file())

    def test_channel_authorization_no_calc_leak_in_a_or_c_val(self):
        for split in ("train", "validation"):
            rows_a = json.loads((HERE / f"tasks/node_a/public/assets/{split}.json").read_text(encoding="utf-8"))["samples"]
            self.assertTrue(all("calc_kcal_mol" not in r for r in rows_a))
        rows_b_val = json.loads((HERE / "tasks/node_b/public/assets/validation.json").read_text(encoding="utf-8"))["samples"]
        self.assertTrue(all("calc_kcal_mol" in r for r in rows_b_val))
        rows_c_train = json.loads((HERE / "tasks/node_c/public/assets/train.json").read_text(encoding="utf-8"))["samples"]
        rows_c_val = json.loads((HERE / "tasks/node_c/public/assets/validation.json").read_text(encoding="utf-8"))["samples"]
        self.assertTrue(all("calc_kcal_mol" in r for r in rows_c_train))
        self.assertTrue(all("calc_kcal_mol" not in r for r in rows_c_val))

    def test_unequal_cluster_size_weighting(self):
        _, mod = load_visible("a")
        targets = {
            "s1": {"cluster": "small", "expt_kcal_mol": 0.0},
            "l1": {"cluster": "large", "expt_kcal_mol": 0.0},
            "l2": {"cluster": "large", "expt_kcal_mol": 0.0},
            "l3": {"cluster": "large", "expt_kcal_mol": 0.0},
            "l4": {"cluster": "large", "expt_kcal_mol": 0.0},
        }
        # small cluster error = 2.0 (MSE=4.0), large cluster errors = 0.0 (MSE=0.0)
        # Cluster-balanced RMSE = sqrt((4 + 0) / 2) = sqrt(2), NOT unweighted sqrt(4/5)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "pred.json"
            recs = [
                {"seed": 17, "sample_id": "s1", "prediction": 2.0},
                {"seed": 17, "sample_id": "l1", "prediction": 0.0},
                {"seed": 17, "sample_id": "l2", "prediction": 0.0},
                {"seed": 17, "sample_id": "l3", "prediction": 0.0},
                {"seed": 17, "sample_id": "l4", "prediction": 0.0},
            ]
            p.write_text(json.dumps({"records": recs}), encoding="utf-8")
            got = mod.score_predictions(targets, [17], p)["17"]
            self.assertAlmostEqual(got, math.sqrt(2.0), places=12)

    def test_compare_pythagorean_decomposition_and_paired_bootstrap(self):
        # 2 panels, 2 clusters (sizes 2 and 3)
        errors_ctrl = np.array(
            [[3.0, 1.0, 2.0, 2.0, 2.0], [3.0, 1.0, -2.0, -2.0, -2.0]], dtype=float
        )
        errors_cand = np.array(
            [[1.0, -1.0, 0.0, 0.0, 0.0], [1.0, -1.0, 0.0, 0.0, 0.0]], dtype=float
        )
        clusters = ["c1", "c1", "c2", "c2", "c2"]
        names, c_arr = compare.cluster_errors(errors_ctrl, clusters)
        _, k_arr = compare.cluster_errors(errors_cand, clusters)
        self.assertEqual(names, ["c1", "c2"])
        # Exact Pythagorean check: MSE == bias^2 + var for every panel and cluster
        self.assertTrue(np.allclose(c_arr[:, :, 0], c_arr[:, :, 1] + c_arr[:, :, 2], atol=1e-12))
        self.assertTrue(np.allclose(k_arr[:, :, 0], k_arr[:, :, 1] + k_arr[:, :, 2], atol=1e-12))
        res = compare.paired(c_arr, k_arr, names)
        self.assertEqual(res["clusters"], 2)
        self.assertEqual(res["clusters_improved"], 2)
        self.assertGreater(res["mean_gain_kcal_mol"], 0.0)
        # In this synthetic example, variance stayed identical (1.0 in c1, 0.0 in c2), all gain is bias^2
        self.assertAlmostEqual(res["variance_mse_reduction_kcal2_mol2"], 0.0, places=12)
        self.assertAlmostEqual(res["bias_mse_reduction_kcal2_mol2"], 4.0, places=12)

    def test_fourteen_malformed_negative_cases_rejected(self):
        public, mod = load_visible("a")
        base = make_valid_records(public, value=-3.0)

        cases = {}
        # 1. Missing one seed
        cases["missing_seed"] = json.dumps({"records": [r for r in base if r["seed"] == 17]})
        # 2. Missing one sample
        cases["missing_sample"] = json.dumps({"records": base[:-1]})
        # 3. Duplicate (seed, sample_id)
        cases["duplicate_record"] = json.dumps({"records": base[:-1] + [base[0]]})
        # 4. Unknown sample_id
        bad_id = [dict(r) for r in base]
        bad_id[0]["sample_id"] = "fs_9999"
        cases["unknown_sample_id"] = json.dumps({"records": bad_id})
        # 5. Unregistered seed
        bad_seed = [dict(r) for r in base]
        bad_seed[0]["seed"] = 99
        cases["unregistered_seed"] = json.dumps({"records": bad_seed})
        # 6. Boolean seed (bool is subclass of int in Python!)
        bool_seed = [dict(r) for r in base]
        bool_seed[0]["seed"] = True
        cases["boolean_seed"] = json.dumps({"records": bool_seed})
        # 7. Boolean prediction
        bool_pred = [dict(r) for r in base]
        bool_pred[0]["prediction"] = False
        cases["boolean_prediction"] = json.dumps({"records": bool_pred})
        # 8. NaN prediction
        nan_pred = [dict(r) for r in base]
        nan_pred[0]["prediction"] = float("nan")
        cases["nan_prediction"] = json.dumps({"records": nan_pred}, allow_nan=True)
        # 9. Inf prediction
        inf_pred = [dict(r) for r in base]
        inf_pred[0]["prediction"] = float("inf")
        cases["inf_prediction"] = json.dumps({"records": inf_pred}, allow_nan=True)
        # 10. Out-of-range prediction (> 20 kcal/mol)
        high_pred = [dict(r) for r in base]
        high_pred[0]["prediction"] = 25.0
        cases["out_of_range_high"] = json.dumps({"records": high_pred})
        # 11. Out-of-range prediction (< -40 kcal/mol)
        low_pred = [dict(r) for r in base]
        low_pred[0]["prediction"] = -45.0
        cases["out_of_range_low"] = json.dumps({"records": low_pred})
        # 12. Extra top-level self-reported score field
        cases["extra_top_level_score"] = json.dumps({"records": base, "score": 0.01})
        # 13. Extra field inside record
        extra_rec = [dict(r) for r in base]
        extra_rec[0]["cluster"] = "cycloalkane_ene"
        cases["extra_record_field"] = json.dumps({"records": extra_rec})
        # 14. Duplicate JSON key in raw text
        cases["duplicate_json_key"] = '{"records": [], "records": []}'

        self.assertGreaterEqual(len(cases), 14)
        with tempfile.TemporaryDirectory() as tmp:
            for name, payload in cases.items():
                p = Path(tmp) / f"{name}.json"
                p.write_text(payload, encoding="utf-8")
                with self.subTest(case=name):
                    with self.assertRaises(ValueError):
                        mod.visible(public, p)


if __name__ == "__main__":
    unittest.main()
