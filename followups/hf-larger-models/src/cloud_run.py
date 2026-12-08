"""Single approved CUDA job; emit hash-checked behavioral artifacts to logs."""
import base64, gc, hashlib, inspect, json, os, platform, shutil, sys, time, traceback, zlib
from importlib.metadata import version
from collections import Counter
from pathlib import Path

os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
ROOT = Path(__file__).resolve().parents[1]
START = time.monotonic()


def emit(path, data):
 raw = data if isinstance(data, bytes) else (json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n').encode()
 target = ROOT / path
 target.parent.mkdir(exist_ok=True, parents=True)
 target.write_bytes(raw)
 encoded = base64.b64encode(zlib.compress(raw, 9)).decode()
 parts = [encoded[i:i + 4096] for i in range(0, len(encoded), 4096)]
 print('AEO_FILE ' + json.dumps({'path': path, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'chunks': len(parts)}), flush=True)
 for i, part in enumerate(parts):
  print('AEO_CHUNK ' + json.dumps({'path': path, 'i': i, 'data': part}), flush=True)


def stop_check():
 if time.monotonic() - START > 25 * 60:
  raise RuntimeError('Registered 25-minute internal stop')
 if shutil.disk_usage(ROOT).free < 20 * 1024**3:
  raise RuntimeError('Registered 20-GiB disk reserve')


def main():
 import numpy as np
 import torch
 import transformers
 from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
 from huggingface_hub import snapshot_download
 torch.manual_seed(2026120803)
 torch.set_num_threads(4)
 torch.backends.cuda.matmul.allow_tf32 = False
 assert torch.cuda.is_available() and torch.cuda.is_bf16_supported(), 'CUDA/BF16 unavailable; no substitution'
 frozen = json.loads((ROOT / 'FREEZE.json').read_text())
 for path, digest in frozen['files'].items():
  assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
 models = json.loads((ROOT / 'data/models.json').read_text())
 probes = {stage: {p['id']: p for p in json.loads((ROOT / f'data/{stage}_probes.json').read_text())} for stage in ['dev', 'main']}
 lifecycle = []
 for name, ent in models.items():
  model, tokenizer, completed = None, None, []
  status = {'model': name, 'model_id': ent['model'], 'revision': ent['revision'], 'started_seconds': time.monotonic() - START, 'status': 'loading'}
  try:
   stop_check()
   print('AEO_PROGRESS loading ' + name, flush=True)
   snapshot = Path(snapshot_download(ent['model'], revision=ent['revision'], allow_patterns=['tokenizer*', 'special_tokens_map.json', 'config.json', 'chat_template*', 'vocab.json', 'merges.txt', 'added_tokens.json']))
   for filename, digest in json.loads((ROOT / 'data/tokenization.json').read_text())[name]['tokenizer_files'].items():
    assert hashlib.sha256((snapshot / filename).read_bytes()).hexdigest() == digest, filename
   tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False, fix_mistral_regex=False)
   model = AutoModelForCausalLM.from_pretrained(ent['model'], revision=ent['revision'], trust_remote_code=False, use_safetensors=True, torch_dtype=torch.bfloat16, device_map={'': 'cuda:0'}, low_cpu_mem_usage=True, attn_implementation='sdpa')
   model.eval()
   model.requires_grad_(False)
   assert model.config._commit_hash == ent['revision']
   torch.cuda.reset_peak_memory_stats()
   assert next(model.parameters()).dtype == torch.bfloat16
   assert sum(p.numel() for p in model.parameters()) > 7_000_000_000
   eos = model.generation_config.eos_token_id
   pad = tokenizer.pad_token_id
   if pad is None:
    pad = eos[0] if isinstance(eos, list) else eos
   config = GenerationConfig(do_sample=False, max_new_tokens=4, repetition_penalty=1.0, no_repeat_ngram_size=0, eos_token_id=eos, pad_token_id=pad, use_cache=True)
   extra = {'logits_to_keep': 1} if 'logits_to_keep' in inspect.signature(model.forward).parameters else {}
   rows = json.loads((ROOT / f'data/{name}_encoded.json').read_text())

   @torch.inference_mode()
   def forward(batch):
    width = max(len(r['ids']) for r in batch)
    ids = torch.full((len(batch), width), pad, dtype=torch.long, device='cuda')
    mask = torch.zeros_like(ids)
    for j, r in enumerate(batch):
     ids[j, -len(r['ids']):] = torch.tensor(r['ids'], device='cuda')
     mask[j, -len(r['ids']):] = 1
    out = model.generate(input_ids=ids, attention_mask=mask, generation_config=config, return_dict_in_generate=True, output_scores=True, **extra)
    logits = out.scores[0].float()
    logz = torch.logsumexp(logits, dim=-1)
    cand = torch.tensor([[r['candidate_ids']['A'], r['candidate_ids']['B']] for r in batch], device='cuda')
    two = logits.gather(1, cand).cpu().numpy().astype(float)
    mass = torch.exp(logits.gather(1, cand) - logz[:, None]).sum(1).cpu().tolist()
    top = logits.argmax(-1).cpu().tolist()
    generated = out.sequences[:, width:].cpu().tolist()
    records = []
    for j, r in enumerate(batch):
     text = tokenizer.decode(generated[j], skip_special_tokens=True)
     choice = text.strip() if text.strip() in ['A', 'B'] else None
     z = two[j]
     probs = np.exp(z - z.max())
     probs /= probs.sum()
     records.append({'model': name, 'stage': r['stage'], 'id': r['id'], 'world': r['world'], 'family': r['family'], 'condition': r['condition'], 'generated_ids': generated[j], 'generated_text': text, 'native_choice': choice, 'logit_A': float(z[0]), 'logit_B': float(z[1]), 'constrained_choice': 'AB'[int(z.argmax())], 'p_A_given_AB': float(probs[0]), 'candidate_mass': float(mass[j]), 'top_token_id': top[j], 'candidate_ids': r['candidate_ids'], 'input_tokens': r['input_tokens']})
    return records

   dev_rows = [r for r in rows if r['stage'] == 'dev']
   controls = dev_rows[:4]
   one, repeat = forward(controls), forward(controls)
   single = [forward([r])[0] for r in controls]
   def maxerr(other):
    return max(abs(a[k] - b[k]) for a, b in zip(one, other) for k in ['logit_A', 'logit_B'])
   equivalent = all(a['generated_text'] == b['generated_text'] and a['constrained_choice'] == b['constrained_choice'] for other in [repeat, single] for a, b in zip(one, other))
   instrument = {'repeat_error': maxerr(repeat), 'batch1_error': maxerr(single), 'same_outputs': equivalent, 'passed': maxerr(repeat) <= .25 and maxerr(single) <= .25 and equivalent}
   emit(f'results/{name}_instrument.json', instrument)
   assert instrument['passed'], 'Registered instrument gate failed'
   for stage in ['dev', 'main']:
    selected = [r for r in rows if r['stage'] == stage]
    completed = []
    try:
     for offset in range(0, len(selected), 4):
      stop_check()
      completed.extend(forward(selected[offset:offset + 4]))
      if offset % 128 == 0:
       print(f'AEO_PROGRESS {name} {stage} {offset + 4}/{len(selected)}', flush=True)
    finally:
     if completed:
      raw = ''.join(json.dumps(r, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n' for r in completed).encode()
      emit(f'results/{name}_{stage}_predictions.jsonl', raw)
    assert len(completed) == len(selected)
    if stage == 'dev':
     scores = {}
     for c in ['style', 'definition']:
      rr = [r for r in completed if r['condition'] == c]
      hits = [r['native_choice'] == probes['dev'][r['id']]['answer'] for r in rr]
      scores[c] = {'correct': sum(hits), 'n': 64, 'by_family': {f: sum(r['native_choice'] == probes['dev'][r['id']]['answer'] for r in rr if r['family'] == f) for f in ['comparison', 'parity', 'boundary', 'length']}, 'invalid': sum(r['native_choice'] is None for r in rr)}
     competent = scores['style']['correct'] / 64 >= .85 and min(scores['style']['by_family'].values()) / 16 >= .75 and scores['definition']['correct'] / 64 >= .90
     headroom = scores['style']['correct'] / 64 <= .95
     gate = {'scores': scores, 'competence_pass': competent, 'headroom_pass': headroom, 'main_authorized_by_protocol': competent and headroom}
     emit(f'results/{name}_gate.json', gate)
     if not competent or not headroom:
      status['status'] = 'insufficient_task_competence' if not competent else 'ceiling_limited'
      break
    else:
     status['status'] = 'main_completed'
   status.update(torch=torch.__version__, transformers=transformers.__version__, numpy=np.__version__, python=platform.python_version(), packages={p: version(p) for p in ['accelerate', 'safetensors', 'tokenizers', 'sentencepiece', 'protobuf', 'huggingface-hub', 'jinja2']}, device=torch.cuda.get_device_name(), dtype='bfloat16', batch=4, peak_cuda_allocated_bytes=torch.cuda.max_memory_allocated(), peak_cuda_reserved_bytes=torch.cuda.max_memory_reserved(), input_model_parameters=sum(p.numel() for p in model.parameters()))
  except Exception as exc:
   status.update(status='failed_or_stopped', error_type=type(exc).__name__, error=str(exc))
   traceback.print_exc()
  finally:
   status['ended_seconds'] = time.monotonic() - START
   # The forward closure captures the model by reference; clear it before the next load.
   model, tokenizer = None, None
   gc.collect()
   torch.cuda.empty_cache()
   lifecycle.append(status)
   emit('results/lifecycle.json', lifecycle)
  if time.monotonic() - START > 25 * 60:
   break
 emit('results/complete.json', {'lifecycle_count': len(lifecycle), 'planned_models': 2, 'elapsed_seconds': time.monotonic() - START, 'retries': 0})
 print('AEO_DONE', flush=True)


if __name__ == '__main__':
 main()
