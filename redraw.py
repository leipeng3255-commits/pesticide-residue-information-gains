"""One-command plotting of all eleven ESPI figures from frozen inputs (sequentially numbered Fig1-4 & FigS1-7)."""
from pathlib import Path
import sys, subprocess, shutil
from matplotlib.font_manager import findfont, FontProperties
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from figure_paths import BUILD

subprocess.run([sys.executable, str(ROOT / 'verify_sha256.py')], check=True)
findfont(FontProperties(family=['Arial', 'Liberation Sans', 'DejaVu Sans']), fallback_to_default=True)
if BUILD.exists():
    raise SystemExit('build/ already exists. Move or remove this generated directory before rebuilding.')
for d in ['04_Main_Figures_Editable', '05_Supplementary_Figures_Editable', 'audit', 'data_mapping', 'figures']:
    (BUILD / d).mkdir(parents=True, exist_ok=True)

scripts = [
    'figure1_reconstruction.py',
    'figure2_reconstruction.py',
    'figure3_reconstruction.py',
    'figure4_reconstruction.py',
    'supplement_s1_s2.py',
    'supplement_s3.py',
    'supplement_s4_s5.py',
    'supplement_s6_s7.py',
    'figure_s5.py',
]
for script in scripts:
    subprocess.run([sys.executable, str(ROOT / 'scripts' / script)], check=True, cwd=ROOT)

# Note: figure_s5.py writes directly to BUILD/figures/FigS5.*; copy it into staging so remapping is clean
staged_supp = BUILD / '05_Supplementary_Figures_Editable'
for ext in ['svg', 'eps', 'pdf', 'tiff']:
    src_s5 = BUILD / 'figures' / f'FigS5.{ext}'
    if src_s5.exists():
        shutil.move(str(src_s5), str(staged_supp / f'FigS5.{ext}'))

# Convert all TIFFs to RGB and copy Main Figs (1-4) and sequentially ordered ESI Figs (S1-S7) into build/figures/
SUPP_RENAME = {
    'FigS1': 'FigS1',  # unscreened coarse budgets
    'FigS2': 'FigS2',  # domestic/imported-first coarse budgets
    'FigS5': 'FigS3',  # fine-budget alternative masking
    'FigS6': 'FigS4',  # historical support & min group size
    'FigS3': 'FigS5',  # UK Table-a-only detailed sensitivity
    'FigS7': 'FigS6',  # UK 2024 Table-a-only benchmark
    'FigS4': 'FigS7',  # PDP/EFSA concentration widening sensitivity
}

for f in sorted((BUILD / '04_Main_Figures_Editable').glob('Fig*')):
    if f.suffix == '.tiff':
        with Image.open(f) as im:
            if im.mode == 'RGBA':
                assert im.getchannel('A').getextrema() == (255, 255)
            rgb = im.convert('RGB')
        rgb.save(f, dpi=(600, 600), compression='tiff_lzw')
    shutil.copyfile(f, BUILD / 'figures' / f.name)

for f in sorted(staged_supp.glob('FigS*')):
    if f.suffix == '.tiff':
        with Image.open(f) as im:
            if im.mode == 'RGBA':
                assert im.getchannel('A').getextrema() == (255, 255)
            rgb = im.convert('RGB')
        rgb.save(f, dpi=(600, 600), compression='tiff_lzw')
    new_stem = SUPP_RENAME[f.stem]
    shutil.copyfile(f, BUILD / 'figures' / f'{new_stem}{f.suffix}')

assert len(list((BUILD / 'figures').glob('*.svg'))) == 11
print('Rebuilt 11 ESPI figures in build/figures (Fig1-4 & sequential FigS1-7); SVG, EPS, RGB TIFF, PDF')
