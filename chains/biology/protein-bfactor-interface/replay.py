"""Verify public node integrity and replay visible starters inside isolated Docker containers."""

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
NODES = ("node_a", "node_b", "node_c")
MAX_PUBLIC_BYTES = 10 * 1024 * 1024


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_node(node_dir: Path):
    allowed = json.loads((node_dir / "allowlist.json").read_text(encoding="utf-8"))
    public = node_dir / "public"
    if public.is_symlink() or any(p.is_symlink() for p in public.rglob("*")):
        raise ValueError(f"Symlink forbidden inside {public}")
    actual = {}
    for p in sorted(public.rglob("*")):
        if p.is_file():
            if p.stat().st_size > MAX_PUBLIC_BYTES:
                raise ValueError(f"File exceeds 10 MiB limit: {p}")
            actual[p.relative_to(node_dir).as_posix()] = digest(p)
    if actual != allowed:
        missing = sorted(set(allowed) - set(actual))
        extra = sorted(set(actual) - set(allowed))
        changed = sorted(k for k in set(allowed) & set(actual) if allowed[k] != actual[k])
        raise ValueError(f"Allowlist mismatch in {node_dir.name}: missing={missing} extra={extra} changed={changed}")

    rubric = json.loads((public / "rubric.json").read_text(encoding="utf-8"))
    weights = list(rubric["weights"].values())
    if len(weights) != 3 or min(weights) <= 0 or sum(weights) != 100:
        raise ValueError(f"Invalid rubric weights in {node_dir.name}: {weights}")

    protocol = json.loads((public / "protocol.json").read_text(encoding="utf-8"))
    if "reference_budget" in protocol or "paper_protocol_differences" in protocol:
        raise ValueError(f"Private protocol fields leaked in {node_dir.name}")
    if protocol["seeds"] != [17, 43] or protocol["metric_name"] != "protein_balanced_rmse_z":
        raise ValueError(f"Unexpected protocol header in {node_dir.name}")

    expected_keys = {"sample_id", "sequence", "coords", "resolution_angstrom"}
    if node_dir.name == "node_b":
        expected_keys.add("partner_coords")
    elif node_dir.name == "node_c":
        expected_keys.add("ligand_coords")

    split_clusters = {}
    split_pdbs = {}
    for split, expected_n in (("train", 80), ("validation", 40)):
        inputs = json.loads((public / "assets" / f"{split}.json").read_text(encoding="utf-8"))["samples"]
        labels = json.loads((public / "assets" / f"{split}_targets.json").read_text(encoding="utf-8"))["labels"]
        origins = json.loads((public / "assets" / f"{split}_map.json").read_text(encoding="utf-8"))
        if len(inputs) != expected_n or len(labels) != expected_n or len(origins) != expected_n:
            raise ValueError(f"Expected {expected_n} proteins in {node_dir.name}/{split}")
        if {r["sample_id"] for r in inputs} != set(labels):
            raise ValueError(f"Label coverage mismatch in {node_dir.name}/{split}")
        clusters, pdbs = set(), set()
        for x, m in zip(inputs, origins, strict=True):
            sid = m["sample_id"]
            if x["sample_id"] != sid or set(x) != expected_keys:
                raise ValueError(f"Input schema mismatch for {sid}")
            y = labels[sid]
            if y["cluster_30"] != m["cluster_30"] or y["n_residues"] != len(x["sequence"]):
                raise ValueError(f"Metadata mismatch for {sid}")
            if len(x["coords"]) != y["n_residues"] or len(y["target"]) != y["n_residues"]:
                raise ValueError(f"Residue count mismatch for {sid}")
            for val in y["target"]:
                if not isinstance(val, (int, float)) or isinstance(val, bool) or not math.isfinite(val) or not (-10.0 <= val <= 10.0):
                    raise ValueError(f"Invalid target value in {sid}")
            clusters.add(m["cluster_30"])
            pdbs.add(m["pdb_id"])
        if len(clusters) != expected_n or len(pdbs) != expected_n:
            raise ValueError(f"Duplicate cluster_30 or pdb_id inside {node_dir.name}/{split}")
        split_clusters[split] = clusters
        split_pdbs[split] = pdbs

    if split_clusters["train"] & split_clusters["validation"]:
        raise ValueError(f"Cluster leakage between train and validation in {node_dir.name}")
    if split_pdbs["train"] & split_pdbs["validation"]:
        raise ValueError(f"PDB ID leakage between train and validation in {node_dir.name}")
    return public, split_clusters["train"] | split_clusters["validation"], split_pdbs["train"] | split_pdbs["validation"]


def verify_all():
    seen_clusters = set()
    seen_pdbs = set()
    out = {}
    for name in NODES:
        pub, clusters, pdbs = verify_node(HERE / "tasks" / name)
        if seen_clusters & clusters:
            raise ValueError(f"Cross-node cluster overlap detected involving {name}")
        if seen_pdbs & pdbs:
            raise ValueError(f"Cross-node PDB ID overlap detected involving {name}")
        seen_clusters |= clusters
        seen_pdbs |= pdbs
        out[name] = pub
    return out


def docker_run(image_ref: str, mounts: list, env: dict, target: Path, script_path: str, *args):
    target.mkdir(parents=True, exist_ok=True)
    target.chmod(0o777)
    cmd = [
        "docker", "run", "--rm",
        "--network=none", "--read-only", "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--cpus=1", "--memory=768m", "--memory-swap=768m", "--pids-limit=128",
        "--tmpfs", "/tmp:rw,nosuid,size=64m",
        "--workdir", "/out",
        "--env", "HOME=/tmp",
        "--env", "PYTHONDONTWRITEBYTECODE=1",
        "--mount", f"type=bind,src={target.resolve()},dst=/out",
    ]
    for src, dst in mounts:
        cmd += ["--mount", f"type=bind,src={Path(src).resolve()},dst={dst},readonly"]
    for k, v in env.items():
        cmd += ["--env", f"{k}={v}"]
    cmd += ["--entrypoint", "python", image_ref, script_path, *args]
    t0 = time.perf_counter()
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    elapsed = round(time.perf_counter() - t0, 5)
    if res.returncode != 0:
        raise RuntimeError(f"Docker command failed ({script_path}):\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return res.stdout.strip(), elapsed


def resolve_image():
    ident = json.loads((HERE / "image/identity.json").read_text(encoding="utf-8"))
    tag = ident.get("image_tag", "protein-bfactor:v1")
    res = subprocess.run(["docker", "image", "inspect", tag, "--format", "{{.Id}}"], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Docker image {tag} not built locally. Build with: docker build -t {tag} image/")
    actual_id = res.stdout.strip()
    return actual_id, ident["image_id"]


def replay_node(node_name: str, repeats: int = 2):
    public, _, _ = verify_node(HERE / "tasks" / node_name)
    image_id, expected_id = resolve_image()
    protocol = json.loads((public / "protocol.json").read_text(encoding="utf-8"))
    tol = float(protocol["replay_tolerance"])
    val_count = len(json.loads((public / "assets/validation.json").read_text(encoding="utf-8"))["samples"])

    runs = []
    first_scores = None
    tmp_base = Path(os.environ.get("TMPDIR", tempfile.gettempdir()))
    tmp_base.mkdir(parents=True, exist_ok=True)

    for rep in range(1, repeats + 1):
        work = Path(tempfile.mkdtemp(prefix=f"replay_{node_name}_r{rep}_", dir=tmp_base))
        work.chmod(0o755)
        try:
            train_out = work / "trained"
            pred_out = work / "pred"
            judge_out = work / "judge"
            inp_dir = work / "inputs"
            inp_dir.mkdir(mode=0o755)
            shutil.copyfile(public / "assets/validation.json", inp_dir / "inputs.json")

            _, t_train = docker_run(
                image_id,
                [(public, "/public"), (public / "assets/prior_code", "/program")],
                {"PC_PUBLIC": "/public", "PC_OUT": "/out", "PC_PROGRAM": "/program"},
                train_out,
                "/program/train.py",
            )
            _, t_pred = docker_run(
                image_id,
                [(public, "/public"), (public / "assets/prior_code", "/program"), (train_out, "/trained"), (inp_dir, "/inputs")],
                {"PC_PUBLIC": "/public", "PC_TRAINED": "/trained", "PC_INPUTS": "/inputs", "PC_OUT": "/out", "PC_PROGRAM": "/program"},
                pred_out,
                "/program/predict.py",
            )
            out_txt, t_judge = docker_run(
                image_id,
                [(public, "/public"), (pred_out, "/candidate")],
                {},
                judge_out,
                "/public/visible.py",
                "/candidate/predictions.json",
            )
            scores = json.loads(out_txt)
            if first_scores is None:
                first_scores = scores
            else:
                for k, v in scores.items():
                    if abs(v - first_scores[k]) > tol:
                        raise RuntimeError(f"Replay drift on {node_name} seed {k}: {v} vs {first_scores[k]}")
            runs.append(
                {
                    "repeat": rep,
                    "elapsed_seconds": {"train": t_train, "predict": t_pred, "judge": t_judge},
                    "train_sha256": digest(train_out / "model.json"),
                    "predictions_sha256": digest(pred_out / "predictions.json"),
                }
            )
        finally:
            shutil.rmtree(work, ignore_errors=True)

    return {
        "image_id": image_id,
        "matches_pinned_identity": image_id == expected_id,
        "development_proteins": val_count,
        "protein_balanced_rmse_z": first_scores,
        "runs": runs,
    }


def main():
    parser = argparse.ArgumentParser(description="Verify allowlists and replay visible starters in Docker.")
    parser.add_argument("target", choices=("all", *NODES), help="Node to verify/replay or 'all'")
    parser.add_argument("--verify-only", action="store_true", help="Only verify allowlists, schemas, and splits (no Docker)")
    parser.add_argument("--write-calibration", action="store_true", help="Write replay summary to calibration/visible.json")
    args = parser.parse_args()

    if args.target == "all":
        verify_all()
        targets = NODES
    else:
        verify_node(HERE / "tasks" / args.target)
        targets = (args.target,)

    if args.verify_only:
        print(json.dumps({"status": "verified", "nodes": list(targets)}, indent=2))
        return

    results = {}
    for name in targets:
        short = name.split("_")[-1]
        results[short] = replay_node(name, repeats=2)

    if args.write_calibration and args.target == "all":
        cal_path = HERE / "calibration/visible.json"
        cal_path.parent.mkdir(parents=True, exist_ok=True)
        cal_path.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
