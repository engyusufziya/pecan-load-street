# Görev Listesi

> Aktif gündem: **Faz 2–5 sıkıştırılmış takvim** (kaynak: ADR-012). Teslim: **5 Aralık 2026**.
> Faz 1 tarihçesi: git geçmişi + `06_gunluk/2026-07-05_faz1_kapanis.md`
> Kural: 1 mikro görev = 1 commit. Plan kayarsa tarih değil kapsam daralır: hiperparametre araması → ek ufuklar → pytorch-forecasting paritesi.

## 11 Kas (tamamlandı)

- [x] Notebook 01'deki keşif çıktısı geri alındı
- [x] Diebold-Mariano testi commit'lendi (`metrics.py::diebold_mariano` + 5 test; 41/41)
- [x] ADR-012 yazıldı; ADR-010'a durum notu; aktif faz üç dosyada Faz 2

## 12–13 Kas — Kararlar

- [ ] **Hedef kararı (kullanıcı + danışman, son gün 13 Kas):** `grid` (gerçek net yük) mi, `grid + solar` (brüt tüketim) mi?
- [ ] **ADR-011:** hedef + B_tight sızıntı düzeltmesi + erratum listesi (hedef kararından sonra yazılır)
- [ ] Notebook 03 §9.3–9.5 hesaplarının `features.py`'ye taşınması için onay
- [ ] MPS cihaz seçimi (`trainer.py`; şu an yalnız cuda)
- [ ] Bitirme 2 metni: LaTeX mi Word mü, hangi şablon

## 14–16 Kas — Tek yeniden koşu

- [ ] Öznitelik fonksiyonları `features.py`'de (gecikmeli solar, yalnız-train statikler, önceki gün kWh, doğru hava gecikmeleri)
- [ ] `tests/test_leakage_guards.py` genişletmesi (yasaklı kolonlar, gecikme ≠ o anki değer, statikler yalnız train, hava gecikmesi 16/96 adım)
- [ ] Notebook 02 → 03 → 04 tek yeniden koşu → BASE-012+ (`experiment_log.md`), SN_lag96 satırı dahil
- [ ] Literatür: Diebold–Mariano (1995) + Harvey–Leybourne–Newbold (1997) → `references.bib` + `literature_notes.md` (3–5 satır)
- [ ] **ADR-013:** karşılaştırma protokolü (H=4, hizalama, metrikler, zaman damgası ortalamalı DM, segmentler, yorumlanabilirlik ölçütü)

## 17–23 Kas — CNN-TFT

- [ ] Hane bazlı pencereleme (`create_windows` hane sınırını gözetmiyor)
- [ ] `tests/test_model_shapes.py` + bileşen testleri (GRN, VSN, attention)
- [ ] Smoke run (yerel MPS)
- [ ] CNN-TFT eğitimi (DL-001+); seçim yalnız validation üzerinde
- [ ] Çok ufuklu baseline'lar (h=2–4: persistence, SN_lag96, XGBoost direct)
- [ ] Paralel, günde ~30 dk: PDF metnini yeni kaynağa aktarma

## 24–28 Kas — Açıklanabilirlik ve karşılaştırma

- [ ] shap kurulumu (onayla)
- [ ] Dört açıklama katmanı, ADR-005 sırasıyla (XAI-001+)
- [ ] Literatür: Lundberg–Lee (2017) + yorumlanabilirlik ölçütünü destekleyen doğrulanmış 1 kaynak
- [ ] Karşılaştırma tablosu, DM testleri, segment analizi (saat dilimi, ay, solarlı/solarsız)

## 29 Kas–4 Ara — Yazım

- [ ] Yeni bölümler (yöntem, sonuçlar, tartışma)
- [ ] Erratum: Eş. 4.1, B_tight değişikliği, §6.2 korelasyon/önem karışıklığı, hava gecikmeleri
- [ ] D1–D3 diyagramları (veri hattı, CNN-TFT blok diyagramı, split zaman çizelgesi)
- [ ] 1 gün tampon

## 5 Ara — Teslim

## Review

*(Görevler tamamlandıkça bu bölüme sonuç özeti eklenir.)*
