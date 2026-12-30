"""Fixed control: rerun the supplied policy unchanged on both visible splits."""
import json
import os
import sys
from pathlib import Path

root = Path(os.environ["PC_PUBLIC"])
out = Path(os.environ["PC_OUT"])
sys.path.insert(0, str(root/"tools"))
from engine import measure

policy = json.loads((root/"assets/prior_code/policy.json").read_text())
for split in ("train", "validation"):
    groups = json.loads((root/f"assets/data/{split}.json").read_text())
    rows = {s: measure(batch, policy) for s, batch in groups.items()}
    (out/f"{split}.json").write_text(json.dumps(rows))
    print(split, {s: round(v["work"], 4) for s, v in rows.items()})
(out/"policy.json").write_text(json.dumps(policy))
