"""Shared paths for the phase-split model input tables, geometry and calculation archives."""
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
INPUTS = PROJECT / "01_背景" / "分相模型"
RESULTS = PROJECT / "03_结果" / "分相模型"
