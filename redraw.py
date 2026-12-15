"""Verify the archive and run the current R figure and table renderer."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    subprocess.run([sys.executable, str(root / "verify_sha256.py")], check=True)
    subprocess.run(["Rscript", "--vanilla", str(root / "draw.R")], check=True)
