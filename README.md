# Pecan Load Forecasting

Konut net yükü tahmini (CNN-TFT + SHAP) lisans tezi: Pecan Street Dataport, Austin TX, 2018 tam yıl, 25 hane, 15 dk çözünürlük. Hedef `net_load` = sayaçtaki işaretli `grid` (ADR-011). Sıcaklık: Open-Meteo 2018 saatlik `temperature_2m` (`data/raw/open-meteo-30.26N97.69W157m.csv`).

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements_local.txt
```

Colab için: `requirements_colab.txt`

## Dizin yapısı

- `data/` — ham, parquet, örnek ve işlenmiş veri
- `notebooks/` — şema, EDA, baseline, TFT, açıklanabilirlik
- `scripts/` — parquet dönüşümü, örnek oluşturma, eğitim
- `src/pecan_forecasting/` — paylaşılan kütüphane kodu
- `experiments/` — deney günlüğü
- `reports/` — şekiller, tablolar, tez notları
- `second_brain/` — literatür ve mimari notlar

## Lisans

Proje ihtiyacına göre ekleyin.
