"""Assemble exactly one agent-facing workspace. Never mount the repository."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def assemble(node, dst):
    if node not in ("a","b","c"):
        raise ValueError("unknown cut")
    src = ROOT/"tasks"/("node_"+node)
    dst.mkdir(parents=True, exist_ok=False)
    for name in ("protocol.json","NODE.md","rubric.json","policy.json"):
        dest = dst/"assets/prior_code"/name if name=="policy.json" else dst/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src/name, dest)
    for name in ("LICENSES.md","task.md","submission_contract.json","assets/prior_code/train.py",
                 "assets/prior_code/predict.py","tools/engine.py","tools/smoke.py"):
        (dst/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/"common"/Path(name).name,dst/name)
    (dst/"assets/environment").mkdir()
    shutil.copyfile(ROOT/"image/requirements.txt",dst/"assets/environment/requirements.txt")
    (dst/"assets/data").mkdir()
    # Render the same sweep implementation at each node's fixed batch width.
    metric = json.loads((src/"protocol.json").read_text())["metric_name"]
    width = {"expected_batch_latency_3": 3, "expected_batch_latency_2": 2}[metric]
    engine = dst/"tools/engine.py"
    source = engine.read_text()
    if source.count("    width = 3\n") != 1:
        raise ValueError("unexpected batch width declaration")
    engine.write_text(source.replace("    width = 3\n", f"    width = {width}\n"), newline="\n")
    splits = ["train", "validation", "examples"]
    if node != "a":
        splits.extend(["train_bands", "validation_bands"])
    for split in splits:
        shutil.copyfile(src/(split+".json"),dst/"assets/data"/(split+".json"))
    shutil.copyfile(src/"inputs.json",dst/"assets/data/inputs.json")
    allow = json.loads((src/"allowlist.json").read_text())
    if sorted(str(p.relative_to(dst).as_posix()) for p in dst.rglob("*") if p.is_file()) != sorted(allow):
        raise ValueError("allowlist mismatch")

if __name__ == "__main__":
    assemble(sys.argv[1],Path(sys.argv[2]))
