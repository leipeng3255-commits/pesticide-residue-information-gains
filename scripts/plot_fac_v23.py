"""Correct censoring terminology and integrate paired sensitivity in 40 panels."""
import json
from pathlib import Path
from matplotlib.text import Text
import plot_fac_v22 as base
from build_global_extension_audit import sha256, write_csv

base.OUT = base.ROOT/'figure_revision_v23_20261013'
ORIGINAL_FINISH = base.finish
PREFIX='scientific_revision_v23_20261013/'

def terms(t):
    for a,b in [('Non-all-ND resolution','Other finite resolution'),
                ('Strict / non-all-ND (%)','Strict / other finite (%)'),
                ('Both-all-ND / shared finite (%)','All censored / shared finite (%)'),
                ('All-ND on common support','All censored on shared keys'),
                ('All-ND vs minimum size','All censored vs minimum size'),
                ('All-ND / finite (%)','All censored / finite (%)'),
                ('Exact ND support vs size','Censor-limit support vs size'),
                ('Exact + ND / maskable (%)','Limit support / maskable (%)'),
                ('Exact\n+ ND','Exact\n+ limits'),('Exact\nno ND','Exact\nno limits'),
                ('Exact + ND','Exact + limits'),('Exact, no ND','Exact, no limits'),
                ('both-all-ND','both all censored'),('exact + ND','exact + limits'),
                ('exact without ND','exact without limits')]:t=t.replace(a,b)
    return t

def reset_panel(ax, letter, title):
    ax.clear()
    ax.text(-.22,1.25,letter,transform=ax.transAxes,fontsize=11,weight='bold',va='top')
    ax.text(-.10,1.25,title,transform=ax.transAxes,fontsize=9.1,va='top')
    ax.grid(alpha=.14,lw=.6);ax.set_axisbelow(True)

def replace_data(number,panel,rows,sources,transformation,denominator):
    assert sum(r['figure']==number and r['panel']==panel for r in base.LEDGER)==1
    base.LEDGER[:]=[r for r in base.LEDGER if (r['figure'],r['panel'])!=(number,panel)]
    base.save_panel(number,panel,rows,sources,transformation,denominator)

def finish(fig,number,footer):
    if number==3:
        # FixedFormatter recreates tick strings on draw; changing Text alone is insufficient.
        axis=fig.axes[2]
        axis.set_xticks(axis.get_xticks(),['Exact\n+ limits','Exact\nno limits','No exact\ncell'])
    if number==4:
        details=base.read(PREFIX+'tableS15d_uk_paired_relative_stress.csv')
        sums=base.read(PREFIX+'tableS15e_uk_paired_stress_summary.csv')
        d,h=fig.axes[3],fig.axes[7]
        reset_panel(d,'D','Width gain under matched stress')
        keys=sorted({tuple(r[k] for k in ('food','form','origin','chemical')) for r in details})
        for key in keys:
            rs=[r for r in details if tuple(r[k] for k in ('food','form','origin','chemical'))==key]
            d.plot([100*float(r['relative_error']) for r in rs],[float(r['width_reduction_pct']) for r in rs],color=base.GREY,lw=.9,marker='.',ms=3)
        x=[100*float(r['relative_error']) for r in sums]
        d.plot(x,[float(r['median_width_reduction_pct']) for r in sums],color=base.BLUE,marker='o',lw=1.8,ms=4,label='Median')
        d.set_xlim(-1,51);d.set_xticks([0,10,20,50]);d.set_ylim(-3,102);d.set_yticks([0,25,50,75,100])
        d.set_xlabel('Relative perturbation (%)');d.set_ylabel('Paired width reduction (%)')
        d.legend(loc='upper right',fontsize=8.6)
        reset_panel(h,'H','Directions under matched stress')
        h.plot(x,[int(r['n_summary_signed']) for r in sums],color=base.BLUE,marker='o',label='Summary',ms=4)
        h.plot(x,[int(r['n_linked_signed']) for r in sums],color=base.ORANGE,marker='s',label='Linked',ms=4)
        h.set_xlim(-1,51);h.set_xticks([0,10,20,50]);h.set_ylim(-.15,3.6);h.set_yticks([0,1,2,3])
        h.set_xlabel('Relative perturbation (%)');h.set_ylabel('Strict directions (of 9)')
        h.legend(loc='upper right',fontsize=8.6)
        replace_data(4,'D',details,[PREFIX+'tableS15d_uk_paired_relative_stress.csv'],
                     '100*(1-linked width/summary width), both representations under identical relative widening; blue line is median of all nine','Same nine admitted pairs at every scenario, including three unchanged widths')
        replace_data(4,'H',sums,[PREFIX+'tableS15e_uk_paired_stress_summary.csv'],
                     'Count strict directions after equally perturbing summary and linked representations','Nine admitted pairs at every scenario')
        footer='B: blue ○ = UK; orange □ = EC. C/E/H: blue = summary; orange = linked.\nD: grey = individual keys; blue = median of all nine. H: paired stress; censoring limits fixed.'
    if number==5:
        rows=base.read(PREFIX+'tableS15a_efsa_common_support_stress.csv')
        h=fig.axes[7];reset_panel(h,'H','Opposite directions under stress')
        configs=[('ST10A','K005A','ST10A','K018A'),('ST10A','K005A','ST20A','K005A'),('ST10A','K009A','ST20A','K005A')]
        grid=['0','0.05','0.10','0.20','0.50'];matrix=[]
        for config in configs:
            rs=[r for r in rows if tuple(r[k] for k in ('strategy_a','programme_a','strategy_b','programme_b'))==config]
            matrix.append([int(next(r for r in rs if r['relative_error']==g)['both_opposite']) for g in grid])
        values=base.np.array(matrix);base.heatmap(h,values,3)
        for i in range(3):
            for j in range(5):h.text(j,i,str(values[i,j]),ha='center',va='center',color='white' if values[i,j]>=2 else 'black',fontsize=8.6)
        h.set_yticks(range(3),['S1–S3','S1–S4','S2–S4']);h.set_xticks(range(5),['0','5','10','20','50'])
        h.set_xlabel('Relative perturbation (%)')
        replace_data(5,'H',rows,[PREFIX+'tableS15a_efsa_common_support_stress.csv'],
                     'Count shared keys whose two strict directions are opposite under the same quantified-value widening; three empty supports retained in CSV','755,943,984 shared finite keys; overlapping supports, not independent studies')
    for t in fig.findobj(Text):t.set_text(terms(t.get_text()))
    ORIGINAL_FINISH(fig,number,terms(footer))

def main():
    base.finish=finish
    base.main()
    assert all(json.loads((base.OUT/f'figure{n}_layout.json').read_text())['status']=='PASS' for n in range(1,6))
    manifest=base.OUT/'plot_manifest.json'
    q=json.loads(manifest.read_text());q['analysis_scope']='Terminology corrections and three panels from the prespecified post-hoc v23 paired sensitivity; no refitting or population inference.'
    q['v23_plot_code_sha256']=sha256(Path(__file__))
    manifest.write_text(json.dumps(q,indent=2))

def supplement2():
    """Preserve every S2 plotted value; correct the mixed-source censoring label."""
    import plot_fac_multipanel_v6 as old
    from matplotlib.ticker import PercentFormatter
    rows=base.read('visible_recoverability_20260930/budget_summary.csv')
    old.plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7.5,'legend.frameon':False,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','pdf.fonttype':42,'lines.linewidth':1.5,'lines.markersize':4})
    f,a=old.panels(2,3,[x+' domestic-first' for x in old.LABELS]+[x+' imported-first' for x in old.LABELS])
    series=[('previous_separation','Previous separation',old.C[1],'o'),('possible_separation','Feasible-first separation',old.C[0],'s'),('possible_random_mean','Feasible-first random','#333333','^')]
    for row,scenario in enumerate(('origin1_first','origin2_first')):
        for i,release in enumerate(old.RELEASES):
            data=sorted([r for r in rows if r['release']==release and r['scenario']==scenario],key=lambda r:float(r['budget_fraction']))
            for k,(key,name,color,marker) in enumerate(series):
                a[row,i].plot([float(r['budget_fraction']) for r in data],[float(r[key]) for r in data],color=color,marker=marker,label=name,linestyle='--' if k==1 else '-',markerfacecolor='none' if k==1 else color,markersize=6 if k==1 else 3.5)
            a[row,i].set_ylim(bottom=0);a[row,i].set_xticks([0,.5,1]);a[row,i].xaxis.set_major_formatter(PercentFormatter(1));a[row,i].set_xlabel('Bundles restored')
        a[row,0].set_ylabel('Additional determinations')
    f.legend(*a[0,0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.075),ncol=2)
    old.finish(f,base.OUT,'figureS2_masking_side','Mask the preferred side only if it contains left-censored results; otherwise use the opposite side.\nFeasible-first curves coincide; support-first versions give the same gains (Supplementary Table S7b).')
    assert json.loads((base.OUT/'figureS2_masking_side_layout.json').read_text())['status']=='PASS'
    print('S2 label and layout PASS')

if __name__=='__main__':
    import sys
    supplement2() if len(sys.argv)>1 and sys.argv[1]=='supplement2' else main()
