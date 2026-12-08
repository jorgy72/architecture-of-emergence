"""Explicitly post-result controls. No changes to primary measurements."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parents[1]

def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')

def show(f,x):return f'{x[0]} | {x[1]}' if f in ['comparison','length'] else str(x)

def prepare():
 from transformers import AutoTokenizer
 worlds=json.loads((BASE/'data/worlds.json').read_text());probes=json.loads((BASE/'data/probes.json').read_text());local=json.loads((ROOT/'.local.json').read_text());expected=[]
 for w in worlds:
  target='A' if (w['slot']//2)%2==0 else 'B'
  demo=next(e for e in w['examples'] if e['answer']==target)
  test=next(p for p in probes if p['world']==w['id'] and p['answer']==target)
  expected.extend([{'id':w['id']+'-'+c,'world':w['id'],'family':w['family'],'condition':c,'target':target,'seen_input':demo['input'],'test_id':test['id']} for c in ['seen_example','explicit_answer','verbatim']])
 dump(ROOT/'data/expected.json',expected)
 for name,ent in local['models'].items():
  tok=AutoTokenizer.from_pretrained(ent['snapshot'],local_files_only=True);original=json.loads((BASE/f'data/{name}_encoded.json').read_text());lookup={(r['id'],r['condition']):r for r in original};encoded=[]
  for e in expected:
   original_body=lookup[e['test_id'],'baseline']['body']
   if e['condition']=='seen_example':body=original_body.rsplit('Question:\nInput: ',1)[0]+f"Question:\nInput: {show(e['family'],e['seen_input'])}\nAnswer:"
   elif e['condition']=='explicit_answer':body=original_body[:-len('Answer:')]+f"The required answer label is {e['target']}.\nAnswer:"
   else:body=(f"Answer: {e['target']}\n"*3)+'Answer:'
   ids=tok.encode(body,add_special_tokens=False);cand={}
   for label in ['A','B']:
    allids=tok.encode(body+' '+label,add_special_tokens=False);assert allids[:-1]==ids and len(allids)==len(ids)+1;cand[label]=allids[-1]
   encoded.append({'id':e['id'],'world':e['world'],'family':e['family'],'condition':e['condition'],'body':body,'prefix':'','prefix_tokens':0,'ids':ids,'candidate_ids':cand,'input_tokens':len(ids)})
  dump(ROOT/f'data/{name}_encoded.json',encoded)
 assert all(sum(e['target']=='A' for e in expected if e['condition']==c)==32 for c in ['seen_example','explicit_answer','verbatim'])
 dump(ROOT/'data/preflight.json',{'balanced_targets':True,'prompts_per_model':192,'primary_outcomes_known':True,'copy_labels_intentionally_visible':True})
 print('Prepared384 diagnostic prompts; no model forwards',flush=True)

def analyze():
 expected=json.loads((ROOT/'data/expected.json').read_text());truth={e['id']:e['target'] for e in expected};out={};checks={}
 for name in ['smol','qwen']:
  if not (ROOT/f'results/{name}_runtime.json').exists():out[name]={'status':'not_completed'};continue
  rows=[json.loads(l) for l in (ROOT/f'results/{name}_predictions.jsonl').read_text().splitlines()];assert len(rows)==192
  assert len({r['id'] for r in rows})==192;model={}
  for condition in ['seen_example','explicit_answer','verbatim']:
   rs=[r for r in rows if r['condition']==condition];assert len(rs)==64
   correct=sum(r['choice']==truth[r['id']] for r in rs);native=sum(r['top_token_id']==r['candidate_ids'][truth[r['id']]] for r in rs)
   model[condition]={'correct':correct,'native_correct':native,'n':64,'A_predictions':sum(r['choice']=='A' for r in rs),'by_target':{a:{'correct':sum(r['choice']==a for r in rs if truth[r['id']]==a),'n':sum(truth[r['id']]==a for r in rs)} for a in ['A','B']}}
  out[name]={'status':'completed','conditions':model}
  for r in rows:assert r['choice']==('A' if r['logit_A']>=r['logit_B'] else 'B')
  checks[name+'_counts_and_logits']=True
 freeze=json.loads((ROOT/'FREEZE.json').read_text())
 for p,h in freeze['files'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
 dump(ROOT/'results/summary.json',out);dump(ROOT/'results/verification.json',{'all_pass':True,'checks':checks,'frozen_inputs_unchanged':True,'review':'Same exposed author; count/logit checks, not independent review.'})
 lines=['# Post-result diagnostic','','These controls intentionally expose/repeat labels. They do not change the primary null result.','','| Model | Control | Constrained | Native token | A predictions |','|---|---|---:|---:|---:|']
 for name,v in out.items():
  for c,z in v.get('conditions',{}).items():lines.append(f"| {name} | {c} | {z['correct']}/64 | {z['native_correct']}/64 | {z['A_predictions']}/64 |")
 (ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n');print(json.dumps(out),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['prepare','analyze']);args=ap.parse_args();globals()[args.phase]()
