# 2026-11-15 Oturum Özeti

- Diebold–Mariano (1995) ve Harvey–Leybourne–Newbold (1997) `references.bib`'e eklendi (DOI'ler Crossref ile doğrulandı; toplam 32 kaynak).
- `05_tez/literature_notes.md`'ye 3 maddelik not işlendi: HAC varyansı, HLN düzeltmesi, zaman damgası ortalamalı DM ihtiyacı.
- ADR-013 yazıldı (kullanıcı onayıyla): H=4, ortak (hane, t0) kümesi, RMSE/MAE/beceri/WAPE (sMAPE ana tablodan çıktı), zaman damgası + günlük ortalamalı DM, segmentler, sadakat (permütasyon) ölçütü.
- Kararlar: çok ufuklu rakip LightGBM direct (XGBoost değil); Ridge yeniden koşulmaz; AS-1…AS-3 eşlemesi boş (metinler repoda yok).
- Sonraki ilk iş: hane bazlı pencereleme (`create_windows` hane sınırını gözetmiyor); ortak (hane, t0) anahtarını üretmeli.
