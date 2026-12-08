"""Frozen offline analysis; no model loading or prompt selection."""
import json,math,os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'.mplcache'))
import numpy as np
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1]
CONDS=['baseline','neutral','style','definition','misleading','reasoning']

def dump(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

def paired(a,b,world_ids,worlds):
 delta=np.array([np.mean([a[j]-b[j] for j,wid in enumerate(world_ids) if wid==w['id']]) for w in worlds])
 effect=float(delta.mean());rng=np.random.default_rng(20261209)
 groups=[np.array([i for i,w in enumerate(worlds) if w['family']==f]) for f in ['comparison','parity','boundary','length']]
 boot=np.zeros(10000)
 for g in groups:boot+=delta[rng.choice(g,(10000,len(g)),replace=True)].sum(1)/len(delta)
 rng=np.random.default_rng(20261210);extreme=0;remaining=19999
 while remaining:
  n=min(1000,remaining);sign=rng.integers(0,2,(n,len(delta)))*2-1
  vals=(sign*delta).mean(1);extreme+=int((np.abs(vals)>=abs(effect)-1e-12).sum());remaining-=n
 return {'gain':effect,'ci95':[float(x) for x in np.quantile(boot,[.025,.975])],'p_cluster_sign_flip':float((extreme+1)/20000),'worlds':len(worlds),'probes':len(a),'world_effects':delta.tolist()}

def holm(values):
 order=sorted(range(len(values)),key=lambda i:values[i]);out=[1.]*len(values);prev=0.
 for k,i in enumerate(order):prev=max(prev,min(1.,(len(values)-k)*values[i]));out[i]=prev
 return out

def rdm(x,center):
 x=x.astype(np.float64)
 if center:x=x-x.mean(0,keepdims=True)
 norms=np.linalg.norm(x,axis=1,keepdims=True)
 if np.any(norms<1e-12):raise ValueError('Degenerate representation')
 u=x/norms;return np.clip(1-u@u.T,0,2)

def rho(a,b):
 result=float(spearmanr(a,b).statistic)
 return result if math.isfinite(result) else None

def main():
 worlds=json.loads((ROOT/'data/worlds.json').read_text());probes=json.loads((ROOT/'data/probes.json').read_text());truth={p['id']:p for p in probes}
 allout={'models':{},'primary_family_size':4,'interpretation':'Constrained binary choice on synthetic tasks; not a test of general intelligence or human-AI joint refinement.'}
 plans=[];geometries={}
 for name in ['smol','qwen']:
  runtime=ROOT/f'results/{name}_runtime.json'
  if not runtime.exists():
   allout['models'][name]={'status':'not_completed'}
   for contrast in ['definition-style','reasoning-style']:plans.append((name,contrast,None))
   continue
  rows=[json.loads(l) for l in (ROOT/f'results/{name}_predictions.jsonl').read_text().splitlines()]
  by={(r['id'],r['condition']):r for r in rows};out={'status':'completed','runtime':json.loads(runtime.read_text()),'conditions':{},'primary':{}}
  hits={};native={}
  for c in CONDS:
   rs=[by[p['id'],c] for p in probes];hit=np.array([r['choice']==p['answer'] for r,p in zip(rs,probes)],dtype=float);hits[c]=hit
   nat=np.array([r['top_token_id']==r['candidate_ids'][p['answer']] for r,p in zip(rs,probes)],dtype=float);native[c]=nat
   pr=np.array([r['p_'+p['answer']+'_given_AB'] for r,p in zip(rs,probes)])
   out['conditions'][c]={'correct':int(hit.sum()),'n':len(hit),'accuracy':float(hit.mean()),'native_correct':int(nat.sum()),'native_accuracy':float(nat.mean()),'mean_candidate_mass':float(np.mean([r['candidate_mass'] for r in rs])),'mean_probability_correct_given_AB':float(pr.mean()),'conditional_brier':float(np.mean((1-pr)**2)),'by_family':{f:{'correct':int(sum(hit[j] for j,p in enumerate(probes) if p['family']==f)),'n':sum(p['family']==f for p in probes)} for f in ['comparison','parity','boundary','length']}}
  for treatment in ['definition','reasoning']:
   contrast=treatment+'-style';stat=paired(hits[treatment],hits['style'],[p['world'] for p in probes],worlds);out['primary'][contrast]=stat;plans.append((name,contrast,stat))
  out['misleading_diagnostic']={'agrees_original':int(hits['misleading'].sum()),'agrees_opposite':int(len(probes)-hits['misleading'].sum()),'prediction_flips_from_style':int(sum(by[p['id'],'misleading']['choice']!=by[p['id'],'style']['choice'] for p in probes))}
  allout['models'][name]=out
  states=np.load(ROOT/f'results/{name}_states.npz');keymap={str(k):i for i,k in enumerate(states['row_keys'])};tri=np.triu_indices(len(probes),1)
  family=np.array([p['family'] for p in probes]);family_rdm=(family[:,None]!=family[None,:]).astype(float)
  geo={};rdms={}
  for layer in out['runtime']['layers']:
   values={c:states[f'layer_{layer}'][[keymap[p['id']+'|'+c] for p in probes]] for c in CONDS}
   raw={c:rdm(x,False) for c,x in values.items()};center={c:rdm(x,True) for c,x in values.items()}
   base=values['baseline'].astype(float);scale=float(np.mean(np.linalg.norm(base-base.mean(0),axis=1)))
   geo[str(layer)]={}
   for c in CONDS:
    x=values[c].astype(float);shift=float(np.linalg.norm(x.mean(0)-base.mean(0)))
    geo[str(layer)][c]={'mean_state_shift':shift,'shift_over_baseline_spread':shift/scale,'raw_rdm_rho_to_baseline':rho(raw[c][tri],raw['baseline'][tri]),'centered_rdm_rho_to_baseline':rho(center[c][tri],center['baseline'][tri]),'centered_rdm_mean_abs_change':float(np.mean(np.abs(center[c][tri]-center['baseline'][tri]))),'centered_family_rsa':rho(center[c][tri],family_rdm[tri])}
    rdms[f'layer_{layer}_{c}_raw']=raw[c].astype(np.float32);rdms[f'layer_{layer}_{c}_centered']=center[c].astype(np.float32)
  np.savez_compressed(ROOT/f'results/{name}_rdms.npz',**rdms);geometries[name]=geo
 adjusted=holm([s['p_cluster_sign_flip'] if s is not None else 1. for _,_,s in plans])
 for (name,contrast,s),p in zip(plans,adjusted):
  if s is not None:s['p_holm']=p;s['registered_benefit']=bool(s['gain']>=.05 and p<.05)
 allout['replicated_benefit']={c:all(allout['models'][n].get('primary',{}).get(c,{}).get('registered_benefit',False) for n in ['smol','qwen']) for c in ['definition-style','reasoning-style']}
 allout['geometry']=geometries
 dump(ROOT/'results/summary.json',allout)
 lines=['# Pilot results','',allout['interpretation'],'','| Model | Context | Constrained correct | Native token correct | Mean A/B mass |','|---|---|---:|---:|---:|']
 for name,out in allout['models'].items():
  if out['status']!='completed':lines.append(f'| {name} | Not completed | — | — | — |');continue
  for c,v in out['conditions'].items():lines.append(f"| {name} | {c} | {v['correct']}/{v['n']} | {v['native_correct']}/{v['n']} | {v['mean_candidate_mass']:.3f} |")
 lines+=['','## Preregistered paired comparisons','','| Model | Comparison | Gain in percentage points | 95% world bootstrap interval | Holm p | Registered benefit |','|---|---|---:|---|---:|---|']
 for name,c,s in plans:
  if s is not None:lines.append(f"| {name} | {c} | {100*s['gain']:.2f} | [{100*s['ci95'][0]:.2f}, {100*s['ci95'][1]:.2f}] | {s['p_holm']:.4f} | {s['registered_benefit']} |")
 lines+=['','No registered replicated benefit: '+str(not any(allout['replicated_benefit'].values()))+'. Missing runs are not null effects. Geometry is descriptive; causal mediation and broad transfer were not tested.','']
 (ROOT/'RESULTS.md').write_text('\n'.join(lines))
 try:
  import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
  completed=[(n,o) for n,o in allout['models'].items() if o['status']=='completed']
  if completed:
   fig,axes=plt.subplots(1,len(completed),figsize=(6.2*len(completed),4.8),squeeze=False)
   for ax,(name,out) in zip(axes[0],completed):
    x=np.arange(len(CONDS));a=[100*out['conditions'][c]['accuracy'] for c in CONDS];b=[100*out['conditions'][c]['native_accuracy'] for c in CONDS]
    ax.bar(x-.18,a,.36,label='Constrained A/B');ax.bar(x+.18,b,.36,label='Native next token',color='#c98d4c');ax.axhline(50,color='gray',linestyle=':',linewidth=1)
    ax.set_xticks(x,CONDS,rotation=30,ha='right');ax.set_ylim(0,105);ax.set_ylabel('Accuracy (%)');ax.set_title(name+' • 128 synthetic probes');ax.legend(fontsize=8)
   fig.suptitle('Context can change behavior; transfer must be demonstrated');fig.tight_layout();(ROOT/'output').mkdir(exist_ok=True);fig.savefig(ROOT/'output/accuracy.png',dpi=160);fig.savefig(ROOT/'output/accuracy.svg');plt.close(fig)
 except ImportError:pass
 print(json.dumps({'models':{n:o['status'] for n,o in allout['models'].items()},'replicated':allout['replicated_benefit']}),flush=True)

if __name__=='__main__':main()
