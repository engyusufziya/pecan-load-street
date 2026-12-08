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

- `src/pecan_forecasting/` — paylaşılan kütüphane: veri, öznitelik, pencereler, modeller (`models/`), metrikler, açıklanabilirlik, API (`api.py`)
- `scripts/` — eğitim, değerlendirme, açıklama ve şekil betikleri (`python scripts/<ad>.py --help`)
- `tests/` — birim, sızıntı ve API testleri (`.venv/bin/python -m pytest`)
- `notebooks/` — şema, EDA, baseline, TFT prototipi, açıklanabilirlik
- `data/` — ham, parquet, örnek ve işlenmiş veri
- `reports/` — `figures/` (tez şekilleri, 300 dpi), `tables/` (metrik CSV'leri), `reviews/` (hakem turları), `thesis_facts/`
- `thesis/` — LaTeX tez kaynağı (`main.tex`; derleme `cd thesis && latexmk -pdf -outdir=build main.tex`)
- `docs/` — arayüz brief'i ve API örnekleri (`ui` dalı)
- `experiments/experiment_log.md` — deney kayıtları; `checkpoints/reproducibility.md` — seed, ortam, SHA256
- `second_brain/` — Obsidian kasası: kararlar (ADR), günlükler, literatür notları
- `tasks/` — iş listesi (`todo.md`) ve dersler (`lessons.md`)
- Git dışı (yerel): `_yerel/` (kurum belgeleri, makale PDF'leri), `Arşiv/` (eski artıklar), `scratch/` (tek seferlik betikler), `logs/`

## Tahmin API'si (FastAPI)

Dondurulan CNN-TFT modelini (DL-001) val ve test pencerelerinde sunar. Kod: `src/pecan_forecasting/api.py`.

```bash
export PECAN_RUN_DIR="<Drive>/pecan/runs/DL-001"   # best.pt + preprocess.joblib (+ shap_values_test.npz)
.venv/bin/uvicorn pecan_forecasting.api:app --app-dir src --port 8000
```

Açılışta `best.pt` ve `preprocess.joblib` dondurulan SHA256 değerleriyle, scaler'lar yeniden kurulan veriyle karşılaştırılır; uyuşmazsa servis başlamaz. Veri yolu varsayılan `data/parquet/15min_eda.parquet`, değiştirmek için `PECAN_DATA`. CORS varsayılan olarak yalnız `http://localhost:3000` (Next.js) için açıktır; değiştirmek için virgülle ayrılmış `PECAN_CORS_ORIGINS`. Etkileşimli belge: `http://localhost:8000/docs`.

| Uç | Girdi | Çıktı |
|---|---|---|
| `GET /health` | — | model, haneler, val/test t0 aralıkları, SHAP pencere sayısı |
| `POST /predict` | `{"household_id": 661, "t0": "2018-11-02T14:00:00Z"}` | h = 1…4 hedef zamanları, q10/q50/q90 (kW), gerçek değer, persistence |
| `POST /explain` | aynı | VSN payları (`cnn_local` dahil), son sorgu dikkati (96 adım), kayıtlı SHAP (kW; pencere npz'de yoksa `null`) |

`t0` son ölçülen adımdır (`preds_<split>.parquet` → `t0_utc`); saat dilimi yoksa UTC kabul edilir. Geçerli pencere yoksa 404 döner. Testler: `.venv/bin/python -m pytest tests/test_api.py` (gerçek model karşılaştırması yalnız `PECAN_RUN_DIR` tanımlıyken koşar).

## Lisans

Proje ihtiyacına göre ekleyin.
