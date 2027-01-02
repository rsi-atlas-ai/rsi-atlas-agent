"""Run with python -B -m unittest test_compare from the chain directory."""

import importlib.util
import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from compare import (
    compare,
    contrast,
    load_errors,
    paired,
    range_increased,
    station_errors,
)
from forcing import CELLS, check_issues, effects, inputs, score, substitute
from replay import check_prefix, prefix_inputs, stage_inputs, verify, verify_coverage


class TestComparison(unittest.TestCase):
    def test_weighting_and_decomposition(self):
        # Two episodes at a quiet site and one at a different site.
        error = np.zeros((2, 3, 24))
        error[:, 2] = [0, 4] * 12
        m = station_errors(error, ["a", "a", "b"])
        np.testing.assert_allclose(m[:, :, 0], m[:, :, 1] + m[:, :, 2])
        result = paired(m, np.zeros_like(m))
        self.assertEqual(result["panel_rmse_gain_degC"], [2, 2])
        self.assertEqual(result["sites_improved"], 1)
        self.assertEqual(result["level_mse_reduction_degC2"], 2)
        self.assertEqual(result["shape_mse_reduction_degC2"], 2)

    def test_pairing(self):
        x = np.array([[[1, 1, 0], [9, 9, 0]], [[9, 9, 0], [1, 1, 0]]])
        # Reversing the two panels should give zero mean change on every draw.
        self.assertEqual(paired(x, x[::-1])["paired_site_interval_degC"], [0, 0])
        self.assertEqual(paired(x, x)["mean_gain_degC"], 0)

    def test_files(self):
        public = Path(__file__).parent / "tasks" / "node_a" / "public"
        targets = json.loads((public / "assets/validation_targets.json").read_text())[
            "labels"
        ]
        seeds = json.loads((public / "protocol.json").read_text())["seeds"]
        rows = [
            {"seed": s, "sample_id": k, "prediction": targets[k]["target"]}
            for s, k in itertools.product(seeds, targets)
        ]
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "out.json"
            good = json.dumps({"records": rows[::-1]})
            f.write_text(good)
            np.testing.assert_array_equal(load_errors(public, f), 0.0)
            for bad in (
                good.replace('"seed":', '"seed": 0, "seed":', 1),
                json.dumps({"records": rows[:-1]}),
                json.dumps({"records": rows + rows[:1]}),
                json.dumps({"records": [dict(rows[0], seed=True), *rows[1:]]}),
            ):
                f.write_text(bad)
                with self.assertRaises(ValueError):
                    load_errors(public, f)


class TestMechanisms(unittest.TestCase):
    def test_early_and_late_are_paired(self):
        x = np.ones((2, 3, 24))
        x[:, :, :6] = 4
        sites = np.array(["b", "a", "a"])
        y = np.zeros_like(x)
        d = contrast(x, y, sites)
        self.assertEqual(d["first_minus_second_degC"], 3)
        self.assertEqual(d["paired_site_interval_degC"], [3, 3])
        # Station gains differ, but the early/late contrast is exactly zero.
        x[:, 0] = 8
        x[:, 1:] = 2
        self.assertEqual(contrast(x, y, sites)["paired_site_interval_degC"], [0, 0])

    def test_forcing_common_sites_and_equal_weight(self):
        # A has two increasing episodes. C has no partner and must drop out.
        sites = np.array(list("aaabbc"))
        inc = np.array([1, 1, 0, 0, 1, 1], dtype=bool)
        x = np.broadcast_to(np.array([1, 1, 2, 2, 3, 70])[None, :, None], (2, 6, 24))
        d = contrast(x, np.zeros_like(x), sites, inc)
        self.assertEqual(d["common_stations"], 2)
        self.assertEqual(
            d["episodes"], {"range_increased": 3, "range_did_not_increase": 2}
        )
        self.assertAlmostEqual(d["first_minus_second_degC"], np.sqrt(5) - 2)
        self.assertEqual(d["paired_site_interval_degC"], [-1, 1])
        inc[3] = True
        self.assertEqual(
            contrast(x, np.zeros_like(x), sites, inc)["status"],
            "insufficient paired stations",
        )

    def test_forcing_uses_correct_endpoints_and_aligns_by_id(self):
        def row(i, change):
            # Adjacent hours outside both windows are irrelevant.
            v = np.zeros(336)
            v[[143, 168, 311]] = 50
            v[144], v[335] = 1, 1 + change
            return {"sample_id": i, "upper": v.tolist()}

        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "assets").mkdir()
            (d / "assets/validation.json").write_text(
                json.dumps({"samples": [row("x", 1e-7), row("z", 1), row("y", -1)]})
            )
            self.assertEqual(
                range_increased(d, ["z", "y", "x"]).tolist(), [True, False, False]
            )

    def test_one_influential_station(self):
        x = np.ones((2, 3, 24))
        y = np.full_like(x, 2)
        x[:, 2] = 6
        sites = ["a", "b", "c"]
        d = paired(station_errors(x, sites), station_errors(y, sites), sites)
        self.assertGreater(d["mean_gain_degC"], 0)
        self.assertEqual(d["sites_improved"], 1)
        self.assertEqual(d["by_station_panel_gain_degC"]["c"], [4, 4])
        self.assertAlmostEqual(d["leave_one_station_out_range_degC"][0], -1)
        self.assertAlmostEqual(
            d["leave_one_station_out_range_degC"][1], np.sqrt(18.5) - 2
        )

    def test_sensor_gain_can_coexist_with_a_weaker_method(self):
        public = Path(__file__).parent / "tasks/node_c/public"
        labels = json.loads((public / "assets/validation_targets.json").read_text())[
            "labels"
        ]
        with tempfile.TemporaryDirectory() as td:

            def predictions(name, offset):
                path = Path(td) / name
                rows = [
                    {
                        "seed": seed,
                        "sample_id": key,
                        "prediction": [z + offset for z in labels[key]["target"]],
                    }
                    for seed, key in itertools.product([17, 43], labels)
                ]
                if name == "D":
                    rows.reverse()
                path.write_text(json.dumps({"records": rows}))
                return path

            result = compare(
                public, predictions("U", 3), predictions("D", 2), predictions("S", 1)
            )
            self.assertAlmostEqual(result["starter_to_shallow"]["mean_gain_degC"], -2)
            self.assertAlmostEqual(result["starter_to_both"]["mean_gain_degC"], -1)
            self.assertAlmostEqual(result["shallow_to_both"]["mean_gain_degC"], 1)

    def test_shared_weather_is_allowed_but_reused_station_windows_are_not(self):
        with tempfile.TemporaryDirectory() as td:

            def folder(name, pairs):
                root = Path(td) / name
                (root / "assets").mkdir(parents=True)
                for split in ("train", "validation"):
                    maps = [
                        {"slot": slot, "wban": site + split, "sha256": site + split}
                        for site, slot in pairs
                    ]
                    (root / "assets" / f"{split}_map.json").write_text(json.dumps(maps))
                return root

            a = folder("a", [("p", 1), ("q", 1)])
            b = folder("b", [("p", 2), ("q", 2)])
            c = folder("c", [("p", 3), ("q", 2)])
            verify_coverage([a, b])
            with self.assertRaisesRegex(ValueError, "Reused"):
                verify_coverage([a, b, c])
            with self.assertRaisesRegex(ValueError, "Different"):
                verify_coverage([a, folder("d", [("p", 3)])])

    def test_stage_isolation(self):
        for node in "abc":
            with self.subTest(node=node), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                public = verify(Path(__file__).parent / "tasks" / f"node_{node}")
                stage_inputs(public, root)

                def files(name, root=root):
                    d = root / name
                    return {
                        p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()
                    }

                self.assertEqual(
                    files("train"),
                    {"protocol.json", "assets/train_targets.json", "assets/train.json"},
                )
                self.assertEqual(
                    files("program"), {"train.py", "predict.py", "method.py"}
                )
                self.assertEqual(files("inputs"), {"inputs.json"})
                self.assertEqual(files("predict"), {"protocol.json"})
                self.assertEqual(
                    files("score"),
                    {"visible.py", "protocol.json", "assets/validation_targets.json"},
                )
                self.assertEqual(
                    (root / "inputs/inputs.json").read_bytes(),
                    (public / "assets/validation.json").read_bytes(),
                )


class TestPhysicalControls(unittest.TestCase):
    @staticmethod
    def program(node):
        name = (
            Path(__file__).parent
            / "tasks"
            / f"node_{node}"
            / "public/assets/prior_code/method.py"
        )
        spec = importlib.util.spec_from_file_location(f"starter_{node}", name)
        starter = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(starter)
        return starter

    def test_constant_profiles_and_isolated_prediction(self):
        for node in "abc":
            with self.subTest(node=node):
                m = self.program(node)
                duration = 192 if node == "a" else 336
                rows = [
                    {
                        "sample_id": str(i),
                        "upper": [10.0 + i] * duration,
                        "history": [10.0 + i] * 168,
                    }
                    for i in range(4)
                ]
                if node == "c":
                    for i, row in enumerate(rows):
                        row["lower"] = [10.0 + i] * duration
                truth = {
                    str(i): {"site": str(i), "target": [10.0 + i] * 24}
                    for i in range(4)
                }
                y = np.array([v["target"] for v in truth.values()])
                for seed in (17, 43):
                    model = m.fit(rows, truth, seed)
                    joint = m.predict(rows, model)
                    isolated = np.vstack([m.predict([r], model) for r in rows])
                    np.testing.assert_allclose(joint, y, rtol=0, atol=1.0e-10)
                    np.testing.assert_allclose(joint, isolated, rtol=0, atol=1.0e-10)

    def test_refitting_the_reset_control(self):
        m = self.program("a")
        assets = Path(__file__).parent / "tasks/node_a/public/assets"

        def load(name):
            return json.loads((assets / (name + ".json")).read_text())

        train = load("train")["samples"]
        labels = load("train_targets")["labels"]
        valid = load("validation")["samples"]
        obs = load("validation_targets")["labels"]
        target = np.array([obs[r["sample_id"]]["target"] for r in valid])
        sites = np.array([obs[r["sample_id"]]["site"] for r in valid])

        control, measured = [], []
        for seed in (17, 43):
            panel = m.panel(train, labels, seed)
            refit = m.calibrate(*panel, initial=False)
            control.append(m.curve(*m.traces(valid), refit, initial=False) - target)
            measured.append(m.predict(valid, m.fit(train, labels, seed)) - target)
        d = contrast(np.array(control), np.array(measured), sites)
        self.assertAlmostEqual(
            d["hours_1_to_6"]["mean_gain_degC"], 0.29859179, places=7
        )
        self.assertAlmostEqual(
            d["hours_7_to_24"]["mean_gain_degC"], 0.09804310, places=7
        )

    def test_b_has_matched_weather_groups_at_each_site(self):
        public = Path(__file__).parent / "tasks/node_b/public"
        labels = json.loads((public / "assets/validation_targets.json").read_text())[
            "labels"
        ]
        sites = np.array([r["site"] for r in labels.values()])
        inc = range_increased(public, list(labels))
        self.assertEqual((sum(inc), sum(~inc)), (14, 17))
        self.assertEqual(set(sites[inc]), set(sites[~inc]))
        self.assertEqual(len(set(sites)), 5)

    def test_lower_trace_is_unused_by_starter_c(self):
        m = self.program("c")
        assets = Path(__file__).parent / "tasks/node_c/public/assets"

        def rows(split):
            return json.loads((assets / (split + ".json")).read_text())["samples"]

        labels = json.loads((assets / "train_targets.json").read_text())["labels"]
        train, test = rows("train"), rows("validation")

        def remove(samples):
            return [{k: v for k, v in r.items() if k != "lower"} for r in samples]

        for seed in (17, 43):
            model = m.fit(train, labels, seed)
            refit = m.fit(remove(train), labels, seed)
            self.assertEqual(model, refit)
            np.testing.assert_array_equal(
                m.predict(test, model), m.predict(remove(test), refit)
            )

    def test_starter_also_runs_in_the_upstream_submission_layout(self):
        public = Path(__file__).resolve().parent / "tasks/node_a/public"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            stage_inputs(public, root)
            program = root / "program"
            env = {**os.environ, "PC_INPUTS": str(root / "inputs")}

            def run_layout(layout):
                for phase in ("train", "predict"):
                    target = root / layout / phase
                    target.mkdir(parents=True)
                    env.update(PC_OUT=str(target), PC_PUBLIC=str(root / phase))
                    subprocess.run(
                        [sys.executable, "-B", str(program / (phase + ".py"))],
                        env=env,
                        cwd=target,
                        check=True,
                        timeout=60,
                    )
                    if phase == "train":
                        env["PC_TRAINED"] = str(target)

            run_layout("starter")
            (program / "code").mkdir()
            (program / "method.py").rename(program / "code/method.py")
            run_layout("submission")
            for path in ("train/model.json", "predict/predictions.json"):
                self.assertEqual(
                    (root / "starter" / path).read_bytes(),
                    (root / "submission" / path).read_bytes(),
                )

    def test_single_pulse_relaxes_at_the_expected_rate(self):
        m = self.program("a")
        # Flat paired histories give a unit gain. Only the first hour changes.
        upper = np.full((2, 192), 11.0)
        history = np.full((2, 168), 9.0)
        upper[:, 168] += [1, -2]
        model = {"hours": 8.0}
        r = np.exp(-1.0 / model["hours"])
        expected = 9 + np.array([[1], [-2]]) * (1 - r) * r ** np.arange(24)
        result = m.curve(upper, history, model)
        np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
        np.testing.assert_allclose(
            m.curve(upper + 3, history + 3, model), result + 3, rtol=0, atol=1e-12
        )

    def test_no_future_observations_needed(self):
        m = self.program("a")
        rng = np.random.default_rng(207)
        upper = rng.normal(size=(3, 192))
        history = rng.normal(size=(3, 168))
        model = {"hours": 5.0}
        whole = m.curve(upper, history, model)
        for h in range(1, 25):
            now = m.predict_now(upper[:, : 168 + h], history, model)
            np.testing.assert_allclose(now, whole[:, h - 1], rtol=0, atol=1e-12)


class TestShallowSignal(unittest.TestCase):
    def test_only_the_requested_hours_change(self):
        sample = {"upper": list(range(192)), "history": [6] * 168, "sample_id": "one"}
        initial = json.dumps(sample)
        for key, (first, second) in {
            "00": (144, 156),
            "10": (168, 156),
            "01": (144, 180),
            "11": (168, 180),
        }.items():
            expected = (
                list(range(168))
                + list(range(first, first + 12))
                + list(range(second, second + 12))
            )
            self.assertEqual(substitute(sample, key), {**sample, "upper": expected})
        self.assertEqual(json.dumps(sample), initial)
        with self.assertRaises(ValueError):
            substitute({**sample, "upper": [1] * 336}, "11")
        with self.assertRaises(ValueError):
            substitute(sample, "20")

    def test_input_directory_contains_only_label_free_rows(self):
        public = Path(__file__).parent / "tasks/node_a/public"
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td) / "days"
            inputs(public, folder)
            self.assertEqual(
                {
                    p.relative_to(folder).as_posix()
                    for p in folder.rglob("*")
                    if p.is_file()
                },
                {f"{c}/inputs.json" for c in CELLS},
            )
            rows = json.loads((public / "assets/validation.json").read_text())
            self.assertEqual(json.loads((folder / "11/inputs.json").read_text()), rows)
            for c in CELLS:
                data = json.loads((folder / c / "inputs.json").read_text())
                self.assertEqual(set(data), {"samples"})
                for x, original in zip(data["samples"], rows["samples"], strict=True):
                    self.assertEqual(set(x), {"upper", "history", "sample_id"})
                    self.assertEqual(x["history"], original["history"])
                    for i, value in enumerate(x["upper"]):
                        offset = 24 if i >= 168 and c[(i - 168) // 12] == "0" else 0
                        self.assertEqual(value, original["upper"][i - offset])

    def test_sign_reversal_when_late_readings_arrive(self):
        # With late updates the early signal hurts. Without them it helps.
        d = effects({k: np.full((2, 3), v) for k, v in zip(CELLS, [9, 4, 1, 3])})
        self.assertEqual(d["early_gain_with_late"]["average"], -2)
        self.assertEqual(d["early_gain_without_late"]["average"], 5)
        self.assertEqual(d["difference"]["average"], -7)
        self.assertEqual(d["difference"]["paired_95_interval"], [-7, -7])

    def test_draws_pair_cells_and_panels(self):
        x = np.array([[4, 9, 16], [16, 9, 4]])
        y = x[::-1]
        d = effects({"00": x, "10": y, "01": x, "11": y})
        for k in (
            "early_gain_with_late",
            "early_gain_without_late",
            "difference",
        ):
            self.assertEqual(d[k]["paired_95_interval"], [0, 0])
        with self.assertRaises(ValueError):
            effects({"00": x, "10": x, "01": x})
        with self.assertRaises(ValueError):
            effects(
                {"00": x, "10": x, "01": x, "11": np.full_like(x, np.nan, dtype=float)}
            )

    def test_observed_replay_matches_selected_by_id(self):
        public = Path(__file__).parent / "tasks/node_a/public"
        obs = json.loads((public / "assets/validation_targets.json").read_text())[
            "labels"
        ]
        rows = [
            {"seed": s, "sample_id": k, "prediction": v["target"]}
            for s in (17, 43)
            for k, v in obs.items()
        ]
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            selected = folder / "selected.json"
            selected.write_text(json.dumps({"records": rows}))
            for cell in CELLS:
                (folder / (cell + ".json")).write_text(
                    json.dumps({"records": rows[::-1]})
                )
            self.assertEqual(
                score(public, folder, selected)["early_gain_with_late"]["average"], 0
            )
            rows[0]["prediction"][0] += 2e-8
            for cell, message in (
                ("00", "Later information"),
                ("11", "Observed replay"),
            ):
                path = folder / (cell + ".json")
                path.write_text(json.dumps({"records": rows}))
                with self.assertRaisesRegex(ValueError, message):
                    score(public, folder, selected)
                path.write_bytes(selected.read_bytes())

    def test_first_half_is_excluded_from_loss(self):
        public = Path(__file__).parent / "tasks/node_a/public"
        truth = json.loads((public / "assets/validation_targets.json").read_text())[
            "labels"
        ]
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            for c in CELLS:
                delta = [3.0 if c[0] == "0" else 0.0] * 12 + [
                    1.0 if c == "01" else 0.0
                ] * 12
                rows = [
                    {
                        "seed": s,
                        "sample_id": k,
                        "prediction": (np.array(v["target"]) + delta).tolist(),
                    }
                    for s in (17, 43)
                    for k, v in truth.items()
                ]
                (folder / (c + ".json")).write_text(json.dumps({"records": rows}))
            d = score(public, folder, folder / "11.json")
            self.assertAlmostEqual(d["early_gain_with_late"]["average"], 1.0)
            self.assertEqual(d["early_gain_without_late"]["average"], 0.0)

    def test_prefixes_are_matched_by_panel_and_sample(self):
        def row(seed, h):
            return {"seed": seed, "sample_id": "one", "prediction": [seed / 10] * h}

        with tempfile.TemporaryDirectory() as td:
            original, partial = Path(td) / "full", Path(td) / "short"
            original.write_text(json.dumps({"records": [row(17, 24), row(43, 24)]}))
            first, second = row(17, 9), row(43, 9)
            partial.write_text(json.dumps({"records": [second, first]}))
            check_prefix(original, partial, 9)
            for bad in (
                [first],
                [first, first],
                [first, row(43, 10)],
                [first, row(44, 9)],
                [first, {**second, "prediction": [False] * 9}],
                [first, {**second, "prediction": [1.7] * 9}],
            ):
                partial.write_text(json.dumps({"records": bad}))
                with self.assertRaises(ValueError):
                    check_prefix(original, partial, 9)

    def test_every_prefix_mount_ends_at_issue_time(self):
        data = Path(__file__).parent / "tasks/node_a/public/assets/validation.json"
        original = json.loads(data.read_text())["samples"]
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "inputs"
            prefix_inputs(data, target)
            self.assertEqual(len(list(target.iterdir())), 23)
            for h in range(1, 24):
                directory = target / str(h)
                path = directory / "inputs.json"
                self.assertEqual(list(directory.iterdir()), [path])
                expected = [{**r, "upper": r["upper"][: 168 + h]} for r in original]
                self.assertEqual(json.loads(path.read_text()), {"samples": expected})

    def test_all_issue_times_and_driver_are_required(self):
        public = Path(__file__).parent / "tasks/node_a/public"
        driver = public / "assets/prior_code/predict.py"
        data = json.loads((public / "assets/validation.json").read_text())
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            selected = folder / "24.json"
            for h in range(1, 25):
                rows = [
                    {
                        "seed": s,
                        "sample_id": r["sample_id"],
                        "prediction": r["history"][:h],
                    }
                    for s in (17, 43)
                    for r in data["samples"]
                ]
                (folder / f"{h}.json").write_text(json.dumps({"records": rows}))
            check_issues(public, folder, selected, driver)
            with self.assertRaisesRegex(ValueError, "driver"):
                check_issues(public, folder, selected, public / "visible.py")
            (folder / "23.json").unlink()
            with self.assertRaises(FileNotFoundError):
                check_issues(public, folder, selected, driver)

    def test_public_starter_from_one_fit_per_panel(self):
        public = Path(__file__).parent / "tasks/node_a/public"
        m = TestPhysicalControls.program("a")

        def read(file):
            return json.loads((public / "assets" / (file + ".json")).read_text())

        train = read("train")["samples"]
        validation = read("validation")["samples"]
        labels = read("train_targets")["labels"]
        truth = read("validation_targets")["labels"]
        target = np.array([truth[r["sample_id"]]["target"] for r in validation])
        sites = [truth[r["sample_id"]]["site"] for r in validation]
        models = [m.fit(train, labels, seed) for seed in (17, 43)]
        loss = {}
        for key in CELLS:
            x = [substitute(row, key) for row in validation]
            errors = np.stack([m.predict(x, model) - target for model in models])
            loss[key] = station_errors(errors[:, :, 12:], sites)[:, :, 0]
        d = effects(loss)
        self.assertAlmostEqual(
            d["early_gain_with_late"]["average"], 0.076307712, places=7
        )
        self.assertAlmostEqual(
            d["early_gain_without_late"]["average"], 0.115989442, places=7
        )
        change = d["difference"]
        self.assertAlmostEqual(change["average"], -0.039681730, places=7)
        self.assertLess(change["paired_95_interval"][0], 0)
        self.assertLess(change["paired_95_interval"][1], 0)


if __name__ == "__main__":
    unittest.main()
