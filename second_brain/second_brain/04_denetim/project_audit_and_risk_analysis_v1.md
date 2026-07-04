---
title: Proje İş Akışı Analizi ve Risk Değerlendirme Raporu (v1)
tarih: 2026-07-04
tur: workflow-analizi + risk-analizi
kaynaklar: second_brain notları (10 dosya), .claude/CLAUDE.md, experiments/experiment_log.md, checkpoints/reproducibility.md, reports/thesis_notes.md
iliskili: "[[project_audit_2026-07-04]]"
tags: [audit, workflow, swot, bpm, risk, ssot]
---

# Proje İş Akışı Analizi ve Değerlendirme Raporu

**Tarih:** 2026-07-04
**Kapsam:** `second_brain/` altındaki 10 doküman, `.claude/CLAUDE.md`, `experiments/experiment_log.md`, `checkpoints/reproducibility.md`, `reports/thesis_notes.md` ve [[project_audit_2026-07-04]] teknik denetim raporu. Tüm bulgular dokümanlardan doğrulanmıştır; tahmin içeren hiçbir madde yoktur.

---

## Aşama 1 — Mevcut Durum Analizi

**Proje konumu:** Bitirme 1 (baseline) fiilen tamamlanmış; derin öğrenme aşamasının kodu yazılmış ama hiç çalıştırılmamış. Dokümantasyon katmanı ise **kod katmanının ~3 hafta gerisinde** donmuş durumda (çoğu not son olarak 2026-05-13'te güncellenmiş; tek istisna 2026-06-09 tarihli teknik dokümantasyon).

| Durum | İşler |
|---|---|
| ✅ Tamamlanmış | ETL (DuckDB, 8 parquet), EDA + feature audit (94→72 kolon), tabular benchmark (XGBoost RMSE 0,361 / R² 0,970), sızıntı kontrolü (A_wide/B_tight tasarımı), ADR-001…008, teknik dokümantasyon (1.411 satır), git deposu + skill altyapısı (2026-07-04) |
| 🟡 Yazılmış, doğrulanmamış | `src/` altındaki CNN-TFT hattı (1.692 satır PyTorch) — tek forward pass kanıtı yok |
| ❌ Hiç başlamamış | DL eğitimi, W&B/deney kaydı, SHAP koşusu, test altyapısı, tez içeriği (`thesis_outline`, `literature_notes`, `thesis_notes`, `experiment_notes` fiilen boş) |

**Alınmış ve net kararlar:** ADR-001 (1min+15min, 1s dışarıda), ADR-002 (net_load tanımı), ADR-003 (15 dk frekans), ADR-004 (CNN→TFT projeksiyon), ADR-005 (XAI sıralaması: VSN → attention → SHAP), ADR-006 (UTC/DST), ADR-008 (PostgreSQL red).

**Belirsiz / askıda kararlar:**
1. **Qdrant (ADR-007):** Karar "alınmış" görünüyor ama hiç uygulanmamış — `vector_store.py` yok, ingestion notebook'u yok ve güncel 5 fazlı yol haritasında Qdrant hiç geçmiyor. Karar fiilen askıda: ne iptal edilmiş ne yürütülmüş.
2. **Yol haritasının kendisi:** `is_akisi_plani.md` 6 fazlı (Qdrant dahil); güncel plan 5 fazlı (Qdrant yok). **5 fazlı plan hiçbir dosyada yazılı değil** — yalnızca konuşma bağlamında yaşıyor.
3. **DL split oranı:** Plan %70/15/15 diyor; uygulanan tarih-bazlı split fiilen ≈%65/13/22. Hangisinin tez metnine gireceği belirsiz.
4. **Baseline-DL karşılaştırma tasarımı:** Benchmark tek-adım (15 dk) tahmin; CNN-TFT hedefi horizon=4 (1 saat). Bu ikisi metodolojik olarak doğrudan kıyaslanamaz — tezin ana karşılaştırma tablosunun tasarımı henüz kararlaştırılmamış.

---

## Aşama 2 — As-Is Workflow (dokümanlardan yeniden inşa)

Dokümanların tarif ettiği değil, **fiilen yürütülmüş** akış şudur:

**Faz 0 — Kurulum (2026-05-11)**
Amaç: ortam + kurallar + iskelet. Girdi: ham CSV'ler. Çıktı: `.venv`, `.cursorrules` + `data-analyst`/`deep-learning` skill'leri (bugün mevcut değil), `src/` iskeleti, ADR-001…005, vault. Sorumlu: kullanıcı + Cursor/AI. Doküman: günlük not, `is_akisi_plani`, `architecture_decisions`.

**Faz 1 — ETL (2026-05-12)**
Amaç: CSV → temiz parquet. Girdi: 2,4 GB + 165 MB CSV + Open-Meteo CSV. Çıktı: `15min_clean.parquet` (876k × 94). Bağımlılık: ADR-001/006. Doküman: ADR-006/007/008 aynı gün eklendi; `ana_not_defteri` sonuç tablosuna satır işlendi. **Ancak `is_akisi_plani` Aşama 1 checkbox'ları hiç işaretlenmedi.**

**Faz 2 — EDA + Feature (2026-05-13)**
Amaç: kolon denetimi + özellik seti. Çıktı: `15min_eda.parquet` (876k × 72), 8 figür, 4 tablo, `03_eda_dokumantasyon.md` (654 satır — projenin en iyi dokümante edilmiş fazı). Plan dosyasına "✅ TAMAMLANDI" bloğu eklendi — tek güncellenen faz.

**Faz 3 — Tabular Benchmark (2026-05-13)**
Amaç: baz çıta. Çıktı: `model_benchmark.csv`, 3 checkpoint, figürler. **Sapmalar:** Planda "Colab'da" deniyordu → lokalde koşuldu; planda LazyPredict merkezli → fiilen doğrudan 7 model; planda "`experiment_log.md`'e kayıt" zorunluydu → **hiç kayıt yapılmadı**; `ana_not_defteri` "Aktif hedefler" listesi güncellenmedi (baseline hâlâ açık görev görünüyor).

**Faz 3.5 — Dokümantasyon sıçraması (2026-06-09)**
`pecan_load_forecasting_technical_documentation.md` yazıldı — güncel durumu doğru yansıtan **tek** doküman. Ancak vault'taki diğer notlarla senkronize edilmedi.

**Faz 4 — Süreç altyapısı (2026-07-04)**
Git commit'leri, JIT skill kurulumu, denetim raporu, vault reorganizasyonu.

**As-Is akışın yapısal özelliği:** Her fazda üretim (kod/çıktı) gerçekleşiyor, ama **faz kapanışı** (plan işaretleme, deney kaydı, hafıza güncelleme) sistematik olarak atlanıyor. Dokümantasyon "akış sırasında" değil "ara sıra toplu" yapılıyor.

---

## Aşama 3 — Tutarlılık Analizi

| # | Tutarsızlık | Nerede | Neden problem | Etki | Çözüm önerisi |
|---|---|---|---|---|---|
| T1 | **Çift yol haritası:** 6 fazlı plan (Qdrant'lı) vs 5 fazlı güncel plan (yalnızca konuşmada, hiçbir dosyada yok) | `is_akisi_plani.md` ↔ konuşma bağlamı | Projenin anayasal planı diskte yok; AI ajanları eski planı okuyup Qdrant'a yönlenebilir | **Yüksek** | 5 fazlı planı tek yetkili yol haritası dosyası olarak yazın; `is_akisi_plani`'yi "arşiv/tarihçe" olarak işaretleyin |
| T2 | **Qdrant limbo:** ADR-007 "karar verildi" diyor, kod/notebook yok, yeni planda geçmiyor | `architecture_decisions.md`, `is_akisi_plani.md` §1.5, teknik dok §9.2/9.3.3 | Alınmış görünen ama yürütülmeyen ADR, ADR mekanizmasının güvenilirliğini bozar | **Yüksek** | ADR-007'ye "Superseded / Deferred" durumu ekleyin (ADR'ler değiştirilmez, durum notu alır) |
| T3 | **Notebook numarası kayması:** İndeks 04=qdrant, 05=baseline, 06=tft diyor; gerçek: 04=baseline, 05=tft, 06=explainability | `00_project_index.md` haritası (2026-07-04'te uyarı eklendi ama içerik duruyor) | Yeni bir AI ajanı/okuyucu var olmayan dosyaya yönlenir | Orta | Haritayı gerçek dosya adlarıyla yeniden yazın |
| T4 | **Birincil hafıza 1 faz geride:** `ana_not_defteri` "Aktif hedefler"de baseline açık görev; oysa 2026-05-13'te bitti | `ana_not_defteri.md` §Aktif hedefler ↔ `model_benchmark.csv` | "Birincil hafıza" iddiasındaki dosya yanlış durum bildiriyor — AI ajanı biteni yeniden yapabilir | **Yüksek** | Her faz kapanışında `ana_not_defteri` güncellemesini zorunlu çıktı yapın |
| T5 | **Dört ayrı sonuç kaydı yeri, ikisi boş:** `experiment_log.md` (boş), `reproducibility.md` koşu tablosu (boş), `ana_not_defteri` tablosu (dolu), `model_benchmark.csv` (dolu) | 4 dosya | Single Source of Truth yok; tez yazarken hangi kaynağa güvenileceği belirsiz; plan §2.10'un zorunlu kıldığı kayıt yapılmamış | **Yüksek** | Tek deney kaydı dosyası belirleyin; diğerleri ona link versin |
| T6 | **"Altın tablo" tanımı çelişkili:** İndeks `15min_clean.parquet` diyor; modelleme fiilen `15min_eda.parquet` üzerinde | `00_project_index.md` ↔ `data.py`, teknik dok | Veri soyu (lineage) belirsizleşir; yanlış tabloyla deney koşulabilir | Orta | İndekste "altın tablo = 15min_eda.parquet (modelleme), 15min_clean = ara katman" netleştirin |
| T7 | **Var olmayan araçlara referans:** İndeks `vector_store.py`'yi kod listesinde sayıyor; günlük not `.cursorrules` + `data-analyst`/`deep-learning` skill'lerinden bahsediyor — hiçbiri diskte yok | `00_project_index.md`, günlük not | Okuyucu/ajan var olmayan altyapı varsayar | Orta | İndeksten kaldırın; günlük not tarihsel kayıt olduğundan dokunmayın |
| T8 | **CLAUDE.md'de yol haritası yok:** Kök CLAUDE.md silindi; `.claude/CLAUDE.md` yalnızca çalışma prensipleri içeriyor — faz, hedef, kısıt yok | `.claude/CLAUDE.md` | "Proje anayasası" projenin **ne** olduğunu anlatmıyor, sadece **nasıl** çalışılacağını | **Yüksek** | CLAUDE.md'ye kısa proje kimliği + 5 faz + aktif faz işaretçisi ekleyin |
| T9 | **CLAUDE.md `tasks/todo.md`+`lessons.md` istiyor, klasör yok** | `.claude/CLAUDE.md` §Task Management | İş akışı kuralı hiç operasyonelleşmemiş; kural-gerçeklik uyumsuzluğu kuralların tümünü aşındırır | Orta | `tasks/` oluşturun ya da kuralı vault'a yönlendirin (ikisinden biri) |
| T10 | **Split oranı çelişkisi:** Plan %70/15/15; uygulanan tarih-bazlı ≈%65/13/22 | `is_akisi_plani` §2.13 ↔ `data.py`, benchmark CSV | Tezde metodoloji bölümü yazılırken çelişki çıkar | Orta | ADR olarak tarih-bazlı split'i gerekçesiyle kayda geçirin |
| T11 | **ADR sıralaması bozuk** (005, 008'den sonra) ve ADR-005 tarihi 001'den önce | `architecture_decisions.md` | Kozmetik; okunabilirlik | Düşük | Dosya içi sıralamayı düzeltin |
| T12 | **Boş şablonlar referans alıyor:** `thesis_outline`, `literature_notes`, `experiment_notes`, `thesis_notes` — hepsi 4-7 satırlık boş şablon ama 15 KB'lık `references.bib` dolu | `05_tez/`, `reports/` | Literatür bilgisi bib dosyasında var ama not katmanı yok; tez yazımında iz sürülemez | Orta | Faz 5 öncesi doldurulacaklar listesine alın; şimdilik dokunmayın |

---

## Aşama 4 — SWOT Analizi

**Strengths (Güçlü Yönler)**
- **Sızıntı denetimi tasarımı** (A_wide/B_tight çift senaryo) — lisans tezi seviyesinin üstünde, hakem savunmasında güçlü bir metodolojik kanıt.
- **ADR pratiği**: 8 karar bağlam→seçenek→karar→gerekçe formatında; ADR-008 gibi "reddedilen alternatif" kaydı akademik olgunluk göstergesi.
- **Teknik dokümantasyon** (1.411 satır): "neden böyle yapıldı" sorusunu her bölümde yanıtlıyor — tez Bölüm 3-4'ün hammaddesi hazır.
- **Determinizm altyapısı kodda mevcut**: `set_seed(42)` CuDNN dahil; checkpoint adlandırma kuralı tanımlı.
- **Kronolojik split + scaler'ın yalnız train'e fit edilmesi** kodda yapısal olarak garanti altında.

**Weaknesses (Zayıf Yönler)**
- **Faz kapanış disiplini yok**: Plan checkbox'ları, deney logu ve birincil hafıza güncellenmeden fazlar "bitmiş" sayılıyor (T4, T5).
- **Yol haritasının diskte olmaması** (T1, T8): Projenin en kritik dokümanı konuşma hafızasında yaşıyor.
- **Doğrulanmamış 1.692 satır DL kodu**: Test/smoke-run olmadan yazılmış kod, Faz 2'ye ertelenmiş birikmiş risk.
- **Deney kaydı sıfır**: Baseline gibi tez tablosuna girecek koşular bile yapılandırılmış loglanmamış; `fit_seconds` gibi değerler tek CSV'de.
- **Dokümantasyon eşzamansızlığı**: Vault notları Mayıs'ta donmuş; tek güncel doküman Haziran tarihli teknik rapor.

**Opportunities (Fırsatlar)**
- **Boş şablonlar doğru anda doldurulursa** (deney logu Faz 3'te, tez notları Faz 5'te) sıfırdan kurulum maliyeti yok — iskelet hazır.
- **`references.bib` (15 KB) dolu**: literatür taraması kısmen yapılmış; `literature_notes` hızla türetilebilir.
- **2026-07-04'te kurulan JIT skill + git altyapısı**, To-Be akışın taşıyıcısı olarak hazır.
- **Teknik dokümantasyonun §10 bölümü** (gelecek iyileştirmeler) tezin "Future Work" bölümüne doğrudan dönüştürülebilir.
- **Qdrant'ın ertelenmesi** kapsam daralması olarak tezde "scope management" örneği diye savunulabilir.

**Threats (Tehditler)**
- **Günde 1,5-2 saatlik pencere + güncel olmayan hafıza**: her oturumun ilk 20-30 dakikası "neredeydik?" sorusuna gidiyor — dokümante edilen kayma bunun kanıtı (Mayıs planı vs Temmuz gerçeği).
- **AI ajanlarının eski dokümanları okuma riski**: `is_akisi_plani` hâlâ Qdrant + LazyPredict + Colab-baseline anlatıyor; bunu okuyan ajan yanlış yöne koşar.
- **Colab-lokal ortam ayrışması**: Lokal Python 3.13/torch 2.11 vs Colab ortamı hiç test edilmemiş; `pip freeze` kuralı (reproducibility.md) hiç işletilmemiş.
- **Karşılaştırma tasarımı riski** (T10 + horizon farkı): tek-adım XGBoost vs 4-adım CNN-TFT tabloya yan yana konursa hakemden metodoloji itirazı gelir.

---

## Aşama 5 — BPM Analizi

**Darboğazlar**
1. **Faz geçişi kapısı (gate) yok**: "Bitti" kararını veren tanımlı bir kontrol listesi yok; bitiş fiilen "çıktı dosyası üretildi" anlamına geliyor. Sonuç: dokümantasyon borcu her fazda birikiyor.
2. **Tek kişi + çok rol, ama rol geçişi tanımsız**: Kodlayıcı-rolü işi bitirince danışman-rolüne (kayıt/yorum) devir yapılmıyor. JIT skill mimarisi tam bu soruna çözüm ama **devir tetiği** (ne zaman hangi skill devreye girer) yazılı değil.

**Gereksiz tekrarlar (duplicate truth)**
- Sonuçlar 4 yerde (T5), durum bilgisi 3 yerde (`ana_not_defteri` §Son güncelleme, indeks, teknik dok §9), plan 2 yerde (T1). Her tekrar bir senkronizasyon yükü ve her oturumda bağlam kirliliği üretiyor.

**Eksik süreçler**
- **Oturum kapanış prosedürü yok**: 1,5-2 saatlik oturumların sonunda ne yazılacağı tanımsız (`handoff` skill'i bu boşluğa denk geliyor ama sürece bağlanmamış).
- **Deney öncesi kontrol listesi yok**: seed/config/ortam kaydı kuralı var (CLAUDE.md, reproducibility.md) ama işletilmesini tetikleyen adım yok.
- **ADR yaşam döngüsü yok**: ADR'ler yazılıyor ama "geçersiz kılındı/ertelendi" durumu tanımlı değil (T2 bu yüzden oluştu).

**Karar/onay mekanizmaları**
- Kararlar ADR'ye giriyor (iyi) ama **kapsam değişiklikleri girmiyor**: Qdrant'ın fiilen ertelenmesi, LazyPredict'ten vazgeçilmesi, baseline'ın lokale alınması — üçü de kaydedilmemiş kapsam kararı.

**AI ajan koordinasyonu ve bilgi akışı**
- Ajanın okuyacağı **giriş noktası belirsiz**: `.claude/CLAUDE.md` (prensipler) → hangi dosyaya bakılacağını söylemiyor. İdeal akış: CLAUDE.md → indeks → aktif faz dosyası şeklinde tek zincir olmalı.
- Bilgi akışı şu an **itme değil çekme** modelinde: bilgi ancak birileri sorunca toparlanıyor (denetim raporu gibi). Oturum sonu otomatik "itme" (handoff notu) yok.

---

## Aşama 6 — Risk Analizi

| # | Risk | Olasılık | Etki | Öncelik | Önerilen aksiyon |
|---|---|---|---|---|---|
| R1 | **Deney tekrar edilemezliği**: DL koşuları başladığında config/seed/ortam kaydedilmezse tez sonuçları yeniden üretilemez | Yüksek (baseline'da kayıt atlandı — emsal var) | Yüksek (tez savunmasında ölümcül) | **P0** | Faz 3 başlamadan deney kayıt şablonunu tek dosyada zorunlu kılın; ilk DL koşusundan itibaren W&B run ID eşleştirin |
| R2 | **SSoT ihlali büyümesi**: DL fazında sonuçlar da 4 yere dağılırsa tez yazımında hangi sayının doğru olduğu bilinemez | Yüksek | Yüksek | **P0** | T5 çözümünü Faz 2 öncesi uygulayın |
| R3 | **Eski plan dosyasının ajan tarafından yürütülmesi** (Qdrant/LazyPredict sapması) | Orta | Yüksek | **P1** | `is_akisi_plani`'ye başa "ARŞİV — güncel plan X dosyasında" bandı ekleyin |
| R4 | **Doğrulanmamış DL kodu**: İlk eğitim denemesinde zincirleme shape/dtype hataları; kısıtlı oturumlarda haftalar kaybettirir | Orta-Yüksek | Orta | **P1** | Faz 2'nin ilk mikro görevi: sentetik tensörle uçtan uca smoke test + shape assertion'ları |
| R5 | **Dokümantasyon borcu bileşik faizi**: Her kapatılmayan faz, sonraki oturumların bağlam yükleme süresini uzatıyor | Yüksek (ölçülü: Mayıs-Temmuz kayması) | Orta | **P1** | Oturum kapanış ritüeli (handoff skill) süreçleştirilsin |
| R6 | **Colab-lokal ortam uyumsuzluğu**: torch/pandas sürüm farkı eğitimde sessiz davranış farkı yaratabilir | Orta | Orta | **P2** | İlk Colab oturumunda `pip freeze` çıktısını `checkpoints/`'e işleyin (kural zaten yazılı, işletilmiyor) |
| R7 | **Karşılaştırma metodolojisi itirazı**: tek-adım baseline vs 4-adım TFT karşılaştırması hakem itirazı çeker | Orta | Yüksek (tezin ana iddiası) | **P1** | ADR olarak karşılaştırma protokolünü kararlaştırın (ör. TFT'nin q50 ilk adımı vs XGBoost, ya da XGBoost'u recursive 4-adıma genişletme) |
| R8 | **Boş tez katmanı**: Faz 5'e gelindiğinde literatür notları sıfırdan yazılırsa tez takvimi sıkışır | Orta | Orta | **P2** | Faz 3-4 sırasında her deney gününe 10 dk "bib→not" mikro görevi serpiştirin |
| R9 | **Tek commit'lik git geçmişi + büyük toplu commit'ler**: hangi değişikliğin hangi sonucu ürettiği izlenemez | Orta | Düşük-Orta | **P2** | Mikro görev = 1 commit kuralını CLAUDE.md'ye ekleyin |

---

## Aşama 7 — To-Be Workflow Önerisi

**Tasarım ilkeleri:** (a) Her bilgi türünün **tek** yetkili dosyası olur, diğerleri link verir; (b) her oturum ve her faz tanımlı bir kapanışla biter; (c) AI ajanının okuma zinciri tek girişten başlar; (d) mevcut dosyalar korunur — yeni sistem icat edilmez, var olan iskelet bağlanır.

### Bilgi mimarisi (Single Source of Truth haritası)

| Bilgi türü | Tek yetkili kaynak | Diğerleri |
|---|---|---|
| Çalışma prensipleri + faz yol haritası + aktif faz | `.claude/CLAUDE.md` | — |
| Güncel durum + sonuç özetleri | `01_hafiza/ana_not_defteri.md` | teknik dok link verir |
| Deney kayıtları (run-level) | `experiments/experiment_log.md` | `reproducibility.md` yalnız seed/ortam; benchmark CSV'ler ham veri |
| Mimari + kapsam kararları | `02_planlama/architecture_decisions.md` (durum alanı eklenmiş: Aktif/Ertelendi/Geçersiz) | — |
| Tez içeriği | `05_tez/` | `reports/thesis_notes.md` kaldırılır ya da yönlendirme olur |
| Tarihçe (değişmez) | `06_gunluk/`, eski `is_akisi_plani` (arşiv bandıyla) | — |

### Faz akışı

**Faz 1 — MLOps Temelleri ve Senkronizasyon** *(mevcut konum)*
Amaç: T1-T9 tutarsızlıklarını kapatmak, test/deney altyapısını kurmak. Girdi: denetim raporu + bu rapor. Çıktı: güncellenmiş CLAUDE.md (yol haritalı), arşivlenmiş eski plan, tek deney kaydı şablonu, `tests/` iskeleti + shape assertion'ları, senkronize `ana_not_defteri`. **Teslim kriteri:** yeni bir AI oturumu yalnızca CLAUDE.md + indeks okuyarak projenin doğru durumunu bilebiliyor. Sorumlu: kullanıcı + `senior-architect` + `data-quality-auditor` skill'leri.

**Faz 2 — CNN-TFT Doğrulama ve Mimari**
Amaç: yazılı kodu çalışır kanıtlı hale getirmek. Girdi: `src/`, `15min_eda.parquet`. Çıktı: sentetik + gerçek mini-batch smoke test, shape doğrulama testleri, 1 epoch'luk lokal sanity koşusu, karşılaştırma protokolü ADR'si (R7). **Teslim kriteri:** `pytest` yeşil + 1 epoch kaydı deney logunda. Sorumlu: `zero-hallucination-coder` + `tdd-guide`.

**Faz 3 — Eğitim ve Optimizasyon (Colab)**
Amaç: tam eğitim + hiperparametre arama. Girdi: doğrulanmış model + veri. Çıktı: W&B run'ları, checkpoint'ler (adlandırma kuralına uygun), her koşu için deney logu satırı, `pip freeze` snapshot. **Teslim kriteri:** en iyi model test RMSE'si benchmark tablosuna eklenmiş, her sayının run ID'si var. Sorumlu: `senior-data-scientist`.

**Faz 4 — SHAP ve Açıklanabilirlik**
Amaç: ADR-005 sırasıyla XAI çıktıları. Girdi: eğitilmiş checkpoint. Çıktı: VSN/attention/SHAP figürleri (300 DPI, tez formatında) + her figürün üretici notebook referansı. **Teslim kriteri:** tez Bölüm 5'in tüm figürleri `reports/figures/`'ta ve yorumları `experiment_notes`'ta.

**Faz 5 — Tez Yazımı**
Amaç: birikmiş dokümantasyonun tez metnine dönüşümü. Girdi: teknik dok, ADR'ler, deney logu, figürler, `references.bib`. Çıktı: LaTeX tez. **Teslim kriteri:** her sonuç cümlesi deney loguna, her karar cümlesi ADR'ye iz sürülebilir.

### Kesişen ritüeller (her oturum/faz)

- **Oturum kapanışı (son 10 dk):** `handoff` skill'i ile 5-10 satır not → sonraki oturumun ilk girdisi. 1,5-2 saatlik pencere kısıtının en yüksek getirili karşı önlemi.
- **Faz kapanış kontrol listesi (5 madde):** ① plan işaretlendi ② deney logu güncel ③ `ana_not_defteri` durum satırı güncellendi ④ commit atıldı ⑤ bir sonraki fazın skill'leri `.cursor/skills/`'e kondu, biteninkiler kaldırıldı.
- **Kapsam değişikliği = ADR:** erteleme/iptal dahil.

---

## Aşama 8 — As-Is / To-Be Karşılaştırması

| Boyut | As-Is (Mevcut) | To-Be (Önerilen) |
|---|---|---|
| **Sadelik** | 4 sonuç kaydı yeri, 2 plan, 3 durum kaynağı; okuma zinciri belirsiz | Bilgi türü başına tek dosya; CLAUDE.md → indeks → aktif faz tek zinciri |
| **Sürdürülebilirlik** | Dokümantasyon toplu ve gecikmeli ("borç" modeli); hafıza 1 faz geride | Oturum/faz kapanış ritüelleriyle akış sırasında güncelleme ("tahakkuk" modeli) |
| **AI uyumluluğu** | Ajan eski planı okuyabilir; giriş noktası ve devir tetiği tanımsız | Arşiv bantları + aktif faz işaretçisi + faz-başı skill rotasyonu; handoff notu her oturumu bağlar |
| **Akademik uygunluk** | ADR pratiği güçlü ama kapsam kararları kayıt dışı; karşılaştırma protokolü tanımsız | ADR yaşam döngüsü (durum alanı) + karşılaştırma protokolü ADR'si; her tez cümlesi iz sürülebilir |
| **Deney yönetimi** | Kural yazılı, hiç işletilmemiş; baseline koşuları bile logsuz | Tek deney logu + W&B run ID + ortam snapshot; faz teslim kriteri buna bağlı |
| **Dokümantasyon kalitesi** | İçerik kalitesi yüksek (EDA doku, teknik dok), senkronizasyon düşük | Aynı içerik kalitesi + tek-kaynak disiplini; boş şablonlar fazına geldiğinde doldurulur, önceden değil |
