"""Starter baseline for Node A: Halle (2002) isotropic r^-2 Weighted Contact Number (WCN) mapped linearly to within-chain B-factor z-scores."""

import hashlib
import numpy as np


def panel_sample_ids(rows, seed):
    """Return the exact registered 80% training panel (64 of 80 protein folds) for seed 17 or 43."""
    sids = sorted(row["sample_id"] for row in rows)
    n = len(sids)
    k_drop = max(1, n // 5)
    order = sorted(sids, key=lambda sid: hashlib.sha256(f"bfactor-panel:{sid}".encode("utf-8")).hexdigest())
    if seed == 17:
        dropped = set(order[:k_drop])
    elif seed == 43:
        dropped = set(order[k_drop : 2 * k_drop])
    else:
        raise ValueError(f"Unsupported registered seed: {seed}")
    return [sid for sid in sids if sid not in dropped]


def znorm(x):
    arr = np.asarray(x, dtype=np.float64)
    sd = float(np.std(arr))
    if sd < 1e-12:
        return np.zeros_like(arr)
    return (arr - float(np.mean(arr))) / sd


def compute_wcn(coords):
    """Halle (2002) PNAS isotropic inverse-square Weighted Contact Number on target chain C-alpha coordinates."""
    c = np.asarray(coords, dtype=np.float64)
    n = len(c)
    diff = c[:, None, :] - c[None, :, :]
    d2 = np.sum(diff * diff, axis=-1)
    mask = ~np.eye(n, dtype=bool)
    return np.sum(np.where(mask, 1.0 / np.maximum(d2, 4.0), 0.0), axis=1)


def fit(rows, labels, seed):
    """Fit protein-balanced linear map z_hat = slope * znorm(WCN) + intercept strictly on the registered seed panel."""
    by_id = {row["sample_id"]: row for row in rows}
    panel_ids = panel_sample_ids(rows, seed)
    xs, ys, ws = [], [], []
    for sid in panel_ids:
        row = by_id[sid]
        x = znorm(compute_wcn(row["coords"]))
        y = np.asarray(labels[sid]["target"], dtype=np.float64)
        if len(x) != len(y):
            raise ValueError(f"Residue length mismatch for {sid}")
        xs.append(x)
        ys.append(y)
        ws.append(np.full(len(y), 1.0 / len(y), dtype=np.float64))
    x_all = np.concatenate(xs)
    y_all = np.concatenate(ys)
    w_all = np.concatenate(ws)
    design = np.column_stack([x_all, np.ones_like(x_all)])
    dw = design * w_all[:, None]
    beta = np.linalg.solve(design.T @ dw + 1e-8 * np.eye(2), dw.T @ y_all)
    return {
        "method": "halle_2002_isotropic_wcn",
        "seed": int(seed),
        "panel_count": len(panel_ids),
        "slope": float(beta[0]),
        "intercept": float(beta[1]),
    }


def predict_one(row, model):
    """Predict standardized C-alpha B-factor profile independently for one protein chain."""
    x = znorm(compute_wcn(row["coords"]))
    pred = model["slope"] * x + model["intercept"]
    pred = pred - float(np.mean(pred))
    return np.clip(pred, -10.0, 10.0)


def predict(rows, model):
    return [predict_one(row, model) for row in rows]
