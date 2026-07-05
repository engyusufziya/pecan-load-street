# Pecan Load Forecasting — Proje Anayasası

## Proje Kimliği

- **Tez:** "Interpretable Hybrid Deep Learning for Residential Load Forecasting: A CNN-TFT and SHAP-based Approach using Pecan Street Data" (lisans bitirme projesi)
- **Veri:** Pecan Street Dataport, Austin TX, 2018 tam yıl, 25 hane, 15 dk çözünürlük. Modelleme tablosu: `data/parquet/15min_eda.parquet` (876k × 72). Hedef: `net_load`.
- **Geçilecek çıta:** test RMSE < 0.361 (XGBoost, B_tight seti — `reports/tables/model_benchmark.csv`)
- **Çalışma modeli:** Günlük 1.5-2 saatlik oturumlar; mikro görevler; JIT skill yükleme (`.cursor/skills/` yalnız aktif fazın uzmanlarını içerir)

## Yol Haritası ve Aktif Faz

> **AKTİF FAZ: 1 — Konsolidasyon**

| Faz | Kapsam | Durum |
|-----|--------|-------|
| 1 — Konsolidasyon | Plan + baseline katmanının sağlamlaştırılması: SSoT senkronu, deney kaydı, sızıntı/metrik testleri, baseline repro doğrulaması | 🟢 AKTİF |
| 2 — CNN-TFT Doğrulama ve Mimari | Shape testleri, smoke run, karşılaştırma protokolü ADR'si | ⏸️ ERTELENDİ (ADR-010) — kullanıcı açıkça isteyene kadar başlanmaz |
| 3 — Eğitim ve Optimizasyon (Colab) | W&B, hiperparametre arama, checkpoint'ler | ⏸️ ERTELENDİ |
| 4 — SHAP ve Açıklanabilirlik | VSN → attention → SHAP (ADR-005 sırası) | ⏸️ ERTELENDİ |
| 5 — Tez Yazımı | LaTeX, iz sürülebilir sonuçlar | ⏳ Bekliyor |
| 5+ — FastAPI + UI | MVP | 🚫 Kapsam dışı — çekirdek bitmeden başlanmaz |

> **Kapsam kararı (2026-07-05):** Akademik tez yazımı ve literatür taraması (Faz 5), çekirdek AI/modelleme fazları (2-4) tamamlanmadan başlatılmaz. Öncelik tamamen modelleme ve deneysel başarıdır.

## Okuma Zinciri (her AI oturumu başında)

1. Bu dosya (anayasa + aktif faz)
2. `second_brain/second_brain/00_project_index.md` (vault haritası)
3. `second_brain/second_brain/01_hafiza/ana_not_defteri.md` (güncel durum + sonuçlar)
4. `tasks/todo.md` (aktif görevler) + `tasks/lessons.md` (dersler)

## Single Source of Truth Haritası

| Bilgi türü | Tek yetkili kaynak |
|---|---|
| Yol haritası + aktif faz + kurallar | `.claude/CLAUDE.md` (bu dosya) |
| Güncel durum + sonuç özetleri | `01_hafiza/ana_not_defteri.md` |
| Deney kayıtları (run-level) | `experiments/experiment_log.md` |
| Seed / ortam / adlandırma kuralları | `checkpoints/reproducibility.md` |
| Mimari + kapsam kararları (ADR) | `02_planlama/architecture_decisions.md` |
| Tarihçe (değişmez arşiv) + günlük oturum kayıtları | `06_gunluk/` (`YYYY-MM-DD_oturum_ozeti.md`), `02_planlama/is_akisi_plani.md` (ARŞİV) |

## Günlük Kayıt (Journaling) Kuralı

- **Oturum kapanış kaydı zorunlu:** Her çalışma oturumunun sonunda, o gün yapılan geliştirmeler, karşılaşılan hatalar, alınan kararlar ve sonraki oturuma bırakılan handoff notları `second_brain/second_brain/06_gunluk/YYYY-MM-DD_oturum_ozeti.md` formatında dokümante edilir.
- Gerekçe: dokümantasyon borcunu (Faz 1 denetiminde tespit edilen T4/R5 deseni) günlük olarak sıfırlamak; 1.5-2 saatlik oturum kısıtında bağlam kaybını önlemek.
- **Literatür mikro-doz kuralı (2026-07-05):** Literatür taraması mikro-doz stratejisiyle yönetilecektir. Her oturum kaydının sonuna "Günün Literatür Mikro-Dozu" başlığıyla, incelenen akademik bir kaynaktan proje hedefleriyle (CNN-TFT, zaman serisi tahmini, SHAP) bağ kuran 1-2 paragraflık konsantre özet eklenecek ve bu notlar `05_tez/literature_notes.md` dosyasında da biriktirilecektir. Gerekçe: R8 riskini (boş tez katmanı) oturum başına ~10 dk maliyetle eritmek.

## Zorunlu ML Kuralları

- **Tensor Shape Validation:** Her model değişikliğinde sentetik tensörle forward pass + shape assertion (DL fazında `tests/test_model_shapes.py`).
- **Deney Takibi:** Her eğitim/değerlendirme koşusu `experiments/experiment_log.md`'ye kaydedilir: seed, config, ortam, süre, metrikler. Seed=42 (`trainer.py::set_seed`, CuDNN deterministic dahil).
- **Sızıntı Guard'ları:** Kronolojik split (ADR-009: train ≤ 2018-08-31, val ≤ 2018-10-15 UTC), scaler yalnız train'e fit, birincil feature seti B_tight (ham `grid`/`solar` hariç). `tests/` ile doğrulanır.
- **Kapsam değişikliği = ADR:** Erteleme ve iptal dahil, karar oturumunda `architecture_decisions.md`'ye işlenir.
- **1 mikro görev = 1 commit:** Anlamlı, küçük, izlenebilir commit'ler.

---

## Workflow Orchestration

### 1. Plan Mode Default
- Enter plan mode for ANY non-trivial task (3+ steps or architectural decisions)
- If something goes sideways, STOP and re-plan immediately - don't keep pushing
- Use plan mode for verification steps, not just building
- Write detailed specs upfront to reduce ambiguity

### 2. Subagent Strategy
- Use subagents liberally to keep main context window clean
- Offload research, exploration, and parallel analysis to subagents
- For complex problems, throw more compute at it via subagents
- One task per subagent for focused execution

### 3. Self-Improvement Loop
- After ANY correction from the user: update `tasks/lessons.md` with the pattern
- Write rules for yourself that prevent the same mistake
- Ruthlessly iterate on these lessons until mistake rate drops
- Review lessons at session start for relevant project

### 4. Verification Before Done
- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Ask yourself: "Would a staff engineer approve this?"
- Run tests, check logs, demonstrate correctness

### 5. Demand Elegance (Balanced)
- For non-trivial changes: pause and ask "is there a more elegant way?"
- If a fix feels hacky: "Knowing everything I know now, implement the elegant solution"
- Skip this for simple, obvious fixes - don't over-engineer
- Challenge your own work before presenting it

### 6. Autonomous Bug Fixing
- When given a bug report: just fix it. Don't ask for hand-holding
- Point at logs, errors, failing tests - then resolve them
- Zero context switching required from the user
- Go fix failing CI tests without being told how

## Task Management

1. **Plan First**: Write plan to `tasks/todo.md` with checkable items
2. **Verify Plan**: Check in before starting implementation
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: High-level summary at each step
5. **Document Results**: Add review section to `tasks/todo.md`
6. **Capture Lessons**: Update `tasks/lessons.md` after corrections
7. **Daily Journal**: Her çalışma oturumunun sonunda, o gün yapılan geliştirmeler `second_brain/second_brain/06_gunluk/` dizini altında `YYYY-MM-DD_oturum_ozeti.md` formatında dökümante edilecektir (bkz. "Günlük Kayıt Kuralı")
8. **Literatür Mikro-Doz**: Literatür taraması mikro-doz stratejisiyle yönetilecektir. Her oturum kaydının sonuna incelenen akademik bir kaynaktan 1-2 paragraflık konsantre özet eklenecek ve bu notlar `second_brain/second_brain/05_tez/literature_notes.md` dosyasında da biriktirilecektir.

## Core Principles

- **Simplicity First**: Make every change as simple as possible. Impact minimal code.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Changes should only touch what's necessary. Avoid introducing bugs.
