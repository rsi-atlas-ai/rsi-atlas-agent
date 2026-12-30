"""One transferable controller, frozen before deployment."""
import json
import os
from pathlib import Path

policy = json.loads((Path(os.environ["PC_TRAINED"])/"policy.json").read_text())
manifest = json.loads((Path(os.environ["PC_INPUTS"])/"inputs.json").read_text())
(Path(os.environ["PC_OUT"])/"predictions.json").write_text(json.dumps(
    {"node": manifest["node"], "policy": policy}, allow_nan=False))
