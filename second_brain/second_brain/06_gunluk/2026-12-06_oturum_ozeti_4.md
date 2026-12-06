# 2026-12-06 — Oturum 4 (B3/B4 hedef sayıları)

- **Yapılan:** nb 03 tam koşusu yerine salt-okunur `scratch/B3_target_stats.py` → `target_stats.csv` + `target_eda.csv`; bolum4 3 TODO kapandı (6ea2c6d), bolum3 eski hedef sayıları yenilendi (negatif %17,1; güneşli segment ort 0,719; lag_1/lag_96 train korelasyonu 0,81/0,62; CDD aylık 0,93 / 15 dk 0,23).
- **Şekil:** `heatmap_hour_month.png` ilk commit'ten kalmaydı (eski hedef, UTC, kodu yok) → `scratch/B3_heatmap.py` ile yerel saatle 300 dpi; zirve Ağu 19:00 3,28 kW. Eski altyazıda eksenler ters yazılmıştı, düzeltildi.
- **Metin düzeltmeleri:** "öğleden sonra" → yaz akşamı; kış ikincil düzey Ara–Şub, en düşük Mar–Nis; segment farkı Mar–May en büyük; solar_owner eşiği train dönemi; nihai sütun 74; sonuç paragrafı WAPE (ADR-013).
- **Sonraki ilk iş:** replot betiği (≥300 dpi; heatmap için scratch/B3_heatmap.py içeriği taşınır).
