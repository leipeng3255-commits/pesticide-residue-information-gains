"""Redraw S1 and S2 from the archived long-form policy tables."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv,json,hashlib,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.lines import Line2D
ROOT=Path(__file__).resolve().parents[1];OUT=BUILD;R=(DATA)
files=[R/'repairability_extension_20260928/figure2_recovery_long.csv',R/'visible_recoverability_20260930/budget_summary.csv'];record=json.loads((R/'submission_FAC_multipanel_v6_20260930/04_figures/plot_manifest.json').read_text())['input_sha256']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as h:return list(csv.DictReader(h))
for p in files:
    assert sha(p)==record[str(p.relative_to(R))];q=OUT/'data_mapping'/('Supp_'+p.name)
    if not q.exists():shutil.copyfile(p,q)
    assert sha(q)==sha(p)
plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
target=OUT/'05_Supplementary_Figures_Editable'
def save(fig,name):
    for ext in ['svg','eps','pdf']:
        p=target/f'{name}.{ext}';assert not p.exists();fig.savefig(p)
    p=target/f'{name}.tiff';assert not p.exists();fig.savefig(p,dpi=600,pil_kwargs={'compression':'tiff_lzw'});fig.savefig(OUT/'audit'/f'{name}_preview.png',dpi=150);plt.close(fig)
old,visible=[read(p) for p in files]; labels=['PDP 2023','PDP 2024','EFSA 2024 V2']; rels=['PDP2023','PDP2024','EFSA2024V2'];fig,axes=plt.subplots(1,3,figsize=(174/25.4,95/25.4));fig.subplots_adjust(left=.105,right=.98,top=.86,bottom=.30,wspace=.4)
policies=[('predicted_separation','Historical ranking','#D55E00','o','-'),('missing_count','Missing rows','#CC79A7','s','--'),('historical_width','Historical width','#009E73','D',':'),('random_gain_mean','Random allocation','#333333','^','-.')]
for i,(ax,label) in enumerate(zip(axes,labels)):
    ax.text(-.18,1.15,chr(97+i),transform=ax.transAxes,fontsize=12,fontweight='bold',va='top')
    ax.set_title(label.replace(' V2',''),fontsize=8.5,fontweight='bold',pad=6)
    for key,name,col,mark,ls in policies:
        z=sorted([q for q in old if q['release']==label and q['policy']==key],key=lambda q:float(q['budget']));assert z,(label,key)
        x=[100*float(q['budget']) for q in z];assert len(x)==len(set(x)),(label,key,x)
        if key=='random_gain_mean':ax.fill_between(x,[float(q['random_min']) for q in z],[float(q['random_max']) for q in z],color='#dedede',zorder=0)
        ax.plot(x,[float(q['gain']) for q in z],color=col,marker=mark,ms=3,ls=ls,lw=1.2)
    ax.set(xlim=(-2,102),xticks=[0,50,100],xlabel='Restored / testable (%)');ax.set_ylim(bottom=0)
axes[0].set_ylabel('Additional directions')
fig.legend([Line2D([],[],color=c,marker=m,ls=s,ms=4) for _,_,c,m,s in policies],[q[1] for q in policies],loc='lower center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(.5,.0));save(fig,'FigS1')
fig,axes=plt.subplots(2,3,figsize=(174/25.4,145/25.4));fig.subplots_adjust(left=.105,right=.98,top=.92,bottom=.16,hspace=.72,wspace=.4)
policies2=[('previous_separation','Historical','#D55E00','o','-'),('possible_separation','Feasible-first','#0072B2','s','--'),('possible_random_mean','Feasible random','#333333','^',':')]
for i,(ax,scenario,release) in enumerate((ax,s,r) for s,row in zip(['origin1_first','origin2_first'],axes) for ax,r in zip(row,rels)):
    ax.text(-.18,1.15,chr(97+i),transform=ax.transAxes,fontsize=12,fontweight='bold',va='top');z=sorted([q for q in visible if q['scenario']==scenario and q['release']==release],key=lambda q:float(q['budget_fraction']));assert z
    ax.set_title(f"{release.replace('PDP','PDP ').replace('EFSA2024V2','EFSA 2024')} · {'Domestic-first' if scenario=='origin1_first' else 'Imported-first'}",fontsize=8.1,fontweight='bold',pad=5)
    for key,name,col,mark,ls in policies2:ax.plot([100*float(q['budget_fraction']) for q in z],[float(q[key]) for q in z],color=col,marker=mark,ms=3,ls=ls,lw=1.2,markerfacecolor='white' if mark=='s' else col)
    ax.set(xlim=(-2,102),xticks=[0,50,100],xlabel='Restored / testable (%)');ax.set_ylim(bottom=0)
axes[0,0].set_ylabel('Additional directions');axes[1,0].set_ylabel('Additional directions')
fig.legend([Line2D([],[],color=c,marker=m,ls=s,ms=4) for _,_,c,m,s in policies2],[q[1] for q in policies2],loc='lower center',ncol=3,frameon=False,fontsize=8,bbox_to_anchor=(.5,.01));save(fig,'FigS2')
(OUT/'data_mapping/FigS1_S2_source_manifest.json').write_text(json.dumps({'sources':{str(p.relative_to(R)):sha(p) for p in files},'S1':'Original policies vs unrestricted random allocation','S2':'Domestic-first and imported-first retrospective masking'},indent=2));print('Fig S1 and S2 generated')
