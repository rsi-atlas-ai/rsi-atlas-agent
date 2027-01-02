"""Create a source-only preregistration bundle before a research attempt."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--code',type=Path,required=True)
    ap.add_argument('--plan',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    code=args.code.resolve()
    out=args.out.resolve()
    if out.is_relative_to(code) or out.exists() or any(p.is_symlink() for p in code.rglob('*')):
        raise ValueError('Use regular files and a new output outside the source tree')
    plan=json.loads(args.plan.read_text())
    required=set(json.loads((Path(__file__).resolve().parents[1]/'round.json').read_text())['preregistration'])
    if set(plan)!=required:raise ValueError('Use the exact fields in round.json')
    if not all((code/f).is_file() for f in ('train.py','predict.py')):
        raise ValueError('Missing entry point')
    shutil.copytree(code,out/'source')
    rows={p.relative_to(out/'source').as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted((out/'source').rglob('*')) if p.is_file()}
    (out/'source-hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
    (out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    print('Source copied. The independent operator records the official trial time.')
