# R1 triyaj — Sızıntı, split, ölçekleme (Codex gpt-6.2-astra xhigh, 2026-12-05)

Ham rapor: `R1_leakage_codex.md`. Genel sonuç: **h=1…4 hedeflerinin split sınırını aştığına ya da val/test değerlerinin
scaler'lara girdiğine dair bulgu yok.** Raporlanan hiçbir sayı değişmiyor. Bulguların çoğu tezde dürüst ifade/sınırlılık.

| Bulgu | Sınıf | Doğrulama | Eylem |
|---|---|---|---|
| R1 test sonuçları karşılaştırıcı (LightGBM) ve metrik sunumu seçiminde biliniyordu | ⚠️ sınırlılık (önemli) | BASE-018 (12 Kas) → ADR-013 (15 Kas) tarih sırası kayıtta. Epoch seçimi val'de. | Teze Codex'in önerdiği cümle; "test hiçbir kararda kullanılmadı" denmez. |
| R2 hazır EDA lag/rolling sütunlarının nedenselliği uçtan uca test edilmemiş | ⚠️ sınırlılık | İleri kaydırma bulunmadı; testler `lag_1` ve ADR-011 türevlerini kapsıyor. | Tezde test kapsamı dar ve doğru ifade edilir. |
| R3 B_tight ilk hedef adımının gerçekleşmiş saatlik havasını görüyor | ⚠️ sınırlılık (önemli) | ADR-011 "mükemmel hava tahmini" varsayımıyla açıkça kabul etmiş; iki model için aynı. | Ana tablo altına not + sınırlılıklar bölümü. |
| R4 %47 → %17 düşüşün tamamı sızıntıya bağlanamaz | ⚠️ belgeleme | Hedef, B_tight ve en iyi model aynı anda değişti. | experiment_log ve tez ifadesi düzeltilir (Bitirme 1 erratum'una da). |
| R5 `check_preprocess` imputer medyanlarını karşılaştırmıyor; `season` one-hot tüm panelden | ⚠️ sınırlılık (gizli) | `evaluate_hybrid.py:82–87`: yalnız öznitelik adları + iki scaler. Mevsim takvimden bilinir → sızıntı değil. | İsteğe bağlı kod: imputer kontrolü ekle (sayı değişmez). Onay bekliyor. |
| R6 `features.chronological_split` oran bazlı, bir damgayı iki bölüme ayırabilir | ✅ gerçek (kullanılmayan yol) | Hiçbir betik çağırmıyor (grep); raporlananlar `data.chronological_split` + `sequences.split_anchors`. | Kod: fonksiyonu kaldır ya da tarih bazlıya yönlendir. Onay bekliyor. |
| R7 "test bir kez" beyanı yalnız betik kilidiyle kanıtlanamaz | ⚠️ sınırlılık | Kayıtsız deneme kanıtı yok. | Beyan experiment_log + checkpoint hash'ine dayandırılır. |

Ek not (Codex soru 5): SHAP top-5 test alt örneğinden seçilip aynı test döneminde sadakat testine girdi → XAI-005 için
sınırlılık (R3 denetiminde de değerlendirilecek). Doğru bulunanlar: split/çapa mantığı, scaler'ların yalnız train'e fit'i,
solar türevlerinin train istatistikleri, val tabanlı epoch seçimi, ortak test kümesi hizalaması; 65 test geçti.
