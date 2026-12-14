"""Rebuild Fig. 2 from frozen coarse and fine-budget tables, without fitting."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv,json,hashlib,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[1];OUT=BUILD
R=(DATA)
paths={'den':'visible_recoverability_20260930/denominators.csv','coarse':'visible_recoverability_20260930/budget_summary.csv','fine':'fine_budget_v24_20261013_ties/tableS16b_all_integer_budgets.csv'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
m=json.loads((R/'figure_revision_v25_delivery_20261015/plot_manifest.json').read_text())['inputs_sha256']; receipt=json.loads((R/'figure_fine_budget_v24_20261013/plot_receipt.json').read_text())
for k in ['den','coarse']: assert sha(R/paths[k])==m[paths[k]]
assert sha(R/paths['fine'])==receipt['source_sha256']
den,coarse,fine=[read(R/paths[k]) for k in ['den','coarse','fine']]
releases=['PDP2023','PDP2024','EFSA2024V2']; scenario=['hash','origin1_first','origin2_first'];assert len(den)==9
for release in releases:
    for typ in scenario:
        v=next(q for q in den if q['release']==release and q['scenario']==typ)
        z=next(q for q in coarse if q['release']==release and q['scenario']==typ and float(q['budget_fraction'])==.1)
        assert int(v['visible_possible'])<=int(.1*int(v['maskable']))
        assert float(z['possible_separation'])==int(v['recoverable'])
    v=next(q for q in den if q['release']==release and q['scenario']=='hash')
    series=[q for q in fine if q['release']==release and q['scenario']=='hash'];assert len(series)==int(v['visible_possible'])+1
    assert all(int(q['maskable'])==int(v['maskable']) and int(q['feasible'])==int(v['visible_possible']) and int(q['recoverable'])==int(v['recoverable']) for q in series)
for k in paths:
    p=R/paths[k];q=OUT/'data_mapping'/('Fig2_'+p.name)
    if not q.exists():shutil.copyfile(p,q)
    assert sha(q)==sha(p)
plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':7.8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65})
fig=plt.figure(figsize=(174/25.4,220/25.4));gs=fig.add_gridspec(4,2,left=.16,right=.98,top=.975,bottom=.13,hspace=.80,wspace=.46)
ax=[fig.add_subplot(gs[i//2,i%2]) for i in range(8)]
for i,a in enumerate(ax):a.text(-.29,1.13,chr(97+i),transform=a.transAxes,fontsize=12,fontweight='bold',va='top')
blue,orange,green,gray='#0072B2','#D55E00','#009E73','#4b4b4b'
for i,release in enumerate(releases):
    a=ax[i];z=sorted([q for q in coarse if q['release']==release and q['scenario']=='hash'],key=lambda q:float(q['budget_fraction']))
    x=[100*float(q['budget_fraction']) for q in z]
    for key,color,marker,style,label in [('previous_separation',orange,'o','-','Historical'),('possible_separation',blue,'s','--','Feasible-first'),('possible_random_mean',gray,'^',':','Feasible random')]:
        a.plot(x,[float(q[key]) for q in z],color=color,marker=marker,ms=3,ls=style,lw=1.1,markerfacecolor='white' if marker=='s' else color,label=label)
    a.set(xlim=(-2,102),xticks=[0,10,50,100],xlabel='Restored / testable M (%)',ylabel='Additional directions')
ax[0].legend(frameon=False,loc='lower right',fontsize=8)
for i,release in enumerate(releases):
    a=ax[3+i];z=sorted([q for q in fine if q['release']==release and q['scenario']=='hash'],key=lambda q:int(q['k']));c=int(z[0]['recoverable'])
    xx=[float(q['feasible_budget_pct']) for q in z]
    for key,col,style,label in [('separation_gain',gray,'-','Historical (fixed ties)'),('tie_averaged_separation_gain',blue,'-','Historical (averaged ties)'),('support_random_expected_gain',green,'--','Prior-year-matched random'),('random_expected_gain',orange,':','Unrestricted feasible random')]:
        a.plot(xx,[100*float(q[key])/c for q in z],color=col,linestyle=style,lw=1.1,label=label)
    a.set(xlim=(0,100),ylim=(0,103),xticks=[0,50,100],yticks=[0,50,100],xlabel='Restored / feasible F (%)',ylabel='Recovered / recoverable C (%)')
    a.text(.03,.96,f"F={z[0]['feasible']}, C={c}",transform=a.transAxes,va='top',fontsize=8)

for j,typ in enumerate(scenario):
    for i,release in enumerate(releases):
        q=next(q for q in den if q['release']==release and q['scenario']==typ)
        ax[6].plot(100*int(q['visible_possible'])/int(q['maskable']),i,marker=['o','s','^'][j],color=[blue,orange,green][j],ls='none',ms=5,markerfacecolor='none' if j==1 else None)
ax[6].set(yticks=[0,1,2],yticklabels=['PDP 2023','PDP 2024','EFSA 2024'],xlabel='Feasible / testable (%)',xlim=(0,8));ax[6].invert_yaxis()
ax[6].legend([Line2D([],[],marker=m,color=c,ls='none',markerfacecolor='none' if j==1 else c) for j,(m,c) in enumerate(zip(['o','s','^'],[blue,orange,green]))],['Random-side','Domestic-first','Imported-first'],frameon=False,fontsize=8,loc='upper left')
for i,release in enumerate(releases):
    for j,typ in enumerate(scenario):
        q=next(q for q in den if q['release']==release and q['scenario']==typ)
        ax[7].text(j,i,q['recoverable'],ha='center',va='center',fontsize=8.4)
ax[7].set(xlim=(-.5,2.5),ylim=(2.5,-.5),xticks=[0,1,2],xticklabels=['Random-side','Domestic','Imported'],yticks=[0,1,2],yticklabels=['PDP 2023','PDP 2024','EFSA 2024']);ax[7].tick_params(length=0)
for spine in ax[7].spines.values():spine.set_visible(False)
handles=[Line2D([],[],color=gray,ls='-'),Line2D([],[],color=blue,ls='-'),Line2D([],[],color=green,ls='--'),Line2D([],[],color=orange,ls=':')]
fig.legend(handles,['Historical (fixed ties)','Historical (averaged ties)','Prior-year-matched random','Unrestricted feasible random'],loc='lower center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(.5,.005))
fig.canvas.draw();target=OUT/'04_Main_Figures_Editable'
for ext in ['svg','eps','pdf']:
    p=target/f'Fig2.{ext}';assert not p.exists();fig.savefig(p)
p=target/'Fig2.tiff';assert not p.exists();fig.savefig(p,dpi=600,pil_kwargs={'compression':'tiff_lzw'});fig.savefig(OUT/'audit/Fig2_preview.png',dpi=150)
plt.close(fig)
(OUT/'data_mapping/Fig2_source_manifest.json').write_text(json.dumps({'files':{k:{'path':v,'sha256':sha(R/v)} for k,v in paths.items()},'comparison': '9 scenario denominators; all feasible sets saturate within floor(0.1 M); fine-budget k=0..F','panel_map':{'a–c':'hash coarse budget by M, three releases','d–f':'hash integer budget by F, three releases','g':'feasible fraction of M across 9 scenarios','h':'recoverable direction count across 9 scenarios'}},indent=2))
print('Fig 2 generated; fine and coarse budget denominators verified')
