#!/usr/bin/env python3
"""TFT prototip eğitimi. `PYTHONPATH=src python scripts/train_tft.py`"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pecan_forecasting.trainer import set_seed  # noqa: E402


def main() -> None:
    set_seed(42)
    # TODO: TFT eğitim döngüsü


if __name__ == "__main__":
    main()
