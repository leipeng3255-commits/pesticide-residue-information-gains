"""Verify all immutable portable inputs and source files against the manifest."""
from pathlib import Path
import csv,hashlib,sys
root=Path(__file__).resolve().parent; manifest=root/'SHA256_MANIFEST.csv';errors=[];seen=set()
with manifest.open(newline='',encoding='utf-8') as f:
 for row in csv.DictReader(f):
  name=row['relative_path'];rel=Path(name)
  if rel.is_absolute() or '..' in rel.parts or name in seen:errors.append('invalid or duplicate: '+name);continue
  seen.add(name);p=root/rel
  if not p.is_file():errors.append('missing: '+name);continue
  h=hashlib.sha256(p.read_bytes()).hexdigest()
  if h!=row['sha256']:errors.append('hash mismatch: '+name)
if errors:print('\n'.join(errors),file=sys.stderr);sys.exit(1)
print('SHA-256 PASS:',len(seen),'frozen inputs and source files')
