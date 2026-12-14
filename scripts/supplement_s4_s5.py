"""Rebuild S4 and S5 from preserved concentration-stress and integer-budget tables."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv,json,hashlib,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
ROOT=Path(__file__).resolve().parents[1];OUT=BUILD;R=(DATA)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
fine=R/'fine_budget_v24_20261013_ties/tableS16b_all_integer_budgets.csv';fine_receipt=json.loads((R/'figure_fine_budget_v24_20261013/plot_receipt.json').read_text());assert sha(fine)==fine_receipt['source_sha256']
src=R/'quantified_value_stress_20261009';fs=[src/'fixed_scenario_summary.csv']+[src/(r+'_baseline_signed_tipping.csv') for r in ['PDP2023','PDP2024','EFSA2024V2']]
receipt=json.loads((R/'figure_revision_v23_20261013/source_hashes_S4.json').read_text());assert all(sha(p)==receipt[str(p.relative_to(R))] for p in fs)
for p in [fine]+fs:
    t=OUT/'data_mapping'/('Supp_'+p.name)
    if not t.exists():shutil.copyfile(p,t)
    assert sha(t)==sha(p)
plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
target=OUT/'05_Supplementary_Figures_Editable'
def save(fig,name):
    for ext in ['svg','eps','pdf']:
        p=target/f'{name}.{ext}';assert not p.exists();fig.savefig(p)
    p=target/f'{name}.tiff';assert not p.exists();fig.savefig(p,dpi=600,pil_kwargs={'compression':'tiff_lzw'});fig.savefig(OUT/'audit'/f'{name}_preview.png',dpi=150);plt.close(fig)
colors=['#0072B2','#D55E00','#009E73'];marks=['o','s','^'];styles=['-','--',':'];releases=['PDP2023','PDP2024','EFSA2024V2']; labels=['PDP 2023','PDP 2024','EFSA 2024'];rows=read(fs[0]);fig,axes=plt.subplots(3,1,figsize=(174/25.4,190/25.4));fig.subplots_adjust(left=.16,right=.97,top=.97,bottom=.08,hspace=.65)
for i,a in enumerate(axes):a.text(-.13,1.09,chr(97+i),transform=a.transAxes,fontsize=12,fontweight='bold',va='top')
for release,label,col,mark,style,p in zip(releases,labels,colors,marks,styles,fs[1:]):
    rs=[r for r in rows if r['release']==release];rs.sort(key=lambda q:float(q['relative_error']));xx=[100*float(r['relative_error']) for r in rs]
    for ax,key in zip(axes[:2],['finite_resolution_pct','finite_baseline_retention_pct']):ax.plot(xx,[float(r[key]) for r in rs],color=col,marker=mark,ls=style,ms=4,label=label)
    tips=sorted(100*float(r['critical_relative_error']) for r in read(p) if r['reference_type']=='finite');assert len(tips)==int(rs[0]['baseline_finite_signed']) and max(tips)<=100
    axes[2].step([0]+tips+[100],[0]+[100*(i+1)/len(tips) for i in range(len(tips))]+[100],where='post',color=col,ls=style,label=label)
axes[0].set(ylabel='Resolved / finite (%)',ylim=(0,1.6));axes[1].set(ylabel='Original directions retained (%)',ylim=(0,105));axes[2].set(ylabel='Original directions lost (%)',ylim=(0,105),xlim=(0,100),xlabel='Relative widening threshold (%)')
for ax in axes[:2]:ax.set(xlim=(-1,51),xticks=[0,5,10,20,50],xlabel='Relative widening (%)')
axes[0].legend(frameon=False,loc='upper right');save(fig,'FigS4')

# Alternative S5 is drawn by figure_s5.py.
(OUT/'data_mapping/FigS4_S5_source_manifest.json').write_text(json.dumps({'sources':{str(p.relative_to(R)):sha(p) for p in [fine]+fs},'S4_finite_signed_counts':[55,53,490],'S5':'redrawn separately from six alternative scenarios'},indent=2));print('Fig S4 generated; alternative Fig S5 is drawn separately')
