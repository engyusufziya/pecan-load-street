# Literatür Notları

Kaynak, özet, proje ile bağlantı.
Bağlı notlar: [[ana_not_defteri]] | [[thesis_outline]]

> **Mikro-doz kuralı (2026-07-05):** Her oturum kaydının sonundaki "Günün Literatür Mikro-Dozu" notları burada da biriktirilir (bkz. `.claude/CLAUDE.md` § Günlük Kayıt Kuralı).

---

## 2026-07-05 — Bitirme 1 Raporu (Demirel, FSMVÜ 2026) — çapraz okuma

**Kaynak:** `2121241028_YusufZiyaDemirel.pdf` (53 s., 38 kaynaklı literatür matrisi). Tam not: [[2026-07-05_faz1_kapanis]] § Günün Literatür Mikro-Dozu.

**Konsantre özet:** (1) Özgünlük iddiası, Stefenon ve ark. CNN-TFT+SHAP'ının [6] yalnızca hidroelektrikte doğrulanması × Pecan Street çalışmalarının [5, 26, 32-34] bu birleşimi hiç denememesi kesişimine kurulu — taşıyıcı kolon "prosumer dinamikli işaretli net yük" olduğundan, B1 hedef-tanımı bulgusu (grid−solar = tüketim−2×solar) tez-kritik: ADR-011 seçimi (`grid+solar` gross vs `grid` net) raporun negatif-kuyruk anlatısının kaderini belirler; Bitirme 2'ye erratum paragrafı gerekir. (2) §6.1'in "üç GBM istatistiksel olarak ayırt edilemez" cümlesi nitel — bekleyen Diebold-Mariano testleri bunu savunulabilir istatistiğe çevirecek; §7.1'in "aynı protokol, aynı hedef, aynı metrik + beceri puanı" vaadi R7 karşılaştırma protokolü ADR'sinin sözleşme taslağı, ancak tek-adım baseline vs [H×Q] kuantil çıktı ufuk uyumsuzluğu ADR'de çözülmeli (TFT h=1 q50 kesiti ve/veya recursive baseline). (3) Dört katmanlı XAI stratejisi (VSN → dikkat → küresel SHAP → yerel SHAP) ADR-005'i doğruluyor; §6.2'nin korelasyonlu öznitelikler (lag_1/roll_mean_4, r=0.90) arasında keyfî kredi paylaşımı eleştirisi SHAP'a da yumuşamış biçimde sirayet eder → Faz 4'te gruplanmış/korelasyon-bilinçli SHAP planlanmalı.

---

## 2026-11-15 — Diebold & Mariano (1995) + Harvey, Leybourne & Newbold (1997)

**Kaynaklar:** `Diebold1995` (JBES 13(3), 253–263) ve `Harvey1997` (IJF 13(2), 281–291); DOI'ler Crossref ile doğrulandı.

- **DM (1995):** İki tahminin doğruluğunu, kayıp farkı d_t = L(e1_t) − L(e2_t) serisinin ortalamasının sıfırdan farkı olarak sınar. Kayıp fonksiyonu serbesttir (kare ya da mutlak hata). Uzun vadeli varyans, h−1 gecikmeye kadar otokovaryanslarla (HAC) tahmin edilir.
- **HLN (1997):** DM istatistiği küçük örneklemde ve h > 1'de fazla reddeder. Çözüm: istatistiği √((n+1−2h+h(h−1)/n)/n) ile ölçekleyip t_{n−1} ile karşılaştırmak. `metrics.py::diebold_mariano` bu düzeltmeyi uyguluyor.
- **Projeye bağlantı:** (1) Bitirme 1 §6.1'deki "üç GBM ayırt edilemez" cümlesi (LightGBM 0.5051, CatBoost 0.5053, XGBoost 0.5083) bu testle sayıya bağlanacak. (2) Test setinde 25 hane aynı zaman damgasını paylaşıyor; hanelerin hataları ilişkili olduğundan DM zaman damgası başına ortalanmış kayıp farkı üzerinde çalıştırılmalı. Bu ADR-013'ün kararıdır. (3) H=4 ufkunda h−1=3 gecikmeli HAC gerekir.

---

## 2026-11-24 — Holm (1979)

**Kaynak:** `Holm1979` (Scand. J. Statist. 6(2), 65–70; DOI 10.2307/4615733). JSTOR kaydı ve dergi PDF'i ile doğrulandı.

- **Yöntem:** m testin p-değerleri küçükten büyüğe sıralanır; i. sıradaki p, α/(m−i+1) ile karşılaştırılır ve ilk kabulde durulur. Aile bazında hata oranını (FWER) Bonferroni gibi korur ama ondan daha güçlüdür; bağımsızlık varsayımı istemez.
- **Projeye bağlantı:** EVAL-007'deki boosting üçlüsü ikili DM testleri (3 test, h=1) Holm ile düzeltildi. Sonuç: LightGBM ≈ CatBoost (p_holm 0,73), XGBoost ikisinden anlamlı daha kötü. Bu, Bitirme 1 §6.1'deki "üç GBM ayırt edilemez" cümlesini kısmen düzeltir → erratum'a işlenmeli.
