from pathlib import Path
from figure_paths import DATA
import csv, hashlib
PROJECT=Path(__file__).resolve().parents[1]
def load_paths(): return {"plant_trade_outputs_root": DATA}
def sha256(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write_csv(path,rows):
    with Path(path).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
