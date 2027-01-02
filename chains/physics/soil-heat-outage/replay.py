"""Verify one node and replay the visible starter in isolated containers."""

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(node):
    allowed = json.loads((node / "allowlist.json").read_text())
    public = node / "public"
    if public.is_symlink() or any(p.is_symlink() for p in public.rglob("*")):
        raise ValueError("Unexpected symlink")
    actual = {
        p.relative_to(node).as_posix(): digest(p)
        for p in public.rglob("*")
        if p.is_file()
    }
    if actual != allowed:
        raise ValueError("Missing, extra or modified node files")
    rubric = json.loads((public / "rubric.json").read_text())
    weights = list(rubric["weights"].values())
    if len(weights) != 3 or min(weights) <= 0 or sum(weights) != 100:
        raise ValueError("Invalid rubric")
    if rubric["node"] != node.name[-1]:
        raise ValueError("Rubric belongs to a different task")
    protocol = json.loads((public / "protocol.json").read_text())
    required = rubric["required_test"]
    if (
        required not in protocol["mechanism_tests"]
        or required not in protocol["evidence_rubric"]["mechanism"]
    ):
        raise ValueError("Inconsistent mechanism test")
    if rubric["node"] == "a":
        post = rubric["post_selection_test"]
        if (
            post not in protocol["mechanism_tests"]
            or post not in protocol["evidence_rubric"]["mechanism"]
        ):
            raise ValueError("Inconsistent post-selection test")
    groups = []
    for split in ("train", "validation"):

        def load(suffix, split=split):
            return json.loads(
                (public / "assets" / (split + suffix + ".json")).read_text()
            )

        inputs = load("")["samples"]
        labels = load("_targets")["labels"]
        origins = load("_map")
        if {r["sample_id"] for r in inputs} != set(labels) or len(labels) != len(
            inputs
        ):
            raise ValueError("Wrong label coverage")
        used = set()
        for x, row in zip(inputs, origins, strict=True):
            pair = (row["wban"], row["slot"])
            if (
                pair in used
                or type(row["slot"]) is not int
                or not 0 <= row["slot"] < 24
            ):
                raise ValueError("Expected distinct station slots")
            used.add(pair)
            y = labels[row["sample_id"]]
            if x["sample_id"] != row["sample_id"] or y["site"] != row["wban"]:
                raise ValueError("Misaligned source map")
            size = 192 if node.name == "node_a" else 336
            dims = {"upper": size, "history": 168}
            if node.name == "node_c":
                dims.update(lower=size)
            if set(x) != {"sample_id", *dims} or len(y["target"]) != 24:
                raise ValueError("Unknown input channel or wrong target size")
            if any(
                type(v) not in (int, float) or not -80 <= v <= 80 for v in y["target"]
            ):
                raise ValueError("Invalid development or training label")
            for k, d in dims.items():
                if len(x[k]) != d or any(
                    type(v) not in (int, float) or not -80 <= v <= 80 for v in x[k]
                ):
                    raise ValueError("Invalid trace")
        groups.append({v["site"] for v in labels.values()})
    if groups[0] & groups[1] or [len(g) for g in groups] != [10, 5]:
        raise ValueError("Station split failed")
    return public


def run(image, mounts, target, script, *args):
    target.mkdir(mode=0o700)
    # The output directory is nested in a private temporary directory.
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


def stage_inputs(public, root):
    """Mount only the starter's declared dependencies in each replay job."""
    for name, files in {
        "train": ("protocol.json", "assets/train.json", "assets/train_targets.json"),
        "predict": ("protocol.json",),
        "score": ("visible.py", "protocol.json", "assets/validation_targets.json"),
    }.items():
        for filename in files:
            dest = root / name / filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(public / filename, dest)
    shutil.copytree(public / "assets/prior_code", root / "program")
    (root / "inputs").mkdir()
    shutil.copyfile(public / "assets/validation.json", root / "inputs/inputs.json")
    for f in root.rglob("*"):
        f.chmod(0o755 if f.is_dir() else 0o644)


def check_prefix(original, partial, h):
    """Compare the same panel/sample identities, ignoring row order."""

    if type(h) is not int or not 1 <= h <= 23:
        raise ValueError("Expected a prefix of 1 to 23 hours")

    def records(path, length):
        if path.stat().st_size > 8 * 1024**2:
            raise ValueError("Prediction file exceeds 8 MiB")
        data = json.loads(path.read_text())
        if (
            type(data) is not dict
            or set(data) != {"records"}
            or type(data["records"]) is not list
        ):
            raise ValueError("Bad prediction file")
        rows = data["records"]
        values = {}
        for row in rows:
            if type(row) is not dict or set(row) != {"seed", "sample_id", "prediction"}:
                raise ValueError("Bad prefix record")
            key = row["seed"], row["sample_id"]
            vec = row["prediction"]
            if (
                type(key[0]) is not int
                or type(key[1]) is not str
                or key in values
                or type(vec) is not list
                or len(vec) != length
                or any(type(v) not in (int, float) or not -80 <= v <= 80 for v in vec)
            ):
                raise ValueError("Bad prefix record")
            values[key] = vec
        return values

    expected = records(original, 24)
    observed = records(partial, h)
    if not expected or observed.keys() != expected.keys():
        raise ValueError("Missing or extra prefix record")
    for key, values in observed.items():
        if any(
            abs(a - b) > 1e-8 for a, b in zip(values, expected[key][:h], strict=True)
        ):
            raise ValueError(f"Earlier estimate changed on prefix of length {h}")


def prefix_inputs(original, directory):
    """Create separate, label-free mounts for all incomplete days."""
    rows = json.loads(original.read_text())["samples"]
    directory.mkdir()
    for h in range(1, 24):
        src = directory / str(h)
        src.mkdir()
        src.chmod(0o755)
        batch = [{**r, "upper": r["upper"][: 168 + h]} for r in rows]
        path = src / "inputs.json"
        path.write_text(json.dumps({"samples": batch}, allow_nan=False))
        path.chmod(0o644)


def replay_prefixes(root, original, predict):
    """Mount one physically shortened file at a time in a fresh job."""
    directory = root / "prefixes"
    prefix_inputs(root / "inputs/inputs.json", directory)
    audit = {}
    for h in range(1, 24):
        src = directory / str(h)
        path = src / "inputs.json"
        start = time.monotonic()
        partial = predict(src, root / f"pred-{h}")
        elapsed = time.monotonic() - start
        check_prefix(original, partial, h)
        audit[str(h)] = {
            "seconds": elapsed,
            "inputs_sha256": digest(path),
            "predictions_sha256": digest(partial),
        }
    return audit


def replay(letter, public, image, save_to=None, forcing=False):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        stage_inputs(public, root)
        trained = root / "trained"
        run(
            image,
            {"public": root / "train", "program": root / "program"},
            trained,
            "/program/train.py",
        )

        def predict(source, target):
            run(
                image,
                {
                    "public": root / "predict",
                    "program": root / "program",
                    "trained": trained,
                    "inputs": source,
                },
                target,
                "/program/predict.py",
            )
            return target / "predictions.json"

        predicted = root / "predictions"
        original = predict(root / "inputs", predicted)
        raw = run(
            image,
            {"public": root / "score", "predictions": predicted},
            root / "scores",
            "/public/visible.py",
            "/predictions/predictions.json",
        )
        scores = json.loads(raw)
        wanted = json.loads((HERE / "calibration/visible.json").read_text())[letter][
            "rmse_degC"
        ]
        if set(scores) != set(wanted) or any(
            not math.isclose(scores[k], v, rel_tol=0, abs_tol=1e-8)
            for k, v in wanted.items()
        ):
            raise ValueError(f"Replay drift in {letter}, got {scores}")
        if save_to is not None:
            with (save_to / f"{letter}.json").open("xb") as f:
                f.write(original.read_bytes())
            if forcing:
                from forcing import CELLS, inputs

                inputs(public, root / "days")
                out = save_to / "forcing"
                out.mkdir()
                receipt = {
                    "image": image,
                    "checkpoint_sha256": digest(trained / "model.json"),
                    "selected_sha256": digest(original),
                    "cells": {},
                }
                for cell in CELLS:
                    source = root / "days" / cell
                    start = time.monotonic()
                    result = predict(source, root / cell)
                    receipt["cells"][cell] = {
                        "seconds": time.monotonic() - start,
                        "inputs_sha256": digest(source / "inputs.json"),
                        "predictions_sha256": digest(result),
                    }
                    if cell == "11" and digest(result) != digest(original):
                        raise ValueError("The observed starter replay changed")
                    shutil.copyfile(result, out / f"{cell}.json")
                receipt["prefixes"] = replay_prefixes(root, original, predict)
                receipt["program"] = {
                    file.name: digest(file)
                    for file in sorted((root / "program").glob("*.py"))
                }
                (save_to / "forcing-receipt.json").write_text(
                    json.dumps(receipt, indent=2) + "\n"
                )
        print(letter, raw.strip())


def verify_coverage(folders):
    """The same stations recur across nodes, but no station-window may recur."""
    for split in ("train", "validation"):
        sources = {}
        seen = set()
        expected = None
        for public in folders:
            path = public / "assets" / f"{split}_map.json"
            sites = set()
            for row in json.loads(path.read_text()):
                site = row["wban"]
                sites.add(site)
                if sources.setdefault(site, row["sha256"]) != row["sha256"]:
                    raise ValueError("Conflicting station source")
                key = (site, row["slot"])
                if key in seen:
                    raise ValueError("Reused station window across tasks")
                seen.add(key)
            if expected is None:
                expected = sites
            if sites != expected:
                raise ValueError("Different station sets across tasks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("node", choices=["a", "b", "c", "all"])
    parser.add_argument("--image", default="soil-heat:v1")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--require-recorded-image", action="store_true")
    parser.add_argument(
        "--save-to",
        type=Path,
        help="New directory for verified validation predictions (a.json, b.json, c.json)",
    )
    parser.add_argument(
        "--forcing",
        action="store_true",
        help="Replay the four A conditions and all 23 shorter prefixes from one fit. Requires a --save-to directory.",
    )
    args = parser.parse_args()
    if args.forcing and (args.node != "a" or args.save_to is None):
        parser.error("--forcing needs node a and --save-to")
    nodes = "abc" if args.node == "all" else args.node
    checked = {n: verify(HERE / "tasks" / ("node_" + n)) for n in nodes}
    if args.node == "all":
        verify_coverage(checked.values())
    if args.save_to is not None:
        if args.verify_only or args.save_to.resolve().is_relative_to(HERE / "tasks"):
            parser.error("Use --save-to for replay only and write outside tasks/")
        args.save_to.mkdir(mode=0o700)
    if not args.verify_only:
        image = subprocess.check_output(
            ["docker", "image", "inspect", args.image, "--format", "{{.Id}}"], text=True
        ).strip()
        expected = json.loads((HERE / "image/identity.json").read_text())["image_id"]
        print("Local Docker image", image)
        if image != expected:
            if args.require_recorded_image:
                raise ValueError("The requested recorded image is unavailable")
            print("Different image. This is a portability check only.")
    for n, public in checked.items():
        if args.verify_only:
            print(n, "verified")
        else:
            replay(n, public, image, args.save_to, args.forcing)


if __name__ == "__main__":
    main()
