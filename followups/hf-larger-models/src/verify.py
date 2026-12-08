"""Separate label/split/record verifier; does not import preparation or analysis."""
import argparse, copy, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ['comparison', 'parity', 'boundary', 'length']


def read(p):
 return json.loads((ROOT / p).read_text())


def decide(f, d, x):
 if f == 'comparison':
  return x[0] > x[1] if d == 0 else x[0] < x[1]
 if f == 'parity':
  return x % 2 == d
 if f == 'boundary':
  return x[0] == 'a' if d == 0 else x[-1] == 'a'
 if f == 'length':
  return len(x[0]) > len(x[1]) if d == 0 else len(x[0]) < len(x[1])
 raise ValueError(f)


def validate(worlds, probes, nworlds):
 assert len(worlds) == nworlds and len(probes) == 2 * nworlds
 wm = {w['id']: w for w in worlds}
 assert len(wm) == nworlds
 for w in worlds:
  fits = [d for d in [0, 1] if all(decide(w['family'], d, e['input']) == e['truth'] for e in w['examples'])]
  assert fits == [w['direction']]
  assert sum(e['truth'] for e in w['examples']) == 2
  assert len({json.dumps(e['input']) for e in w['examples']}) == 4
  for e in w['examples']:
   assert e['answer'] == (w['yes'] if e['truth'] else w['no'])
 for p in probes:
  w = wm[p['world']]
  truth = decide(p['family'], w['direction'], p['input'])
  assert truth == p['truth'] and p['answer'] == (w['yes'] if truth else w['no'])
  assert p['family'] == w['family']
  assert all(p['input'] != e['input'] for e in w['examples'])
 for f in FAMILIES:
  ws = [w for w in worlds if w['family'] == f]
  assert len(ws) == nworlds // 4
  for d in [0, 1]:
   for yes in ['A', 'B']:
    for template in [0, 1]:
     assert sum(w['direction'] == d and w['yes'] == yes and w['template'] == template for w in ws) == nworlds // 32
  ps = [p for p in probes if p['family'] == f]
  assert sum(p['answer'] == 'A' for p in ps) == len(ps) // 2
 return True


def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--decode', action='store_true', help='Recheck generated IDs with pinned tokenizer; no weights or forwards')
 args = ap.parse_args()
 devw, devp, mainw, mainp = [read('data/' + s + '.json') for s in ['dev_worlds', 'dev_probes', 'main_worlds', 'main_probes']]
 validate(devw, devp, 32)
 validate(mainw, mainp, 64)
 bad = copy.deepcopy(devp)
 bad[0]['answer'] = 'B' if bad[0]['answer'] == 'A' else 'A'
 try:
  validate(devw, bad, 32)
 except AssertionError:
  pass
 else:
  raise AssertionError('Corrupted answer escaped separate verifier')
 devkeys = {(p['family'], json.dumps(p['input'])) for p in devp}
 mainkeys = {(p['family'], json.dumps(p['input'])) for p in mainp}
 assert not devkeys & mainkeys
 provenance = read('data/provenance.json')
 for kind, h in provenance['main_copy_sha256'].items():
  assert hashlib.sha256((ROOT / f'data/main_{kind}.json').read_bytes()).hexdigest() == h
 checks = {'labels_splits_counterbalances': True, 'altered_label_rejected': True, 'dev_main_query_disjoint': True, 'original_benchmark_copies': True}
 for name in read('data/models.json'):
  path = ROOT / f'data/{name}_encoded.json'
  if not path.exists():
   checks[name + '_encoded'] = 'not_prepared'
   continue
  rows = json.loads(path.read_text())
  tokenizer = None
  if args.decode:
   from transformers import AutoTokenizer
   from huggingface_hub import snapshot_download
   ent = read('data/models.json')[name]
   snapshot = Path(snapshot_download(ent['model'], revision=ent['revision'], allow_patterns=['tokenizer*', 'special_tokens_map.json', 'config.json', 'chat_template*', 'vocab.json', 'merges.txt', 'added_tokens.json']))
   tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False, fix_mistral_regex=False)
   for filename, digest in read('data/tokenization.json')[name]['tokenizer_files'].items():
    assert hashlib.sha256((snapshot / filename).read_bytes()).hexdigest() == digest
  assert len(rows) == 896
  assert len({(r['stage'], r['id'], r['condition']) for r in rows}) == 896
  lookup = {(r['stage'], r['id'], r['condition']): r for r in rows}
  for stage, probes, conditions in [('dev', devp, ['style', 'definition']), ('main', mainp, ['baseline', 'neutral', 'style', 'definition', 'misleading', 'reasoning'])]:
   for p in probes:
    grouped = [lookup[stage, p['id'], c] for c in conditions]
    assert len({r['body'] for r in grouped}) == len({r['chat_before'] for r in grouped}) == len({r['chat_after'] for r in grouped}) == 1
    assert len({r['input_tokens'] for r in grouped if r['condition'] != 'baseline'}) == 1
    for r in grouped:
     assert not set(r) & {'answer', 'truth', 'target', 'expected'}
     assert r['prefix_tokens'] == (0 if r['condition'] == 'baseline' else 96)
     assert len(r['ids']) == r['input_tokens']
     assert r['candidate_ids']['A'] != r['candidate_ids']['B']
     assert r['family'] == p['family'] and r['world'] == p['world']
     if tokenizer is not None:
      start = tokenizer.encode(r['chat_before'], add_special_tokens=False)
      tail = tokenizer.encode(r['chat_after'], add_special_tokens=False)
      assert r['ids'][:len(start)] == start and r['ids'][-len(tail):] == tail
      middle = r['ids'][len(start):len(r['ids']) - len(tail)]
      assert len(middle) == r['prefix_tokens'] and tokenizer.decode(middle) == r['prefix']
      assert not set(middle) & set(tokenizer.all_special_ids)
      for a in ['A', 'B']:
       extended = tokenizer.encode(r['chat_after'] + a, add_special_tokens=False)
       assert extended[:-1] == tail and extended[-1] == r['candidate_ids'][a]
  checks[name + '_encoded'] = True
  for stage, probes in [('dev', devp), ('main', mainp)]:
   saved = ROOT / f'results/{name}_{stage}_predictions.jsonl'
   if not saved.exists():
    continue
   results = [json.loads(l) for l in saved.read_text().splitlines()]
   expected = {p['id']: p for p in probes}
   assert len(results) == (128 if stage == 'dev' else 768), 'Partial output; no completed score'
   assert len({(r['id'], r['condition']) for r in results}) == len(results)
   for r in results:
    row = lookup[stage, r['id'], r['condition']]
    assert r['model'] == name and r['stage'] == stage and r['family'] == expected[r['id']]['family']
    assert r['candidate_ids'] == row['candidate_ids'] and r['input_tokens'] == row['input_tokens']
    stripped = r['generated_text'].strip()
    assert r['native_choice'] == (stripped if stripped in ['A', 'B'] else None)
    assert r['constrained_choice'] == ('A' if r['logit_A'] >= r['logit_B'] else 'B')
    assert 0 <= r['candidate_mass'] <= 1.00001 and len(r['generated_ids']) <= 4
    assert r['generated_ids'][0] == r['top_token_id']
    if tokenizer is not None:
     assert tokenizer.decode(r['generated_ids'], skip_special_tokens=True) == r['generated_text']
   checks[name + '_' + stage + '_records'] = True
  gatefile = ROOT / f'results/{name}_gate.json'
  if gatefile.exists():
   rr = [json.loads(l) for l in (ROOT / f'results/{name}_dev_predictions.jsonl').read_text().splitlines()]
   truth = {p['id']: p['answer'] for p in devp}
   counts = {c: sum(r['native_choice'] == truth[r['id']] for r in rr if r['condition'] == c) for c in ['style', 'definition']}
   per = {f: sum(r['native_choice'] == truth[r['id']] for r in rr if r['condition'] == 'style' and r['family'] == f) for f in FAMILIES}
   g = json.loads(gatefile.read_text())
   competent = counts['style'] >= 55 and counts['definition'] >= 58 and min(per.values()) >= 12
   headroom = counts['style'] <= 60
   assert g['competence_pass'] == competent and g['headroom_pass'] == headroom
   assert g['main_authorized_by_protocol'] == (competent and headroom)
   assert not (ROOT / f'results/{name}_main_predictions.jsonl').exists() or (competent and headroom)
   checks[name + '_gate'] = True
 freeze = ROOT / 'FREEZE.json'
 if freeze.exists():
  for path, h in json.loads(freeze.read_text())['files'].items():
   assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == h, path
  checks['freeze_unchanged'] = True
 out = {'all_pass': all(v is True for v in checks.values()), 'checks': checks, 'review': 'Separate algorithm by same exposed assistant; not independent review.'}
 destination = ROOT / ('results/verification.json' if any(k.endswith('_records') for k in checks) else ('results/frozen_preflight.json' if freeze.exists() else 'data/preflight.json'))
 destination.write_text(json.dumps(out, indent=2) + '\n')
 print(json.dumps(out))


if __name__ == '__main__':
 main()
