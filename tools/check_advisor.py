"""Recalculate X13's clipped centipawn comparisons from the archived rows."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]
directory = root / 'research' / 'advisor'
report = json.loads((directory / 'evaluation.json').read_text())
if hashlib.sha256((root / 'x13.json').read_bytes()).hexdigest() != report['net_sha256']:
    raise SystemExit('Advisor weights differ from the archived test')
gains = {'vs_cpu': [], 'vs_gpu': [], 'vs_cheap': []}
ids = set()
with (directory / 'heldout.csv').open(newline='') as f:
    for row in csv.DictReader(f):
        if row['board_id'] in ids:
            raise ValueError('Repeated board identifier')
        ids.add(row['board_id'])
        delta = max(-120, min(120, float(row['target_gpu_minus_cpu_cp'])))
        chosen = float(row['predicted_delta']) > report['margin']
        if str(chosen) != row['prefer_gpu']:
            raise ValueError('Policy mismatch')
        gains['vs_cpu'].append(delta * chosen)
        gains['vs_gpu'].append(delta * (chosen - 1))
        gains['vs_cheap'].append(delta * (chosen - (float(row['cheap_delta']) > 0)))
if len(ids) != report['all']['n']:
    raise ValueError('Incorrect row count')
for ref, values in gains.items():
    print(ref, round(mean(values), 4))
    if abs(mean(values) - report['all'][ref]['mean']) > 0.000051:
        raise ValueError(ref)
