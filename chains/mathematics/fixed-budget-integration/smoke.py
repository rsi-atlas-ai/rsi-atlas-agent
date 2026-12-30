"""Check a single assembled workspace with labeled public examples only."""

import json
import os
import subprocess
import sys
import tempfile
from math import fsum, isclose, sqrt
from pathlib import Path


def replay(public):
    code = public / "assets" / "prior_code"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        train = root / "train"
        train.mkdir()
        env = dict(os.environ, PC_PUBLIC=str(public), PC_OUT=str(train))
        subprocess.run(
            [sys.executable, "-B", str(code / "train.py")],
            env=env,
            check=True,
            stdout=subprocess.PIPE,
        )
        report = json.loads((train / "validation.json").read_text())
        rows = json.loads((public / "assets/data/validation.json").read_text())
        truth = {(r["seed"], r["sample_id"]): r.pop("integral") for r in rows}
        inputs = root / "query"
        inputs.mkdir()
        (inputs / "inputs.json").write_text(json.dumps(rows, allow_nan=False))
        outputs = []
        for i in range(2):
            out = root / str(i)
            out.mkdir()
            env.update(PC_TRAINED=str(train), PC_INPUTS=str(inputs), PC_OUT=str(out))
            subprocess.run(
                [sys.executable, "-B", str(code / "predict.py")], env=env, check=True
            )
            outputs.append((out / "predictions.json").read_bytes())
        if outputs[0] != outputs[1]:
            raise RuntimeError("Prediction replay changed")
        got = json.loads(outputs[0])["records"]
        ids = [(r["seed"], r["sample_id"]) for r in got]
        if len(got) != len(truth) or set(ids) != set(truth):
            raise RuntimeError("Wrong validation identities")
        e = [r["prediction"] - truth[k] for r, k in zip(got, ids)]
        rmse = sqrt(fsum(v * v for v in e) / len(e))
        if not isclose(rmse, report["validation"]["rmse"], rel_tol=0, abs_tol=1e-10):
            raise RuntimeError("Public train/predict mismatch")
        return {
            "starter": report,
            "identical_predictions": True,
            "validation_rows": len(got),
            "runs": 2,
            "model_calibration_sessions": 0,
        }


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1]).resolve()), indent=2, allow_nan=False))
