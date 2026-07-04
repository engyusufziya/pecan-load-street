# Reproducibility Paketi

> **Rol (2026-07-04):** Bu dosya yalnızca **seed, ortam ve adlandırma kurallarını** tutar.
> Koşu kayıtları (run-level metrikler, config, süre) tek kaynakta: **`experiments/experiment_log.md`** (SSoT).

---

## Sabit Seed Değerleri

| Kütüphane | Seed | Kod konumu |
|-----------|------|-----------|
| Python `random` | 42 | `trainer.py::set_seed()` |
| NumPy | 42 | `trainer.py::set_seed()` |
| PyTorch CPU | 42 | `trainer.py::set_seed()` |
| PyTorch CUDA | 42 | `trainer.py::set_seed()` |
| CuDNN deterministic | True | `trainer.py::set_seed()` |

---

## Koşu Kaydı

Koşu kayıtları buradan taşındı → **`experiments/experiment_log.md`** (tek yetkili kaynak). W&B run ID'leri de deney logunun ilgili satırına işlenir.

---

## Checkpoint Dosya Adlandırma Kuralı

```
checkpoints/{model}_{veri_araligi}_{epoch:03d}_mae{mae:.4f}.pt
```

Örnek:
```
checkpoints/cnn_tft_20180101_20191231_epoch042_mae0.0312.pt
```

---

## Scaler Dosyaları

| Dosya | Eğitim seti aralığı | Özellik sayısı |
|-------|---------------------|----------------|
| `checkpoints/scaler_train.pkl` | — | — |

---

## Ortam Snapshot

Her koşu öncesi aşağıdaki komutla ortam dondurulmalı:

```bash
pip freeze > checkpoints/requirements_frozen_$(date +%Y%m%d).txt
```
