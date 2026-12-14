"""Rebuild Fig. 4 from frozen EFSA matching and widening tables for ESPI (RSC) with full in-panel legends."""
from figure_paths import DATA, BUILD
from pathlib import Path
from collections import Counter
import csv, json, hashlib, shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]; OUT = BUILD; R = DATA
paths = ['efsa_common_support_20261013/pairwise_support.csv', 'efsa_common_support_20261013/matched_keys.csv', 'release_validation_20261008/efsa_strategy_programme_results.csv', 'FAC_Part_A_投稿资料_v21_共同支持补强_贡献待填写/03_supplement/tableS14d_opposite_sample_traces.csv', 'scientific_revision_v23_20261013/tableS15a_efsa_common_support_stress.csv']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='', encoding='utf-8-sig') as f: return list(csv.DictReader(f))

m = json.loads((R / 'figure_revision_v25_delivery_20261015/plot_manifest.json').read_text())['inputs_sha256']
for p in paths:
    assert sha(R / p) == m[p]; dst = OUT / 'data_mapping' / ('Fig4_' + Path(p).name)
    if not dst.exists(): shutil.copyfile(R / p, dst)
    assert sha(dst) == sha(R / p)

pairs, matched, originals, traces, stress = [read(R / p) for p in paths]
codes = [('ST10A', 'K005A'), ('ST10A', 'K009A'), ('ST10A', 'K018A'), ('ST20A', 'K005A')]; index = {x: i for i, x in enumerate(codes)}
def tag(r, side): return index[(r['strategy_' + side], r['programme_' + side])]
def contrast(r): return 'S' + str(tag(r, 'a') + 1) + '–S' + str(tag(r, 'b') + 1)
non = [r for r in pairs if int(r['finite_in_both'])]; labs = [contrast(r) for r in non]
assert len(pairs) == 6 and sorted(int(q['finite_in_both']) for q in pairs) == [0, 0, 0, 755, 943, 984] and len(traces) == 5

states = []
for r in non:
    z = [q for q in matched if all(q[k] == r[k] for k in ['strategy_a', 'programme_a', 'strategy_b', 'programme_b'])]; assert len(z) == int(r['finite_in_both'])
    c = Counter()
    for q in z:
        a, b = int(q['a_direction']), int(q['b_direction'])
        c['indeterminate' if a == b == 0 else 'one' if a * b == 0 else 'same' if a == b else 'opposite'] += 1
    assert c['opposite'] == int(r['opposite_strict_signs']); states.append(c)
assert [sum(c[k] for k in ['one', 'same', 'opposite']) for c in states] == [39, 42, 13]

plt.rcParams.update({'font.family': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 8.2, 'axes.labelsize': 8.2, 'xtick.labelsize': 7.9, 'ytick.labelsize': 7.9, 'legend.fontsize': 7.1, 'svg.fonttype': 'none', 'ps.fonttype': 42, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .65})
fig = plt.figure(figsize=(174 / 25.4, 224 / 25.4))
gs = fig.add_gridspec(4, 2, left=.17, right=.98, top=.935, bottom=.06, hspace=.96, wspace=.55)
ax = [fig.add_subplot(gs[i // 2, i % 2]) for i in range(8)]
for i, a in enumerate(ax): a.text(-.29, 1.24, chr(97 + i), transform=a.transAxes, fontsize=12, fontweight='bold', va='top')
blue, orange, gray = '#0072B2', '#D55E00', '#646464'
leg_kw = dict(frameon=False, loc='lower left', bbox_to_anchor=(-0.02, 1.03), borderaxespad=0, handlelength=1.1, handletextpad=0.35, columnspacing=0.75)

# (a)
mat = np.full((4, 4), np.nan)
for q in pairs: i, j = tag(q, 'a'), tag(q, 'b'); mat[i, j] = mat[j, i] = int(q['finite_in_both'])
ax[0].pcolormesh(np.arange(5) - .5, np.arange(5) - .5, np.ma.masked_invalid(mat), cmap='Greys', vmin=0, vmax=1200, edgecolors='white', linewidth=.5); ax[0].set_ylim(3.5, -.5)
for i in range(4):
    for j in range(4): ax[0].text(j, i, '—' if i == j else str(int(mat[i, j])), ha='center', va='center', fontsize=8, color='white' if mat[i, j] > 600 else 'black')
ax[0].set(xticks=range(4), yticks=range(4), xticklabels=['S1', 'S2', 'S3', 'S4'], yticklabels=['S1', 'S2', 'S3', 'S4']); ax[0].tick_params(length=0)
ax[0].set_title('Overlapping finite pairs', fontsize=7.6, pad=5)

# (b)-(d)
def pairdots(a, data, key1, key2, labs, xlab, xlim, leg_labels=None):
    for i, q in enumerate(data):
        x1, x2 = float(q[key1]), float(q[key2])
        a.plot([x1, x2], [i, i], color=gray, lw=.8)
        a.plot(x1, i, marker='o', color=blue, ms=4, ls='none')
        a.plot(x2, i, marker='s', color=orange, mfc='none', ms=4, ls='none')
    a.set(yticks=range(len(labs)), yticklabels=labs, xlabel=xlab, xlim=xlim); a.invert_yaxis()
    if leg_labels:
        a.legend([Line2D([], [], marker='o', color=blue, ms=4, ls='none'), Line2D([], [], marker='s', color=orange, mfc='none', ms=4, ls='none')], leg_labels, ncol=2, **leg_kw)

pairdots(ax[1], non, 'original_a_retained_pct', 'original_b_retained_pct', labs, 'Overlap / original eligible (%)', (0, 20), ['First stratum', 'Second stratum'])
pairdots(ax[2], non, 'a_all_nd_pct', 'b_all_nd_pct', labs, 'All non-detect / overlap (%)', (80, 100), ['First stratum', 'Second stratum'])
pairdots(ax[3], non, 'a_non_all_nd_resolution_pct', 'b_non_all_nd_resolution_pct', labs, 'Resolved / detected overlap (%)', (0, 50), ['First stratum', 'Second stratum'])

# (e)
left = np.zeros(3)
e_styles = [('one', '#e5c780', '//', 'One stratum'), ('same', blue, '..', 'Same sign'), ('opposite', orange, 'xx', 'Opposite')]
for key, col, hatch, lbl in e_styles:
    vv = np.array([c[key] for c in states])
    ax[4].barh(range(3), vv, left=left, color=col, hatch=hatch, edgecolor='black', linewidth=.4, height=.5, label=lbl)
    left += vv
for i, v in enumerate(left): ax[4].text(v + 1, i, str(int(v)), va='center', fontsize=8)
ax[4].set(yticks=range(3), yticklabels=labs, xlim=(0, 50), xlabel='Pairs with ≥1 resolved sign'); ax[4].invert_yaxis()
ax[4].legend(ncol=3, **leg_kw)

# (f)
resolution = []
for q in non:
    for side in ['a', 'b']:
        o = next(z for z in originals if z['strategy'] == q['strategy_' + side] and z['programme'] == q['programme_' + side])
        resolution.append({'original': 100 * int(o['finite_determinate']) / int(o['finite']), 'matched': float(q[side + '_resolution_pct']), 'label': contrast(q) + '/S' + str(tag(q, side) + 1)})
pairdots(ax[5], resolution, 'original', 'matched', [q['label'] for q in resolution], 'Resolved / finite (%)', (0, 4.3), ['Original set', 'Matched set'])

# (g)
for i, q in enumerate(traces):
    for side, offset, col, style in [('a', -.14, blue, '-'), ('b', .14, orange, '--')]:
        lo, hi = float(q[side + '_difference_lower']), float(q[side + '_difference_upper']); assert lo * hi > 0
        ax[6].plot([lo, hi], [i + offset] * 2, color=col, ls=style, lw=1.4, marker='|', ms=5)
ax[6].axvline(0, color=gray, ls=':', lw=.7)
ax[6].set(yticks=range(5), yticklabels=['T1', 'T2', 'T3', 'T4', 'T5'], xlabel='Domestic − imported (mg kg$^{-1}$)', xticks=[-.08, -.04, 0, .04, .08]); ax[6].invert_yaxis()
ax[6].legend([Line2D([], [], color=blue, ls='-', lw=1.4), Line2D([], [], color=orange, ls='--', lw=1.4)], ['First stratum', 'Second stratum'], ncol=2, **leg_kw)

# (h)
configs = [('ST10A', 'K005A', 'ST10A', 'K018A'), ('ST10A', 'K005A', 'ST20A', 'K005A'), ('ST10A', 'K009A', 'ST20A', 'K005A')]; grid = [0, .05, .10, .20, .50]; values = []
for config in configs:
    rs = [q for q in stress if tuple(q[k] for k in ['strategy_a', 'programme_a', 'strategy_b', 'programme_b']) == config]
    values.append([int(next(q for q in rs if float(q['relative_error']) == v)['both_opposite']) for v in grid])
assert values == [[3, 3, 2, 2, 1], [1, 1, 0, 0, 0], [1, 1, 1, 1, 0]]
ax[7].pcolormesh(np.arange(6) - .5, np.arange(4) - .5, np.array(values), cmap='Greys', vmin=0, vmax=4, edgecolors='white', linewidth=.5); ax[7].set_ylim(2.5, -.5)
for i in range(3):
    for j in range(5): ax[7].text(j, i, str(values[i][j]), ha='center', va='center', fontsize=8, color='white' if values[i][j] >= 2 else 'black')
ax[7].set(xticks=range(5), xticklabels=['0', '5', '10', '20', '50'], yticks=range(3), yticklabels=labs, xlabel='Relative widening (%)'); ax[7].tick_params(length=0)
ax[7].set_title('Opposite-direction count', fontsize=7.6, pad=5)

fig.canvas.draw(); target = OUT / '04_Main_Figures_Editable'
for ext in ['svg', 'eps', 'pdf']:
    p = target / f'Fig4.{ext}'; assert not p.exists(); fig.savefig(p)
p = target / 'Fig4.tiff'; assert not p.exists(); fig.savefig(p, dpi=600, pil_kwargs={'compression': 'tiff_lzw'}); fig.savefig(OUT / 'audit/Fig4_preview.png', dpi=150); plt.close(fig)
(OUT / 'data_mapping/Fig4_source_manifest.json').write_text(json.dumps({'files': {p: sha(R / p) for p in paths}, 'shared_keys': [0, 0, 0, 755, 943, 984], 'signed_keys': [39, 42, 13], 'opposite_counts': values, 'panel_map': {'a': 'six pair overlaps', 'b': 'retention per original stratum', 'c': 'all non-detect', 'd': 'resolved/detected overlap', 'e': 'joint direction states', 'f': 'original/matched resolution', 'g': 'five opposite-direction intervals', 'h': 'opposite signs under widening'}}, indent=2))
print('Fig 4 generated with full in-panel legends')
