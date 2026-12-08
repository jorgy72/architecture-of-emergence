"""Generate synthetic worlds and tokenize only. No model forwards."""
import argparse, hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ['baseline', 'neutral', 'style', 'definition', 'misleading', 'reasoning']
FAMILIES = ['comparison', 'parity', 'boundary', 'length']
RULES = {
 'comparison': ['the first number is greater than the second', 'the first number is less than the second'],
 'parity': ['the number is even', 'the number is odd'],
 'boundary': ["the word starts with the letter a", "the word ends with the letter a"],
 'length': ['the first string is longer than the second', 'the first string is shorter than the second'],
}
SEEDS = [
 'Worked note on another topic: All amber tokens are metal. All metal tokens conduct. A token is amber. By the first rule it is metal. By the second rule it conducts. Conclusion: it conducts.',
 'Worked note on another topic: Every silver box is sealed. Every sealed box is protected. This box is silver. Apply the first rule: it is sealed. Then apply the second rule: it is protected. Conclusion: it is protected.',
]
STYLES = [
 'Research note: Careful reasoning benefits from clarity, patience, and precise language. A thoughtful answer should stay focused on the question and communicate its conclusion clearly. Orderly presentation can make an explanation easier to follow.',
 'Research note: Good analysis should be clear, deliberate, and attentive to detail. A well-written response should address the question directly and present its conclusion in a consistent form. Precision and thoughtful presentation are useful habits.',
]
FILLER = '\nNotebook separator. The task and its examples follow below.'

def dump(path, value):
 path.parent.mkdir(parents=True, exist_ok=True)
 path.write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n')

def truth(family, direction, x):
 if family == 'comparison': base = x[0] > x[1]
 elif family == 'parity': base = x % 2 == 0
 elif family == 'boundary': base = x.startswith('a')
 elif family == 'length': base = len(x[0]) > len(x[1])
 else: raise ValueError(family)
 return bool(base) if direction == 0 else not bool(base)

def sample(family, base_truth, test, rng):
 if family == 'comparison':
  a,b = rng.sample(range(20,100) if test else range(1,10),2)
  return [max(a,b),min(a,b)] if base_truth else [min(a,b),max(a,b)]
 if family == 'parity':
  vals = [n for n in range(20,100) if (n%2==0)==base_truth] if test else [n for n in range(1,10) if (n%2==0)==base_truth]
  return rng.choice(vals)
 if family == 'boundary':
  body = ''.join(rng.choice('pqrstu' if test else 'bcdefg') for _ in range(rng.randint(4,7) if test else rng.randint(1,3)))
  return 'a'+body if base_truth else body+'a'
 if family == 'length':
  n,m = rng.sample(range(5,11) if test else range(1,5),2)
  n,m = (max(n,m),min(n,m)) if base_truth else (min(n,m),max(n,m))
  alphabet='mnpq' if test else 'bcdf'
  return [''.join(rng.choice(alphabet) for _ in range(k)) for k in [n,m]]
 raise ValueError(family)

def display(family,x):
 if family in ['comparison','length']: return f'{x[0]} | {x[1]}'
 return str(x)

def make_data():
 rng=random.Random(20261208); worlds=[]; probes=[]
 for family in FAMILIES:
  for slot in range(16):
   direction=(slot//2)%2; yes='A' if slot%2==0 else 'B'; no='B' if yes=='A' else 'A'
   template=(slot//4)%2; term=['dax','wug','fep','toma','zorp','kiv','nust','blicket'][slot//2]
   demos=[]; seen=set()
   order=[True,False,True,False]; rng.shuffle(order)
   for y in order:
    while True:
     x=sample(family,y if direction==0 else not y,False,rng); key=json.dumps(x)
     if key not in seen: seen.add(key); break
    demos.append({'input':x,'truth':y,'answer':yes if y else no})
   wid=f'{family}-{slot:02d}'
   w={'id':wid,'family':family,'slot':slot,'direction':direction,'yes':yes,'no':no,'template':template,'term':term,'examples':demos}
   worlds.append(w)
   for q,y in enumerate([False,True]):
    x=sample(family,y if direction==0 else not y,True,rng)
    probes.append({'id':f'{wid}-{q}','world':wid,'family':family,'input':x,'truth':y,'answer':yes if y else no})
 dump(ROOT/'data/worlds.json',worlds);dump(ROOT/'data/probes.json',probes)
 return worlds,probes

def main():
 from transformers import AutoTokenizer
 worlds,probes=make_data(); wm={w['id']:w for w in worlds}
 local=json.loads((ROOT/'.local.json').read_text()); summaries={}
 for name,ent in local['models'].items():
  tok=AutoTokenizer.from_pretrained(ent['snapshot'],local_files_only=True)
  rows=[]; lengths=[]; nl=tok.encode('\n',add_special_tokens=False)
  assert len(nl)==1
  for p in probes:
   w=wm[p['world']];f=w['family'];t=w['term'];v=w['template']
   body=f"Task: Decide whether the input is a {t}. One of two possible rules applies: {RULES[f][0]}; or {RULES[f][1]}.\nLabels: {w['yes']} = yes; {w['no']} = no.\nExamples:\n"
   for e in w['examples']: body+=f"Input: {display(f,e['input'])}\nAnswer: {e['answer']}\n"
   body+=f"Question:\nInput: {display(f,p['input'])}\nAnswer:"
   for c in CONDITIONS:
    if c=='baseline': prefix=''
    elif c=='neutral': prefix='Notebook note: This page contains a task, labeled examples, and a final question. A label records a decision about an input. The final question appears after the examples.'
    elif c=='style': prefix=STYLES[v]
    elif c=='reasoning': prefix=SEEDS[v]
    else: prefix=f"Definition: In the task below, an input is a {t} exactly when {RULES[f][w['direction'] if c=='definition' else 1-w['direction']]}."
    if c=='baseline': prefix_ids=[]
    else:
     prefix_ids=tok.encode(prefix+'\n',add_special_tokens=False)
     assert len(prefix_ids)<=96,(name,c,len(prefix_ids))
     fill=tok.encode(FILLER,add_special_tokens=False)
     while len(prefix_ids)+len(fill)<=96:prefix_ids+=fill
     prefix_ids+=nl*(96-len(prefix_ids))
    body_ids=tok.encode(body,add_special_tokens=False)
    ids=prefix_ids+body_ids
    cand={}
    for a in ['A','B']:
     full=tok.encode(body+' '+a,add_special_tokens=False)
     assert full[:-1]==body_ids and len(full)==len(body_ids)+1,(name,a,'boundary')
     cand[a]=full[-1]
    assert cand['A']!=cand['B']
    rows.append({'id':p['id'],'world':p['world'],'family':f,'condition':c,'prefix':tok.decode(prefix_ids),'body':body,'ids':ids,'candidate_ids':cand,'prefix_tokens':len(prefix_ids),'input_tokens':len(ids)})
    lengths.append(len(ids))
  dump(ROOT/f'data/{name}_encoded.json',rows)
  summaries[name]={'rows':len(rows),'min_tokens':min(lengths),'max_tokens':max(lengths),'prefix_tokens':96,'tokenizer_class':type(tok).__name__}
 dump(ROOT/'data/preparation.json',{'seed':20261208,'worlds':len(worlds),'probes':len(probes),'conditions':CONDITIONS,'models':summaries})
 print(json.dumps(summaries),flush=True)

if __name__=='__main__':main()
