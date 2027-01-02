"""Compare two development predictions on the same clinical sites and panels.

Computes paired site-block bootstrap 95% confidence intervals jointly across both
registered panels (seeds 17 and 43), deterministic QRS-window vs. ST-T/non-QRS
segment decomposition (from authorized Lead II R-peaks), and per-lead RMSE
reductions across V1, V3, V4, V5, and V6.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

TARGET_LEADS = ("V1", "V3", "V4", "V5", "V6")
WINDOW_SAMPLES = 200


def detect_qrs_mask(lead_ii):
    """Deterministic QRS mask (+/-60 ms around high-pass Lead-II R-peaks)."""
    x = np.asarray(lead_ii, dtype=np.float64)
    ker = np.ones(15, dtype=np.float64) / 15.0
    low = np.convolve(np.pad(x, 7, mode="edge"), ker, mode="valid")[: len(x)]
    en = np.abs(x - low)
    thr = max(0.35 * float(np.max(en)), 0.08)
    peaks = []
    for t in range(len(en)):
        if en[t] >= thr:
            lo = max(0, t - 15)
            hi = min(len(en), t + 16)
            if en[t] == float(np.max(en[lo:hi])):
                if not peaks or t - peaks[-1] >= 30:
                    peaks.append(t)
    mask = np.zeros(len(en), dtype=bool)
    for pk in peaks:
        mask[max(0, pk - 6) : min(len(en), pk + 7)] = True
    if not np.any(mask):
        mask[int(np.argmax(en))] = True
    return mask


def load_errors(public, path):
    """Validate development predictions via visible.py and build per-site error cubes."""
    spec = importlib.util.spec_from_file_location("visible", public / "visible.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    expected = mod.visible(public, path)

    val_inputs = json.loads((public / "assets" / "validation.json").read_text(encoding="utf-8"))["samples"]
    targets = json.loads((public / "assets" / "validation_targets.json").read_text(encoding="utf-8"))["labels"]
    rows = json.loads(path.read_text(encoding="utf-8"))["records"]

    ii_by_id = {s["sample_id"]: s["II"] for s in val_inputs}
    index = {(r["seed"], r["sample_id"]): r["prediction"] for r in rows}
    keys = sorted(targets)
    seeds = [int(s) for s in expected]

    sq_errors = np.empty((len(seeds), len(keys), WINDOW_SAMPLES, len(TARGET_LEADS)), dtype=np.float64)
    qrs_masks = np.empty((len(keys), WINDOW_SAMPLES), dtype=bool)
    sites = []
    for j, k in enumerate(keys):
        qrs_masks[j] = detect_qrs_mask(ii_by_id[k])
        sites.append(targets[k]["site"])
        tgt = np.column_stack([np.asarray(targets[k]["target"][ld], dtype=np.float64) for ld in TARGET_LEADS])
        for i, s in enumerate(seeds):
            pred = np.column_stack([np.asarray(index[(s, k)][ld], dtype=np.float64) for ld in TARGET_LEADS])
            sq_errors[i, j] = np.square(pred - tgt)

    result = site_errors(sq_errors, qrs_masks, sites)
    recomputed = np.sqrt(result["site_total_mse"].mean(axis=1))
    if not np.allclose(recomputed, list(expected.values()), atol=1e-12, rtol=0):
        raise ValueError("Independent site aggregation disagrees with visible.py")
    return result


def site_errors(sq_errors, qrs_masks, sites):
    """Aggregate total, QRS, ST-T/rest, and per-lead MSE per (panel, clinical site)."""
    site_arr = np.asarray(sites)
    unique_sites = sorted(set(sites))
    if sq_errors.ndim != 4 or sq_errors.shape[1:] != (len(sites), WINDOW_SAMPLES, len(TARGET_LEADS)) or not unique_sites:
        raise ValueError("Expected (panels, episodes, 200, 5) squared error array and matching sites")

    n_panels = sq_errors.shape[0]
    ep_total = sq_errors.mean(axis=(2, 3))
    ep_lead = sq_errors.mean(axis=2)
    ep_qrs = np.empty((n_panels, len(sites)), dtype=np.float64)
    ep_stt = np.empty((n_panels, len(sites)), dtype=np.float64)
    for j in range(len(sites)):
        m = qrs_masks[j]
        ep_qrs[:, j] = sq_errors[:, j, m, :].mean(axis=(1, 2))
        ep_stt[:, j] = sq_errors[:, j, ~m, :].mean(axis=(1, 2))

    site_total = np.stack([ep_total[:, site_arr == s].mean(axis=1) for s in unique_sites], axis=1)
    site_qrs = np.stack([ep_qrs[:, site_arr == s].mean(axis=1) for s in unique_sites], axis=1)
    site_stt = np.stack([ep_stt[:, site_arr == s].mean(axis=1) for s in unique_sites], axis=1)
    site_lead = np.stack([ep_lead[:, site_arr == s, :].mean(axis=1) for s in unique_sites], axis=1)
    return {
        "sites": unique_sites,
        "site_total_mse": site_total,
        "site_qrs_mse": site_qrs,
        "site_stt_mse": site_stt,
        "site_lead_mse": site_lead,
    }


def paired(control, candidate):
    """Positive values favor the candidate. Resample clinical sites once for both methods and panels."""
    if control["sites"] != candidate["sites"] or control["site_total_mse"].shape != candidate["site_total_mse"].shape:
        raise ValueError("Unpaired site error summaries")

    c_tot = control["site_total_mse"]
    k_tot = candidate["site_total_mse"]
    n_sites = c_tot.shape[1]
    rng = np.random.default_rng(20270102)
    idx = rng.integers(n_sites, size=(20000, n_sites))

    def boot_mean_rmse(mat):
        return np.sqrt(mat[:, idx].mean(axis=2)).mean(axis=0)

    ci = np.quantile(boot_mean_rmse(c_tot) - boot_mean_rmse(k_tot), [0.025, 0.975])
    per_panel = np.sqrt(c_tot.mean(axis=1)) - np.sqrt(k_tot.mean(axis=1))
    per_site = (np.sqrt(c_tot) - np.sqrt(k_tot)).mean(axis=0)

    qrs_ctrl = float(np.sqrt(control["site_qrs_mse"].mean(axis=1)).mean())
    qrs_cand = float(np.sqrt(candidate["site_qrs_mse"].mean(axis=1)).mean())
    stt_ctrl = float(np.sqrt(control["site_stt_mse"].mean(axis=1)).mean())
    stt_cand = float(np.sqrt(candidate["site_stt_mse"].mean(axis=1)).mean())

    per_lead = {}
    for col, ld in enumerate(TARGET_LEADS):
        lc = float(np.sqrt(control["site_lead_mse"][:, :, col].mean(axis=1)).mean())
        lk = float(np.sqrt(candidate["site_lead_mse"][:, :, col].mean(axis=1)).mean())
        per_lead[ld] = {"control_rmse_mV": lc, "candidate_rmse_mV": lk, "gain_mV": lc - lk}

    return {
        "clinical_sites": n_sites,
        "panel_rmse_gain_mV": per_panel.tolist(),
        "mean_gain_mV": float(per_panel.mean()),
        "paired_site_interval_mV": ci.tolist(),
        "median_site_gain_mV": float(np.median(per_site)),
        "sites_improved": int(np.sum(per_site > 0)),
        "per_site_gain_mV": {s: float(g) for s, g in zip(control["sites"], per_site)},
        "qrs_rmse_control_mV": qrs_ctrl,
        "qrs_rmse_candidate_mV": qrs_cand,
        "qrs_rmse_gain_mV": qrs_ctrl - qrs_cand,
        "qrs_mse_reduction_mV2": float((control["site_qrs_mse"] - candidate["site_qrs_mse"]).mean()),
        "stt_rmse_control_mV": stt_ctrl,
        "stt_rmse_candidate_mV": stt_cand,
        "stt_rmse_gain_mV": stt_ctrl - stt_cand,
        "stt_mse_reduction_mV2": float((control["site_stt_mse"] - candidate["site_stt_mse"]).mean()),
        "per_lead_rmse": per_lead,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=list("abc"))
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    public = Path(__file__).resolve().parent / "tasks" / f"node_{args.node}" / "public"
    print(json.dumps(paired(load_errors(public, args.control), load_errors(public, args.candidate)), indent=2))
