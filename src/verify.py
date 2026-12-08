"""Separate label/geometry verifier. Does not import generator or analyzer."""
import argparse,copy,hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def read(p):return json.loads((ROOT/p).read_text())

def evaluate(f,d,x):
 if f=='comparison':return (x[0]-x[1]>0) if d==0 else (x[0]-x[1]<0)
 if f=='parity':return (x&1)==d
 if f=='boundary':return x[0]=='a' if d==0 else x[-1]=='a'
 if f=='length':return (len(x[0])-len(x[1])>0) if d==0 else (len(x[0])-len(x[1])<0)
 raise ValueError(f)

def validate(worlds,probes):
 wm={w['id']:w for w in worlds}
 assert len(worlds)==64 and len(probes)==128 and len(wm)==64
 for w in worlds:
  fits=[]
  for d in [0,1]:
   if all(evaluate(w['family'],d,e['input'])==e['truth'] for e in w['examples']):fits.append(d)
  assert fits==[w['direction']]
  assert sum(e['truth'] for e in w['examples'])==2
  for e in w['examples']:assert e['answer']==(w['yes'] if e['truth'] else w['no'])
 for p in probes:
  w=wm[p['world']];actual=evaluate(w['family'],w['direction'],p['input'])
  assert actual==p['truth'] and p['answer']==(w['yes'] if actual else w['no'])
  assert all(p['input']!=e['input'] for e in w['examples'])
  if w['family']=='comparison':assert min(p['input'])>=20 and all(max(e['input'])<10 for e in w['examples'])
  if w['family']=='parity':assert p['input']>=20 and all(e['input']<10 for e in w['examples'])
  if w['family']=='length':assert min(map(len,p['input']))>=5 and all(max(map(len,e['input']))<=4 for e in w['examples'])
  if w['family']=='boundary':assert len(p['input'])>=5 and all(len(e['input'])<=4 for e in w['examples'])
 for f in ['comparison','parity','boundary','length']:
  ws=[w for w in worlds if w['family']==f];assert len(ws)==16
  for key in ['direction','template']:assert sum(w[key] for w in ws)==8
  assert sum(w['yes']=='A' for w in ws)==8
  for d in [0,1]:
   for yes in ['A','B']:
    for template in [0,1]:assert sum(w['direction']==d and w['yes']==yes and w['template']==template for w in ws)==2
 return True

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preflight',action='store_true');args=ap.parse_args()
 worlds=read('data/worlds.json');probes=read('data/probes.json');validate(worlds,probes);checks={'separate_labels_and_splits':True}
 bad=copy.deepcopy(probes);bad[0]['answer']='B' if bad[0]['answer']=='A' else 'A'
 try:validate(worlds,bad)
 except AssertionError:checks['altered_label_rejected']=True
 else:raise AssertionError('Altered label escaped verifier')
 for name in ['smol','qwen']:
  enc=read(f'data/{name}_encoded.json');assert len(enc)==768
  grouped={p['id']:[] for p in probes}
  for r in enc:
   assert not set(r)&{'truth','answer','expected','target'}
   assert r['prefix_tokens']==(0 if r['condition']=='baseline' else 96)
   assert len(r['ids'])==r['input_tokens'] and len(set(r['candidate_ids'].values()))==2
   grouped[r['id']].append(r)
  for rs in grouped.values():
   assert len(rs)==6 and len({r['body'] for r in rs})==1
   assert len({r['input_tokens'] for r in rs if r['condition']!='baseline'})==1
   assert len({r['condition'] for r in rs})==6
  checks[name+'_encoded_controls']=True
 x=np.arange(40,dtype=float).reshape(8,5)**1.2
 def centered(z):
  a=z-z.mean(0);a=a/np.sqrt((a*a).sum(1))[:,None];return 1-a.dot(a.T)
 assert np.allclose(centered(x),centered(x+np.array([2,-3,4,5,8])),atol=1e-12)
 checks['centered_rdm_offset_control']=True
 if not args.preflight:
  freeze=read('FREEZE.json')
  for path,digest in freeze['files'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
  checks['frozen_inputs_unchanged']=True;summary=read('results/summary.json');truth={p['id']:p['answer'] for p in probes}
  for name,out in summary['models'].items():
   if out['status']!='completed':continue
   rows=[json.loads(l) for l in (ROOT/f'results/{name}_predictions.jsonl').read_text().splitlines()]
   assert len(rows)==768 and len({(r['id'],r['condition']) for r in rows})==768
   for c,v in out['conditions'].items():
    rs=[r for r in rows if r['condition']==c]
    assert len(rs)==128 and sum(r['choice']==truth[r['id']] for r in rs)==v['correct']
    assert sum(r['top_token_id']==r['candidate_ids'][truth[r['id']]] for r in rs)==v['native_correct']
   for r in rows:
    z=np.array([r['logit_A'],r['logit_B']]);assert r['choice']=='AB'[int(z.argmax())]
    pr=np.exp(z-z.max());pr/=pr.sum();assert abs(pr[0]-r['p_A_given_AB'])<1e-9
    assert -1e-6<=r['candidate_mass']<=1+1e-6
   for treatment in ['definition','reasoning']:
    lookup={(r['id'],r['condition']):r for r in rows};ds=[]
    for w in worlds:
     tests=[p for p in probes if p['world']==w['id']]
     ds.append(sum(int(lookup[p['id'],treatment]['choice']==p['answer'])-int(lookup[p['id'],'style']['choice']==p['answer']) for p in tests)/2)
    assert abs(float(np.mean(ds))-out['primary'][treatment+'-style']['gain'])<1e-12
   states=np.load(ROOT/f'results/{name}_states.npz');rdms=np.load(ROOT/f'results/{name}_rdms.npz');keys={str(k):i for i,k in enumerate(states['row_keys'])}
   for layer in out['runtime']['layers']:
    h=states[f'layer_{layer}'];assert h.shape[0]==768 and np.isfinite(h).all()
    for c in out['conditions']:
     z=np.asarray(h[[keys[p['id']+'|'+c] for p in probes]],dtype=np.float64)
     for cent in [False,True]:
      q=z-z.mean(axis=0) if cent else z;q=q/np.sqrt(np.square(q).sum(axis=1))[:,None];d=np.clip(1-np.einsum('ik,jk->ij',q,q),0,2)
      saved=rdms[f'layer_{layer}_{c}_'+('centered' if cent else 'raw')]
      assert np.allclose(d,saved,atol=2e-6)
   checks[name+'_predictions_statistics_and_rdms']=True
 result={'all_pass':all(checks.values()),'checks':checks,'review':'Separate algorithm, same exposed author; not independent peer review.'}
 path=ROOT/('data/preflight_verification.json' if args.preflight else 'results/verification.json');path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
