# Literatür Notları

Kaynak, özet, proje ile bağlantı.
Bağlı notlar: [[ana_not_defteri]] | [[thesis_outline]]

> **Mikro-doz kuralı (2026-07-05):** Her oturum kaydının sonundaki "Günün Literatür Mikro-Dozu" notları burada da biriktirilir (bkz. `.claude/CLAUDE.md` § Günlük Kayıt Kuralı).

---

## 2026-07-05 — Bitirme 1 Raporu (Demirel, FSMVÜ 2026) — çapraz okuma

**Kaynak:** `2121241028_YusufZiyaDemirel.pdf` (53 s., 38 kaynaklı literatür matrisi). Tam not: [[2026-07-05_faz1_kapanis]] § Günün Literatür Mikro-Dozu.

**Konsantre özet:** (1) Özgünlük iddiası, Stefenon ve ark. CNN-TFT+SHAP'ının [6] yalnızca hidroelektrikte doğrulanması × Pecan Street çalışmalarının [5, 26, 32-34] bu birleşimi hiç denememesi kesişimine kurulu — taşıyıcı kolon "prosumer dinamikli işaretli net yük" olduğundan, B1 hedef-tanımı bulgusu (grid−solar = tüketim−2×solar) tez-kritik: ADR-011 seçimi (`grid+solar` gross vs `grid` net) raporun negatif-kuyruk anlatısının kaderini belirler; Bitirme 2'ye erratum paragrafı gerekir. (2) §6.1'in "üç GBM istatistiksel olarak ayırt edilemez" cümlesi nitel — bekleyen Diebold-Mariano testleri bunu savunulabilir istatistiğe çevirecek; §7.1'in "aynı protokol, aynı hedef, aynı metrik + beceri puanı" vaadi R7 karşılaştırma protokolü ADR'sinin sözleşme taslağı, ancak tek-adım baseline vs [H×Q] kuantil çıktı ufuk uyumsuzluğu ADR'de çözülmeli (TFT h=1 q50 kesiti ve/veya recursive baseline). (3) Dört katmanlı XAI stratejisi (VSN → dikkat → küresel SHAP → yerel SHAP) ADR-005'i doğruluyor; §6.2'nin korelasyonlu öznitelikler (lag_1/roll_mean_4, r=0.90) arasında keyfî kredi paylaşımı eleştirisi SHAP'a da yumuşamış biçimde sirayet eder → Faz 4'te gruplanmış/korelasyon-bilinçli SHAP planlanmalı.
