"""Public sample replay only. Never point this program at an evaluation directory."""

import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def check(public):
    code = public / "assets/prior_code"
    sys.path.insert(0, str(code))
    from measure import loss
    from records import load

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        train = tmp / "train"
        train.mkdir()
        env = dict(os.environ, PC_PUBLIC=str(public), PC_OUT=str(train))
        subprocess.run(
            [sys.executable, "-B", str(code / "train.py")], env=env, check=True
        )
        raw = json.loads((public / "assets/data/validation.json").read_text())
        rows = load(public / "assets/data", "validation")
        targets = {(r["seed"], r["sample_id"]): r["y"] for r in rows}
        if len(targets) != len(rows):
            raise ValueError("duplicate public ID")
        inputs = tmp / "inputs"
        inputs.mkdir()
        for row in raw:
            row.pop("y")
        (inputs / "inputs.json").write_text(json.dumps(raw))
        blobs = public / "assets/data/validation.npz"
        if blobs.exists():
            import numpy as np

            with np.load(blobs, allow_pickle=False) as src:
                np.savez_compressed(
                    inputs / "inputs.npz",
                    **{k: src[k] for k in src.files if k.startswith("x_")},
                )
        outputs = []
        for i in ("first", "second"):
            out = tmp / i
            out.mkdir()
            env.update(PC_INPUTS=str(inputs), PC_TRAINED=str(train), PC_OUT=str(out))
            subprocess.run(
                [sys.executable, "-B", str(code / "predict.py")], env=env, check=True
            )
            outputs.append((out / "predictions.json").read_bytes())
        if outputs[0] != outputs[1]:
            raise RuntimeError("replay changed")
        got = json.loads(outputs[0])["records"]
        ids = [(r["seed"], r["sample_id"]) for r in got]
        if len(got) != len(targets) or set(ids) != set(targets):
            raise RuntimeError("coverage failure")
        recorded = {
            (r["seed"], r["sample_id"]): r["loss"]
            for r in json.loads((train / "validation.json").read_text())
        }
        result = {}
        for key, row in zip(ids, got):
            score = loss(row["prediction"], targets[key])
            if not math.isclose(score, recorded[key], abs_tol=1e-8, rel_tol=1e-8):
                raise ValueError("validation mismatch")
            result.setdefault(key[0], []).append(score)
        return {
            "rows": len(got),
            "identical_replay": True,
            "mean_loss": {
                str(k): round(math.fsum(v) / len(v), 9) for k, v in result.items()
            },
        }


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]).resolve()), indent=2, allow_nan=False))
