"""Compare two development predictions on identical scaffold clusters and panels.

Computes paired cluster-block bootstrap intervals (20,000 resamples) and the exact
Pythagorean MSE decomposition per cluster:
    MSE_g = (mean error_g)^2  +  Var(error_g)
separating systematic scaffold mean-bias^2 from within-cluster residual variance.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True


def load_cluster_errors(public, path):
    """Validate predictions with visible.py, then compute per-panel per-cluster MSE components."""
    spec = importlib.util.spec_from_file_location("visible", public / "visible.py")
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    expected = check.visible(public, path)

    targets = json.loads((public / "assets/validation_targets.json").read_text(encoding="utf-8"))["labels"]
    rows = json.loads(path.read_text(encoding="utf-8"))["records"]
    index = {(int(r["seed"]), r["sample_id"]): float(r["prediction"]) for r in rows}
    keys = sorted(targets)
    seeds = [int(s) for s in expected]
    errors = np.array(
        [[index[(s, k)] - float(targets[k]["expt_kcal_mol"]) for k in keys] for s in seeds],
        dtype=float,
    )
    clusters = [targets[k]["cluster"] for k in keys]
    names, result = cluster_errors(errors, clusters)
    recomputed = np.sqrt(result[:, :, 0].mean(axis=1))
    if not np.allclose(recomputed, [expected[str(s)] for s in seeds], atol=1e-12, rtol=0):
        raise ValueError("Independent cluster aggregation disagrees with visible.py")
    return names, result


def cluster_errors(errors, clusters):
    """Return sorted cluster names and array of shape (n_panels, n_clusters, 3): [mse, bias^2, variance]."""
    cl = np.asarray(clusters)
    if errors.ndim != 2 or errors.shape[1] != len(cl) or len(cl) == 0:
        raise ValueError("Expected 2D array (n_panels, n_samples) and matching cluster labels")
    names = sorted(set(clusters))
    out = np.zeros((errors.shape[0], len(names), 3), dtype=float)
    for j, name in enumerate(names):
        e = errors[:, cl == name]
        mse = np.mean(e * e, axis=1)
        bias_sq = np.mean(e, axis=1) ** 2
        var = np.var(e, axis=1)
        out[:, j, 0] = mse
        out[:, j, 1] = bias_sq
        out[:, j, 2] = var
    return names, out


def paired(control, candidate, cluster_names=None):
    """Positive gains favor candidate. Resample whole scaffold clusters jointly across methods and panels."""
    if control.shape != candidate.shape:
        raise ValueError("Unpaired prediction shapes")
    n = control.shape[1]
    rng = np.random.default_rng(20270102)
    idx = rng.integers(n, size=(20000, n))

    def bootstrap(data):
        return np.sqrt(data[:, idx, 0].mean(axis=2)).mean(axis=0)

    interval = np.quantile(bootstrap(control) - bootstrap(candidate), [0.025, 0.975])
    per_panel = np.sqrt(control[:, :, 0].mean(axis=1)) - np.sqrt(candidate[:, :, 0].mean(axis=1))
    per_cluster = (np.sqrt(control[:, :, 0]) - np.sqrt(candidate[:, :, 0])).mean(axis=0)
    summary = {
        "clusters": int(n),
        "panel_rmse_gain_kcal_mol": per_panel.tolist(),
        "mean_gain_kcal_mol": float(per_panel.mean()),
        "paired_cluster_interval_kcal_mol": interval.tolist(),
        "median_cluster_gain_kcal_mol": float(np.median(per_cluster)),
        "clusters_improved": int(np.sum(per_cluster > 0)),
        "bias_mse_reduction_kcal2_mol2": float((control - candidate)[:, :, 1].mean()),
        "variance_mse_reduction_kcal2_mol2": float((control - candidate)[:, :, 2].mean()),
    }
    if cluster_names is not None:
        summary["per_cluster_rmse_gain_kcal_mol"] = {
            name: float(gain) for name, gain in zip(cluster_names, per_cluster, strict=True)
        }
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=list("abc"))
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    public = Path(__file__).resolve().parent / "tasks" / f"node_{args.node}" / "public"
    names_a, ctrl = load_cluster_errors(public, args.control)
    names_b, cand = load_cluster_errors(public, args.candidate)
    if names_a != names_b:
        raise ValueError("Mismatched cluster sets")
    print(json.dumps(paired(ctrl, cand, names_a), indent=2))
