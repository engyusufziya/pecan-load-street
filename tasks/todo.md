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
- [ ] B1. `.claude/CLAUDE.md`: proje kimliği + yol haritası + aktif faz + okuma zinciri + zorunlu ML kuralları
- [ ] B2. `is_akisi_plani.md`'ye arşiv bandı
- [ ] B3. ADR-010: DL fazının ertelenmesi (kapsam kararı)
- [ ] B4. ADR durum konvansiyonu + ADR-007 "Ertelendi" + sıralama düzeltme
- [ ] B5. `00_project_index.md`: notebook haritası, altın tablo, vector_store düzeltmeleri
- [ ] B6. `ana_not_defteri.md` durum senkronizasyonu
- [ ] B7. ADR-009: tarih-bazlı kronolojik split protokolü

### Blok D — Deney Kaydı SSoT
- [ ] D1. `experiments/experiment_log.md` şablon genişletme
- [ ] D2. Baseline koşularını geriye dönük loglama + benchmark CSV mükerrer satır temizliği
- [ ] D3. `reproducibility.md` rol netleştirme

### Blok T — Test İskeleti (veri + metodoloji)
- [ ] T1. pytest kurulumu + `tests/` yapısı + fixture'lar
- [ ] T2. Sızıntı guard testleri (split sınırları, B_tight içeriği, scaler train-only)
- [ ] T3. Metrik doğruluk testleri
- [ ] T4. Feature engineering testleri (orta öncelik)

### Blok E — Baseline Yeniden Üretilebilirlik
- [ ] E1. Checkpoint'lerden test metriklerini yeniden üret, `model_benchmark.csv` ile karşılaştır
- [ ] E2. Reproduction run'ı deney loguna işle
- [ ] E3. Faz kapanışı: todo işaretle, `ana_not_defteri` güncelle, kapanış commit'i

## DL Fazı Ön Koşulları (ERTELENDİ — ADR-010; kullanıcı açıkça isteyene kadar başlanmaz)
- [ ] Model shape validation testleri (cnn/tft/hybrid sentetik forward)
- [ ] CNN-TFT gerçek veri smoke run + ilk DL deney logu satırı
- [ ] Baseline-DL karşılaştırma protokolü ADR'si (horizon uyumu)

## Review
_(Faz kapanışında doldurulur)_
