"""Train both registered fits. Only the training table and protocol are read."""
from pathlib import Path
import json
import os
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / 'code'))
from model import fit

public = Path(os.environ['PC_PUBLIC'])
out = Path(os.environ['PC_OUT'])
seeds = json.loads((public / 'protocol.json').read_text())['seeds']
data = np.loadtxt(public / 'assets/data/train.csv', delimiter=',', skiprows=1, ndmin=2)
for seed in seeds:
    fitted = fit(data[:, 1:-1], data[:, -1], seed)
    np.savez(out / f'fit-{seed}.npz', **fitted)
print(json.dumps({'training_rows': len(data), 'seeds': seeds}))
