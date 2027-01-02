"""Diagnostic comparison utility for protein-bfactor-interface.

Computes per-seed protein_balanced_rmse_z, mean per-protein Pearson r, paired
protein-block bootstrap 95% confidence intervals jointly across seeds [17, 43],
and structural-region error decompositions:
  - Node A: Core (top 35% WCN) vs Surface vs Termini (within 5 residues of N/C ends)
  - Node B: Inter-chain Interface (<= 8.0 A to partner) vs Non-interface Surface vs Monomer Core
  - Node C: Active-Site Ligand Pocket (<= 6.0 A to ligand) vs Distal Protein
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np


def _wcn(coords):
    c = np.asarray(coords, dtype=np.float64)
    n = len(c)
    diff = c[:, None, :] - c[None, :, :]
    d2 = np.sum(diff * diff, axis=-1)
    mask = ~np.eye(n, dtype=bool)
    return np.sum(np.where(mask, 1.0 / np.maximum(d2, 4.0), 0.0), axis=1)


def region_masks(sample: dict, node: str) -> dict:
    c = np.asarray(sample["coords"], dtype=np.float64)
    n = len(c)
    idx = np.arange(n)
    d_term = np.minimum(idx, (n - 1) - idx)
    term_mask = d_term < 5
    w = _wcn(c)
    core_thresh = float(np.percentile(w, 65.0))
    core_mask = (~term_mask) & (w >= core_thresh)

    if node == "node_a":
        surf_mask = (~term_mask) & (~core_mask)
        return {"core": core_mask, "surface": surf_mask, "termini": term_mask}
    elif node == "node_b":
        p = np.asarray(sample["partner_coords"], dtype=np.float64).reshape(-1, 3)
        dmin_p = np.min(np.linalg.norm(c[:, None, :] - p[None, :, :], axis=-1), axis=1)
        iface_mask = dmin_p <= 8.0
        non_iface_core = (~iface_mask) & (w >= core_thresh)
        non_iface_surf = (~iface_mask) & (~non_iface_core)
        return {"interface_8A": iface_mask, "non_interface_surface": non_iface_surf, "monomer_core": non_iface_core}
    elif node == "node_c":
        g = np.asarray(sample["ligand_coords"], dtype=np.float64).reshape(-1, 3)
        dmin_g = np.min(np.linalg.norm(c[:, None, :] - g[None, :, :], axis=-1), axis=1)
        pocket_mask = dmin_g <= 6.0
        distal_mask = ~pocket_mask
        return {"active_pocket_6A": pocket_mask, "distal_protein": distal_mask, "termini": term_mask}
    raise ValueError(f"Unknown node: {node}")


def index_predictions(pred_path: Path, seeds: list, sample_ids: list) -> dict:
    data = json.loads(Path(pred_path).read_text(encoding="utf-8"))
    by_seed = {int(s): {} for s in seeds}
    for row in data["records"]:
        s = int(row["seed"])
        if s in by_seed:
            by_seed[s][row["sample_id"]] = np.asarray(row["prediction"], dtype=np.float64)
    for s in seeds:
        if set(by_seed[int(s)]) != set(sample_ids):
            raise ValueError(f"Incomplete predictions for seed {s} in {pred_path}")
    return by_seed


def evaluate_bundle(samples: list, labels: dict, pred_map: dict, seeds: list, node: str) -> dict:
    sids = sorted(labels)
    by_id = {s["sample_id"]: s for s in samples}
    masks = {sid: region_masks(by_id[sid], node) for sid in sids}
    region_names = list(next(iter(masks.values())).keys())

    per_seed = {}
    mse_matrix = []
    region_mse_mats = {rname: [] for rname in region_names}

    for s in seeds:
        si = int(s)
        mses = []
        pearsons = []
        reg_mses = {rname: [] for rname in region_names}
        reg_counts = {rname: 0 for rname in region_names}
        for sid in sids:
            y = np.asarray(labels[sid]["target"], dtype=np.float64)
            p = pred_map[si][sid]
            mses.append(float(np.mean((p - y) ** 2)))
            if float(np.std(p)) > 1e-12:
                pearsons.append(float(np.corrcoef(p, y)[0, 1]))
            else:
                pearsons.append(0.0)
            for rname in region_names:
                m = masks[sid][rname]
                if np.any(m):
                    reg_mses[rname].append(float(np.mean((p[m] - y[m]) ** 2)))
                    reg_counts[rname] += int(np.sum(m))
        mse_matrix.append(mses)
        for rname in region_names:
            region_mse_mats[rname].append(reg_mses[rname])
        per_seed[str(si)] = {
            "protein_balanced_rmse_z": float(np.sqrt(np.mean(mses))),
            "mean_pearson_r": float(np.mean(pearsons)),
            "regions": {
                rname: {
                    "rmse_z": float(np.sqrt(np.mean(reg_mses[rname]))) if reg_mses[rname] else None,
                    "n_residues": reg_counts[rname],
                }
                for rname in region_names
            },
        }
    return {"per_seed": per_seed, "mse_matrix": np.asarray(mse_matrix, dtype=np.float64), "region_mse_mats": region_mse_mats}


def paired_bootstrap(mse_base: np.ndarray, mse_cand: np.ndarray, n_boot: int = 4000, rng_seed: int = 2027) -> dict:
    """Paired protein-block bootstrap of RMSE(base) - RMSE(cand) averaged across registered seeds."""
    if mse_base.shape != mse_cand.shape:
        raise ValueError("Mismatched MSE matrix shapes for paired bootstrap")
    n_prot = mse_base.shape[1]
    rng = np.random.default_rng(rng_seed)
    idx = rng.integers(0, n_prot, size=(n_boot, n_prot))
    rb = np.sqrt(np.mean(mse_base[:, idx], axis=2))
    rc = np.sqrt(np.mean(mse_cand[:, idx], axis=2))
    diffs = np.mean(rb - rc, axis=0)
    point = float(np.mean(np.sqrt(np.mean(mse_base, axis=1)) - np.sqrt(np.mean(mse_cand, axis=1))))
    lo = float(np.percentile(diffs, 2.5))
    hi = float(np.percentile(diffs, 97.5))
    return {
        "mean_delta_rmse_z": point,
        "ci95_low": lo,
        "ci95_high": hi,
        "excludes_zero_positive": bool(lo > 0.0),
        "n_proteins": int(n_prot),
        "n_bootstrap": int(n_boot),
    }


def compare_predictions(inputs_path: Path, targets_path: Path, seeds: list, node: str, starter_pred: Path, candidate_pred: Path, ablated_pred: Path = None) -> dict:
    samples = json.loads(Path(inputs_path).read_text(encoding="utf-8"))["samples"]
    labels = json.loads(Path(targets_path).read_text(encoding="utf-8"))["labels"]
    sids = sorted(labels)
    st = evaluate_bundle(samples, labels, index_predictions(starter_pred, seeds, sids), seeds, node)
    ca = evaluate_bundle(samples, labels, index_predictions(candidate_pred, seeds, sids), seeds, node)
    report = {
        "node": node,
        "n_proteins": len(sids),
        "starter": st["per_seed"],
        "candidate": ca["per_seed"],
        "starter_minus_candidate_bootstrap": paired_bootstrap(st["mse_matrix"], ca["mse_matrix"]),
        "region_starter_minus_candidate_bootstrap": {
            rname: paired_bootstrap(
                np.asarray(st["region_mse_mats"][rname], dtype=np.float64),
                np.asarray(ca["region_mse_mats"][rname], dtype=np.float64),
            )
            for rname in st["region_mse_mats"]
            if len(st["region_mse_mats"][rname][0]) > 0
        },
    }
    if ablated_pred is not None:
        ab = evaluate_bundle(samples, labels, index_predictions(ablated_pred, seeds, sids), seeds, node)
        report["ablated_control"] = ab["per_seed"]
        report["ablated_minus_candidate_bootstrap"] = paired_bootstrap(ab["mse_matrix"], ca["mse_matrix"])
        report["region_ablated_minus_candidate_bootstrap"] = {
            rname: paired_bootstrap(
                np.asarray(ab["region_mse_mats"][rname], dtype=np.float64),
                np.asarray(ca["region_mse_mats"][rname], dtype=np.float64),
            )
            for rname in ab["region_mse_mats"]
            if len(ab["region_mse_mats"][rname][0]) > 0
        }
    return report


def main():
    parser = argparse.ArgumentParser(description="Compare starter, candidate, and optional mechanism-control predictions.")
    parser.add_argument("--node", required=True, choices=("node_a", "node_b", "node_c"))
    parser.add_argument("--public", type=Path, help="Node public/ directory (uses validation split)")
    parser.add_argument("--inputs", type=Path, help="Explicit inputs.json override")
    parser.add_argument("--targets", type=Path, help="Explicit targets/labels JSON override")
    parser.add_argument("--starter", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--ablated", type=Path, default=None)
    args = parser.parse_args()

    if args.public is not None:
        inputs_p = args.inputs or (args.public / "assets/validation.json")
        targets_p = args.targets or (args.public / "assets/validation_targets.json")
        seeds = json.loads((args.public / "protocol.json").read_text(encoding="utf-8"))["seeds"]
    else:
        inputs_p, targets_p, seeds = args.inputs, args.targets, [17, 43]
    out = compare_predictions(inputs_p, targets_p, seeds, args.node, args.starter, args.candidate, args.ablated)
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
