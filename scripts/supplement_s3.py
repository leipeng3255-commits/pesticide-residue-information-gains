"""Redraw UK Table-a-only sensitivity from archived results."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv,json,hashlib,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
ROOT=Path(__file__).resolve().parents[1];OUT=BUILD;R=(DATA);files=[R/'real_release_extension_20261008_v2/uk_comparisons.csv',R/'release_validation_20261008/uk_sensitivity.csv',R/'release_validation_20261008/uk_relative_tipping_points.csv']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
receipt=json.loads((R/'release_validation_figures_20261008/source_hashes.json').read_text())
for p in files:
    assert sha(p)==receipt[str(p.relative_to(R))];t=OUT/'data_mapping'/('Supp_'+p.name)
    if not t.exists():shutil.copyfile(p,t)
    assert sha(t)==sha(p)
ps=[r for r in read(files[0]) if r['status']=='PASS'];rs=[r for r in read(files[1]) if r['new_direction_from_linkage']=='True'];ts=read(files[2]);assert [len(ps),len(rs),len(ts)]==[9,7,3]
plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig=plt.figure(figsize=(174/25.4,190/25.4));gs=fig.add_gridspec(3,1,left=.34,right=.98,top=.97,bottom=.08,height_ratios=[1.2,1,.65],hspace=.85);a,b,c=[fig.add_subplot(gs[i]) for i in range(3)]
for i,ax in enumerate([a,b,c]):ax.text(-.45,1.09,chr(97+i),transform=ax.transAxes,fontsize=12,fontweight='bold',va='top')
food=lambda s:s.split('(')[0].replace('Peppers','Pepper')
labels=[food(r['food'])+': '+r['chemical'].replace(' (sum)','').replace(' (partial sum)','*') for r in ps];values=[100*float(r['width_reduction']) for r in ps]
bars=a.barh(range(9),values,color='#0072B2',height=.55,edgecolor='black',linewidth=.4)
for bar,record in zip(bars,ps):
    if record['food'].startswith('Broccoli') and 'spirotetramat' in record['chemical'].lower():bar.set_hatch('//');bar.set_color('#D55E00');bar.set_edgecolor('black')
a.set(yticks=range(9),yticklabels=labels,xlim=(0,110),xticks=[0,25,50,75,100],xlabel='Width reduction vs Table a (%)');a.invert_yaxis()
for i,v in enumerate(values):a.text(v+1.2,i,f'{v:.1f}',va='center',fontsize=8)
modes=['Reported points','Uniform ±0.005 mg kg$^{-1}$','Half last displayed digit','Quantified values ±5%','Quantified values ±10%','Quantified values ±20%','Quantified values ±50%']
for i,r in enumerate(rs):
    lo,hi=float(r['lower']),float(r['upper']);col='#0072B2' if int(r['direction']) else '#D55E00';b.plot([lo,hi],[i,i],color=col,lw=1.3,ls='-' if int(r['direction']) else '--',marker='|' if int(r['direction']) else 'o',ms=4)
b.axvline(0,color='#555555',ls=':',lw=.7);b.set(yticks=range(7),yticklabels=modes,xlim=(-.014,.034),xticks=[-.01,0,.01,.02,.03],xlabel='UK − EC difference (mg kg$^{-1}$)');b.invert_yaxis()
for i,r in enumerate(ts):
    v=100*float(r['relative_error_tipping_fraction']);isbroc=r['food'].startswith('Broccoli');c.barh(i,v,color='#D55E00' if isbroc else '#0072B2',height=.48,hatch='//' if isbroc else '',edgecolor='black',linewidth=.4);c.text(v+1.2,i,f'{v:.1f}%',va='center',fontsize=8)
c.set(yticks=range(3),yticklabels=[food(r['food'])+': '+r['chemical'].replace(' (sum)','').replace(' (partial sum)','*') for r in ts],xlim=(0,105),xlabel='Widening to cross zero (%)');c.invert_yaxis()
target=OUT/'05_Supplementary_Figures_Editable'
for ext in ['svg','eps','pdf']:
    p=target/f'FigS3.{ext}';assert not p.exists();fig.savefig(p)
p=target/'FigS3.tiff';assert not p.exists();fig.savefig(p,dpi=600,pil_kwargs={'compression':'tiff_lzw'});fig.savefig(OUT/'audit/FigS3_preview.png',dpi=150);plt.close(fig)
(OUT/'data_mapping/FigS3_source_manifest.json').write_text(json.dumps({'sources':{str(p.relative_to(R)):sha(p) for p in files},'status_counts':[len(ps),len(rs),len(ts)],'baseline':'Table a only; separate candidate universe from Fig3'},indent=2));print('Fig S3 generated')
