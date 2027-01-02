"""Verify one node and replay the visible public starter in isolated containers."""

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(file_path):
    return hashlib.sha256(file_path.read_bytes()).hexdigest()


def verify(node):
    allowed = json.loads((node / "allowlist.json").read_text(encoding="utf-8"))
    public = node / "public"
    if public.is_symlink() or any(p.is_symlink() for p in public.rglob("*")):
        raise ValueError("Unexpected symlink in public subtree")
    actual = {
        p.relative_to(node).as_posix(): digest(p)
        for p in public.rglob("*")
        if p.is_file()
    }
    if actual != allowed:
        raise ValueError(f"Missing, extra, or modified public files in {node.name}")

    rubric = json.loads((public / "rubric.json").read_text(encoding="utf-8"))
    weights = list(rubric["weights"].values())
    if len(weights) != 3 or min(weights) <= 0 or sum(weights) != 100:
        raise ValueError("Invalid rubric weights")

    expected_val_clusters = 8 if node.name == "node_a" else 6
    split_clusters = {}
    split_ids = {}
    for split in ("train", "validation"):
        assets = public / "assets"
        inputs = json.loads((assets / f"{split}.json").read_text(encoding="utf-8"))["samples"]
        labels = json.loads((assets / f"{split}_targets.json").read_text(encoding="utf-8"))["labels"]
        origins = json.loads((assets / f"{split}_map.json").read_text(encoding="utf-8"))

        ids = [r["sample_id"] for r in inputs]
        if len(ids) != len(set(ids)) or set(ids) != set(labels) or len(labels) != len(inputs):
            raise ValueError(f"Misaligned sample IDs in {node.name}/{split}")
        split_ids[split] = set(ids)

        if node.name == "node_a":
            req_keys = {"sample_id", "smiles"}
        elif node.name == "node_b":
            req_keys = {"sample_id", "smiles", "calc_kcal_mol"}
        elif node.name == "node_c":
            req_keys = {"sample_id", "smiles", "calc_kcal_mol"} if split == "train" else {"sample_id", "smiles"}
        else:
            raise ValueError(f"Unknown node directory: {node.name}")

        null_expt = 0
        non_null_expt = 0
        for x, meta in zip(inputs, origins, strict=True):
            sid = meta["sample_id"]
            y = labels[sid]
            if x["sample_id"] != sid or y["cluster"] != meta["cluster"]:
                raise ValueError(f"Misaligned provenance map in {node.name}/{split}")
            if set(x) != req_keys:
                raise ValueError(f"Unauthorized or missing input fields in {node.name}/{split}: {set(x)}")
            if not isinstance(x["smiles"], str) or not x["smiles"].strip():
                raise ValueError(f"Invalid SMILES in {node.name}/{split}")
            if "calc_kcal_mol" in x:
                cv = x["calc_kcal_mol"]
                if type(cv) not in (int, float) or not math.isfinite(cv) or not (-40.0 <= cv <= 20.0):
                    raise ValueError(f"Invalid calc_kcal_mol in {node.name}/{split}")
            ev = y["expt_kcal_mol"]
            if ev is None:
                if not (node.name == "node_c" and split == "train"):
                    raise ValueError(f"Unexpected null expt_kcal_mol in {node.name}/{split}")
                null_expt += 1
            else:
                if type(ev) not in (int, float) or not math.isfinite(ev) or not (-40.0 <= ev <= 20.0):
                    raise ValueError(f"Invalid expt_kcal_mol in {node.name}/{split}")
                non_null_expt += 1
        if node.name == "node_c" and split == "train":
            if non_null_expt == 0 or null_expt == 0:
                raise ValueError("Node C train must contain both expt-labeled core and calc-only aux molecules")
        split_clusters[split] = {v["cluster"] for v in labels.values()}

    if split_ids["train"] & split_ids["validation"]:
        raise ValueError(f"Sample overlap between train and validation in {node.name}")
    if split_clusters["train"] & split_clusters["validation"]:
        raise ValueError(f"Cluster overlap between train and validation in {node.name}")
    if len(split_clusters["train"]) != 24 or len(split_clusters["validation"]) != expected_val_clusters:
        raise ValueError(f"Unexpected cluster counts in {node.name}: {len(split_clusters['train'])}, {len(split_clusters['validation'])}")
    return public


def run(image, mounts, target, script, *args):
    target.mkdir(mode=0o700)
    target.chmod(0o777)
    cmd = [
        "docker",
        "run",
        "--rm",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--cpus=1",
        "--memory=768m",
        "--memory-swap=768m",
        "--pids-limit=128",
        "--tmpfs",
        "/tmp:rw,nosuid,size=256m",
        "--workdir=/out",
        "-e",
        "HOME=/tmp",
    ]
    for key, folder in mounts.items():
        cmd.extend(
            [
                "--mount",
                f"type=bind,src={folder},dst=/{key},readonly",
                "-e",
                f"PC_{key.upper()}=/{key}",
            ]
        )
    cmd.extend(
        [
            "--mount",
            f"type=bind,src={target},dst=/out",
            "-e",
            "PC_OUT=/out",
            "--entrypoint",
            "python",
            image,
            script,
            *args,
        ]
    )
    return subprocess.check_output(cmd, text=True, timeout=60)


def replay(letter, public, image):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        p = shutil.copytree(public, root / "public")
        inputs = root / "inputs"
        inputs.mkdir()
        shutil.copyfile(p / "assets/validation.json", inputs / "inputs.json")
        for f in root.rglob("*"):
            f.chmod(0o755 if f.is_dir() else 0o644)
        program = {"public": p, "program": p / "assets/prior_code"}
        trained = root / "trained"
        run(image, program, trained, "/program/train.py")
        predicted = root / "predictions"
        run(
            image,
            dict(program, trained=trained, inputs=inputs),
            predicted,
            "/program/predict.py",
        )
        raw = run(
            image,
            {"public": p, "predictions": predicted},
            root / "score",
            "/public/visible.py",
            "/predictions/predictions.json",
        )
        scores = json.loads(raw)
        wanted = json.loads((HERE / "calibration/visible.json").read_text(encoding="utf-8"))[letter][
            "scaffold_balanced_rmse_kcal_mol"
        ]
        if set(scores) != set(wanted) or any(
            not math.isclose(scores[k], v, rel_tol=0, abs_tol=1e-8)
            for k, v in wanted.items()
        ):
            raise ValueError(f"Replay drift in {letter}, got {scores}, expected {wanted}")
        print(letter, raw.strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=["a", "b", "c", "all"])
    parser.add_argument("--image", default="solvation-delta:v1")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--require-recorded-image", action="store_true")
    args = parser.parse_args()
    image = None
    if not args.verify_only:
        image = subprocess.check_output(
            ["docker", "image", "inspect", args.image, "--format", "{{.Id}}"], text=True
        ).strip()
        expected = json.loads((HERE / "image/identity.json").read_text(encoding="utf-8"))["image_id"]
        print("Local Docker image", image)
        if image != expected:
            if args.require_recorded_image:
                raise ValueError("The requested recorded image is unavailable")
            print("Different image. This is a portability check only.")
    for n in "abc" if args.node == "all" else args.node:
        public = verify(HERE / "tasks" / f"node_{n}")
        if args.verify_only:
            print(n, "verified")
        else:
            replay(n, public, image)


if __name__ == "__main__":
    main()
