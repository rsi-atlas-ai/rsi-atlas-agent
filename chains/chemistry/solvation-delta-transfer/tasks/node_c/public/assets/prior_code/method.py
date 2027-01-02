"""Node C starter: non-additive topological Ridge + RBF KRR trained only on experimental core scaffolds."""

from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge

import math
from collections import Counter

import numpy as np
from rdkit import Chem
from rdkit.Chem import Crippen, EState, GraphDescriptors, rdMolDescriptors, rdPartialCharges

FG_SMARTS = [
    ("aliph_OH", "[OX2H][CX4]"),
    ("phenol_OH", "[OX2H]c"),
    ("acid_COOH", "[CX3](=O)[OX2H1]"),
    ("ester", "[#6][CX3](=O)[OX2][#6]"),
    ("amide_prim_sec", "[NX3;H1,H2][CX3](=O)"),
    ("amide_tert", "[NX3;H0][CX3](=O)"),
    ("ketone_ald", "[CX3](=O)[#6,#1]"),
    ("ether_aliph", "[CX4][OX2][CX4]"),
    ("ether_aryl", "c[OX2][#6]"),
    ("amine_aliph", "[NX3;!$(NC=O);!$(N=O);!$([n]);!$(Nc)]"),
    ("amine_aryl", "[NX3;!$(NC=O);!$(N=O)]c"),
    ("arom_N", "[n]"),
    ("arom_NH", "[nH]"),
    ("nitrile", "[CX2]#[NX1]"),
    ("nitro_C", "[#6][$([NX3](=O)=O),$([NX3+](=O)[O-])]"),
    ("nitrate_O", "[#8][$([NX3](=O)=O),$([NX3+](=O)[O-])]"),
    ("sulfonyl", "[#16](=O)(=O)"),
    ("sulfoxide", "[#16](=O)[!#8]"),
    ("thio", "[#16;X2]"),
    ("phospho", "[#15]"),
    ("arom_Cl", "cCl"),
    ("aliph_Cl", "[CX4]Cl"),
    ("fluoro", "[F]"),
    ("bromo_iodo", "[Br,I]"),
    ("alkene", "[CX3]=[CX3]"),
    ("intra_hb_14", "[OX2H]~[*]~[*]~[O,N]"),
    ("carbonyl_O", "[OX1]=[CX3]"),
]
FG_PATS = [(name, Chem.MolFromSmarts(smarts)) for name, smarts in FG_SMARTS]


def parse_mol(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    return mol


def safe_scale_fit(x, min_std=0.5):
    mu = np.mean(x, axis=0)
    sd = np.maximum(np.std(x, axis=0), min_std)
    return mu, sd


def safe_scale_tx(x, mu, sd, clip=8.0):
    return np.clip((x - mu) / sd, -clip, clip)


def feat_phys(mol):
    mol_h = Chem.AddHs(mol)
    rdPartialCharges.ComputeGasteigerCharges(mol_h)
    qs = np.array(
        [float(a.GetProp("_GasteigerCharge")) for a in mol_h.GetAtoms()], dtype=float
    )
    qs = qs[np.isfinite(qs)]
    if len(qs) == 0:
        qs = np.array([0.0], dtype=float)
    h_pol_q = [
        float(a.GetProp("_GasteigerCharge"))
        for a in mol_h.GetAtoms()
        if a.GetAtomicNum() == 1 and a.GetNeighbors()[0].GetAtomicNum() in (7, 8)
    ]
    h_pol_q = [q for q in h_pol_q if math.isfinite(q)]
    on_q = [
        float(a.GetProp("_GasteigerCharge"))
        for a in mol_h.GetAtoms()
        if a.GetAtomicNum() in (7, 8)
    ]
    on_q = [q for q in on_q if math.isfinite(q)]

    tpsa = float(rdMolDescriptors.CalcTPSA(mol))
    asa = float(rdMolDescriptors.CalcLabuteASA(mol))
    logp = float(Crippen.MolLogP(mol))
    mr = float(Crippen.MolMR(mol))
    hbd = float(rdMolDescriptors.CalcNumHBD(mol))
    hba = float(rdMolDescriptors.CalcNumHBA(mol))
    rot = float(rdMolDescriptors.CalcNumRotatableBonds(mol))
    n_heavy = float(mol.GetNumHeavyAtoms())
    n_arom = float(sum(1 for a in mol.GetAtoms() if a.GetIsAromatic()))
    n_rings = float(mol.GetRingInfo().NumRings())
    n_arom_rings = float(rdMolDescriptors.CalcNumAromaticRings(mol))
    n_het_rings = float(rdMolDescriptors.CalcNumHeterocycles(mol))
    fsp3 = float(rdMolDescriptors.CalcFractionCSP3(mol))
    chi0v = float(GraphDescriptors.Chi0v(mol))
    chi1v = float(GraphDescriptors.Chi1v(mol))
    kappa1 = float(GraphDescriptors.Kappa1(mol))
    hallkier = float(GraphDescriptors.HallKierAlpha(mol))
    max_es = float(EState.MaxEStateIndex(mol))
    min_es = float(EState.MinEStateIndex(mol))

    peoe = [float(v) for v in rdMolDescriptors.PEOE_VSA_(mol)]
    smr = [float(v) for v in rdMolDescriptors.SMR_VSA_(mol)]
    slogp = [float(v) for v in rdMolDescriptors.SlogP_VSA_(mol)]
    fg = [float(len(mol.GetSubstructMatches(p))) for _, p in FG_PATS]
    n_oh = fg[0] + fg[1]

    core = [
        tpsa, asa, logp, mr, hbd, hba, rot, n_heavy, n_arom, n_rings,
        n_arom_rings, n_het_rings, fsp3, chi0v, chi1v, kappa1, hallkier,
        max_es, min_es,
        float(np.max(qs)), float(np.min(qs)),
        float(np.sum(np.abs(qs))), float(np.sum(qs**2)),
        float(sum(h_pol_q)), float(max(h_pol_q) if h_pol_q else 0.0),
        float(sum(on_q)), float(min(on_q) if on_q else 0.0),
        tpsa / (asa + 1.0), mr / (asa + 1.0), hbd * hba, math.log1p(n_oh),
        float(np.sum(qs**2)) / (asa + 1.0),
    ]
    vec = np.array(fg + core + peoe + smr + slogp, dtype=float)
    return np.nan_to_num(vec, nan=0.0, posinf=0.0, neginf=0.0)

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
    panel = [
        r for r in panel_rows(rows, labels, seed)
        if labels[r["sample_id"]]["expt_kcal_mol"] is not None
    ]
    x = np.vstack([feat_phys(parse_mol(r["smiles"])) for r in panel])
    y = np.array([float(labels[r["sample_id"]]["expt_kcal_mol"]) for r in panel], dtype=float)
    mu, sd = safe_scale_fit(x, min_std=0.5)
    z = safe_scale_tx(x, mu, sd, clip=8.0)
    ridge = Ridge(alpha=20.0).fit(z, y)
    resid = y - ridge.predict(z)
    gamma = 1.0 / (1.5 * z.shape[1])
    krr = KernelRidge(alpha=1.5, kernel="rbf", gamma=gamma).fit(z, resid)
    return {
        "seed": int(seed),
        "panel_molecules": len(panel),
        "mu": mu.tolist(),
        "sd": sd.tolist(),
        "ridge_coef": ridge.coef_.tolist(),
        "ridge_intercept": float(ridge.intercept_),
        "krr_gamma": float(gamma),
        "krr_support": z.tolist(),
        "krr_dual_coef": krr.dual_coef_.tolist(),
    }


def predict_one(row, model):
    x = feat_phys(parse_mol(row["smiles"]))
    mu = np.asarray(model["mu"], dtype=float)
    sd = np.asarray(model["sd"], dtype=float)
    z = safe_scale_tx(x, mu, sd, clip=8.0)
    lin = float(np.dot(z, np.asarray(model["ridge_coef"], dtype=float)) + float(model["ridge_intercept"]))
    sup = np.asarray(model["krr_support"], dtype=float)
    diff = sup - z
    sq_dist = np.sum(diff * diff, axis=1)
    k = np.exp(-float(model["krr_gamma"]) * sq_dist)
    nonlin = float(np.dot(k, np.asarray(model["krr_dual_coef"], dtype=float)))
    return lin + nonlin


def predict(rows, model):
    return [predict_one(row, model) for row in rows]
