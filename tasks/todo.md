# Görev Listesi

> Aktif gündem: **Faz 2 Ön Koşulları** (kaynak: `04_denetim/faz1_sonu_degerlendirme_2026-07-05.md`)
> Faz 1 tarihçesi: git geçmişi + `06_gunluk/2026-07-05_faz1_kapanis.md` (Faz 1 ✅ tamamen kapandı — 36/36 test, REPRO-001 5/5 PASS)
> Kural: 1 mikro görev = 1 commit. Faz kapanışında bu dosya + `ana_not_defteri` güncellenir.

## Faz 2 Ön Koşulları (2026-07-05)

- [ ] **(P0) ADR-011:** Hedef değişkenin `grid + solar` (Gross Load) olarak yeniden tanımlanması.
  - ⚠️ Karar notu (ADR yazılırken çözülecek): Bitirme 1 raporunun anlatısı (Eş. 4.1, %24 negatif, işaretli hedef, metrik gerekçeleri) **işaretli net yük** üzerine kurulu. `grid + solar` (gross) tez başlığı "Load Forecasting" ile birebir uyumludur ama negatif kuyruk anlatısını değiştirir; alternatif `grid` (gerçek net yük) anlatıyı korur. ADR-011 bu gerilimi açıkça gerekçelendirmeli ve Bitirme 2'ye şeffaf bir düzeltme (erratum) paragrafı planlamalı. Detay: `faz1_sonu_degerlendirme_2026-07-05.md` §1.2 + günlük 2026-07-05 mikro-doz notu.
- [ ] **(P0)** Notebook 02, 03 ve 04'ün ADR-011'e göre yeniden koşulması ve bekleyen Diebold-Mariano testlerinin entegrasyonu.
  - Working tree'de hazır bekleyen DM kodu kullanılacak: `src/pecan_forecasting/metrics.py::diebold_mariano` + `tests/test_metrics.py` (5 test). Ek: SN_lag96 (günlük seasonal naive) satırı, yeni çıta + `experiment_log.md` kayıtları (BASE-012+).
- [ ] **(P1)** Karşılaştırma protokolü ADR'sinin (R7) yazılması.
  - İçerik sözleşmesi: hedef (ADR-011) + ufuk hizalaması (tek-adım baseline vs H×Q TFT çıktısı) + metrik seti + anlamlılık testi (DM) + persistence beceri puanı (Bitirme 1 §7.1 değerlendirme vaadiyle uyumlu).
- [ ] **(P1)** D1-D3 diyagramlarının üretilmesi: veri hattı (D1), CNN-TFT mimari blok diyagramı (D2), kronolojik split zaman çizelgesi (D3).
  - Kaynak dosyalar (Mermaid/draw.io) versiyon kontrolünde; tez için 300 DPI dışa aktarım.

## Review

*(Görevler tamamlandıkça bu bölüme sonuç özeti eklenir.)*
