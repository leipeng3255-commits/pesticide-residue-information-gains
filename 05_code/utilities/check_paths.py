"""Validate portable project paths and manifest-listed frozen inputs before figure generation."""
from pathlib import Path
import csv, sys

ROOT = Path(__file__).resolve().parents[2]

try:
    import yaml
    def _load_cfg(text): return yaml.safe_load(text)
except ImportError:
    def _load_cfg(text):
        out = {}
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith('#') and ':' in line:
                k, v = line.split(':', 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
        return out

cfg = _load_cfg((ROOT / 'paths.yaml').read_text(encoding='utf-8'))
errors = []

for key in ('data_root', 'build_root'):
    if key not in cfg:
        errors.append(f'paths.yaml missing key: {key}')
        continue
    p = Path(cfg[key])
    if p.is_absolute() or '..' in p.parts:
        errors.append(f'{key} must be a project-relative path: {cfg[key]}')

if 'data_root' in cfg and not (ROOT / cfg['data_root']).is_dir():
    errors.append(f'missing data_root: {cfg["data_root"]}')

manifest = ROOT / 'SHA256_MANIFEST.csv'
if not manifest.is_file():
    errors.append('missing SHA256_MANIFEST.csv')
else:
    with manifest.open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            name = row['relative_path']
            rel = Path(name)
            if rel.is_absolute() or '..' in rel.parts:
                errors.append('invalid manifest path: ' + name)
            elif not (ROOT / rel).is_file():
                errors.append('missing: ' + name)

if errors:
    print('\n'.join(errors), file=sys.stderr)
    sys.exit(1)
print('PATH CHECK PASS: portable paths and manifest-listed inputs present')
