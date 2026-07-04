"""Ortak test fixture'ları — küçük sentetik panel verisi.

Gerçek parquet'e dokunmaz; tüm testler milisaniyeler içinde koşar.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def panel_df() -> pd.DataFrame:
    """2 haneli, ADR-009 split sınırlarını kapsayan sentetik 15dk panel.

    Aralık: 2018-08-30 → 2018-10-20 (UTC) — train/val ve val/test
    sınırlarının her iki yakasında da satır bulunur.
    """
    ts = pd.date_range("2018-08-30", "2018-10-20", freq="15min", tz="UTC")
    frames = []
    rng = np.random.default_rng(42)
    for dataid in (100, 200):
        frames.append(
            pd.DataFrame(
                {
                    "dataid": dataid,
                    "ts_utc": ts,
                    "net_load": rng.normal(loc=dataid / 100, scale=0.5, size=len(ts)),
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


@pytest.fixture
def two_household_series() -> pd.DataFrame:
    """Hane bazlı lag sızıntısını yakalamak için ayırt edilebilir iki seri.

    Hane 1'in tüm değerleri 1000'ler, hane 2'ninkiler 2000'ler bandında —
    lag bir haneden diğerine taşarsa değer bandından anında belli olur.
    """
    ts = pd.date_range("2018-01-01", periods=10, freq="15min", tz="UTC")
    rows = []
    for dataid, base in ((1, 1000.0), (2, 2000.0)):
        for i, t in enumerate(ts):
            rows.append({"dataid": dataid, "local_15min": t, "net_load": base + i})
    return pd.DataFrame(rows)
