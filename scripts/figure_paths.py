"""Resolve project paths from portable relative configuration."""
from pathlib import Path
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

ROOT = Path(__file__).resolve().parents[1]
config = _load_cfg((ROOT / 'paths.yaml').read_text(encoding='utf-8'))
def local_path(key):
    p = Path(config[key])
    if p.is_absolute() or '..' in p.parts:
        raise ValueError(f'{key} must be a project-relative path')
    return ROOT / p
DATA = local_path('data_root')
BUILD = local_path('build_root')
