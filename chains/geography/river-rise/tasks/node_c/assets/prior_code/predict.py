"""Produce an ordered response for each query and registered fit."""
from pathlib import Path
import csv
import json
import os
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / 'code'))
from model import predict

public = Path(os.environ['PC_PUBLIC'])
trained = Path(os.environ['PC_TRAINED'])
seeds = json.loads((public / 'protocol.json').read_text())['seeds']
with (Path(os.environ['PC_INPUTS']) / 'test.csv').open(newline='') as f:
    reader = csv.reader(f)
    header = next(reader)
    if header[:2] != ['id', 'site'] or 'y' in header:
        raise ValueError('Query schema')
    records = list(reader)
inputs = np.array([row[1:] for row in records], dtype=float)
output = []
for seed in seeds:
    with np.load(trained / f'fit-{seed}.npz', allow_pickle=False) as archive:
        model = {k: archive[k] for k in archive.files}
    values = predict(inputs, model)
    for row, value in zip(records, values, strict=True):
        output.append(dict(seed=seed, sample_id=row[0], prediction=round(float(value), 10)))
path = Path(os.environ['PC_OUT']) / 'predictions.json'
path.write_text(json.dumps({'records': output}, allow_nan=False, separators=(',', ':')) + '\n')
