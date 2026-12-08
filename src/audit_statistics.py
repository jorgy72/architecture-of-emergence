"""Post-result exact sign-flip check; does not replace registered Monte Carlo tests."""
import json
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 summary=json.loads((ROOT/'results/summary.json').read_text());out={}
 for model,v in summary['models'].items():
  for contrast,s in v.get('primary',{}).items():
   units=[int(round(2*x)) for x in s['world_effects']];assert all(abs(u/2-x)<1e-12 for u,x in zip(units,s['world_effects']))
   distribution={0:1};n=0
   for a in map(abs,units):
    if a==0:continue
    nxt=defaultdict(int)
    for total,count in distribution.items():nxt[total+a]+=count;nxt[total-a]+=count
    distribution=dict(nxt);n+=1
   observed=abs(sum(units));p=sum(count for total,count in distribution.items() if abs(total)>=observed)/(2**n)
   error=abs(p-s['p_cluster_sign_flip']);assert error<.02
   out[model+'/'+contrast]={'exact_sign_flip_p':p,'registered_monte_carlo_p':s['p_cluster_sign_flip'],'absolute_difference':error,'score_or_primary_test_changed':False}
 result={'all_pass':True,'method':'Exact integer dynamic-program sign-flip distribution versus registered Monte Carlo; post-result verification only.','comparisons':out}
 (ROOT/'results/statistical_audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
