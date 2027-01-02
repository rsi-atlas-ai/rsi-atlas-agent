"""Node A starter: additive atom and H-bond functional-group Ridge QSPR."""

import numpy as np
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from sklearn.linear_model import Ridge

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


def feat_additive(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    atoms = [a.GetAtomicNum() for a in mol.GetAtoms()]
    return np.array(
        [
            sum(1 for z in atoms if z == 6),
            sum(1 for z in atoms if z == 7),
            sum(1 for z in atoms if z == 8),
            sum(1 for z in atoms if z == 9),
            sum(1 for z in atoms if z == 17),
            sum(1 for z in atoms if z == 35),
            sum(1 for z in atoms if z == 53),
            sum(1 for z in atoms if z == 16),
            sum(1 for z in atoms if z == 15),
            rdMolDescriptors.CalcNumHBD(mol),
            rdMolDescriptors.CalcNumHBA(mol),
            sum(1 for a in mol.GetAtoms() if a.GetIsAromatic()),
            mol.GetRingInfo().NumRings(),
            rdMolDescriptors.CalcNumRotatableBonds(mol),
        ],
        dtype=float,
    )


def fit(rows, labels, seed):
    panel = panel_rows(rows, labels, seed)
    x = np.vstack([feat_additive(r["smiles"]) for r in panel])
    y = np.array([float(labels[r["sample_id"]]["expt_kcal_mol"]) for r in panel], dtype=float)
    mu = np.mean(x, axis=0)
    sd = np.maximum(np.std(x, axis=0), 0.5)
    z = np.clip((x - mu) / sd, -8.0, 8.0)
    model = Ridge(alpha=10.0).fit(z, y)
    return {
        "seed": int(seed),
        "panel_molecules": len(panel),
        "mu": mu.tolist(),
        "sd": sd.tolist(),
        "coef": model.coef_.tolist(),
        "intercept": float(model.intercept_),
    }


def predict_one(row, model):
    x = feat_additive(row["smiles"])
    mu = np.asarray(model["mu"], dtype=float)
    sd = np.asarray(model["sd"], dtype=float)
    z = np.clip((x - mu) / sd, -8.0, 8.0)
    coef = np.asarray(model["coef"], dtype=float)
    return float(np.dot(z, coef) + float(model["intercept"]))


def predict(rows, model):
    return [predict_one(row, model) for row in rows]
