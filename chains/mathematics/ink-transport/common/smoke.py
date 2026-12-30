"""Run inside an isolated public directory: python tools/smoke.py."""
import json
from pathlib import Path
from engine import measure

root = Path(__file__).resolve().parents[1]
policy = json.loads((root/"assets/prior_code/policy.json").read_text())
for split in ("train","validation"):
    for seed,cases in json.loads((root/f"assets/data/{split}.json").read_text()).items():
        print(split,seed,measure(cases,policy))
