"""Rebuild Fig. 3 from frozen UK data for ESPI (RSC) with full in-panel legends."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv, json, hashlib, shutil
from collections import Counter
from fractions import Fraction
from statistics import median
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
OUT = BUILD
SRC = DATA / 'uk_rotation_transfer_v25_verified_20261015'
VERIFY = DATA / 'reviewed/interval_rechecked.csv'
MANIFEST = DATA / 'figure_revision_v25_delivery_20261015/plot_manifest_v25.json'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='', encoding='utf-8-sig') as f: return list(csv.DictReader(f))

expected = json.loads(MANIFEST.read_text())['input_sha256']
for name, h in expected.items(): assert digest(SRC / name) == h, name
candidates = read(SRC / 'tableS17a_candidates.csv'); rows = read(SRC / 'tableS17b_intervals.csv'); check = read(VERIFY)
assert len(candidates) == 138 and len(rows) == len(check) == 80
lookup = {(r['unit'], r['chemical'], Fraction(r['stress'])): r for r in check}
for r in rows:
    s = lookup[(r['unit'], r['chemical'], Fraction(r['stress']))]
    for a, b in [('table_a', 'table_a'), ('audited_summary', 'summary_only'), ('linked', 'linked')]:
        for lim in ['lower', 'upper']:
            assert Fraction(r[f'{a}_{lim}_exact']) == Fraction(s[f'{b}_{lim}_exact'])
        assert int(r[f'{a}_sign']) == int(s[f'{b}_sign'])
    assert abs(float(r['gain_vs_audited_summary_pct']) - float(Fraction(s['gain_pct_exact']))) < 1e-9
assert Counter(r['unit'][:6] for r in candidates if r['status'] == 'PASS') == Counter({'UK2021': 7, 'UK2024': 9})
for year, baseline, linked in [('2021', 1, 2), ('2024', 3, 3)]:
    z = [r for r in rows if year in r['unit'] and float(r['stress_pct']) == 0]
    assert sum(int(r['audited_summary_sign']) != 0 for r in z) == baseline
    assert sum(int(r['linked_sign']) != 0 for r in z) == linked
z24 = [r for r in rows if '2024' in r['unit'] and float(r['stress_pct']) == 0]
assert round(median(float(r['gain_vs_table_a_pct']) for r in z24), 2) == 40.27
assert median(float(r['gain_vs_audited_summary_pct']) for r in z24) == 0
chlor0 = next(q for q in check if '2021' in q['unit'] and 'aubergine' in q['unit'] and q['chemical'] == 'chlorate' and Fraction(q['stress']) == 0)
chlor5 = next(q for q in check if q['unit'] == chlor0['unit'] and q['chemical'] == 'chlorate' and Fraction(q['stress']) == Fraction(1, 20))
lo0 = Fraction(chlor0['linked_lower_exact']); lo5 = Fraction(chlor5['linked_lower_exact']); threshold = lo0 / ((lo0 - lo5) * 20)
assert threshold == Fraction(121, 10933) and round(float(threshold) * 100, 2) == 1.11

for p in [SRC / 'tableS17a_candidates.csv', SRC / 'tableS17b_intervals.csv', VERIFY, MANIFEST]:
    target = OUT / 'data_mapping' / p.name
    if not target.exists(): shutil.copyfile(p, target)
    assert digest(target) == digest(p)

plt.rcParams.update({'font.family': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 8.2, 'axes.labelsize': 8.2,
 'xtick.labelsize': 7.9, 'ytick.labelsize': 7.9, 'legend.fontsize': 7.1,
 'svg.fonttype': 'none', 'ps.fonttype': 42, 'pdf.fonttype': 42, 'axes.spines.top': False,
 'axes.spines.right': False, 'axes.linewidth': 0.65, 'lines.linewidth': 1.2,
 'savefig.facecolor': 'white', 'axes.unicode_minus': True})

fig = plt.figure(figsize=(174 / 25.4, 224 / 25.4))
gs = fig.add_gridspec(4, 2, left=.19, right=.98, top=.935, bottom=.06, hspace=.94, wspace=.60)
axes = [fig.add_subplot(gs[i // 2, i % 2]) for i in range(8)]
for i, ax in enumerate(axes): ax.text(-.30, 1.23, chr(97 + i), transform=ax.transAxes, fontsize=12, fontweight='bold', va='top', ha='left')
gray, blue, orange = '#6B6B6B', '#0072B2', '#D55E00'
fields = ['table_a', 'audited_summary', 'linked']; colors = [gray, blue, orange]; marks = ['o', 's', '^']; labels = ['Table a', 'Summary', 'Linked']
units = [('UK2021_GB_aubergine', '2021 aubergine'), ('UK2021_GB_broccoli', '2021 broccoli'), ('UK2018_broccoli', '2018 broccoli'), ('UK2024_GB_aubergine_development', '2024 aubergine'), ('UK2024_GB_broccoli_development', '2024 broccoli'), ('UK2024_GB_pepper_development', '2024 pepper')]
a, b, c, d, e, f, g, h = axes
leg_kw = dict(frameon=False, loc='lower left', bbox_to_anchor=(-0.02, 1.03), borderaxespad=0, handlelength=1.1, handletextpad=0.35, columnspacing=0.75)

# (a)
for i, (u, name) in enumerate(units):
    n = sum(q['unit'] == u for q in candidates); k = sum(q['unit'] == u and q['status'] == 'PASS' for q in candidates)
    a.barh(i, n, color='#e5e5e5', edgecolor='black', linewidth=.5, height=.58)
    a.barh(i, k, color=blue, edgecolor='black', linewidth=.5, height=.58, hatch='//')
    a.text(n + .6, i, f'{k}/{n}', va='center', fontsize=7.9)
a.set(yticks=range(6), yticklabels=[q[1] for q in units], xlabel='Included / candidate pesticides', xlim=(0, 39)); a.invert_yaxis()
a.legend([Patch(facecolor='#e5e5e5', edgecolor='black', lw=.5), Patch(facecolor=blue, edgecolor='black', hatch='//', lw=.5)], ['All candidates', 'Included'], ncol=2, **leg_kw)

# (b)
for i, year in enumerate(['2021', '2024']):
    z = [q for q in rows if year in q['unit'] and float(q['stress_pct']) == 0]
    for j, (key, col, mrk) in enumerate([('gain_vs_table_a_pct', gray, 'o'), ('gain_vs_audited_summary_pct', blue, 's')]):
        v = median(float(q[key]) for q in z); y = 2 * i + j
        b.plot([0, v], [y, y], color=col, lw=1.2); b.plot(v, y, marker=mrk, color=col, ms=5)
        b.text(v + 1.5, y, f'{v:.2f}%', va='center', fontsize=7.9)
b.set(yticks=[.5, 2.5], yticklabels=['2021 (n=7)', '2024 (n=9)'], xlabel='Median width reduction (%)', xlim=(-1, 65)); b.invert_yaxis()
b.legend([Line2D([], [], color=gray, marker='o', ms=4), Line2D([], [], color=blue, marker='s', ms=4)], ['vs. Table a', 'vs. Summary'], ncol=2, **leg_kw)

# (c)
zero = [q for q in rows if float(q['stress_pct']) == 0]
for fld, col, mrk in [('table_a', gray, 'o'), ('audited_summary', blue, 's'), ('linked', orange, '^')]:
    c.plot(range(1, 17), [100 * float(q[fld + '_width']) / float(q['table_a_width']) for q in zero], marker=mrk, ms=5 if fld == 'audited_summary' else 3.5, markerfacecolor='none' if fld == 'audited_summary' else col, linestyle='none', color=col, label=labels[fields.index(fld)])
c.axvline(7.5, color=gray, linestyle=':', linewidth=.7)
c.set(xlim=(.5, 16.5), ylim=(-5, 108), xticks=[1, 4, 7, 10, 13, 16], xlabel='Comparison ID (ESI Table S4)', ylabel='Width / Table a width (%)')
c.legend(ncol=3, **leg_kw)

# (d)
grid = [0, 5, 10, 20, 50]; counts = []
for year in ['2021', '2024']:
    for fld in fields: counts.append([sum(int(q[fld + '_sign']) != 0 for q in rows if year in q['unit'] and float(q['stress_pct']) == r) for r in grid])
mat = np.array(counts); d.pcolormesh(np.arange(6) - .5, np.arange(7) - .5, mat, cmap='Greys', vmin=0, vmax=5, edgecolors='white', linewidth=.4); d.set_ylim(5.5, -.5)
for i in range(6):
    for j in range(5): d.text(j, i, str(mat[i, j]), ha='center', va='center', fontsize=8, color='white' if mat[i, j] >= 3 else 'black')
d.set(xticks=range(5), xticklabels=grid, yticks=range(6), yticklabels=['21 Table a', '21 Summary', '21 Linked', '24 Table a', '24 Summary', '24 Linked'], xlabel='Relative widening (%)'); d.tick_params(length=0)
d.set_title('Resolved direction count', fontsize=7.6, pad=5)

# (e)-(f)
for ax, year in [(e, '2021'), (f, '2024')]:
    keys = [(q['unit'], q['chemical']) for q in zero if year in q['unit']]
    for u, chem in keys:
        z = sorted([q for q in rows if (q['unit'], q['chemical']) == (u, chem)], key=lambda q: float(q['stress_pct']))
        ax.plot([float(q['stress_pct']) for q in z], [float(q['gain_vs_audited_summary_pct']) for q in z], color='#9c9c9c', lw=.65)
    vals = [median(float(q['gain_vs_audited_summary_pct']) for q in rows if year in q['unit'] and float(q['stress_pct']) == v) for v in grid]
    ax.plot(grid, vals, color=blue, marker='o', ms=3, label='Median')
    ax.set(xlim=(-1, 51), ylim=(-4, 103), xticks=grid, yticks=[0, 50, 100], xlabel='Relative widening (%)', ylabel='Gain vs. summary (%)')
e.legend([Line2D([], [], color='#9c9c9c', lw=.8), Line2D([], [], color=blue, marker='o', ms=3.5)], ['Individual (2021)', 'Median'], ncol=2, **leg_kw)
f.legend([Line2D([], [], color='#9c9c9c', lw=.8), Line2D([], [], color=blue, marker='o', ms=3.5)], ['Individual (2024)', 'Median'], ncol=2, **leg_kw)

# (g)-(h)
for ax, (year, unit, chem), title_lbl in zip([g, h], [('2021', 'aubergine', 'chlorate'), ('2024', 'broccoli', 'spirotetramat')], ['2021 aubergine chlorate', '2024 broccoli spirotetramat']):
    z = sorted([q for q in rows if year in q['unit'] and unit in q['unit'] and chem in q['chemical'] and float(q['stress_pct']) in [0, 5]], key=lambda q: float(q['stress_pct']))
    assert len(z) == 2
    for i, q in enumerate(z):
        for j, (fld, col, mrk) in enumerate(zip(fields, colors, marks)):
            lo, hi = float(q[fld + '_lower']), float(q[fld + '_upper']); y = 3 * i + j
            ax.plot([lo, hi], [y, y], color=col, lw=1.3, ls='--' if fld == 'linked' else '-', marker='|', ms=5)
            ax.plot([lo], [y], marker=mrk, color=col, ms=3.5, markerfacecolor='none' if fld == 'audited_summary' else col)
    ax.axvline(0, color='black', lw=.7, ls=':')
    ax.set(yticks=range(6), yticklabels=['0% Table a', '0% Summary', '0% Linked', '5% Table a', '5% Summary', '5% Linked'], xlabel='UK − EC difference (mg kg$^{-1}$)')
    ax.invert_yaxis(); ax.locator_params(axis='x', nbins=3)
    ax.set_title(title_lbl, fontsize=7.6, pad=5)
g.text(0.02, 0.04, 'Crosses zero: 1.11%', transform=g.transAxes, ha='left', va='bottom', fontsize=7.2, bbox=dict(facecolor='white', edgecolor='none', pad=0.8, alpha=0.85))

fig.canvas.draw()
out = OUT / '04_Main_Figures_Editable'
for ext in ['svg', 'eps', 'pdf']:
    p = out / f'Fig3.{ext}'; assert not p.exists(), p; fig.savefig(p)
p = out / 'Fig3.tiff'; assert not p.exists(); fig.savefig(p, dpi=600, pil_kwargs={'compression': 'tiff_lzw'})
fig.savefig(OUT / 'audit/Fig3_preview.png', dpi=150)
plt.close(fig)
(OUT / 'data_mapping/Fig3_source_manifest.json').write_text(json.dumps({'candidate_sha256': digest(SRC / 'tableS17a_candidates.csv'), 'interval_sha256': digest(SRC / 'tableS17b_intervals.csv'), 'reviewed_sha256': digest(VERIFY), 'checks': '80 exact endpoint sets and signs, 2021/24 direction counts, 2024 median baseline gains', 'n_comparisons': 16, 'stress_percent': [0, 5, 10, 20, 50], 'panel_map': {'a': 'candidate counts by publication unit', 'b': 'median gain vs Table a and audited summary by year', 'c': 'all 16 widths normalized to Table a', 'd': 'direction count by year, representation, perturbation', 'e': 'all 7 2021 gains and median', 'f': 'all 9 2024 gains and median', 'g': 'chlorate endpoints at 0%, 5%', 'h': 'spirotetramat endpoints at 0%, 5%'}}, indent=2))
print('Fig 3 generated with full in-panel legends')
