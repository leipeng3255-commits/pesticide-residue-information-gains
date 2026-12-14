"""Rebuild Fig. 1 from frozen descriptive outputs for ESPI (RSC); no numerical modelling."""
from figure_paths import DATA, BUILD
from pathlib import Path
import csv, json, hashlib, shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]; OUT = BUILD; R = DATA
paths = ['grilling_sensitivity_20260930/denominators.csv', 'quantified_value_stress_20261009/fixed_scenario_summary.csv']
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline='', encoding='utf-8-sig') as f: return list(csv.DictReader(f))

manifest = json.loads((R / 'figure_revision_v25_delivery_20261015/plot_manifest.json').read_text())['inputs_sha256']
for p in paths:
    assert sha(R / p) == manifest[p]
    target = OUT / 'data_mapping' / ('Fig1_' + Path(p).name)
    if not target.exists(): shutil.copyfile(R / p, target)
    assert sha(target) == sha(R / p)

den, stress = [read(R / p) for p in paths]
rels = ['PDP2023', 'PDP2024', 'EFSA2024V2']
labels = ['PDP 2023', 'PDP 2024', 'EFSA 2024']
prime = [next(x for x in den if x['release'] == r and x['min_n'] == '10') for r in rels]
stress0 = [next(x for x in stress if x['release'] == r and float(x['relative_error']) == 0) for r in rels]
assert [int(q['finite']) for q in prime] == [4133, 4212, 36011]
assert [int(q['finite_determinate']) for q in prime] == [55, 53, 490]
assert [int(q['finite']) - int(q['both_all_nd']) for q in prime] == [414, 448, 2125]
assert [int(q['maskable']) for q in prime] == [4133, 4212, 36010]

plt.rcParams.update({'font.family': ['Arial', 'Liberation Sans', 'DejaVu Sans'], 'font.size': 8.2, 'axes.labelsize': 8.2, 'xtick.labelsize': 7.9, 'ytick.labelsize': 7.9, 'legend.fontsize': 7.2, 'svg.fonttype': 'none', 'ps.fonttype': 42, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .65})
fig = plt.figure(figsize=(174 / 25.4, 224 / 25.4))
gs = fig.add_gridspec(4, 2, left=.165, right=.975, top=.935, bottom=.06, hspace=.96, wspace=.50)
ax = [fig.add_subplot(gs[i // 2, i % 2]) for i in range(8)]
for i, a in enumerate(ax): a.text(-.29, 1.24, chr(97 + i), transform=a.transAxes, fontsize=12, fontweight='bold', va='top')
blue, orange, green, gray = '#0072B2', '#D55E00', '#009E73', '#6b6b6b'; y = np.arange(3)
leg_kw = dict(frameon=False, loc='lower left', bbox_to_anchor=(-0.02, 1.03), borderaxespad=0, handlelength=1.1, handletextpad=0.35, columnspacing=0.8)

# (a)
for j, (k, c, m, lbl) in enumerate([('eligible', gray, 'o', 'Eligible'), ('finite', blue, 's', 'Finite'), ('maskable', orange, '^', 'Testable')]):
    ax[0].plot([int(r[k]) for r in prime], y + (j - 1) * .14, ls='none', marker=m, ms=4, color=c, label=lbl)
ax[0].set_xscale('log'); ax[0].set_xlim(3500, 50000); ax[0].set_xticks([5000, 10000, 30000], ['5k', '10k', '30k']); ax[0].minorticks_off()
ax[0].set(yticks=y, yticklabels=labels, xlabel='Comparison count (log scale)'); ax[0].invert_yaxis()
ax[0].legend(ncol=3, **leg_kw)

# (b)
comp = []
for q in prime:
    finite = int(q['finite']); cens = int(q['both_all_nd']); signed = int(q['finite_determinate'])
    comp.append((100 * cens / finite, 100 * (finite - cens - signed) / finite, 100 * signed / finite))
left = np.zeros(3)
b_styles = [('#d9d9d9', '', 'All non-detect'), ('#f0e1a1', '//', 'Unresolved'), (blue, 'xx', 'Resolved')]
for j, (c, h, lbl) in enumerate(b_styles):
    vals = [z[j] for z in comp]
    ax[1].barh(y, vals, left=left, color=c, edgecolor='black', linewidth=.45, hatch=h, height=.5, label=lbl)
    left += vals
assert np.allclose(left, 100); ax[1].set(yticks=y, yticklabels=labels, xlim=(0, 100), xlabel='Finite comparisons (%)'); ax[1].invert_yaxis()
ax[1].legend(ncol=3, **leg_kw)

# (c)-(d)
for a, vals, limit, xlab in [(ax[2], [q[2] for q in comp], 2, 'Resolved / finite (%)'), (ax[3], [100 * int(q['finite_determinate']) / (int(q['finite']) - int(q['both_all_nd'])) for q in prime], 28, 'Resolved / detected finite (%)')]:
    a.hlines(y, 0, vals, color=blue, lw=1.1); a.plot(vals, y, 'o', color=blue, ms=4)
    for i, v in enumerate(vals): a.text(v + limit * .025, i, f'{v:.2f}', va='center', fontsize=8)
    a.set(yticks=y, yticklabels=labels, xlim=(0, limit), xlabel=xlab); a.invert_yaxis()

# (e)
for i, q in enumerate(stress0):
    ax[4].barh(i, -int(q['finite_negative']), height=.5, color=blue, hatch='//', edgecolor='black', linewidth=.4)
    ax[4].barh(i, int(q['finite_positive']), height=.5, color=orange, hatch='..', edgecolor='black', linewidth=.4)
ax[4].axvline(0, color='black', lw=.6); ax[4].set(yticks=y, yticklabels=labels, xlabel='Negative ← count → Positive'); ax[4].invert_yaxis()
ax[4].legend([Patch(facecolor=blue, edgecolor='black', hatch='//', lw=.4), Patch(facecolor=orange, edgecolor='black', hatch='..', lw=.4)], ['Imported > Dom.', 'Dom. > Imported'], ncol=2, **leg_kw)

# (f)
for j, (k, col, m) in enumerate([('baseline_finite_signed', blue, 'o'), ('baseline_open_signed', orange, 's')]):
    ax[5].plot([int(q[k]) for q in stress0], y + (j - .5) * .14, ls='none', marker=m, ms=4, color=col, markerfacecolor='none' if j else col, label=['Finite', 'Open-bound'][j])
ax[5].set(yticks=y, yticklabels=labels, xlabel='Resolved direction count', xlim=(-10, 540)); ax[5].invert_yaxis()
ax[5].legend(ncol=2, **leg_kw)

# (g)
for i, r in enumerate(rels):
    z = sorted([q for q in den if q['release'] == r], key=lambda q: int(q['min_n']))
    ax[6].plot([int(q['min_n']) for q in z], [100 * int(q['finite_determinate']) / int(q['finite']) for q in z], color=[blue, orange, green][i], marker=['o', 's', '^'][i], ms=4, ls=['-', '--', ':'][i], label=labels[i])
ax[6].axvline(10, color=gray, lw=.7, ls=':')
ax[6].set(xticks=[5, 10, 20], xlabel='Minimum observations per origin', ylabel='Resolved / finite (%)')
ax[6].legend(ncol=3, **leg_kw)

# (h)
ax[7].barh(y, [int(q['initial_determinate']) for q in prime], height=.5, color=blue, edgecolor='black', linewidth=.4, label='Visible')
ax[7].barh(y, [int(q['recoverable']) for q in prime], left=[int(q['initial_determinate']) for q in prime], height=.5, color=orange, hatch='//', edgecolor='black', linewidth=.4, label='Recoverable')
ax[7].set(yticks=y, yticklabels=labels, xlabel='Visible + recoverable directions'); ax[7].invert_yaxis()
ax[7].legend(ncol=2, **leg_kw)

fig.canvas.draw(); target = OUT / '04_Main_Figures_Editable'
for ext in ['svg', 'eps', 'pdf']:
    p = target / f'Fig1.{ext}'; assert not p.exists(); fig.savefig(p)
p = target / 'Fig1.tiff'; assert not p.exists(); fig.savefig(p, dpi=600, pil_kwargs={'compression': 'tiff_lzw'}); fig.savefig(OUT / 'audit/Fig1_preview.png', dpi=150); plt.close(fig)
(OUT / 'data_mapping/Fig1_source_manifest.json').write_text(json.dumps({'files': {p: sha(R / p) for p in paths}, 'checked_finite': [4133, 4212, 36011], 'checked_signed': [55, 53, 490], 'panel_map': {'a': 'eligible, finite, maskable counts', 'b': 'three finite categories', 'c': 'resolved/finite', 'd': 'resolved/detected finite', 'e': 'positive vs negative counts', 'f': 'finite vs open resolved counts', 'g': 'threshold sensitivity', 'h': 'visible + recoverable'}}, indent=2))
print('Fig 1 generated with full in-panel legends')
