"""Export just one node into a fresh directory, never the entire repository."""

import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def export(node, out):
    if node not in ("a", "b", "c"):
        raise ValueError("use a, b or c")
    out = Path(out)
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("export outside the chain")
    scope = ROOT / "tasks" / ("node_" + node)
    entries = json.loads((scope / "allowlist.json").read_text())
    out.mkdir(parents=True, exist_ok=False)
    for path, spec in entries.items():
        dest = out / path
        src = ROOT / spec["source"]
        if not dest.resolve().is_relative_to(out.resolve()) or any(
            x.is_symlink() for x in (dest, src)
        ):
            raise ValueError("unsafe path")
        if src.resolve() != ROOT / "image" / "requirements.lock" and not any(
            src.resolve().is_relative_to(base)
            for base in (scope, ROOT / "common")
        ):
            raise ValueError("out of scope")
        if hashlib.sha256(src.read_bytes()).hexdigest() != spec["sha256"]:
            raise ValueError(f"source mismatch: {path}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    return out


if __name__ == "__main__":
    export(sys.argv[1], sys.argv[2])
