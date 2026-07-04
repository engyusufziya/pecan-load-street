#!/usr/bin/env python3
"""CSV dosyalarını Parquet'e dönüştür. Çalıştırma: proje kökünden `PYTHONPATH=src python scripts/convert_csv_to_parquet.py`"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pecan_forecasting.data import DATA_PARQUET, DATA_RAW  # noqa: E402


def main() -> None:
    print(f"Ham: {DATA_RAW}, çıktı: {DATA_PARQUET}")
    # TODO: pandas read_csv + to_parquet


if __name__ == "__main__":
    main()
