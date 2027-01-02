"""Generate per-episode precordial ECG predictions for every registered seed panel."""

import json
import os
from pathlib import Path

from method import predict_episode


def main():
    public = Path(os.environ["PC_PUBLIC"])
    trained = Path(os.environ["PC_TRAINED"])
    inputs = Path(os.environ["PC_INPUTS"])
    out = Path(os.environ["PC_OUT"])

    protocol = json.loads((public / "protocol.json").read_text(encoding="utf-8"))
    models = json.loads((trained / "model.json").read_text(encoding="utf-8"))["models"]
    samples = json.loads((inputs / "inputs.json").read_text(encoding="utf-8"))["samples"]

    records = []
    for seed in protocol["seeds"]:
        panel_model = models[str(seed)]
        for sample in samples:
            records.append({
                "seed": int(seed),
                "sample_id": sample["sample_id"],
                "prediction": predict_episode(panel_model, sample),
            })

    (out / "predictions.json").write_text(
        json.dumps({"records": records}, separators=(",", ":"), ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
