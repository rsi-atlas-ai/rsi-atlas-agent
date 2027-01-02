"""Verify one or all nodes and replay the visible starter in isolated Docker containers."""

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET_LEADS = ("V1", "V3", "V4", "V5", "V6")
WINDOW_SAMPLES = 200
EXPECTED_SITES = {
    "node_a": (10, 8),
    "node_b": (10, 8),
    "node_c": (10, 5),
}
EXPECTED_INPUTS = {
    "node_a": ("I", "II", "V2"),
    "node_b": ("I", "II", "V2"),
    "node_c": ("I", "II"),
}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(node):
    allowed = json.loads((node / "allowlist.json").read_text(encoding="utf-8"))
    public = node / "public"
    if public.is_symlink() or any(p.is_symlink() for p in public.rglob("*")):
        raise ValueError("Unexpected symlink")
    actual = {
        p.relative_to(node).as_posix(): digest(p)
        for p in public.rglob("*")
        if p.is_file()
    }
    if actual != allowed:
        raise ValueError(f"Missing, extra or modified node files in {node.name}")

    rubric = json.loads((public / "rubric.json").read_text(encoding="utf-8"))
    weights = list(rubric["weights"].values())
    if len(weights) != 3 or min(weights) <= 0 or sum(weights) != 100:
        raise ValueError("Invalid rubric weights")

    protocol = json.loads((public / "protocol.json").read_text(encoding="utf-8"))
    if "reference_budget" in protocol or "paper_protocol_differences" in protocol:
        raise ValueError("Private protocol fields leaked into public protocol")

    in_leads = EXPECTED_INPUTS[node.name]
    site_sets = []
    patient_sets = []
    device_sets = []

    for split in ("train", "validation"):
        def load(suffix, split=split):
            p = public / "assets" / f"{split}{suffix}.json"
            if p.stat().st_size > 10 * 1024 * 1024:
                raise ValueError(f"Oversized public asset: {p.name}")
            return json.loads(p.read_text(encoding="utf-8"))

        raw_in = load("")
        inputs = raw_in["samples"]
        labels = load("_targets")["labels"]
        origins = load("_map")

        if tuple(raw_in["input_leads"]) != in_leads or tuple(raw_in["target_leads"]) != TARGET_LEADS:
            raise ValueError(f"Unexpected lead header in {node.name}/{split}")
        if {r["sample_id"] for r in inputs} != set(labels) or len(labels) != len(inputs):
            raise ValueError("Wrong label coverage")

        pts = set()
        devs = set()
        for x, row in zip(inputs, origins, strict=True):
            sid = row["sample_id"]
            y = labels[sid]
            if x["sample_id"] != sid or y["site"] != row["site"]:
                raise ValueError("Misaligned origin provenance map")
            if set(x) != {"sample_id", *in_leads} or set(y["target"]) != set(TARGET_LEADS):
                raise ValueError("Unexpected input or target lead keys")
            for ld in in_leads:
                vals = x[ld]
                if len(vals) != WINDOW_SAMPLES or any(
                    type(v) not in (int, float) or not math.isfinite(v) or not (-10.0 <= v <= 10.0)
                    for v in vals
                ):
                    raise ValueError(f"Invalid input waveform in {sid}:{ld}")
            for ld in TARGET_LEADS:
                vals = y["target"][ld]
                if len(vals) != WINDOW_SAMPLES or any(
                    type(v) not in (int, float) or not math.isfinite(v) or not (-10.0 <= v <= 10.0)
                    for v in vals
                ):
                    raise ValueError(f"Invalid target waveform in {sid}:{ld}")
            if row["patient_id"] in pts:
                raise ValueError("Duplicate patient inside split")
            pts.add(row["patient_id"])
            devs.add(row["device"])

        site_sets.append({v["site"] for v in labels.values()})
        patient_sets.append(pts)
        device_sets.append(devs)

    if site_sets[0] & site_sets[1]:
        raise ValueError("Clinical site leakage between train and validation")
    if patient_sets[0] & patient_sets[1]:
        raise ValueError("Patient leakage between train and validation")
    if (len(site_sets[0]), len(site_sets[1])) != EXPECTED_SITES[node.name]:
        raise ValueError(f"Unexpected site counts in {node.name}: {(len(site_sets[0]), len(site_sets[1]))}")
    if node.name == "node_c" and (device_sets[0] & device_sets[1]):
        raise ValueError("ECG recording device leakage between Node C train and validation")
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
        cmd.extend([
            "--mount",
            f"type=bind,src={folder},dst=/{key},readonly",
            "-e",
            f"PC_{key.upper()}=/{key}",
        ])
    cmd.extend([
        "--mount",
        f"type=bind,src={target},dst=/out",
        "-e",
        "PC_OUT=/out",
        "--entrypoint",
        "python",
        image,
        script,
        *args,
    ])
    return subprocess.check_output(cmd, text=True, timeout=60)


def replay(letter, public, image):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        root.chmod(0o755)
        p = shutil.copytree(public, root / "public")
        inputs = root / "inputs"
        inputs.mkdir()
        shutil.copyfile(p / "assets" / "validation.json", inputs / "inputs.json")
        for f in root.rglob("*"):
            f.chmod(0o755 if f.is_dir() else 0o644)
        program = {"public": p, "program": p / "assets" / "prior_code"}
        trained = root / "trained"
        run(image, program, trained, "/program/train.py")
        predicted = root / "predictions"
        run(image, dict(program, trained=trained, inputs=inputs), predicted, "/program/predict.py")
        raw = run(
            image,
            {"public": p, "predictions": predicted},
            root / "score",
            "/public/visible.py",
            "/predictions/predictions.json",
        )
        scores = json.loads(raw)
        wanted = json.loads((HERE / "calibration" / "visible.json").read_text(encoding="utf-8"))[letter][
            "site_balanced_rmse_mV"
        ]
        if set(scores) != set(wanted) or any(
            not math.isclose(scores[k], v, rel_tol=0, abs_tol=1e-8)
            for k, v in wanted.items()
        ):
            raise ValueError(f"Replay drift in {letter}: got {scores}, expected {wanted}")
        print(letter, raw.strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=["a", "b", "c", "all"])
    parser.add_argument("--image", default="ecg-precordial:v1")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--require-recorded-image", action="store_true")
    args = parser.parse_args()
    image = None
    if not args.verify_only:
        image = subprocess.check_output(
            ["docker", "image", "inspect", args.image, "--format", "{{.Id}}"], text=True
        ).strip()
        expected = json.loads((HERE / "image" / "identity.json").read_text(encoding="utf-8"))["image_id"]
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
