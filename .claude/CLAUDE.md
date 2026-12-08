# Pecan Load Forecasting — Proje Anayasası

## Proje Kimliği

- **Tez:** "Interpretable Hybrid Deep Learning for Residential Load Forecasting: A CNN-TFT and SHAP-based Approach using Pecan Street Data" (lisans bitirme projesi)
- **Veri:** Pecan Street Dataport, Austin TX, 2018 tam yıl, 25 hane, 15 dk çözünürlük. Modelleme tablosu: `data/parquet/15min_eda.parquet` (876k × 72). Hedef: `net_load` (= `grid` kolonu; ADR-011).
- **Geçilecek çıta:** test RMSE < 0.5051 (LightGBM, hedef `grid`, B_tight seti; BASE-018, ADR-011 — `reports/tables/model_benchmark.csv`). Eski 0.361 eski hedefe aittir ve kıyaslanamaz.
- **Teslim:** 5 Aralık 2026. Tek öncelik tezi eksiksiz teslim etmek.
- **Çalışma modeli:** Günlük 5+ saat (ADR-012); mikro görevler; JIT skill yükleme (`.cursor/skills/` yalnız aktif fazın uzmanlarını içerir)

## Yol Haritası ve Aktif Faz

> **AKTİF FAZ: 2 — CNN-TFT Doğrulama ve Mimari** (ADR-012, 2026-11-11)

| Faz | Kapsam | Durum |
|-----|--------|-------|
| 1 — Konsolidasyon | Plan + baseline katmanının sağlamlaştırılması: SSoT senkronu, deney kaydı, sızıntı/metrik testleri, baseline repro doğrulaması | ✅ Tamamlandı |
| 2 — CNN-TFT Doğrulama ve Mimari | ADR-011 (hedef + B_tight), tek yeniden koşu (BASE-012+), ADR-013 (karşılaştırma protokolü), shape testleri, smoke run | 🟢 AKTİF (12–23 Kas) |
| 3 — Eğitim ve Optimizasyon | Colab GPU (ADR-014; 63,5 CU); W&B/Optuna yalnız gerekirse | ⏳ 17–23 Kas |
| 4 — SHAP ve Açıklanabilirlik | VSN → attention → SHAP (ADR-005 sırası) | ⏳ 24–28 Kas |
| 5 — Tez Yazımı | Yeni bölümler + erratum + D1–D3; metin aktarımı 17 Kas'tan itibaren paralel | ⏳ 29 Kas–4 Ara |
| 5+ — FastAPI + UI | Sunum için çalışan sistem (ADR-012 notu 22 Kas) | ⏳ 6–11 Ara — yalnız tez 5 Ara'da bitince; gecikmede demo betiği |

> **Kapsam kararı (ADR-012, 2026-11-11):** Tez metni aktarımı modellemeyle paralel yürür. Yalnız AS-1, AS-2 ve AS-3'e hizmet eden işler yapılır. Plan kayarsa tarih değil kapsam daralır: hiperparametre araması → ek ufuklar → pytorch-forecasting paritesi. Günlük takvim: `tasks/todo.md`.
>
> **Araştırma soruları (Bitirme 1, Giriş):**
> - **AS-1:** Konut net yükü tahmininde başlangıç ML modelleri (Rastgele Orman ve gradyan artırma) hangi doğruluğu sağlamakta ve naif baseline'ları ne ölçüde aşmaktadır?
> - **AS-2:** Tahmini hangi öznitelikler sürüklemektedir ve ağaç tabanlı öznitelik önemi, model davranışını açıklamak için tek başına yeterli midir?
> - **AS-3:** Yorumlanabilir hibrit bir derin mimari (CNN-TFT + SHAP), bu başlangıç çizgisini hangi mekanizmalarla aşmayı hedeflemektedir? (Bitirme 2'de ölçülür; aşmazsa bu da sonuç olarak raporlanır.)

## Okuma Zinciri (her AI oturumu başında)

1. Bu dosya (anayasa + aktif faz)
2. `tasks/todo.md` (aktif görevler + takvim)

Yalnız görev gerektirdiğinde okunur: `second_brain/second_brain/00_project_index.md` (vault haritası), `second_brain/second_brain/01_hafiza/ana_not_defteri.md` (güncel durum + sonuçlar), `tasks/lessons.md` (dersler), ilgili ADR.

## Token Tasarrufu Kuralları (2026-11-11)

- **Oturum akışı (kullanıcı kararı, 2026-12-08):** Görevler aynı oturumda kesintisiz sürer; `/clear` önerilmez. Bağlam dolunca Claude Code otomatik compact yapar. Her mikro görev kendi commit'iyle biter, böylece compact sonrası durum git'ten ve `tasks/todo.md`'den okunabilir.
- **Model: yalnız Opus (kullanıcı kararı, 2026-11-22).** Bu projede Sonnet ya da başka model önerilmez; `Tip:` satırı ve model geçiş önerisi verilmez. Bu kural global `~/.claude/CLAUDE.md`'deki "Model tipi" kuralının yerine geçer.
- **Notebook'lar bütün okunmaz.** Yalnız ilgili hücre okunur (arama ya da hücre numarasıyla).
- **Uzun çıktılar dosyaya yazılır.** Eğitim ve yeniden koşu çıktıları log dosyasına gider; yalnız son satırları okunur.
- **Subagent yalnız kullanıcı isteyince.** Artifact/rapor da yalnız istenince üretilir.

## Single Source of Truth Haritası

Vault yolları `second_brain/second_brain/` köküne göredir.

| Bilgi türü | Tek yetkili kaynak |
|---|---|
| Yol haritası + aktif faz + kurallar | `.claude/CLAUDE.md` (bu dosya) |
| Güncel durum + sonuç özetleri | `01_hafiza/ana_not_defteri.md` |
| Deney kayıtları (run-level) | `experiments/experiment_log.md` |
| Seed / ortam / adlandırma kuralları | `checkpoints/reproducibility.md` |
| Mimari + kapsam kararları (ADR) | `02_planlama/architecture_decisions.md` |
| Tarihçe (değişmez arşiv) + günlük oturum kayıtları | `06_gunluk/` (`YYYY-MM-DD_oturum_ozeti.md`), `02_planlama/is_akisi_plani.md` (ARŞİV) |

## Günlük Kayıt (Journaling) Kuralı

- **Oturum kapanış kaydı zorunlu, en çok 5 satır (ADR-012):** Her çalışma oturumunun sonunda yapılanlar, kararlar ve sonraki oturumun ilk işi `second_brain/second_brain/06_gunluk/YYYY-MM-DD_oturum_ozeti.md` dosyasına yazılır.
- Gerekçe: dokümantasyon borcunu (Faz 1 denetiminde tespit edilen T4/R5 deseni) günlük olarak sıfırlamak; oturumlar arası bağlam kaybını önlemek.
- **Hedefli literatür listesi (ADR-012):** 24 Kas'a kadar Lundberg–Lee (2017) ve yorumlanabilirlik ölçütünü destekleyen doğrulanmış 1 kaynak. Her kaynak, kullanıldığı oturumda `05_tez/literature_notes.md`'ye 3–5 satırlık notla işlenir.

## Zorunlu ML Kuralları

- **Tensor Shape Validation:** Her model değişikliğinde sentetik tensörle forward pass + shape assertion (DL fazında `tests/test_model_shapes.py`).
- **Deney Takibi:** Her eğitim/değerlendirme koşusu `experiments/experiment_log.md`'ye kaydedilir: seed, config, ortam, süre, metrikler. Seed=42 (`trainer.py::set_seed`, CuDNN deterministic dahil).
- **Eğitim Ortamı ve Onay (ADR-014):** Varsayılan ortam Colab GPU; ancak her koşunun ortamı (Colab ya da yerel) ve Colab GPU tipi kullanıcının kararıdır. Claude seçmez, seçim aşamasında haber verir. Her eğitimden önce amaç, config, ortam/GPU seçenekleri, tahmini süre ve CU kullanıcıya sunulur; kullanıcı karar vermeden koşu başlatılmaz. GPU tipi ve harcanan CU deney kaydına yazılır.
- **Sızıntı Guard'ları:** Kronolojik split (ADR-009: train ≤ 2018-08-31, val ≤ 2018-10-15 UTC), scaler yalnız train'e fit, birincil feature seti B_tight (ham `grid`/`solar` hariç). `tests/` ile doğrulanır.
- **Kapsam değişikliği = ADR:** Erteleme ve iptal dahil, karar oturumunda `architecture_decisions.md`'ye işlenir.
- **1 mikro görev = 1 commit:** Anlamlı, küçük, izlenebilir commit'ler.

---

## Workflow Orchestration

### 1. Plan Mode for Structural Changes Only
- Enter plan mode only for structural changes or architectural decisions (new module, target/feature change, ADR)
- Small, well-defined micro tasks run directly, without plan mode
- If something goes sideways, stop and re-plan instead of pushing on

### 2. Subagent Strategy
- Do not spawn subagents unless the user asks (each one starts cold and re-reads context)
- Search and read with direct tools; read only the part of a file that is needed

### 3. Self-Improvement Loop
- When a user correction will matter in future sessions, add a short rule to `tasks/lessons.md` that prevents the same mistake

### 4. Verification Before Done
- Never mark a task complete without proving it works
- Diff behavior between main and your changes when relevant
- Run tests, check logs, demonstrate correctness

### 5. Autonomous Bug Fixing
- When given a bug report: just fix it. Don't ask for hand-holding
- Point at logs, errors, failing tests - then resolve them
- Zero context switching required from the user

## Task Management

1. **Plan First**: Write plan to `tasks/todo.md` with checkable items
2. **Verify Plan**: For structural changes (see Plan Mode above), check in before starting implementation
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: Summarize what changed when a micro task finishes
5. **Document Results**: Add review section to `tasks/todo.md`
6. **Capture Lessons**: Update `tasks/lessons.md` after corrections
7. **Daily Journal**: Her çalışma oturumunun sonunda `second_brain/second_brain/06_gunluk/YYYY-MM-DD_oturum_ozeti.md` dosyasına en çok 5 satırlık kayıt yazılır (bkz. "Günlük Kayıt Kuralı")
8. **Hedefli Literatür**: Kaynaklar ADR-012'deki tarihli listeye göre okunur; her kaynak kullanıldığı oturumda `second_brain/second_brain/05_tez/literature_notes.md`'ye 3–5 satırlık notla işlenir.

## Core Principles

- **Simplicity First**: Make each change as simple as possible and touch only what the task needs.
- **Root causes**: Fix the cause, not the symptom; no temporary patches.
