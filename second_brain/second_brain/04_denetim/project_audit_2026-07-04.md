# Project Audit Raporu — Pecan Load Forecasting

**Tarih:** 2026-07-04
**Kapsam:** Çalışma dizinindeki tüm klasörler, dosyalar, notebook'lar, Python modülleri ve veri akışı. Salt okuma ile hazırlandı; hiçbir dosya değiştirilmedi, hiçbir varsayım yapılmadı. Her madde dosya sisteminden doğrulanmıştır.

---

## 1. Yönetici Özeti

Proje **Bitirme 1 (baseline) aşamasını fiilen tamamlamış**, Faz 2'nin (CNN-TFT) kod iskeletini yazmış ama **hiç çalıştırmamış** durumda:

- ✅ **Tamamlanmış:** ETL hattı (CSV → Parquet, DuckDB), EDA, özellik mühendisliği, sızıntı-kontrollü baseline benchmark (7 model + 2 naive referans). En iyi baseline: **XGBoost, RMSE 0.361 / R² 0.970** (B_tight set).
- 🟡 **Yazılmış ama hiç çalıştırılmamış:** `src/pecan_forecasting/` altındaki PyTorch CNN-TFT hibrit mimari (1.692 satır) — eğitim döngüsü yok, checkpoint yok, deney kaydı yok.
- ❌ **Boş / eksik:** Notebook 05-06 (stub), `scripts/` altındaki 5 eğitim scripti (hepsi tek satır TODO), `experiments/experiment_log.md` (boş şablon), `tasks/` klasörü (CLAUDE.md referans veriyor ama mevcut değil).

---

## 2. Dizin Yapısı (doğrulanmış)

```
pecan-load-forecasting/
├── CLAUDE.md                  # Proje anayasası (iş akışı + gömülü senior-architect + graphify)
├── README.md, references.bib  # references.bib: 15 KB bibliyografya
├── requirements_local.txt / requirements_colab.txt
├── .cursor/skills/            # senior-architect.md, zero-hallucination-coder.md
├── .claude/skills/graphify/   # graphify SKILL.md
├── data/
│   ├── raw/                   # 15min CSV (165 MB), 1min CSV (2.4 GB), Open-Meteo CSV (188 KB)
│   ├── parquet/               # 8 işlenmiş parquet (~330 MB) — asıl veri hattı burada
│   ├── processed/, samples/   # BOŞ (.gitkeep)
├── notebooks/                 # 01-04 dolu ve çalıştırılmış; 05-06 stub
├── scripts/                   # 5 script, hepsi TODO stub
├── src/pecan_forecasting/     # Gerçek kütüphane kodu (PyTorch), 1.692 satır
├── checkpoints/               # xgb_B.ubj, lgb_B.pkl, catboost_B.cbm, 2 scaler, reproducibility.md
├── experiments/experiment_log.md   # BOŞ şablon
├── reports/                   # figures/ (30 PNG), tables/ (6 CSV), thesis_notes.md (boş)
├── logs/                      # BOŞ
├── second_brain/second_brain/ # Obsidian: ADR'ler, iş akışı planı, veri sözlüğü, tez taslağı
└── claude-skills/             # Üçüncü parti skill deposu (klon) — proje kodu değil
```

---

## 3. Veri Akışı

### 3.1 Ham veri (`data/raw/`)
| Dosya | Boyut | İçerik |
|---|---|---|
| `15minute_data_austin.csv` | 165 MB | 873.286 satır × 79 kolon, 25 hane, Austin 2018 — "altın tablo" |
| `1minute_data_austin.csv` | 2.4 GB | ~13,1 M satır — yalnızca 15 dk'lık volatilite özellikleri türetmek için |
| `open-meteo-30.26N97.69W157m.csv` | 188 KB | Hava durumu (Austin koordinatları) |

### 3.2 Parquet hattı (`data/parquet/`, DuckDB ETL — notebook 02)
```
15min_austin (14 MB) ─┐
1min_austin (142 MB) → 1min_agg_15min (17 MB) ─┤
weather_austin_2018 (83 KB) ──────────────────┤
        → 15min_merged (29 MB) → 15min_imputed (34 MB) → 15min_clean (35 MB)
        → 15min_eda.parquet (62 MB)  ← MODELLEME TABLOSU
```
**Modelleme tablosu:** 876.000 satır × 72 kolon, hedef = `net_load`. 25 dataid (19 solarlı / 6 solarsız). `net_load` ort. 0,294 / std 2,411. lag96 doluluk %98,89. (Kaynak: `reports/tables/dataset_summary.csv`)

### 3.3 Bölünme ve sızıntı kontrolü (`src/pecan_forecasting/data.py`)
- `chronological_split`: train ≤ 2018-08-31, val ≤ 2018-10-15, test sonrası. Kronolojik — rastgele karıştırma yok.
- İki özellik seti tanımlı:
  - **B_tight** (birincil, ~45 özellik): sızıntıya açık `grid` / `solar` kolonları hariç.
  - **A_wide** (sızıntı referansı): ham `grid`, `grid_1m_mean`, `solar` dahil — kasıtlı üst sınır ölçümü.
- Scaler yalnızca train üzerinde fit ediliyor ve persist ediliyor (`features.py`, `checkpoints/scaler_*.pkl`).

---

## 4. Kod Envanteri

### 4.1 `src/pecan_forecasting/` — 1.692 satır, PyTorch (yazılmış, **hiç eğitilmemiş**)
| Modül | Satır | İçerik |
|---|---|---|
| `data.py` | 135 | Veri yükleme, `chronological_split`, `FEATURE_SETS` (A_wide/B_tight) |
| `features.py` | 464 | Döngüsel zaman özellikleri, lag/rolling, Open-Meteo (CDD/HDD), scaler, tensör pencereleme |
| `metrics.py` | 226 | MAE/RMSE/MAPE/sMAPE/pinball + persistence & seasonal-naive baseline'lar |
| `trainer.py` | 115 | `set_seed(42)` (tam determinizm), checkpoint save/load, `find_best_checkpoint` |
| `explainability.py` | 257 | VSN önem skorları, attention ısı haritası, SHAP GradientExplainer (ADR-005 sırası) |
| `models/cnn.py` | 104 | `Conv1dBlock` + `LocalCNNExtractor` (1D CNN) |
| `models/tft.py` | 238 | Sıfırdan TFT: GLU, GRN, VSN, LSTM encoder, MultiheadAttention, quantile head [0.1, 0.5, 0.9], `_attn_weights` XAI kancası |
| `models/hybrid.py` | 129 | `CNNTFTHybrid` (CNN → projeksiyon → concat → TFT) + pinball loss |

### 4.2 Notebook'lar
| Notebook | Durum | İçerik |
|---|---|---|
| `01_schema_check` | ✅ Çalıştırılmış | Şema doğrulama |
| `02_csv_to_parquet` | ✅ Çalıştırılmış | DuckDB ETL hattı |
| `03_initial_eda` | ✅ Çalıştırılmış (1,76 MB) | Ana EDA — çıktılar `reports/figures/`'a |
| `04_baseline_model` | ✅ Çalıştırılmış | Baseline benchmark — `model_benchmark.csv` üretti |
| `05_tft_prototype` | ❌ Stub (tek boş hücre) | — |
| `06_explainability_check` | ❌ Stub | — |

### 4.3 `scripts/` — **tamamı stub**
`convert_csv_to_parquet.py`, `create_sample.py`, `train_baseline.py`, `train_tft.py`, `train_hybrid.py` — her biri path/seed kurulumu + tek `# TODO`. Gerçek iş notebook'larda ve `src/`'de.

---

## 5. Baseline Sonuçları (`reports/tables/model_benchmark.csv`)

**B_tight (sızıntı-kontrollü, geçerli benchmark)** — test seti ~184,5 K satır:

| Model | RMSE | MAE | R² | sMAPE | Eğitim (sn) |
|---|---|---|---|---|---|
| Persistence (lag1) | 0,679 | 0,331 | 0,892 | 32,9 | 0 |
| SeasonalNaive (lag672) | 1,837 | 1,010 | 0,212 | 67,1 | 0 |
| Ridge | 0,632 | 0,399 | 0,907 | 52,3 | 17 |
| ElasticNet | 0,653 | 0,407 | 0,900 | 50,6 | 20 |
| RandomForest | 0,413 | 0,207 | 0,960 | 23,4 | 311 |
| LightGBM | 0,370 | 0,187 | 0,968 | 22,3 | 28 |
| **XGBoost** ⭐ | **0,361** | **0,186** | **0,970** | **22,1** | 18 |
| CatBoost | 0,361 | 0,187 | 0,970 | 22,5 | 107 |

**A_wide (sızıntı referansı — gerçek hedef DEĞİL):** Ridge/LightGBM/CatBoost R² ≈ 0,999, RMSE ≈ 0,05. Ham `grid`/`solar` kolonlarının hedefi neredeyse deterministik belirlediğini kanıtlıyor; sızıntı denetiminin doğru kurgulandığını gösteren kasıtlı kontrol.

**Not:** CSV'de `Ridge_A` ve `LightGBM_A` satırları mükerrer (2'şer kez) kayıtlı — kozmetik bir temizlik adayı.

**CNN-TFT için hedef çıta: test RMSE < 0,361** (XGBoost'u geçmek).

Kayıtlı artefaktlar: `checkpoints/xgb_B.ubj` (19 MB), `lgb_B.pkl` (12 MB), `catboost_B.cbm` (8,5 MB), `scaler_train.pkl`, `scaler_net_load.pkl`. 30 figür (`model_benchmark_B.png`, `best_model_pred_vs_true.png`, `acf_pacf.png`, `scenario_A_vs_B.png` vb.).

---

## 6. MLOps ve Yeniden Üretilebilirlik Durumu

| Alan | Durum |
|---|---|
| Git | ✅ Repo başlatılmış, tek commit (`e50620c "Initial commit"`), `origin/main` remote'u bağlı. 🟡 Working tree'de commit edilmemiş değişiklikler var (ağırlıklı olarak silinmiş `graphify-out/cache/` dosyaları). |
| Random seed | ✅ `trainer.py`'de `set_seed(42)` tam determinizmle tanımlı; `checkpoints/reproducibility.md`'de seed tablosu var |
| Deney takibi | ❌ `experiments/experiment_log.md` boş şablon; W&B/MLflow'a hiç run loglanmamış (wandb sadece `requirements_colab.txt`'de) |
| Checkpoint konvansiyonu | ✅ Tanımlı: `{model}_{range}_epoch{NNN}_mae{X}.pt` (`reproducibility.md`) — henüz hiç DL checkpoint yok |
| Tensor shape validation | ❌ Kural CLAUDE.md'de zorunlu ama kodda/testte karşılığı yok (test klasörü mevcut değil) |
| `tasks/todo.md`, `tasks/lessons.md` | ❌ CLAUDE.md iş akışı bunlara referans veriyor; `tasks/` klasörü mevcut değil |
| `.gitignore` | ✅ data/, checkpoints/, logs/, wandb/, .venv, .env kapsanıyor |
| Ortamlar | `requirements_local.txt` (temel + baseline stack) / `requirements_colab.txt` (+ pytorch-lightning, wandb, optuna, shap) |

---

## 7. Dokümantasyon (second_brain)

Mevcut ve dolu: `is_akisi_plani.md` (6 fazlı iş akışı), `architecture_decisions.md` (ADR-001…008), `veri_sozlugu.md`, `03_eda_dokumantasyon.md`, `literature_notes.md`, `thesis_outline.md`, `00_project_index.md`, `pecan_load_forecasting_technical_documentation.md`.
Boş/şablon: `reports/thesis_notes.md`, `experiments/experiment_log.md`, `experiment_notes.md`.

---

## 8. Tespit Edilen Boşluklar ve Riskler (Faz 1 girdisi)

1. **DL hattı hiç ateşlenmemiş:** `src/` kodu statik olarak var ama tek bir forward pass / eğitim koşusu kanıtı yok. İlk somut risk: tensör boyut uyuşmazlıkları (CLAUDE.md'nin shape-validation kuralının tam hedefi).
2. **Deney takibi fiilen sıfır:** Baseline sonuçları var ama tek kaynak CSV; run-level metadata (seed, config, süre, ortam) yapılandırılmış biçimde loglanmamış.
3. **Test altyapısı yok:** `tests/` klasörü mevcut değil; shape-validation kuralı otomatikleştirilmemiş.
4. **`tasks/` klasörü eksik:** CLAUDE.md iş akışının (todo.md, lessons.md) çalışması için oluşturulması gerekiyor.
5. **Git hijyeni:** Tek commit var; `graphify-out/cache/` silmeleri commit edilmemiş; baseline çalışması (notebook 01-04, src/) commit geçmişinde ayrıştırılmamış tek blok halinde.
6. **Kozmetik:** `model_benchmark.csv`'de mükerrer A_wide satırları; `scripts/` stub'ları ile notebook'lar arasında kaynak-of-truth belirsizliği.
7. **CLAUDE.md içine gömülü senior-architect metni:** Aynı içerik hem `CLAUDE.md`'de (343 satır) hem `.cursor/skills/senior-architect.md`'de — her oturumda bağlama yüklenen gereksiz tekrar; JIT skill prensibiyle çelişiyor.

---

## 9. Faz Hazırlık Değerlendirmesi

| Faz | Hazırlık |
|---|---|
| Faz 1 — Denetim & MLOps temelleri | 🟢 Bu rapor Faz 1'in ilk çıktısı. Kalan: sızıntı denetiminin bağımsız doğrulaması, test/CI iskeleti, deney takibi kurulumu, git hijyeni |
| Faz 2 — CNN-TFT mimari | 🟡 Kod yazılmış; smoke test + shape validation ile doğrulanmayı bekliyor |
| Faz 3 — Eğitim & optimizasyon | 🔴 Eğitim scriptleri boş; Colab/W&B akışı kurulmamış |
| Faz 4 — SHAP & açıklanabilirlik | 🟡 `explainability.py` hazır; eğitilmiş model olmadan çalıştırılamaz |
| Faz 5 — Tez yazımı | 🟡 `thesis_outline.md` + `references.bib` mevcut; içerik boş |
