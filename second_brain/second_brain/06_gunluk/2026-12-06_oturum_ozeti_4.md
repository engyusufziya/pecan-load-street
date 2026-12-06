# 2026-12-06 — Oturum 4 (B3/B4 hedef sayıları)

- **Yapılan:** nb 03 tam koşusu yerine (zaten ADR-011 ile koşulmuş, feb0791; parquet'i yeniden yazardı) salt-okunur `scratch/B3_target_stats.py` → `reports/tables/target_stats.csv` (negatif oran tüm/train/val/test %17,1/17,6/14,4/17,3; min/maks −7,65/16,46 kW; lag_96 train korelasyonu 0,62).
- **Tez:** bolum4_onisleme.tex 3 TODO(review) kapandı; B4 kartına 7 satır; check_chapter 0 hata, check_thesis_facts 411/411.
- **Açık:** bolum3_veriseti.tex hâlâ eski hedef sayıları taşıyor (ort 0,29, std 2,41, −16,337, segment tablosu, lag korelasyonu 0,90/…); bolum4'teki 0,62 ile çelişiyor.
- **Sonraki ilk iş:** bolum3 eski sayılarını target_stats/segment CSV ile güncelle → sonra replot betiği (≥300 dpi).
