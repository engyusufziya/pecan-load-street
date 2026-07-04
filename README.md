# Pecan Load Forecasting

Elektrik yük tahmini (Pecan Street benzeri veri) için araştırma ve tez iskeleti.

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
