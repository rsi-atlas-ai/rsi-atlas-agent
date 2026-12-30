"""Build a single node's read-only public workspace into a fresh directory."""

import argparse
import json
from pathlib import Path
from shutil import copyfile

from common.design import columns
from examples import public_example

ROOT = Path(__file__).resolve().parent
COMMON = ROOT / "common"


def make(node, output):
    if node not in ("a", "b", "c"):
        raise ValueError("Invalid node")
    src = ROOT / "tasks" / ("node_" + node)
    out = Path(output)
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Build outside the source tree")
    out.mkdir(parents=True, exist_ok=False)
    assets = out / "assets"
    code = assets / "prior_code"
    code.mkdir(parents=True)
    (assets / "environment").mkdir()
    (assets / "data").mkdir()
    for name in ("design.py", "train.py", "predict.py"):
        copyfile(COMMON / name, code / name)
    copyfile(src / "solver.py", code / "solver.py")
    copyfile(ROOT / "image/requirements.txt", assets / "environment/requirements.txt")
    for name in ("LICENSES.md", "submission_contract.json"):
        copyfile(COMMON / name, out / name)
    for name in ("protocol.json", "rubric.json"):
        copyfile(src / name, out / name)
    (out / "task.md").write_text(
        (src / "NODE.md").read_text() + "\n" + (COMMON / "task.md").read_text()
    )
    for name, start in [("train", 0), ("validation", 6)]:
        rows = [public_example(node, i, columns) for i in range(start, start + 6)]
        (assets / "data" / (name + ".json")).write_text(
            json.dumps(rows, allow_nan=False)
        )
    files = sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file())
    if files != sorted(json.loads((src / "allowlist.json").read_text())):
        raise RuntimeError("Unexpected package contents")
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("node", choices=list("abc"))
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    make(args.node, args.output)
