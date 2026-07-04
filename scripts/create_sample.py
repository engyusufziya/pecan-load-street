#!/usr/bin/env python3
"""Küçük örnek veri seti üret. `PYTHONPATH=src python scripts/create_sample.py`"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pecan_forecasting.data import DATA_SAMPLES  # noqa: E402


def main() -> None:
    print(f"Örnek çıktı klasörü: {DATA_SAMPLES}")
    # TODO: parquet'ten alt örnekleme


if __name__ == "__main__":
    main()
