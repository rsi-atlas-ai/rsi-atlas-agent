"""Node B starter: global OLS linear recalibration of GAFF/AM1-BCC/TIP3P calc."""

import numpy as np

PANEL_DROPS = {
    17: frozenset({
        "acyclic_alkene_alkyne",
        "acyclic_amine",
        "aliph_OS_heterocycle",
        "acyclic_amide_urea",
    }),
    43: frozenset({
        "acyclic_alkane",
        "acyclic_nitrile",
        "biphenyl_diaryl",
        "aryl_amine",
    }),
}


def panel_rows(rows, labels, seed):
    if seed not in PANEL_DROPS:
        raise ValueError(f"Unregistered panel seed: {seed}")
    excluded = PANEL_DROPS[seed]
    selected = [r for r in rows if labels[r["sample_id"]]["cluster"] not in excluded]
    return sorted(selected, key=lambda r: r["sample_id"])


def fit(rows, labels, seed):
    panel = panel_rows(rows, labels, seed)
    calc = np.array([float(r["calc_kcal_mol"]) for r in panel], dtype=float)
    y = np.array([float(labels[r["sample_id"]]["expt_kcal_mol"]) for r in panel], dtype=float)
    design = np.column_stack([np.ones(len(panel), dtype=float), calc])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    return {
        "seed": int(seed),
        "panel_molecules": len(panel),
        "b0": float(coef[0]),
        "b1": float(coef[1]),
    }


def predict_one(row, model):
    return float(model["b0"]) + float(model["b1"]) * float(row["calc_kcal_mol"])


def predict(rows, model):
    return [predict_one(row, model) for row in rows]
