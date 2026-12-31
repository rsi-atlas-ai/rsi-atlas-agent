"""Run one trusted starter in fresh isolated jobs and compare visible development scores."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import uuid

NODE=Path(__file__).resolve().parents[1]
BOOT="""import os,resource,sys
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
os.execv(sys.executable,[sys.executable,'-I','-B',sys.argv[1]])
"""


def check(ok,reason):
    if not ok:raise ValueError(reason)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def smoke(engine,out):
    check(not out.exists() and not out.is_relative_to(NODE),'Use a new external output directory')
    files=read(NODE/'allowlist.json')['files']
    actual={x.relative_to(NODE).as_posix():digest(x) for x in NODE.rglob('*') if x.is_file() and x!=NODE/'allowlist.json'}
    check(files==actual and not any(p.is_symlink() for p in NODE.rglob('*')),'Node content changed')
    identity=read(NODE/'assets/environment/runtime.json')
    image=identity['image_id']
    actual=json.loads(subprocess.check_output([engine,'image','inspect',image],text=True,timeout=15))[0]
    check(actual['Id'].removeprefix('sha256:')==image[7:],'Wrong runtime')
    out.mkdir(parents=True)
    receipts={}
    with tempfile.TemporaryDirectory(dir='/tmp') as t:
        scratch=Path(t)
        public=scratch/'public'
        (public/'assets/data').mkdir(parents=True)
        for file in ['protocol.json','assets/data/train.csv']:
            shutil.copyfile(NODE/file,public/file)
        query=scratch/'queries'
        query.mkdir()
        labels={}
        with (NODE/'assets/data/validation.csv').open(newline='') as src,(query/'test.csv').open('w',newline='') as dst:
            data=csv.reader(src)
            header=next(data)
            check(header[-1]=='y','Invalid development data')
            writer=csv.writer(dst,lineterminator='\n')
            writer.writerow(header[:-1])
            for row in data:
                check(row[0] not in labels,'Duplicate ID')
                labels[row[0]]=float(row[-1])
                writer.writerow(row[:-1])
        code=NODE/'assets/prior_code'
        for step in ['train','predict']:
            target=scratch/step
            target.mkdir()
            name='river-smoke-'+uuid.uuid4().hex[:14]
            cmd=[engine,'run','--rm','--name',name,'--pull=never','--network=none','--read-only','--cap-drop=all',
                 '--security-opt=no-new-privileges','--ulimit','fsize=67108864:67108864',
                 '-v',str(target)+':/output:rw','-e','PC_OUT=/output']
            inputs={'PC_PROGRAM':code,'PC_PUBLIC':public}
            if step=='predict':inputs.update(PC_TRAINED=scratch/'train',PC_INPUTS=query)
            for key,path in inputs.items():
                dest='/river/'+key[3:].lower()
                cmd+=['-v',str(path)+':'+dest+':ro','-e',key+'='+dest]
            cmd+=[image,'python','-I','-c',BOOT,'/river/program/'+step+'.py']
            start=time.monotonic()
            try:
                result=subprocess.run(cmd,timeout=60,check=True,capture_output=True,text=True)
            except subprocess.TimeoutExpired:
                subprocess.run([engine,'rm','-f',name],capture_output=True,timeout=15)
                raise
            receipts[step]=dict(elapsed_s=round(time.monotonic()-start,6),stdout=result.stdout,
                                 output_sha256={p.name:digest(p) for p in target.iterdir()})
        path=scratch/'predict/predictions.json'
        check(list(path.parent.iterdir())==[path] and not path.is_symlink(),'Invalid prediction files')
        obj=read(path)
        seeds=read(public/'protocol.json')['seeds']
        expected=[(seed,sid) for seed in seeds for sid in labels]
        loss={str(seed):[] for seed in seeds}
        check(set(obj)=={'records'},'Unexpected fields')
        for row,(seed,sid) in zip(obj['records'],expected,strict=True):
            check(set(row)=={'seed','sample_id','prediction'} and type(row['seed']) is int and
                  row['seed']==seed and row['sample_id']==sid,'Misordered records')
            y=row['prediction']
            check(type(y) in (int,float) and math.isfinite(y) and abs(y)<=100,'Invalid prediction')
            loss[str(seed)].append(abs(y-labels[sid]))
        mae={key:math.fsum(values)/len(values) for key,values in loss.items()}
        target=read(NODE/'assets/prior_history/development.json')['mae_m']
        check(all(abs(mae[k]-target[k])<=1e-9 for k in mae),'Starter drift')
        record=dict(status='passed',development_rows=len(labels),mae_m=mae,image_id=image,receipts=receipts)
        (out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps(record,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--engine',choices=['podman','docker'],default='podman')
    args=parser.parse_args()
    smoke(args.engine,args.out.resolve())
