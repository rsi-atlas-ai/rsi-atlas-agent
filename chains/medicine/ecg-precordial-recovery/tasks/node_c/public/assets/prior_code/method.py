"""Starter baseline: instantaneous limb-only Einthoven linear projection from leads I and II onto precordial leads V1, V3, V4, V5, and V6 (chest anchor V2 removed; cross-device + baseline-drift regime)."""

import numpy as np

SEEDS = (17, 43)
PANELS = {
    17: ("site_01", "site_04", "site_05", "site_07", "site_08", "site_09", "site_11", "site_13"),
    43: ("site_01", "site_07", "site_08", "site_09", "site_11", "site_13", "site_14", "site_15"),
}
INPUT_LEADS = ("I", "II")
TARGET_LEADS = ("V1", "V3", "V4", "V5", "V6")
WINDOW_SAMPLES = 200


def design_matrix(sample):
    cols = [np.ones(WINDOW_SAMPLES, dtype=np.float64)]
    for lead in INPUT_LEADS:
        arr = np.asarray(sample[lead], dtype=np.float64)
        if arr.shape != (WINDOW_SAMPLES,):
            raise ValueError(f"Expected {WINDOW_SAMPLES} samples for lead {lead}")
        cols.append(arr)
    return np.column_stack(cols)


def fit_panel(samples, labels, panel_sites):
    site_set = set(panel_sites)
    ordered = sorted((s for s in samples if labels[s["sample_id"]]["site"] in site_set), key=lambda s: s["sample_id"])
    if not ordered:
        raise ValueError("Empty training panel")
    x_mat = np.vstack([design_matrix(s) for s in ordered])
    y_mat = np.vstack([
        np.column_stack([np.asarray(labels[s["sample_id"]]["target"][ld], dtype=np.float64) for ld in TARGET_LEADS])
        for s in ordered
    ])
    weights, *_ = np.linalg.lstsq(x_mat, y_mat, rcond=None)
    return {
        "method": "instantaneous_linear_dipole_ols",
        "panel_sites": list(panel_sites),
        "input_leads": list(INPUT_LEADS),
        "target_leads": list(TARGET_LEADS),
        "train_episodes": len(ordered),
        "weights": weights.tolist(),
    }


def predict_episode(panel_model, sample):
    weights = np.asarray(panel_model["weights"], dtype=np.float64)
    pred = design_matrix(sample) @ weights
    return {
        lead: [round(float(v), 6) for v in pred[:, col]]
        for col, lead in enumerate(TARGET_LEADS)
    }
