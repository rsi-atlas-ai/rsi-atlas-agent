"""Fit the starter instantaneous linear dipole projection for every registered seed panel."""

import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np

from method import PANELS, TARGET_LEADS, fit_panel, predict_episode


def site_balanced_rmse(samples, labels, panel_model):
    by_site = defaultdict(list)
    for sample in samples:
        sid = sample["sample_id"]
        pred = predict_episode(panel_model, sample)
        p_arr = np.column_stack([np.asarray(pred[ld], dtype=np.float64) for ld in TARGET_LEADS])
        t_arr = np.column_stack([np.asarray(labels[sid]["target"][ld], dtype=np.float64) for ld in TARGET_LEADS])
        by_site[labels[sid]["site"]].append(float(np.mean(np.square(p_arr - t_arr))))
    return float(np.sqrt(np.mean([np.mean(mses) for mses in by_site.values()])))


def main():
    public = Path(os.environ["PC_PUBLIC"])
    out = Path(os.environ["PC_OUT"])
    protocol = json.loads((public / "protocol.json").read_text(encoding="utf-8"))
    train_data = json.loads((public / "assets" / "train.json").read_text(encoding="utf-8"))["samples"]
    train_labels = json.loads((public / "assets" / "train_targets.json").read_text(encoding="utf-8"))["labels"]
    val_data = json.loads((public / "assets" / "validation.json").read_text(encoding="utf-8"))["samples"]
    val_labels = json.loads((public / "assets" / "validation_targets.json").read_text(encoding="utf-8"))["labels"]

    models = {}
    val_metrics = {}
    for seed in protocol["seeds"]:
        panel_sites = PANELS[seed]
        fitted = fit_panel(train_data, train_labels, panel_sites)
        models[str(seed)] = fitted
        val_metrics[str(seed)] = site_balanced_rmse(val_data, val_labels, fitted)

    (out / "model.json").write_text(
        json.dumps({"models": models}, sort_keys=True, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    (out / "validation_summary.json").write_text(
        json.dumps({"metric": protocol["metric_name"], "validation": val_metrics}, sort_keys=True, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
