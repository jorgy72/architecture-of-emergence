"""One frozen neural run. Offline, MPS fp16, no full-sequence vocabulary logits."""
import os
os.environ['HF_HUB_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse,hashlib,json,math,platform,resource,time
from pathlib import Path
import numpy as np
import torch
import psutil
from transformers import AutoModelForCausalLM,AutoTokenizer

ROOT=Path(__file__).resolve().parents[1]

def write(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 temp=path.with_suffix('.tmp');temp.write_text(json.dumps(obj,indent=2)+'\n');temp.replace(path)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('model',choices=['smol','qwen']);args=ap.parse_args();name=args.model
 torch.set_num_threads(3);torch.set_num_interop_threads(1);torch.manual_seed(20261208)
 assert torch.backends.mps.is_available(),'MPS unavailable: stop without substitution'
 local=json.loads((ROOT/'.local.json').read_text());ent=local['models'][name]
 rows=json.loads((ROOT/f'data/{name}_encoded.json').read_text())
 freeze=json.loads((ROOT/'FREEZE.json').read_text())
 for rel,digest in freeze['files'].items():assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest,rel
 started=time.time(); print('loading',name,flush=True)
 model=AutoModelForCausalLM.from_pretrained(ent['snapshot'],local_files_only=True,torch_dtype=torch.float16,attn_implementation='sdpa')
 model.eval();model.requires_grad_(False);model.to('mps')
 tok=AutoTokenizer.from_pretrained(ent['snapshot'],local_files_only=True)
 nlayer=len(model.model.layers);layers=sorted(set([math.ceil(nlayer/4),math.ceil(nlayer/2),math.ceil(3*nlayer/4)]))
 captures={l:[] for l in layers};records=[];checks={};max_alloc=0

 @torch.inference_mode()
 def forward(batch,capture=True):
  n=len(batch);length=max(len(r['ids']) for r in batch)
  ids=torch.full((n,length),tok.eos_token_id,dtype=torch.long,device='mps');mask=torch.zeros_like(ids)
  for j,r in enumerate(batch):ids[j,:len(r['ids'])]=torch.tensor(r['ids'],device='mps');mask[j,:len(r['ids'])]=1
  ix=torch.arange(n,device='mps');pos=torch.tensor([len(r['ids'])-1 for r in batch],device='mps');states={};handles=[]
  for l in layers if capture else []:
   def hook(module,inp,out,l=l):
    h=out[0] if isinstance(out,tuple) else out
    states[l]=h[ix,pos].float().cpu().numpy().copy()
   handles.append(model.model.layers[l-1].register_forward_hook(hook))
  try:
   h=model.model(input_ids=ids,attention_mask=mask,use_cache=False).last_hidden_state
   logits=model.lm_head(h[ix,pos]).float();cand=torch.tensor([[r['candidate_ids']['A'],r['candidate_ids']['B']] for r in batch],device='mps')
   two=logits.gather(1,cand);logz=torch.logsumexp(logits,dim=-1)
   top=logits.argmax(-1);tp=logits.gather(1,top[:,None]).squeeze(1)-logz
   return two.cpu().numpy(),logz.cpu().numpy(),top.cpu().numpy(),tp.cpu().numpy(),states
  finally:
   for handle in handles:handle.remove()

 first=rows[:4];a=forward(first,False);b=forward(first,False)
 repeat_error=float(np.max(np.abs(a[0]-b[0])));single=np.concatenate([forward([r],False)[0] for r in first])
 batch_error=float(np.max(np.abs(a[0]-single)));same=bool(np.all(a[0].argmax(1)==single.argmax(1)))
 checks={'repeat_max_logit_error':repeat_error,'batch1_max_logit_error':batch_error,'batch1_predictions_identical':same,'passed':repeat_error<=0.1 and batch_error<=0.1 and same}
 write(ROOT/f'results/{name}_instrument.json',checks)
 assert checks['passed'],checks
 print('instrument passed',name,checks,flush=True)
 path=ROOT/f'results/{name}_predictions.jsonl'
 with path.open('x') as out:
  for start in range(0,len(rows),4):
   batch=rows[start:start+4];z,logz,top,tp,states=forward(batch)
   for l in layers:captures[l].append(states[l])
   for j,r in enumerate(batch):
    zz=z[j].astype(float);d=zz-zz.max();p=np.exp(d)/np.exp(d).sum();label='AB'[int(zz.argmax())]
    rec={'id':r['id'],'world':r['world'],'family':r['family'],'condition':r['condition'],'logit_A':float(zz[0]),'logit_B':float(zz[1]),'choice':label,'p_A_given_AB':float(p[0]),'p_B_given_AB':float(p[1]),'candidate_mass':float(np.exp(zz-logz[j]).sum()),'top_token_id':int(top[j]),'top_token':tok.decode([int(top[j])]),'top_probability':float(np.exp(tp[j])),'candidate_ids':r['candidate_ids'],'input_tokens':r['input_tokens']}
    out.write(json.dumps(rec)+'\n');records.append(rec)
   out.flush()
   max_alloc=max(max_alloc,int(torch.mps.current_allocated_memory()))
   if start%64==0:print(name,start+len(batch),'/',len(rows),'elapsed',round(time.time()-started,1),'mps_bytes',max_alloc,flush=True)
   if time.time()-started>570:raise RuntimeError('Prospective self wall stop before600s')
   if psutil.virtual_memory().available<256*1024**2:raise RuntimeError('Prospective available-memory stop')
 arrays={f'layer_{l}':np.concatenate(v) for l,v in captures.items()}
 arrays['row_keys']=np.array([r['id']+'|'+r['condition'] for r in rows]);np.savez_compressed(ROOT/f'results/{name}_states.npz',**arrays)
 write(ROOT/f'results/{name}_runtime.json',{'model':ent['model'],'revision':ent['revision'],'dtype':'float16','device':'mps','batch':4,'layers':layers,'rows':len(records),'elapsed_seconds':time.time()-started,'peak_cpu_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'max_sampled_mps_allocated_bytes':max_alloc,'torch':torch.__version__,'transformers':__import__('transformers').__version__,'numpy':np.__version__,'platform':platform.platform(),'instrument':checks})
 print('completed',name,len(records),flush=True)

if __name__=='__main__':main()
