"""Six alternative fine-budget masking scenarios from the frozen integer table."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv, json, hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import findfont, FontProperties
from matplotlib.lines import Line2D
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]; SRC=DATA/'fine_budget/tableS16b_all_integer_budgets.csv'; OUT=BUILD/'figures'; OUT.mkdir(parents=True,exist_ok=True)
findfont(FontProperties(family=['Arial','Liberation Sans','DejaVu Sans']),fallback_to_default=True)
with SRC.open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(2,3,figsize=(174/25.4,155/25.4));fig.subplots_adjust(left=.105,right=.98,top=.93,bottom=.155,hspace=.56,wspace=.36)
rels=['PDP2023','PDP2024','EFSA2024V2'];side=['origin1_first','origin2_first'];mapping=[]
lines=[('separation_gain','Historical (fixed ties)','#4b4b4b','-'),('tie_averaged_separation_gain','Historical (averaged ties)','#0072B2','-'),('support_random_expected_gain','Prior-year-matched random','#009E73','--'),('random_expected_gain','Unrestricted feasible random','#D55E00',':')]
for row,scenario in enumerate(side):
 for col,release in enumerate(rels):
  a=axes[row,col];letter=chr(97+row*3+col);a.text(-.2,1.15,letter,transform=a.transAxes,fontsize=12,fontweight='bold',va='top');a.set_title(f"{release.replace('PDP','PDP ').replace('EFSA2024V2','EFSA 2024')} · {'Domestic-first' if scenario=='origin1_first' else 'Imported-first'}",fontsize=8.1,fontweight='bold',pad=5)
  z=sorted([q for q in rows if q['release']==release and q['scenario']==scenario],key=lambda q:int(q['k']));assert z
  F,C,M=(int(z[0][k]) for k in ['feasible','recoverable','maskable']);assert C>0 and len(z)==F+1 and [int(q['k']) for q in z]==list(range(F+1))
  assert all((int(q['feasible']),int(q['recoverable']),int(q['maskable']))==(F,C,M) for q in z)
  for key,name,color,style in lines:a.plot([float(q['feasible_budget_pct']) for q in z],[100*float(q[key])/C for q in z],color=color,ls=style,lw=1.15)
  a.set(xlim=(0,100),ylim=(0,103),xticks=[0,50,100],yticks=[0,50,100],xlabel='Restored / feasible F (%)');a.text(.03,.96,f'F={F}; C={C}\nM={M:,}',transform=a.transAxes,va='top',fontsize=8)
  if col==0:a.set_ylabel('Recovered / recoverable C (%)')
  mapping.append({'panel':letter,'release':release,'scenario':scenario,'F':F,'C':C,'M':M,'rows':len(z),'budget':'k/F; integer k=0..F','gain':'100 * field / C'})
fig.legend([Line2D([],[],color=c,ls=s) for _,_,c,s in lines],[q[1] for q in lines],loc='lower center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(.5,.005))
for ext in ['svg','eps','pdf']:fig.savefig(OUT/f'FigS5.{ext}')
tmp=OUT/'FigS5.tiff';fig.savefig(tmp,dpi=600,pil_kwargs={'compression':'tiff_lzw'})
with Image.open(tmp) as im:
 assert im.mode=='RGBA' and im.getchannel('A').getextrema()==(255,255);image=im.convert('RGB')
image.save(tmp,dpi=(600,600),compression='tiff_lzw');fig.savefig(BUILD/'FigS5_preview.png',dpi=150);plt.close(fig)
(BUILD/'FigS5_panel_mapping.json').write_text(json.dumps({'source':'data/fine_budget/tableS16b_all_integer_budgets.csv','source_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'panels':mapping},indent=2))
print('FigS5: six non-hash masking scenarios plotted')
