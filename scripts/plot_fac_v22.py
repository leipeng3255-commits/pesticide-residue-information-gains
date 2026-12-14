"""Five eight-panel quantitative figures from verified CSVs; no refitting."""
import csv
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.text import Text
from matplotlib.ticker import PercentFormatter, MaxNLocator, NullLocator
from build_global_extension_audit import PROJECT, load_paths, sha256, write_csv

ROOT = load_paths()['plant_trade_outputs_root']
OUT = ROOT / 'figure_upgrade_v22_20261013'
RELEASES = ['PDP2023', 'PDP2024', 'EFSA2024V2']
LABELS = ['PDP 2023', 'PDP 2024', 'EFSA V2']
BLUE, ORANGE, GREEN, GREY, PURPLE = '#0072B2', '#D55E00', '#009E73', '#B7C1C8', '#CC79A7'
COLORS = [BLUE, ORANGE, GREEN]
LEDGER, INPUTS = [], {}


def read(relative):
    path = ROOT / relative
    INPUTS[relative] = sha256(path)
    with path.open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def val(row, key):
    return float(row[key])


def save_panel(fig, panel, rows, sources, transformation, denominator):
    name = f'figure{fig}{panel}.csv'
    write_csv(OUT / 'source_data' / name, rows)
    LEDGER.append(dict(figure=fig, panel=panel, file='source_data/'+name,
                       sources=sources, transformation=transformation,
                       denominator=denominator, sha256=sha256(OUT/'source_data'/name)))


def panels(titles):
    fig = plt.figure(figsize=(7.2, 9.6))
    axes = []
    for i, title in enumerate(titles):
        row, col = divmod(i, 2)
        ax = fig.add_axes([.135 + .50*col, .805 - .230*row, .325, .142])
        ax.text(-.22, 1.25, chr(65+i), transform=ax.transAxes, fontsize=11,
                weight='bold', va='top')
        ax.text(-.10, 1.25, title, transform=ax.transAxes, fontsize=9.1, va='top')
        ax.grid(axis='x', alpha=.14, lw=.6)
        ax.set_axisbelow(True)
        axes.append(ax)
    return fig, axes


def dotbars(ax, values, labels=LABELS, color=BLUE, maximum=None, fmt='.2f'):
    y = np.arange(len(values))
    ax.hlines(y, 0, values, color=color, lw=1.2)
    ax.scatter(values, y, s=22, color=color, zorder=3)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    top = maximum if maximum is not None else max(values)*1.25
    ax.set_xlim(0, top or 1)
    for yy, vv in zip(y, values):
        ax.text(vv+top*.035, yy, format(vv, fmt), va='center', fontsize=8.6)


def pairdots(ax, rows, keya, keyb, labels, xlabel, limits=None, fmt='.1f'):
    for i, row in enumerate(rows):
        va, vb = val(row, keya), val(row, keyb)
        ax.plot([va,vb], [i,i], color=GREY, lw=1.4)
        ax.plot(va, i, 'o', color=BLUE, ms=4)
        ax.plot(vb, i, 's', color=ORANGE, ms=4, mfc='none')
    ax.set_yticks(range(len(rows)), labels)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    if limits: ax.set_xlim(*limits)


def heatmap(ax, matrix, maximum):
    rows, cols = matrix.shape
    ax.pcolormesh(np.arange(cols+1)-.5, np.arange(rows+1)-.5,
                  np.ma.masked_invalid(matrix), cmap='Blues', vmin=0,
                  vmax=maximum, linewidth=.7, edgecolors='white', rasterized=False)
    ax.set_xlim(-.5, cols-.5)
    ax.set_ylim(rows-.5, -.5)
    ax.grid(False)


def finish(fig, number, footer):
    fig.text(.50, .008, footer, ha='center', va='bottom', fontsize=8.6)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    w, h = fig.canvas.get_width_height()
    undrawn = set()
    for ax in fig.axes:
        for axis, limits in [(ax.xaxis,ax.get_xlim()),(ax.yaxis,ax.get_ylim())]:
            lo, hi = sorted(limits)
            for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                if not lo <= tick.get_loc() <= hi:
                    undrawn.update([id(tick.label1),id(tick.label2)])
    texts, issues = [], []
    for text in fig.findobj(Text):
        if not text.get_visible() or not text.get_text().strip() or id(text) in undrawn:
            continue
        box = text.get_window_extent(renderer)
        if box.width <= 0 or box.height <= 0: continue
        if min(box.x0,box.y0) < -1 or box.x1 > w+1 or box.y1 > h+1:
            issues.append(dict(kind='outside_canvas',text=text.get_text()))
        texts.append((text.get_text(),box))
    for i,(tx,box) in enumerate(texts):
        for other,b in texts[i+1:]:
            if min(box.x1,b.x1)-max(box.x0,b.x0)>1 and min(box.y1,b.y1)-max(box.y0,b.y0)>1:
                issues.append(dict(kind='text_overlap',texts=[tx,other]))
    minfont = min(t.get_fontsize() for t in fig.findobj(Text) if t.get_text().strip())
    report = dict(status='PASS' if not issues else 'NEEDS_REVIEW', issues=issues,
                  master_size_inches=[7.2,9.6], minimum_master_font_pt=minfont,
                  minimum_font_at_6_4_inches=minfont*6.4/7.2, panels=8)
    (OUT/f'figure{number}_layout.json').write_text(json.dumps(report,indent=2))
    for ext,dpi in [('svg',300),('pdf',300),('png',300),('tiff',600)]:
        kw={'dpi':dpi}
        if ext=='tiff': kw['pil_kwargs']={'compression':'tiff_lzw'}
        fig.savefig(OUT/f'figure{number}.{ext}',**kw)
    tree = ET.parse(OUT/f'figure{number}.svg')
    assert len(tree.findall('.//{http://www.w3.org/2000/svg}text')) > 30
    assert not tree.findall('.//{http://www.w3.org/2000/svg}image')
    plt.close(fig)
    print(f'Figure {number}: {report["status"]}; {len(issues)} layout flags', flush=True)


def main():
    subprocess.run([sys.executable,str(PROJECT/'05_code/utilities/check_paths.py')],
                   check=True,stdout=subprocess.DEVNULL)
    OUT.mkdir(exist_ok=True)
    (OUT/'source_data').mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.6,
        'axes.labelsize':8.6,'axes.titlesize':9.1,'xtick.labelsize':8.6,
        'ytick.labelsize':8.6,'legend.fontsize':8.6,'legend.frameon':False,
        'axes.spines.top':False,'axes.spines.right':False,
        'svg.fonttype':'none','pdf.fonttype':42,'lines.linewidth':1.4,
        'lines.markersize':4,'axes.unicode_minus':True})
    ds='grilling_sensitivity_20260930/denominators.csv'
    ss='grilling_sensitivity_20260930/support_mechanisms.csv'
    vs='visible_recoverability_20260930/denominators.csv'
    bs='visible_recoverability_20260930/budget_summary.csv'
    qs='quantified_value_stress_20261009/fixed_scenario_summary.csv'
    den, support, sides, budget, stress = [read(x) for x in [ds,ss,vs,bs,qs]]
    primary = [next(x for x in den if x['release']==r and x['min_n']=='10') for r in RELEASES]
    stress0 = [next(x for x in stress if x['release']==r and val(x,'relative_error')==0) for r in RELEASES]
    x=np.arange(3)
    # 1 — source denominators and direction information.
    f,a=panels(['Comparison universes','Finite-pair composition','All-finite resolution',
                'Non-all-ND resolution','Finite strict directions','Finite / open strict counts',
                'Minimum-size sensitivity','Masking recovery ceiling'])
    for k,col,marker in [('eligible',BLUE,'o'),('finite',ORANGE,'s'),('maskable',GREEN,'^')]:
        a[0].plot([val(r,k) for r in primary],x+(0 if k=='eligible' else .12 if k=='finite' else -.12),
                  ls='none',marker=marker,color=col,label=k.capitalize())
    a[0].set_xscale('log');a[0].set_yticks(x,LABELS);a[0].invert_yaxis()
    a[0].set_xlim(3500,45000);a[0].set_xticks([5000,10000,30000],['5k','10k','30k'])
    a[0].xaxis.set_minor_locator(NullLocator())
    a[0].set_xlabel('Pair count (log scale)');a[0].legend(loc='upper right')
    save_panel(1,'A',primary,[ds],'Select min_n=10; plot eligible, finite and maskable counts','Each source-specific comparison universe')
    composition=[]
    for r in primary:
        n=val(r,'finite');nd=val(r,'both_all_nd');signed=val(r,'finite_determinate')
        composition.append(dict(release=r['release'],finite=int(n),both_all_nd=int(nd),
            other_indeterminate=int(n-nd-signed),strict=int(signed),
            all_nd_pct=100*nd/n,other_pct=100*(n-nd-signed)/n,strict_pct=100*signed/n,
            non_all_nd=int(n-nd),conditional_pct=100*signed/(n-nd)))
    left=np.zeros(3)
    for key,col,hatch in [('all_nd_pct',GREY,''),('other_pct','#E69F00','//'),('strict_pct',BLUE,'')]:
        yy=[r[key] for r in composition];a[1].barh(x,yy,left=left,color=col,hatch=hatch,height=.50);left+=yy
    assert np.allclose(left,100)
    a[1].set_yticks(x,LABELS);a[1].invert_yaxis();a[1].set_xlim(0,100)
    a[1].set_xlabel('Finite comparisons (%)')
    save_panel(1,'B',composition,[ds],'Disjoint partition finite = both-all-ND + other indeterminate + strict','Finite comparisons per source')
    dotbars(a[2],[r['strict_pct'] for r in composition],maximum=1.95)
    a[2].set_xlabel('Strict / finite (%)')
    save_panel(1,'C',composition,[ds],'100 * finite_determinate / finite','4133, 4212, 36011 finite pairs')
    dotbars(a[3],[r['conditional_pct'] for r in composition],maximum=28)
    a[3].set_xlabel('Strict / non-all-ND (%)')
    save_panel(1,'D',composition,[ds],'100 * finite_determinate / (finite - both_all_nd); diagnostic only','414, 448, 2125 non-all-ND pairs; does not replace full denominator')
    for i,r in enumerate(stress0):
        a[4].barh(i,-val(r,'finite_negative'),color=BLUE,height=.5)
        a[4].barh(i,val(r,'finite_positive'),color=ORANGE,height=.5)
    a[4].axvline(0,color='#555555',lw=.7);a[4].set_yticks(x,LABELS);a[4].invert_yaxis()
    a[4].set_xlabel('− direction  ←  count  →  + direction')
    save_panel(1,'E',stress0,[qs],'Select r=0; display counts left/right of zero by sign, not negative frequencies','Finite-reference comparisons, separately by source')
    for offset,key,col,mark in [(-.10,'baseline_finite_signed',BLUE,'o'),(.10,'baseline_open_signed',ORANGE,'s')]:
        a[5].plot([val(r,key) for r in stress0],x+offset,ls='none',marker=mark,color=col,label=key.split('_')[1].capitalize())
    a[5].set_xlim(-10,540);a[5].set_yticks(x,LABELS);a[5].invert_yaxis()
    a[5].set_xlabel('Strict direction count');a[5].legend(loc='upper right')
    save_panel(1,'F',stress0,[qs],'Select r=0; do not merge finite and genuinely open strict signs','Finite: 4133/4212/36011; open: 295/263/371')
    for i,r in enumerate(RELEASES):
        rs=sorted([x for x in den if x['release']==r],key=lambda x:val(x,'min_n'))
        a[6].plot([val(x,'min_n') for x in rs],[100*val(x,'finite_determinate')/val(x,'finite') for x in rs],marker=['o','s','^'][i],color=COLORS[i],label=LABELS[i])
    a[6].axvline(10,color='#555555',lw=.8,ls=':');a[6].set_xticks([5,10,20]);a[6].set_ylim(1.15,1.65)
    a[6].set_xlabel('Minimum observations per origin');a[6].set_ylabel('Strict / finite (%)')
    save_panel(1,'G',den,[ds],'For each fixed n=5,10,20 calculate 100*finite_determinate/finite','Separate release/threshold finite counts in CSV; same samples, no independent replications')
    a[7].barh(x,[val(r,'initial_determinate') for r in primary],color=BLUE,height=.5)
    a[7].barh(x,[val(r,'recoverable') for r in primary],left=[val(r,'initial_determinate') for r in primary],color=ORANGE,hatch='//',height=.5)
    a[7].set_yticks(x,LABELS);a[7].invert_yaxis();a[7].set_xlabel('Visible + recoverable directions')
    save_panel(1,'H',primary,[ds],'Stack determinate after masking plus additional recoverable signs','Maskable pairs: 4133,4212,36010; EFSA has one non-maskable finite strict pair')
    finish(f,1,'B: grey = both-all-ND; hatched = other indeterminate; blue = strict. E: domestic − imported.\nG: blue ○ PDP 2023, orange □ PDP 2024, green △ EFSA. H: blue = visible; hatched = recoverable.')

    # 2 — equal-information recovery and intervention dependence.
    f,a=panels(['PDP 2023: restoration','PDP 2024: restoration','EFSA V2: restoration',
                'PDP 2023: fair difference','PDP 2024: fair difference','EFSA V2: fair difference',
                'Visible feasible fraction','Conditional recovery ceilings'])
    for i,release in enumerate(RELEASES):
        rows=sorted([r for r in budget if r['release']==release and r['scenario']=='hash'],key=lambda r:val(r,'budget_fraction'))
        xx=[100*val(r,'budget_fraction') for r in rows];random=np.array([val(r,'possible_random_mean') for r in rows])
        ceiling=val(primary[i],'recoverable')
        a[i].axhline(ceiling,color='#555555',lw=.8,ls=':')
        for key,col,marker,name in [('previous_separation',ORANGE,'o','Previous'),('possible_separation',BLUE,'s','Feasible score'),('possible_random_mean','#333333','^','Feasible random')]:
            yy=np.array([val(r,key) for r in rows])
            a[i].plot(xx,yy,color=col,marker=marker,mfc='none' if marker=='s' else col,ms=5 if marker=='s' else 3.5,label=name)
            if key!='possible_random_mean':a[i+3].plot(xx,yy-random,color=col,marker=marker,mfc='none' if marker=='s' else col)
        for ax in [a[i],a[i+3]]:ax.set_xticks([0,10,50,100]);ax.set_xlabel('Bundles restored (%)')
        a[i].set_ylim(bottom=0);a[i+3].axhline(0,color='#555555',lw=.8,ls=':')
        a[i].set_ylabel('Additional strict directions');a[i+3].set_ylabel('Gain − feasible random')
        assert all(val(r,'possible_random_min')==val(r,'possible_random_max')==val(r,'possible_random_mean') for r in rows)
        save_panel(2,chr(65+i),rows,[bs],'Hash intervention; compare previous, feasible-first score and random means at identical budgets','All maskable pairs retained in budget; no fine-budget inference')
        save_panel(2,chr(68+i),[r|{'previous_minus_random':val(r,'previous_separation')-val(r,'possible_random_mean'),'feasible_minus_random':val(r,'possible_separation')-val(r,'possible_random_mean')} for r in rows],[bs],'Algebraic policy gain minus feasible-first random mean','Same maskable-pair budget and visible information; not a significance test')
    scenarios=['hash','origin1_first','origin2_first'];short=['Hash','Domestic','Imported']
    for j,scenario in enumerate(scenarios):
        rows=[next(x for x in sides if x['release']==r and x['scenario']==scenario) for r in RELEASES]
        y=x+(j-1)*.16
        a[6].plot([100*val(r,'visible_possible')/val(r,'maskable') for r in rows],y,ls='none',marker=['o','s','^'][j],color=COLORS[j],label=short[j])
    a[6].axvline(10,color='#555555',ls=':',lw=.8);a[6].set_xlim(0,11);a[6].set_yticks(x,LABELS);a[6].invert_yaxis()
    a[6].set_xlabel('Feasible / maskable (%)')
    matrix=np.array([[val(next(x for x in sides if x['release']==r and x['scenario']==s),'recoverable') for s in scenarios] for r in RELEASES])
    heatmap(a[7],matrix,350)
    a[7].set_xticks(range(3),short);a[7].set_yticks(range(3),LABELS);a[7].grid(False)
    for (i,j),value in np.ndenumerate(matrix):a[7].text(j,i,f'{value:.0f}',ha='center',va='center',color='white' if value>210 else '#222222')
    save_panel(2,'G',[r|{'visible_feasible_pct':100*val(r,'visible_possible')/val(r,'maskable')} for r in sides],[vs],'100 * visible_possible / maskable, all nine intervention/source cells','Maskable counts; screening uses no hidden upper limits')
    save_panel(2,'H',sides,[vs],'Recoverable direction counts by source and masked-side intervention','Same samples; three interventions not independent studies')
    finish(f,2,'A–F: orange ○ previous, blue open □ feasible score, black △ feasible random; dotted = ceiling / zero.\nG: blue ○ hash, orange □ domestic-first, green △ imported-first. H: numbers are counts, not safety scores.')

    # 3 — support mechanisms and prespecified threshold sensitivities.
    reasons=['MATCHED_WITH_ND','MATCHED_NO_ND','NO_EXACT_CELL'];names=['Exact + ND','Exact, no ND','No exact cell']
    categories=[[next(x for x in support if x['release']==r and x['min_n']=='10' and x['support_reason']==reason) for reason in reasons] for r in RELEASES]
    for i,rs in enumerate(categories):
        assert sum(val(r,'pairs') for r in rs)==val(primary[i],'maskable')
        assert sum(val(r,'recoverable') for r in rs)==val(primary[i],'recoverable')
    f,a=panels(['Historical-support composition','Recovery by historical support','Category-conditional recovery',
                'Unmatched EFSA: availability','Unmatched EFSA: recoveries','Recovery vs minimum size',
                'All-ND vs minimum size','Exact ND support vs size'])
    for ax,key,percent in [(a[0],'pairs',True),(a[1],'recoverable',False)]:
        left=np.zeros(3)
        for j,(col,hatch) in enumerate([(BLUE,''),(PURPLE,'..'),(ORANGE,'//')]):
            vals=np.array([val(rs[j],key) for rs in categories])
            if percent:vals=100*vals/np.array([val(r,'maskable') for r in primary])
            ax.barh(x,vals,left=left,color=col,hatch=hatch,height=.50);left+=vals
        ax.set_yticks(x,LABELS);ax.invert_yaxis()
        ax.set_xlabel('Maskable comparisons (%)' if percent else 'Recoverable directions')
    save_panel(3,'A',[r for rs in categories for r in rs],[ss,ds],'100*category pairs/maskable; three mutually exclusive historical-support classes','Maskable counts per source at n=10')
    save_panel(3,'B',[r for rs in categories for r in rs],[ss],'Category recoverable counts; no conditioning on observed success for eligibility','All maskable pairs; bars sum to conditional ceiling')
    conditional=[];mat=np.full((3,3),np.nan)
    for i,rs in enumerate(categories):
        for j,r in enumerate(rs):
            rate=100*val(r,'recoverable')/val(r,'pairs') if val(r,'pairs') else None
            conditional.append(r|{'conditional_recovery_pct':rate})
            if rate is not None:mat[i,j]=rate
    heatmap(a[2],mat,15)
    a[2].set_xticks(range(3),['Exact\n+ ND','Exact\nno ND','No exact\ncell']);a[2].set_yticks(x,LABELS);a[2].grid(False)
    for i in range(3):
        for j in range(3):a[2].text(j,i,'NA' if np.isnan(mat[i,j]) else f'{mat[i,j]:.2f}',ha='center',va='center',color='white' if mat[i,j]>9 else '#222222')
    save_panel(3,'C',conditional,[ss],'100*recoverable/pairs within each support class; empty class is NA, not 0','Each category-specific pair count, not all finite comparisons')
    unmatched=categories[2][2]
    for ax,key,coarse in [(a[3],'pairs','coarser_history_pairs'),(a[4],'recoverable','coarser_history_recoverable')]:
        vals=[val(unmatched,coarse),val(unmatched,key)-val(unmatched,coarse)]
        dotbars(ax,vals,['Coarser','No match'],fmt='.0f');ax.set_xlabel('Unmatched pair count' if key=='pairs' else 'Unmatched recoverable count')
    save_panel(3,'D',[unmatched|{'no_coarser_pairs':val(unmatched,'pairs')-val(unmatched,'coarser_history_pairs')}],[ss],'Partition EFSA no-exact-cell pairs into specified coarser match and none','15229 unmatched EFSA pairs; descriptors not relaxed for analysis')
    save_panel(3,'E',[unmatched|{'no_coarser_recovery':val(unmatched,'recoverable')-val(unmatched,'coarser_history_recoverable')}],[ss],'Partition no-exact-cell recoverable directions into coarser match and none','116 recoverable unmatched EFSA pairs; one additional exact-no-ND recovery separate')
    threshold=[]
    for i,release in enumerate(RELEASES):
        rs=sorted([r for r in den if r['release']==release],key=lambda r:val(r,'min_n'))
        rr=[]
        for r in rs:
            s=next(t for t in support if t['release']==release and t['min_n']==r['min_n'] and t['support_reason']=='MATCHED_WITH_ND')
            rr.append(r|{'recovery_pct':100*val(r,'recoverable')/val(r,'maskable'),
                        'all_nd_pct':100*val(r,'both_all_nd')/val(r,'finite'),
                        'exact_nd_pct':100*val(s,'pairs')/val(r,'maskable')})
        threshold+=rr
        for ax,key in [(a[5],'recovery_pct'),(a[6],'all_nd_pct'),(a[7],'exact_nd_pct')]:
            ax.plot([val(r,'min_n') for r in rr],[val(r,key) for r in rr],marker=['o','s','^'][i],color=COLORS[i])
            ax.axvline(10,color='#555555',lw=.6,ls=':');ax.set_xticks([5,10,20]);ax.set_xlabel('Minimum observations per origin')
    a[5].set_ylabel('Recoverable / maskable (%)');a[6].set_ylabel('All-ND / finite (%)');a[7].set_ylabel('Exact + ND / maskable (%)')
    for panel,key,denominator in [('F','recovery_pct','Maskable pairs at each threshold'),('G','all_nd_pct','Finite pairs at each threshold'),('H','exact_nd_pct','Maskable pairs at each threshold')]:
        save_panel(3,panel,threshold,[ds,ss],f'Plot {key} at prespecified n=5,10,20; primary n=10',denominator+'; same samples, no repeated-study inference')
    finish(f,3,'A–B: blue = exact + ND, purple dotted = exact without ND, orange hatched = no exact cell.\nF–H: blue ○ PDP 2023, orange □ PDP 2024, green △ EFSA. Coarser matches are diagnostic, not permission to pool.')

    # 4 — actual linkage gains, not a synthetic population.
    us='real_release_extension_20261008_v2/uk_comparisons.csv';es='release_validation_20261008/uk_sensitivity.csv';ts='release_validation_20261008/uk_relative_tipping_points.csv'
    ukall,errors,tips=[read(s) for s in [us,es,ts]]
    uk=[r|{'key':f'K{i+1}'} for i,r in enumerate([r for r in ukall if r['status']=='PASS'])]
    assert len(uk)==9
    ukwidth=[r|{'table_width':val(r,'table_a_upper')-val(r,'table_a_lower'),
                'linked_width':val(r,'linked_upper')-val(r,'linked_lower'),
                'reduction_pct':100*val(r,'width_reduction')} for r in uk]
    for r in ukwidth:assert np.isclose(1-r['linked_width']/r['table_width'],val(r,'width_reduction'))
    f,a=panels(['Admission of released candidates','Admitted origin-group sizes','Difference-bound width','Observed width reduction',
                'Before / after difference bounds','Strict-direction transitions','New broccoli sign: stress','Three sign-loss thresholds'])
    counts=Counter(r['status'] for r in ukall)
    assert counts['PASS']==9 and sorted(counts.values())==[5,9,142]
    dotbars(a[0],[142,5,9],['Not listed\nin both','Below n≥10','Admitted'],maximum=175,fmt='.0f')
    a[0].set_xlabel('Candidate comparisons (N=156)')
    save_panel(4,'A',[{'status':k,'count':v} for k,v in counts.items()],[us],'Count exhaustive mutually exclusive candidate admission statuses','156 candidate form/analyte/import-stratum comparisons, not independent studies')
    pairdots(a[1],uk,'n_uk','n_import',[r['key'] for r in uk],'Observations per origin',limits=(0,80))
    save_panel(4,'B',uk,[us],'Plot n_uk and n_import separately for each admitted native definition','Nine admitted fresh UK–EC comparison keys; K1–K9 caption mapping')
    pairdots(a[2],ukwidth,'table_width','linked_width',[r['key'] for r in uk],'Width of UK − EC bound (mg/kg)',limits=(-.01,.40))
    save_panel(4,'C',ukwidth,[us],'Width=upper-lower for Table a comparator and linked sample detail','Nine admitted comparisons; comparator already uses attained bin minima/maxima')
    dotbars(a[3],[r['reduction_pct'] for r in ukwidth],[r['key'] for r in uk],maximum=113,fmt='.1f')
    median=np.median([r['reduction_pct'] for r in ukwidth]);assert np.isclose(median,40.266469282013323)
    a[3].axvline(median,color='#555555',ls=':',lw=.8);a[3].set_xlabel('Width reduction (%)')
    save_panel(4,'D',ukwidth,[us],'100*(1-linked_width/table_width); dotted line=median across nine admitted keys','Nine admitted comparisons; 3 zero reductions remain visible')
    for i,r in enumerate(uk):
        for offset,prefix,col,mark in [(-.15,'table_a',BLUE,'|'),(.15,'linked',ORANGE,'|')]:
            lo,hi=val(r,prefix+'_lower'),val(r,prefix+'_upper')
            a[4].plot([lo,hi],[i+offset]*2,color=col,lw=1.2,marker=mark,ms=3)
    a[4].axvline(0,color='#555555',ls=':',lw=.8);a[4].set_yticks(range(9),[r['key'] for r in uk]);a[4].invert_yaxis()
    a[4].set_xlabel('UK − EC sample mean (mg/kg)');a[4].set_xticks([-.2,0,.2])
    save_panel(4,'E',uk,[us],'Plot full domestic-minus-EC bounds before/after linkage; no interval is a CI','Nine admitted reported-point comparison keys')
    transition=np.zeros((3,3),dtype=int)
    for r in uk:transition[int(r['direction_before'])+1,int(r['direction_after'])+1]+=1
    assert transition.sum()==9 and transition[1,2]==1 and transition[2,2]==2
    heatmap(a[5],transition,6)
    a[5].set_xticks(range(3),['−','0','+']);a[5].set_yticks(range(3),['−','0','+'])
    a[5].set_xlabel('After linkage');a[5].set_ylabel('Before linkage')
    for (i,j),v in np.ndenumerate(transition):a[5].text(j,i,str(v),ha='center',va='center',color='white' if v>3 else '#222222')
    save_panel(4,'F',[{'before':i-1,'after':j-1,'count':int(transition[i,j])} for i in range(3) for j in range(3)],[us],'3×3 counts of strict signs before/after linkage; zero is indeterminate','Nine admitted comparison keys; not nine independent trials')
    new=[r for r in errors if r['new_direction_from_linkage']=='True'];assert len(new)==7
    for i,r in enumerate(new):
        col=BLUE if int(r['direction']) else ORANGE
        a[6].plot([val(r,'lower'),val(r,'upper')],[i]*2,color=col,lw=1.5,marker='|' if int(r['direction']) else 'o',ms=3)
    a[6].axvline(0,color='#555555',ls=':',lw=.8)
    a[6].set_yticks(range(7),['Points','±0.005','Half digit','±5%','±10%','±20%','±50%']);a[6].invert_yaxis()
    a[6].set_xlabel('Broccoli UK − EC (mg/kg)');a[6].set_xticks([-.01,0,.01,.02,.03])
    save_panel(4,'G',new,[es],'Display all seven fixed perturbation envelopes for new spirotetramat partial-sum direction','One fresh broccoli UK–EC sample comparison; ND limits held fixed')
    tiplabels=['K2','K6','K8']
    values=[100*val(r,'relative_error_tipping_fraction') for r in tips]
    for i,v in enumerate(values):
        col=ORANGE if tips[i]['food'].startswith('Broccoli') else BLUE
        a[7].hlines(i,0,v,color=col,lw=1.4);a[7].plot(v,i,'s' if col==ORANGE else 'o',color=col)
        a[7].text(v+4,i,f'{v:.1f}',va='center')
    a[7].set_yticks(range(3),tiplabels);a[7].invert_yaxis();a[7].set_xlim(0,110)
    a[7].set_xlabel('Relative perturbation at sign loss (%)')
    save_panel(4,'H',tips,[ts],'100*relative_error_tipping_fraction; loss at equality under strict rule','Three initially signed linked comparisons; only K6 newly signed after linking')
    finish(f,4,'B: blue ○ UK, orange open □ EC. C/E: blue = Table a, orange = linked details. D: dotted = median.\nG: capped blue = strict; orange circles = zero included. H: orange □ = newly signed K6. Envelopes ≠ CIs.')
    write_csv(OUT/'source_data/UK_key_dictionary.csv',uk)

    # 5 — no causal or population interpretation of shared descriptor sets.
    cs='efsa_common_support_20261013/pairwise_support.csv'
    ms='efsa_common_support_20261013/matched_keys.csv'
    os='release_validation_20261008/efsa_strategy_programme_results.csv'
    tr='FAC_Part_A_投稿资料_v21_共同支持补强_贡献待填写/03_supplement/tableS14d_opposite_sample_traces.csv'
    pairs,matched,originals,traces=[read(s) for s in [cs,ms,os,tr]]
    codes=[('ST10A','K005A'),('ST10A','K009A'),('ST10A','K018A'),('ST20A','K005A')]
    index={code:i for i,code in enumerate(codes)}
    def tag(r,side):return index[(r['strategy_'+side],r['programme_'+side])]
    def contrast(r):return 'S'+str(tag(r,'a')+1)+'–S'+str(tag(r,'b')+1)
    nonempty=[r for r in pairs if val(r,'finite_in_both')]
    labels=[contrast(r) for r in nonempty]
    assert [int(r['finite_in_both']) for r in nonempty]==[755,943,984]
    f,a=panels(['Shared native-key counts','Retention of original strata','All-ND on common support',
                'Non-all-ND resolution','Joint strict-sign states','Original / matched resolution',
                'All opposite-direction bounds','Sample counts for those traces'])
    mat=np.full((4,4),np.nan)
    for r in pairs:
        i,j=tag(r,'a'),tag(r,'b');mat[i,j]=mat[j,i]=val(r,'finite_in_both')
    heatmap(a[0],mat,1000)
    a[0].set_xticks(range(4),['S1','S2','S3','S4']);a[0].set_yticks(range(4),['S1','S2','S3','S4'])
    for i in range(4):
        for j in range(4):a[0].text(j,i,'—' if i==j else str(int(mat[i,j])),ha='center',va='center',color='white' if mat[i,j]>600 else '#222222')
    save_panel(5,'A',pairs,[cs],'Symmetric matrix of shared finite keys; diagonal not a contrast; all six sets retained','Shared finite keys per exact six-field contrast, no pooled total')
    pairdots(a[1],nonempty,'original_a_retained_pct','original_b_retained_pct',labels,'Shared / original eligible (%)',limits=(0,20))
    pairdots(a[2],nonempty,'a_all_nd_pct','b_all_nd_pct',labels,'Both-all-ND / shared finite (%)',limits=(80,100))
    pairdots(a[3],nonempty,'a_non_all_nd_resolution_pct','b_non_all_nd_resolution_pct',labels,'Strict / non-all-ND (%)',limits=(0,50))
    for panel,formula,denominator in [('B','100*shared/original_eligible for each stratum','Each original eligible stratum count'),('C','100*both-all-ND/shared finite for each stratum','755,943,984 shared finite keys'),('D','100*strict/(shared finite - both-all-ND) for each stratum','Each stratum-specific non-all-ND count, not original universe')]:
        save_panel(5,panel,nonempty,[cs],formula+'; empty supports excluded from rate plots and remain in A',denominator+'; overlapping contrasts not independent')
    states=[]
    for r in nonempty:
        selected=[q for q in matched if all(q[k]==r[k] for k in ['strategy_a','programme_a','strategy_b','programme_b'])]
        n=len(selected);assert n==int(r['finite_in_both'])
        counts=Counter()
        for q in selected:
            da,db=int(q['a_direction']),int(q['b_direction'])
            state='both_indeterminate' if da==db==0 else 'one_signed' if da*db==0 else 'both_same' if da==db else 'opposite'
            counts[state]+=1
        assert counts['opposite']==int(r['opposite_strict_signs'])
        states.append(dict(contrast=contrast(r),shared=n,**{k:counts[k] for k in ['both_indeterminate','one_signed','both_same','opposite']}))
    left=np.zeros(3)
    for key,col,hatch in [('one_signed','#E69F00','//'),('both_same',BLUE,''),('opposite',ORANGE,'xx')]:
        vv=np.array([r[key] for r in states]);a[4].barh(range(3),vv,left=left,color=col,hatch=hatch,height=.50);left+=vv
    assert all(int(left[i])+r['both_indeterminate']==r['shared'] for i,r in enumerate(states))
    for i,r in enumerate(states):a[4].text(left[i]+1.5,i,str(int(left[i])),va='center')
    a[4].set_yticks(range(3),labels);a[4].invert_yaxis();a[4].set_xlim(0,50);a[4].set_xlabel('Keys with ≥1 strict sign (count)')
    save_panel(5,'E',states,[cs,ms],'Among keys with ≥1 strict sign, disjoint counts of one signed, both same, both opposite; neither retained in CSV','39,42,13 keys with ≥1 sign, selected from 755,943,984 shared finite keys; no pooled support')
    resolution=[]
    for r in nonempty:
        for side in ['a','b']:
            orig=next(q for q in originals if q['strategy']==r['strategy_'+side] and q['programme']==r['programme_'+side])
            resolution.append(dict(contrast=contrast(r),stratum='S'+str(tag(r,side)+1),
                original_finite=int(orig['finite']),original_signed=int(orig['finite_determinate']),
                original_pct=100*val(orig,'finite_determinate')/val(orig,'finite'),
                shared_finite=int(r['finite_in_both']),matched_signed=int(r[side+'_signed']),matched_pct=val(r,side+'_resolution_pct')))
    pairdots(a[5],resolution,'original_pct','matched_pct',[r['contrast']+' / '+r['stratum'] for r in resolution], 'Strict / finite (%)',limits=(0,4.2))
    save_panel(5,'F',resolution,[cs,os],'Compare original and matched strict/finite percentages without statistical adjustment','Original finite denominator vs each selected shared finite denominator; not strategy effects')
    trace_labels=[]
    for i,r in enumerate(traces):
        trace_labels.append('T'+str(i+1))
        for side,offset,col,marker in [('a',-.14,BLUE,'|'),('b',.14,ORANGE,'|')]:
            lo,hi=val(r,side+'_difference_lower'),val(r,side+'_difference_upper')
            a[6].plot([lo,hi],[i+offset]*2,color=col,lw=1.8,marker=marker,ms=4)
            assert lo*hi>0
    a[6].axvline(0,color='#555555',ls=':',lw=.8);a[6].set_yticks(range(5),trace_labels);a[6].invert_yaxis()
    a[6].set_xlabel('Domestic − imported (mg/kg)');a[6].set_xticks([-.08,-.04,0,.04,.08])
    countmat=np.array([[val(r,k) for k in ['a_domestic_n','a_imported_n','b_domestic_n','b_imported_n']] for r in traces])
    heatmap(a[7],countmat,150)
    a[7].set_xticks(range(4),['A dom','A imp','B dom','B imp'],rotation=25,ha='right');a[7].set_yticks(range(5),trace_labels)
    for (i,j),v in np.ndenumerate(countmat):a[7].text(j,i,f'{v:.0f}',ha='center',va='center',color='white' if v>90 else '#222222')
    save_panel(5,'G',[r|{'trace':trace_labels[i]} for i,r in enumerate(traces)],[tr],'All five outcome-selected opposite direction trace endpoints; zero reference line','Five contrast entries, not independent samples/studies; no robustness test added')
    save_panel(5,'H',[r|{'trace':trace_labels[i]} for i,r in enumerate(traces)],[tr],'Show exact domestic/imported observation counts in both contrasted strata','Trace-specific observations; released IDs differ but biological independence is unproven')
    write_csv(OUT/'source_data/EFSA_trace_dictionary.csv',[r|{'trace':trace_labels[i],'contrast':contrast(r)} for i,r in enumerate(traces)])
    finish(f,5,'B–D/G: blue ○ / upper = first stratum; orange □ / lower = second. F: blue ○ original, orange □ matched.\nE: hatched one signed; blue both same; orange crossed opposite. Empty rates are undefined, not agreement.')
    assert len(LEDGER)==40
    assert all(sha256(ROOT/rel)==h for rel,h in INPUTS.items())
    write_csv(OUT/'panel_ledger.csv',[r|{'sources':json.dumps(r['sources'])} for r in LEDGER])
    (OUT/'plot_manifest.json').write_text(json.dumps(dict(inputs_sha256=INPUTS,panels=LEDGER,
        manuscript_width_inches=6.4,main_figures=5,main_panels=40,
        analysis_scope='Re-expression of saved CSVs only; no fitted model or new population estimate',
        software={'python':sys.version,'matplotlib':matplotlib.__version__,'numpy':np.__version__}),indent=2))
    # Combining the vector PDFs is a packaging operation in the bundled runtime.


if __name__=='__main__':
    main()
