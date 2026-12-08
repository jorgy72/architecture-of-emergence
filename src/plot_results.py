"""Presentation-only figure using the already frozen analysis outputs."""
import json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplcache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
 s=json.loads((ROOT/'results/summary.json').read_text())
 fig,ax=plt.subplots(figsize=(8.2,3.6))
 for j,(model,color,label) in enumerate([('smol','#1e637f','SmolLM2-360M'),('qwen','#b66530','Qwen2.5-0.5B')]):
  for k,c in enumerate(['definition-style','reasoning-style']):
   stat=s['models'][model]['primary'][c];gain=100*stat['gain'];lo,hi=[100*x for x in stat['ci95']]
   ax.errorbar(gain,k+(-.11 if j==0 else .11),xerr=[[gain-lo],[hi-gain]],fmt='o',color=color,capsize=4,label=label if k==0 else None)
 ax.axvline(0,color='#59636b',linewidth=1);ax.axvline(5,color='#aaa',linestyle=':',linewidth=1)
 ax.set_yticks([0,1],['Correct definition\nminus style control','Unrelated reasoning seed\nminus style control'])
 ax.set_xlabel('Accuracy difference (percentage points)');ax.set_xlim(-8,7);ax.set_ylim(1.5,-.5)
 ax.set_title('Neither context met the preregistered benefit criterion',loc='left',fontsize=12,pad=13)
 ax.legend(loc='lower right',fontsize=9);ax.spines[['top','right']].set_visible(False)
 fig.text(.5,.015,'Intervals: 95% stratified bootstrap over64 synthetic worlds. All four Holm p-values=1.00.\nDotted line: required minimum gain; statistical significance was also required.',ha='center',fontsize=8,color='#59636b')
 fig.tight_layout(rect=[0,.09,1,1]);fig.savefig(ROOT/'output/primary-effects.png',dpi=180);fig.savefig(ROOT/'output/primary-effects.svg');plt.close(fig)

if __name__=='__main__':main()
