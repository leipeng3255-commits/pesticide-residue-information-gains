"""Rebuild S6/S7 by isolating the frozen v22/v23 plotting code and data."""
from figure_paths import DATA, BUILD
from pathlib import Path
import sys, csv, json,hashlib,shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.text import Text

ROOT=Path(__file__).resolve().parents[1]; OUT=BUILD; R=(DATA)
P=R/'figure_revision_v25_delivery_20261015';m=json.loads((P/'plot_manifest.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name,h in m['inputs_sha256'].items():assert sha(R/name)==h,name
for row in m['panels']:
    if int(row['figure']) in [3,4]: assert sha(P/row['file'])==row['sha256'],row['file']
sys.path.insert(0,str(ROOT/'scripts'))
import plot_fac_v23 as previous
base=previous.base
base.OUT=OUT/'audit/s6_s7_isolated_source';assert not base.OUT.exists();base.OUT.mkdir();(base.OUT/'source_data').mkdir()
base.LEDGER.clear();base.INPUTS.clear()

def panels(titles):
    plt.rcParams.update({'font.family':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':8,'svg.fonttype':'none','ps.fonttype':42,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65})
    fig=plt.figure(figsize=(174/25.4,220/25.4));gs=fig.add_gridspec(4,2,left=.17,right=.98,top=.975,bottom=.07,hspace=.78,wspace=.58);axes=[fig.add_subplot(gs[i//2,i%2]) for i in range(8)]
    for i,ax in enumerate(axes):ax.text(-.29,1.12,chr(97+i),transform=ax.transAxes,fontsize=12,fontweight='bold',va='top');ax.set_axisbelow(True)
    return fig,axes
base.panels=panels
def reset_panel(ax,letter,title):
    ax.clear();ax.text(-.29,1.12,letter.lower(),transform=ax.transAxes,fontsize=12,fontweight='bold',va='top');ax.set_axisbelow(True)
previous.reset_panel=reset_panel

def finish(fig,number,footer):
    if number==3:
        for ax in fig.axes:
            for axis in [ax.xaxis, ax.yaxis]:
                labs = axis.get_ticklabels()
                if any('EFSA V2' in t.get_text() for t in labs):
                    axis.set_ticklabels([t.get_text().replace('EFSA V2', 'EFSA 2024') for t in labs])
        for t in fig.findobj(Text):
            s = t.get_text()
            s = s.replace('Maskable comparisons (%)', 'Testable comparisons (%)')
            s = s.replace('Recoverable / maskable (%)', 'Recoverable / testable (%)')
            s = s.replace('Limit support / maskable (%)', 'Prior-year limits / testable (%)')
            s = s.replace('All censored / finite (%)', 'All non-detect / finite (%)')
            s = s.replace('Coarser', 'Broader')
            t.set_text(s)
    if number==4:
        fig.axes[5].set_xlabel('Origin-linked');fig.axes[5].set_ylabel('Table a only')
        for ax in fig.axes:
            for axis in [ax.xaxis,ax.yaxis]:
                labs=axis.get_ticklabels()
                if any('Summary' in t.get_text() or 'summary' in t.get_text() for t in labs):axis.set_ticklabels([t.get_text().replace('Summary','Table a').replace('summary','Table a') for t in labs])
        for t in fig.findobj(Text):t.set_text(t.get_text().replace('Summary','Table a').replace('summary','Table a').replace('New broccoli sign: stress','Broccoli direction: stress').replace('Before / after difference bounds','Table a / linked bounds').replace('UK − EC sample mean (mg/kg)','UK − EC mean difference (mg kg$^{-1}$)').replace('mg/kg','mg kg$^{-1}$'))
        fig.axes[0].set_yticks([0,1,2],['Not listed\nin both','Below n=10','Included'])
        for t in fig.findobj(Text):
            s = t.get_text()
            s = s.replace('Relative perturbation (%)', 'Relative widening (%)')
            s = s.replace('Strict directions (of 9)', 'Resolved directions (of 9)')
            t.set_text(s)
    if number in [3,4]:
        name='FigS6' if number==3 else 'FigS7';target=OUT/'05_Supplementary_Figures_Editable';fig.canvas.draw()
        for ext in ['svg','eps','pdf']:
            p=target/f'{name}.{ext}';assert not p.exists();fig.savefig(p)
        p=target/f'{name}.tiff';assert not p.exists();fig.savefig(p,dpi=600,pil_kwargs={'compression':'tiff_lzw'});fig.savefig(OUT/'audit'/f'{name}_preview.png',dpi=150)
    plt.close(fig)
previous.ORIGINAL_FINISH=finish;base.finish=previous.finish
base.main()
records=[q for q in base.LEDGER if q['figure'] in [3,4]]
assert len(records)==16
for row in records:
    src=base.OUT/row['file'];dst=OUT/'data_mapping'/('S6_' if row['figure']==3 else 'S7_')/Path(row['file']).name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);assert sha(src)==row['sha256']
(OUT/'data_mapping/FigS6_S7_source_manifest.json').write_text(json.dumps({'panel_records':records,'original_manifest_sha256':sha(P/'plot_manifest.json'),'original_input_hashes':m['inputs_sha256'],'note':'Re-expression of frozen data; labels corrected to Table a baseline; no refitting.'},indent=2))
print('Fig S6 and S7 generated from the frozen per-panel plotting logic')
