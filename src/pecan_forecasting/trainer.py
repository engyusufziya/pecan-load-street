"""Eğitim döngüsü ve checkpoint yardımcıları."""

from __future__ import annotations

import os
import random
from pathlib import Path

import numpy as np
import torch

PROJECT_ROOT   = Path(__file__).resolve().parents[2]
CHECKPOINTS_DIR = PROJECT_ROOT / "checkpoints"
LOGS_DIR        = PROJECT_ROOT / "logs"
CHECKPOINTS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────
# Tekrarlanabilirlik
# ─────────────────────────────────────────────

def set_seed(seed: int = 42) -> None:
    """Tüm kütüphaneler için deterministik seed ayarlar.

    PyTorch Lightning kullanıldığında `pl.seed_everything(seed)` tercih edilir;
    yoksa bu fonksiyon çağrılabilir.
    """
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


# ─────────────────────────────────────────────
# Cihaz seçimi
# ─────────────────────────────────────────────

def get_device(prefer: str | None = None) -> torch.device:
    """Eğitim cihazını seçer: cuda → mps (Apple Silicon) → cpu.

    Args:
        prefer: "cuda", "mps" veya "cpu". Verilirse yalnız o cihaz kullanılır;
                kullanılamıyorsa sessizce başka cihaza düşülmez, hata verilir.
    """
    available = {
        "cuda": torch.cuda.is_available(),
        "mps": torch.backends.mps.is_available(),
        "cpu": True,
    }
    if prefer is not None:
        if prefer not in available:
            raise ValueError(f"prefer 'cuda', 'mps' veya 'cpu' olmalı, alınan: {prefer!r}")
        if not available[prefer]:
            raise RuntimeError(f"İstenen cihaz kullanılamıyor: {prefer}")
        return torch.device(prefer)
    return torch.device(next(name for name, ok in available.items() if ok))


# ─────────────────────────────────────────────
# Checkpoint yardımcıları
# ─────────────────────────────────────────────

def save_checkpoint(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    epoch: int,
    metric_val: float,
    model_name: str = "cnn_tft",
    date_range: str = "",
    extra: dict | None = None,
) -> Path:
    """Modeli ve optimizer durumunu checkpoint olarak kaydeder.

    Dosya adlandırma: `{model_name}_{date_range}_epoch{epoch:03d}_mae{metric:.4f}.pt`

    Args:
        model:       PyTorch modeli.
        optimizer:   Optimizer.
        epoch:       Mevcut epoch numarası.
        metric_val:  Doğrulama metriği (dosya adına yansıtılır).
        model_name:  Model adı (dosya adı için).
        date_range:  Eğitim verisi tarih aralığı (opsiyonel, dosya adına eklenir).
        extra:       Ek meta veri sözlüğü (W&B run ID, config, vb.).

    Returns:
        Kaydedilen checkpoint dosya yolu.
    """
    suffix = f"_{date_range}" if date_range else ""
    filename = f"{model_name}{suffix}_epoch{epoch:03d}_mae{metric_val:.4f}.pt"
    path = CHECKPOINTS_DIR / filename

    payload: dict = {
        "epoch"      : epoch,
        "model_state": model.state_dict(),
        "optim_state": optimizer.state_dict(),
        "metric_val" : metric_val,
    }
    if extra:
        payload.update(extra)

    torch.save(payload, path)
    return path


def load_checkpoint(
    path: str | Path,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer | None = None,
    device: str = "cpu",
) -> dict:
    """Checkpoint yükler ve model / optimizer durumunu geri yükler.

    Returns:
        Checkpoint sözlüğü (epoch, metric_val, vb. içerir).
    """
    ckpt = torch.load(path, map_location=device)
    model.load_state_dict(ckpt["model_state"])
    if optimizer is not None and "optim_state" in ckpt:
        optimizer.load_state_dict(ckpt["optim_state"])
    return ckpt


def find_best_checkpoint(model_name: str = "cnn_tft") -> Path | None:
    """CHECKPOINTS_DIR içinde belirtilen model için en düşük MAE'ye sahip dosyayı döner."""
    candidates = list(CHECKPOINTS_DIR.glob(f"{model_name}*.pt"))
    if not candidates:
        return None

    def extract_mae(p: Path) -> float:
        try:
            return float(p.stem.split("_mae")[-1])
        except (ValueError, IndexError):
            return float("inf")

    return min(candidates, key=extract_mae)
