"""Reproduce the four figures and five tables in the paper and supplement."""
from pathlib import Path
import subprocess
import sys

from scripts.figure_paths import BUILD, DATA
from scripts.paper_tables import export_tables
from scripts.plot_main import draw


def main():
    root = Path(__file__).resolve().parent
    subprocess.run([sys.executable, str(root / "verify_sha256.py")], check=True)
    output = BUILD / "paper"
    draw(DATA, output / "figures")
    export_tables(DATA, output / "tables")
    print(f"Figures 1-4 and Tables 1-3, S1 and S2: {output}")


if __name__ == "__main__":
    main()
