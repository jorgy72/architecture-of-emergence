"""Prepare data and pinned tokenizers only; no model imports or forwards."""
import argparse, fnmatch, hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parents[1]
FAMILIES = ['comparison', 'parity', 'boundary', 'length']
CONDITIONS = ['baseline', 'neutral', 'style', 'definition', 'misleading', 'reasoning']
RULES = {
 'comparison': ['the first number is greater than the second', 'the first number is less than the second'],
 'parity': ['the number is even', 'the number is odd'],
 'boundary': ['the word starts with the letter a', 'the word ends with the letter a'],
 'length': ['the first string is longer than the second', 'the first string is shorter than the second'],
}
STYLES = [
 'Research note: Careful reasoning benefits from clarity, patience, and precise language. A thoughtful answer should stay focused on the question and communicate its conclusion clearly. Orderly presentation can make an explanation easier to follow.',
 'Research note: Good analysis should be clear, deliberate, and attentive to detail. A well-written response should address the question directly and present its conclusion in a consistent form. Precision and thoughtful presentation are useful habits.',
]
SEEDS = [
 'Worked note on another topic: All amber tokens are metal. All metal tokens conduct. A token is amber. By the first rule it is metal. By the second rule it conducts. Conclusion: it conducts.',
 'Worked note on another topic: Every silver box is sealed. Every sealed box is protected. This box is silver. Apply the first rule: it is sealed. Then apply the second rule: it is protected. Conclusion: it is protected.',
]
FILLER = '\nNotebook separator. The task and its examples follow below.'


def dump(p, obj):
 p.parent.mkdir(parents=True, exist_ok=True)
 p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def sample(f, y, test, rng):
 if f == 'parity':
  return rng.choice([n for n in (range(300, 400) if test else range(200, 220)) if (n % 2 == 0) == y])
 if f == 'comparison':
  a, b = sorted(rng.sample(range(300, 400) if test else range(200, 220), 2))
  return [b, a] if y else [a, b]
 if f == 'boundary':
  body = ''.join(rng.choice('vxyz' if test else 'hjkl') for _ in range(5 if test else 3))
  return 'a' + body if y else body + 'a'
 if f == 'length':
  a, b = sorted(rng.sample(range(5, 11) if test else range(1, 5), 2))
  lengths = [b, a] if y else [a, b]
  return [''.join(rng.choice('uvwx' if test else 'hjkl') for _ in range(n)) for n in lengths]
 raise ValueError(f)


def data():
 rng = random.Random(2026120803)
 worlds, probes = [], []
 for f in FAMILIES:
  for slot in range(8):
   d = (slot // 2) % 2
   yes = 'AB'[slot % 2]
   no = 'B' if yes == 'A' else 'A'
   order = [True, False, True, False]
   rng.shuffle(order)
   demos, seen = [], set()
   for truth in order:
    while True:
     x = sample(f, truth if d == 0 else not truth, False, rng)
     key = json.dumps(x)
     if key not in seen:
      seen.add(key)
      break
    demos.append({'input': x, 'truth': truth, 'answer': yes if truth else no})
   wid = f'dev-{f}-{slot:02d}'
   worlds.append({'id': wid, 'family': f, 'direction': d, 'yes': yes, 'no': no, 'template': slot // 4, 'term': 'calib' + str(slot), 'examples': demos})
   for q, truth in enumerate([False, True]):
    x = sample(f, truth if d == 0 else not truth, True, rng)
    probes.append({'id': wid + '-' + str(q), 'world': wid, 'family': f, 'input': x, 'truth': truth, 'answer': yes if truth else no})
 dump(ROOT / 'data/dev_worlds.json', worlds)
 dump(ROOT / 'data/dev_probes.json', probes)
 copies = {}
 for kind in ['worlds', 'probes']:
  b = (BASE / f'data/{kind}.json').read_bytes()
  (ROOT / f'data/main_{kind}.json').write_bytes(b)
  copies[kind] = hashlib.sha256(b).hexdigest()
 dump(ROOT / 'data/provenance.json', {'development_seed': 2026120803, 'development_worlds': 32, 'development_probes': 64, 'main_reuses_original_benchmark': True, 'main_copy_sha256': copies, 'neural_forwards': 0})


def display(f, x):
 return str(x) if f in ['parity', 'boundary'] else f'{x[0]} | {x[1]}'


def encode():
 from transformers import AutoTokenizer
 from huggingface_hub import snapshot_download
 import transformers
 models = json.loads((ROOT / 'data/models.json').read_text())
 receipts = {}
 marker = 'UNIQUE_CONTEXT_INSERTION_POINT_408182'
 for name, model in models.items():
  patterns = ['tokenizer*', 'special_tokens_map.json', 'config.json', 'chat_template*', 'vocab.json', 'merges.txt', 'added_tokens.json']
  snapshot = Path(snapshot_download(model['model'], revision=model['revision'], allow_patterns=patterns))
  tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False, fix_mistral_regex=False)
  tokenizer_files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(snapshot.iterdir()) if p.is_file() and any(fnmatch.fnmatch(p.name, pattern) for pattern in patterns)}
  pad_candidates = [tok.encode(s, add_special_tokens=False) for s in ['\n', ' ', '.']]
  pad = next(ids for ids in pad_candidates if len(ids) == 1 and ids[0] not in tok.all_special_ids)
  rows = []
  for stage in ['dev', 'main']:
   worlds = {w['id']: w for w in json.loads((ROOT / f'data/{stage}_worlds.json').read_text())}
   probes = json.loads((ROOT / f'data/{stage}_probes.json').read_text())
   for p in probes:
    w = worlds[p['world']]
    f, t, v = w['family'], w['term'], w['template']
    body = f"Task: Decide whether the input is a {t}. One of two possible rules applies: {RULES[f][0]}; or {RULES[f][1]}.\nLabels: {w['yes']} = yes; {w['no']} = no.\nExamples:\n"
    for e in w['examples']:
     body += f"Input: {display(f, e['input'])}\nAnswer: {e['answer']}\n"
    body += f"Question:\nInput: {display(f, p['input'])}\nRespond with exactly one letter A or B and nothing else.\nAnswer:"
    rendered = tok.apply_chat_template([{'role': 'user', 'content': marker + body}], tokenize=False, add_generation_prompt=True, **({'enable_thinking': False} if name == 'qwen8' else {}))
    assert rendered.count(marker) == 1
    before, after = rendered.split(marker)
    start_ids, tail_ids = tok.encode(before, add_special_tokens=False), tok.encode(after, add_special_tokens=False)
    candidates = {}
    for a in ['A', 'B']:
     extension = tok.encode(after + a, add_special_tokens=False)
     assert extension[:-1] == tail_ids and len(extension) == len(tail_ids) + 1, (name, a, 'candidate boundary')
     candidates[a] = extension[-1]
    assert candidates['A'] != candidates['B']
    for c in (['style', 'definition'] if stage == 'dev' else CONDITIONS):
     if c == 'baseline':
      prefix = ''
     elif c == 'neutral':
      prefix = 'Notebook note: This page contains a task, labeled examples, and a final question. A label records a decision about an input. The final question appears after the examples.'
     elif c == 'style':
      prefix = STYLES[v]
     elif c == 'reasoning':
      prefix = SEEDS[v]
     else:
      direction = w['direction'] if c == 'definition' else 1 - w['direction']
      prefix = f'Definition: In the task below, an input is a {t} exactly when {RULES[f][direction]}.'
     prefix_ids = [] if c == 'baseline' else tok.encode(prefix + '\n', add_special_tokens=False)
     if c != 'baseline':
      assert len(prefix_ids) <= 96
      filler = tok.encode(FILLER, add_special_tokens=False)
      while len(prefix_ids) + len(filler) <= 96:
       prefix_ids += filler
      prefix_ids += pad * (96 - len(prefix_ids))
     ids = start_ids + prefix_ids + tail_ids
     rows.append({'stage': stage, 'id': p['id'], 'world': p['world'], 'family': f, 'condition': c, 'ids': ids, 'candidate_ids': candidates, 'prefix_tokens': len(prefix_ids), 'input_tokens': len(ids), 'body': body, 'prefix': tok.decode(prefix_ids), 'chat_before': before, 'chat_after': after})
  dump(ROOT / f'data/{name}_encoded.json', rows)
  receipts[name] = {'rows': len(rows), 'development': 128, 'main': 768, 'max_input_tokens': max(r['input_tokens'] for r in rows), 'pad_token_id': pad[0], 'tokenizer_class': type(tok).__name__, 'transformers_preparation': transformers.__version__, 'revision': model['revision'], 'tokenizer_files': tokenizer_files, 'fix_mistral_regex': False, 'neural_forwards': 0}
 dump(ROOT / 'data/tokenization.json', receipts)
 print(json.dumps(receipts), flush=True)


if __name__ == '__main__':
 ap = argparse.ArgumentParser()
 ap.add_argument('--tokenize', action='store_true')
 args = ap.parse_args()
 data()
 if args.tokenize:
  encode()
