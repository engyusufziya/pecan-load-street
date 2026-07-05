# Görev Listesi

> Aktif faz: **Faz 1 — Konsolidasyon** (bkz. `.claude/CLAUDE.md` yol haritası)
> Plan kaynağı: `second_brain/second_brain/04_denetim/project_audit_and_risk_analysis_v1.md`
> Kural: 1 mikro görev = 1 commit. Faz kapanışında bu dosya + `ana_not_defteri` güncellenir.

## Faz 1 — Konsolidasyon (2026-07-04 başladı)

### Blok A — Git Hijyeni
- [x] A1. Git identity düzeltildi (user.name/email)
- [x] A2. Vault reorganizasyonu + 2 denetim raporu commit edildi (`a537c51`)
- [x] A3. "1 mikro görev = 1 commit" kuralı CLAUDE.md'ye (B1 ile birlikte)

### Blok C — Görev Yönetimi
- [x] C1. `tasks/todo.md` oluşturuldu (bu dosya)
- [x] C2. `tasks/lessons.md` oluşturuldu (ilk 2 ders kaydı)

### Blok B — SSoT Senkronizasyonu
- [x] B1. `.claude/CLAUDE.md`: proje kimliği + yol haritası + aktif faz + okuma zinciri + zorunlu ML kuralları
- [x] B2. `is_akisi_plani.md`'ye arşiv bandı
- [x] B3. ADR-010: DL fazının ertelenmesi (kapsam kararı)
- [x] B4. ADR durum konvansiyonu + ADR-007 "Ertelendi" + sıralama düzeltme
- [x] B5. `00_project_index.md`: notebook haritası, altın tablo, vector_store düzeltmeleri
- [x] B6. `ana_not_defteri.md` durum senkronizasyonu
- [x] B7. ADR-009: tarih-bazlı kronolojik split protokolü

### Blok D — Deney Kaydı SSoT
- [x] D1. `experiments/experiment_log.md` şablon genişletme
- [x] D2. Baseline koşularını geriye dönük loglama + benchmark CSV mükerrer satır temizliği
- [x] D3. `reproducibility.md` rol netleştirme

### Blok T — Test İskeleti (veri + metodoloji)
- [x] T1. pytest kurulumu + `tests/` yapısı + fixture'lar
- [x] T2. Sızıntı guard testleri (split sınırları, B_tight içeriği, scaler train-only)
- [x] T3. Metrik doğruluk testleri
- [x] T4. Feature engineering testleri — zamansal döngüsel + create_windows (12 test, 2026-07-05)

### Blok E — Baseline Yeniden Üretilebilirlik
- [x] E1. Checkpoint'lerden test metriklerini yeniden üret, `model_benchmark.csv` ile karşılaştır
- [x] E2. Reproduction run'ı deney loguna işle
- [x] E3. Faz kapanışı: todo işaretle, `ana_not_defteri` güncelle, kapanış commit'i

## DL Fazı Ön Koşulları — Faz 2 Hazırlığı (2026-07-05: sıradaki oturumun doğrudan adayı)

> Durum: ADR-010 gereği hâlâ **ERTELENDİ** — kullanıcı açıkça "başla" demeden bu maddelere geçilmez. Ancak 2026-07-05 kararıyla, tez/literatür yerine bu liste bir sonraki oturumun birincil hazırlık gündemidir.

- [ ] Model shape validation testleri (cnn/tft/hybrid sentetik forward)
- [ ] CNN-TFT gerçek veri smoke run + ilk DL deney logu satırı
- [ ] Baseline-DL karşılaştırma protokolü ADR'si (horizon uyumu)

## Review — Faz 1 Konsolidasyon (2026-07-04 kapanış)

**Definition of Done durumu:**
- ✅ D1: Okuma zinciri kuruldu — CLAUDE.md (kimlik+yol haritası+aktif faz) → indeks → ana_not_defteri → tasks/
- ✅ D2: Deney logu SSoT: BASE-001…011 geriye dönük + REPRO-001; seed=42 notebook'tan doğrulandı
- ✅ D3: **REPRO-001: 5/5 PASS** — XGB/LGB/CatBoost checkpoint'leri + 2 naive, CSV metriklerini tolerans içinde (≤1e-3) yeniden üretti (`scripts/reproduce_baseline.py`, 8.4s)
- ✅ D4: pytest 24/24 yeşil (<1s): ADR-009 split sınırları, B_tight sızıntı sözleşmesi, scaler train-only, hane bazlı lag, metrik el-hesabı doğrulamaları
- ✅ D5: Mikro-commit düzeni: identity düzeltildi, 6 anlamlı commit

**Bilinçli açık bırakılanlar:**
- ~~T4~~ → 2026-07-05'te tamamlandı (12 test). Faz 1 içindeki tüm görevler kapalı.
- Ridge/EN/RF repro — checkpoint yok, yeniden eğitim gerektirir (deney logunda not)
- Kapatılan tutarsızlık/riskler: T1-T11 (T12 Faz 5'e planlı), R1/R2/R3/R4(veri)/R9 kapalı; R4 model-shape kısmı DL ön koşulu olarak park

**Faz 1 DURUM: ✅ TAMAMEN KAPANDI (2026-07-05).** pytest 36/36 yeşil.

**Stratejik karar (2026-07-05):** Tez yazımı ve literatür taraması (Faz 5) çekirdek AI/modelleme fazları (2-4) tamamlanmadan başlatılmayacak — bkz. `.claude/CLAUDE.md`. Bu nedenle sonraki oturum adayları arasından tez/literatür maddeleri çıkarıldı.

**Sonraki oturum için doğrudan aday — Faz 2 Hazırlığı (DL Fazı Ön Koşulları, yukarıdaki liste; ADR-010 onayı bekliyor):**
1. Model shape validation testleri (cnn/tft/hybrid sentetik forward)
2. CNN-TFT gerçek veri smoke run + ilk DL deney logu satırı
3. Baseline-DL karşılaştırma protokolü ADR'si (horizon uyumu)

**Küçük yan görev (isteğe bağlı):** Teknik dokümantasyonun (`pecan_load_forecasting_technical_documentation.md`) §9 durum tablosunu Faz 1 sonucuyla güncelleme.
