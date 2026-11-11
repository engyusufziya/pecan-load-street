# 2026-11-11 Oturum Özeti

- Faz 2 başladı (ADR-012); ADR-010 geçersiz; takvim `tasks/todo.md`'de, teslim 5 Aralık.
- DM testi commit'lendi (41/41 test); notebook 01'deki keşif çıktısı geri alındı.
- Salt okunur inceleme: B1 yalnız train'de de doğrulandı; B_tight'taki dört sızıntı maddesi kodda doğrulandı.
- Yeni bulgular: hava gecikme öznitelikleri yanlış hesaplı (nb 03 hücre 25), `solar_owner` tüm yıldan, DM panelde iyimser, `create_windows` hane sınırını gözetmiyor.
- Hedef kararı geldi: `grid` (danışman net yük istiyor); ADR-011 yazıldı (hedef + B_tight düzeltmeleri + erratum), ADR-002 geçersiz. Gece: ADR-011 kod katmanı (`add_leakage_safe_features`, yeni B_tight, 15 sızıntı testi, `get_device`; 64/64 test). Sonraki ilk iş: diff'i gözden geçir → notebook hücrelerini fonksiyonlara bağla → 02 → 03 → 04 yeniden koşu (liste `tasks/todo.md`'de).
