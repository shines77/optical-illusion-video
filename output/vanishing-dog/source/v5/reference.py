"""Reference and analysis paths for the v5 comparison."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/v5"
VIDEO = ROOT.parents[1] / "examples/GPT-6.3-Astra-running-dog.mp4"
