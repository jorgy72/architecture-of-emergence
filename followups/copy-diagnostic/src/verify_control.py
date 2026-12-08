"""Independent construction check for post-result control labels and prompts."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parents[1]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preflight',action='store_true');args=ap.parse_args()
 worlds={w['id']:w for w in json.loads((BASE/'data/worlds.json').read_text())};probes={p['id']:p for p in json.loads((BASE/'data/probes.json').read_text())};expected=json.loads((ROOT/'data/expected.json').read_text());truth={}
 for e in expected:
  w=worlds[e['world']];a='AB'[(w['slot']//2)%2];assert a==e['target']
  assert any(d['input']==e['seen_input'] and d['answer']==a for d in w['examples'])
  assert probes[e['test_id']]['answer']==a and probes[e['test_id']]['world']==w['id'];truth[e['id']]=a
 for name in ['smol','qwen']:
  enc=json.loads((ROOT/f'data/{name}_encoded.json').read_text());assert len(enc)==192
  for r in enc:
   a=truth[r['id']];assert r['body'].endswith('Answer:')
   if r['condition']=='verbatim':assert r['body']==f'Answer: {a}\n'*3+'Answer:'
   elif r['condition']=='explicit_answer':assert r['body'].endswith(f'The required answer label is {a}.\nAnswer:')
   elif r['condition']=='seen_example':
    previous,query=r['body'].rsplit('Question:\n',1)
    assert query+' '+a+'\n' in previous
   assert not set(r)&{'target','answer','truth'}
  for c in ['seen_example','explicit_answer','verbatim']:
   rs=[r for r in enc if r['condition']==c];assert len(rs)==64 and sum(truth[r['id']]=='A' for r in rs)==32
 if not args.preflight:
  freeze=json.loads((ROOT/'FREEZE.json').read_text())
  for p,h in freeze['files'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
  summary=json.loads((ROOT/'results/summary.json').read_text())
  for name,out in summary.items():
   if out['status']!='completed':continue
   rows=[json.loads(l) for l in (ROOT/f'results/{name}_predictions.jsonl').read_text().splitlines()];assert len(rows)==192
   for c,z in out['conditions'].items():
    rr=[r for r in rows if r['condition']==c];assert sum(r['choice']==truth[r['id']] for r in rr)==z['correct']
    assert sum(r['top_token_id']==r['candidate_ids'][truth[r['id']]] for r in rr)==z['native_correct']
   for r in rows:assert r['choice']==('A' if r['logit_A']>=r['logit_B'] else 'B')
 result={'all_pass':True,'controls':3,'worlds':64,'prompts_per_model':192,'labels_and_prompt_construction':'separate algorithm checked','primary_results_changed':False,'independent_reviewer':False}
 path=ROOT/('data/separate_preflight.json' if args.preflight else 'results/separate_verification.json');path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
