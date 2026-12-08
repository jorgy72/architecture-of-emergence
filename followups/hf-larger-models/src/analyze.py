"""Frozen behavioral analysis; no model loading and no changes to primary pilot."""
import json
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ['comparison', 'parity', 'boundary', 'length']
CONDITIONS = ['baseline', 'neutral', 'style', 'definition', 'misleading', 'reasoning']


def exact_sign_flip(deltas):
 weights = [int(round(2 * x)) for x in deltas]
 counts = Counter({0: 1})
 for magnitude in [abs(w) for w in weights if w]:
  new = Counter()
  for subtotal, n in counts.items():
   new[subtotal + magnitude] += n
   new[subtotal - magnitude] += n
  counts = new
 observed = abs(sum(weights))
 return sum(n for total, n in counts.items() if abs(total) >= observed) / sum(counts.values())


def holm(ps):
 result, previous = [1.] * len(ps), 0.
 for rank, i in enumerate(sorted(range(len(ps)), key=lambda j: ps[j])):
  previous = max(previous, min(1., (len(ps) - rank) * ps[i]))
  result[i] = previous
 return result


def paired(deltas, worlds):
 rng = np.random.default_rng(2026120804)
 boot = np.zeros(10000)
 deltas = np.array(deltas, dtype=float)
 for f in FAMILIES:
  group = np.array([i for i, w in enumerate(worlds) if w['family'] == f])
  boot += deltas[rng.choice(group, (10000, len(group)), replace=True)].sum(1) / len(worlds)
 return {'gain': float(deltas.mean()), 'ci95': np.quantile(boot, [.025, .975]).tolist(), 'p_exact_sign_flip': exact_sign_flip(deltas), 'world_effects': deltas.tolist()}


def main():
 models = json.loads((ROOT / 'data/models.json').read_text())
 probes = {stage: json.loads((ROOT / f'data/{stage}_probes.json').read_text()) for stage in ['dev', 'main']}
 worlds = json.loads((ROOT / 'data/main_worlds.json').read_text())
 out, plans = {'models': {}, 'status': 'behavioral follow-up; not a causal test of size or fresh task-family generalization'}, []
 for name in models:
  gate = ROOT / f'results/{name}_gate.json'
  result = {'gate': json.loads(gate.read_text()) if gate.exists() else None, 'main': None}
  path = ROOT / f'results/{name}_main_predictions.jsonl'
  if path.exists():
   rows = [json.loads(l) for l in path.read_text().splitlines()]
   assert len(rows) == 768
   by = {(r['id'], r['condition']): r for r in rows}
   assert len(by) == 768 and result['gate']['main_authorized_by_protocol']
   conditions = {}
   for c in CONDITIONS:
    rr = [by[p['id'], c] for p in probes['main']]
    conditions[c] = {'n': 128, 'native_correct': sum(r['native_choice'] == p['answer'] for r, p in zip(rr, probes['main'])), 'constrained_correct': sum(r['constrained_choice'] == p['answer'] for r, p in zip(rr, probes['main'])), 'invalid_outputs': sum(r['native_choice'] is None for r in rr), 'by_family_native_correct': {f: sum(by[p['id'], c]['native_choice'] == p['answer'] for p in probes['main'] if p['family'] == f) for f in FAMILIES}, 'by_label_native_correct': {a: sum(by[p['id'], c]['native_choice'] == a for p in probes['main'] if p['answer'] == a) for a in ['A', 'B']}, 'margins_below_instrument_tolerance': sum(abs(r['logit_A'] - r['logit_B']) < .25 for r in rr)}
   result['main'] = {'conditions': conditions, 'primary': {}}
   for treatment in ['definition', 'reasoning']:
    ds = []
    for w in worlds:
     pp = [p for p in probes['main'] if p['world'] == w['id']]
     ds.append(sum(int(by[p['id'], treatment]['native_choice'] == p['answer']) - int(by[p['id'], 'style']['native_choice'] == p['answer']) for p in pp) / 2)
    s = paired(ds, worlds)
    result['main']['primary'][treatment + '-style'] = s
    plans.append((name, treatment + '-style', s))
  else:
   plans += [(name, t + '-style', None) for t in ['definition', 'reasoning']]
  out['models'][name] = result
 for (_, _, stat), p in zip(plans, holm([s['p_exact_sign_flip'] if s else 1. for _, _, s in plans])):
  if stat is not None:
   stat['p_holm'] = p
   stat['registered_benefit'] = stat['gain'] >= .05 and p < .05
 out['replicated_benefit'] = {c: all(out['models'][n]['main'] is not None and out['models'][n]['main']['primary'][c]['registered_benefit'] for n in models) for c in ['definition-style', 'reasoning-style']}
 (ROOT / 'results/summary.json').write_text(json.dumps(out, indent=2, allow_nan=False) + '\n')
 print(json.dumps(out, indent=2))


if __name__ == '__main__':
 main()
