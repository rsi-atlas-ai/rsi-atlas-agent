"""Unit tests for chain integrity, comparison metrics, invariance, and >=14 negative input rejections."""

import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

CHAIN = Path(__file__).resolve().parent
sys.path.insert(0, str(CHAIN))
import compare  # noqa: E402
import replay  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_starter_predictions(node_letter):
    public = CHAIN / "tasks" / f"node_{node_letter}" / "public"
    method = load_module(f"method_{node_letter}", public / "assets" / "prior_code" / "method.py")
    train_s = json.loads((public / "assets" / "train.json").read_text(encoding="utf-8"))["samples"]
    train_y = json.loads((public / "assets" / "train_targets.json").read_text(encoding="utf-8"))["labels"]
    val_s = json.loads((public / "assets" / "validation.json").read_text(encoding="utf-8"))["samples"]
    records = []
    models = {}
    for seed in method.SEEDS:
        m = method.fit_panel(train_s, train_y, method.PANELS[seed])
        models[seed] = m
        for s in val_s:
            records.append({"seed": seed, "sample_id": s["sample_id"], "prediction": method.predict_episode(m, s)})
    return public, method, models, val_s, {"records": records}


class ChainVerificationTests(unittest.TestCase):
    def test_verify_all_nodes_and_global_disjointness(self):
        for n in "abc":
            replay.verify(CHAIN / "tasks" / f"node_{n}")
        # Verify Node A and Node B patients are disjoint (NORM vs PATH)
        a_pts = {
            r["patient_id"]
            for sp in ("train", "validation")
            for r in json.loads((CHAIN / "tasks/node_a/public/assets" / f"{sp}_map.json").read_text(encoding="utf-8"))
        }
        b_pts = {
            r["patient_id"]
            for sp in ("train", "validation")
            for r in json.loads((CHAIN / "tasks/node_b/public/assets" / f"{sp}_map.json").read_text(encoding="utf-8"))
        }
        self.assertEqual(a_pts & b_pts, set())

    def test_row_order_and_single_row_invariance(self):
        for n in "abc":
            public, method, models, val_s, payload = build_starter_predictions(n)
            # Reversed order & single-episode prediction must match bit-for-bit
            m17 = models[17]
            full_map = {r["sample_id"]: r["prediction"] for r in payload["records"] if r["seed"] == 17}
            for sample in reversed(val_s[:10]):
                single = method.predict_episode(m17, sample)
                self.assertEqual(single, full_map[sample["sample_id"]])

    def test_compare_math_and_qrs_decomposition(self):
        public, _, _, _, payload = build_starter_predictions("b")
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "starter.json"
            p2 = Path(td) / "shifted.json"
            p1.write_text(json.dumps(payload), encoding="utf-8")
            shifted = copy.deepcopy(payload)
            for rec in shifted["records"]:
                for ld in compare.TARGET_LEADS:
                    rec["prediction"][ld] = [round(v * 0.9, 6) for v in rec["prediction"][ld]]
            p2.write_text(json.dumps(shifted), encoding="utf-8")
            e1 = compare.load_errors(public, p1)
            e2 = compare.load_errors(public, p2)
            out = compare.paired(e1, e2)
            self.assertEqual(out["clinical_sites"], 8)
            self.assertEqual(len(out["panel_rmse_gain_mV"]), 2)
            self.assertEqual(len(out["paired_site_interval_mV"]), 2)
            self.assertEqual(set(out["per_lead_rmse"]), set(compare.TARGET_LEADS))
            self.assertGreater(out["qrs_rmse_control_mV"], out["stt_rmse_control_mV"])

    def test_fourteen_malformed_negative_inputs_rejected(self):
        public, _, _, _, base = build_starter_predictions("a")
        vis = load_module("visible_a", public / "visible.py")

        def assert_rejected(label, raw_text=None, obj=None):
            with tempfile.TemporaryDirectory() as td:
                fp = Path(td) / f"{label}.json"
                if raw_text is not None:
                    fp.write_text(raw_text, encoding="utf-8")
                else:
                    fp.write_text(json.dumps(obj, allow_nan=True), encoding="utf-8")
                with self.assertRaises(ValueError, msg=f"Negative case {label} was not rejected!"):
                    vis.visible(public, fp)

        # 1. Forged self-reported score top-level key
        d = copy.deepcopy(base)
        d["score"] = 0.001
        assert_rejected("01_forged_score", obj=d)

        # 2. Missing registered seed (drop seed 43)
        d = {"records": [r for r in base["records"] if r["seed"] != 43]}
        assert_rejected("02_missing_seed", obj=d)

        # 3. Unknown extra seed
        d = copy.deepcopy(base)
        extra = copy.deepcopy(d["records"][0])
        extra["seed"] = 99
        d["records"].append(extra)
        assert_rejected("03_extra_seed", obj=d)

        # 4. Missing one sample
        d = {"records": base["records"][:-1]}
        assert_rejected("04_missing_sample", obj=d)

        # 5. Duplicate (seed, sample_id)
        d = copy.deepcopy(base)
        d["records"].append(copy.deepcopy(d["records"][0]))
        assert_rejected("05_duplicate_record", obj=d)

        # 6. Unknown sample_id
        d = copy.deepcopy(base)
        d["records"][0]["sample_id"] = "ecg-a-va-9999"
        assert_rejected("06_unknown_sample_id", obj=d)

        # 7. Boolean disguised as integer seed
        d = copy.deepcopy(base)
        d["records"][0]["seed"] = True
        assert_rejected("07_bool_seed", obj=d)

        # 8. Extra unexpected record field
        d = copy.deepcopy(base)
        d["records"][0]["confidence"] = 1.0
        assert_rejected("08_extra_record_field", obj=d)

        # 9. Missing target lead (drop V6)
        d = copy.deepcopy(base)
        del d["records"][0]["prediction"]["V6"]
        assert_rejected("09_missing_target_lead", obj=d)

        # 10. Extra unexpected lead (e.g., V2 leaked into target)
        d = copy.deepcopy(base)
        d["records"][0]["prediction"]["V2"] = [0.0] * 200
        assert_rejected("10_extra_target_lead", obj=d)

        # 11. Wrong waveform length (199 instead of 200)
        d = copy.deepcopy(base)
        d["records"][0]["prediction"]["V1"] = d["records"][0]["prediction"]["V1"][:-1]
        assert_rejected("11_wrong_waveform_length", obj=d)

        # 12. Out-of-domain voltage (> 10.0 mV)
        d = copy.deepcopy(base)
        d["records"][0]["prediction"]["V3"][10] = 12.5
        assert_rejected("12_out_of_domain_voltage", obj=d)

        # 13. Non-finite NaN value
        d = copy.deepcopy(base)
        d["records"][0]["prediction"]["V4"][5] = float("nan")
        assert_rejected("13_nan_voltage", obj=d)

        # 14. Boolean inside waveform array
        d = copy.deepcopy(base)
        d["records"][0]["prediction"]["V5"][0] = False
        assert_rejected("14_bool_voltage", obj=d)

        # 15. Duplicate JSON key in raw payload
        raw_dup = '{"records": [], "records": []}'
        assert_rejected("15_duplicate_json_key", raw_text=raw_dup)

        # 16. Top-level not a dict (list)
        assert_rejected("16_top_level_list", obj=base["records"])


if __name__ == "__main__":
    unittest.main()
