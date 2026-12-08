# H1 Hakem Turu — Bitirme 2 çekirdeği (2026-12-06)

**Kapsam:** `thesis/bolumler/bolum7_cnntft.tex`, `bolum8_degerlendirme.tex`, `bolum9_aciklanabilirlik.tex`, `bolum10_sonuc.tex`, `thesis/onbolumler/ozet.tex` (ÖZET + SUMMARY), `bolum1_giris.tex` (AS-1…AS-3). Başlangıç durumu: PDF 163 s., LaTeX uyarısı 0, facts 447/447.

**Yöntem:** `adversarial-reviewer` üç persona, akademik eşleme (`AKADEMIK-REVIZYON-YETENEK-SETI.md` §3.2(6)): Saboteur → **Metodoloji (M)**, New Hire → **Yeniden üretilebilirlik / okunabilirlik (Y)**, Security Auditor → **Bilimsel bütünlük (B)**. Her persona ≥ 1 bulgu; 2+ persona aynı bulguyu yakalarsa şiddet bir kademe yükseltilir. Ek mercekler: `statistical-analyst` (otokorelasyon, çoklu karşılaştırma, pratik anlamlılık), `senior-data-scientist` (sızıntı, eğitim/test dağılımı, baseline adaleti), `zero-hallucination-coder` (her iddia **KNOWN** = kart/CSV/kod/log ile doğrulandı, **INFERRED** = koddan ve matematikten çıkarım, **UNKNOWN** = ölçülmedi; UNKNOWN'a dayanan cümle yazılmaz).

Şiddet → akademik karşılık: CRITICAL = Major Revision engelleyici · WARNING = revizyon maddesi · NOTE = editöryal.

**Karar (tur öncesi): BLOCK** (Major Revision) — 4 CRITICAL (3'ü terfi ile).
**Karar (H2 sonrası):** bkz. en alttaki "H2 sonucu".

## Bulgular

| id | persona | şiddet | konum (tex:satır) | kanıt (etiket) | öneri | karar |
|---|---|---|---|---|---|---|
| M1 | M + Y | **CRITICAL** (WARNING'den terfi) | bolum7:49, bolum9:29, bolum10:25 | **KNOWN:** Eğitim ≤ 31 Ağu; sonbahar yok. `sequences.py:60–75` mevsimi tekil sıcak kodlar, `StandardScaler` yalnız eğitime uyar → `season_fall` eğitimde sabit 0 (ortalama 0, ölçek 1), doğrulamada ve testin sonbahar kısmında (15 Eki–30 Kas) ölçekli değer 1. `tft.py:177` `nn.Linear(1, d)` ve CNN çekirdeğinin bu kanala ait ağırlıkları sıfır gradyan alır; ağırlık azaltma yok → başlangıç (rastgele) değerinde kalır. LightGBM sabit sütunda bölünme yapamaz, etkilenmez. **UNKNOWN (tur başında):** tahmine etkisi. Tez bunu yalnız VSN önemi için not ediyor (bolum9:29), başarım için değil. | Eğitimsiz duyarlılık: aynı `best.pt` ile `season_fall` = 0 verilerek val/test yinelensin (EVAL-010, `scratch/H1_season_fall_sensitivity.py`); sonuç ne olursa olsun Bölüm 7 ve Sınırlılıklar'a yazılsın. Model ve ana sonuç değişmez (ADR-013 §8). | **Uygulandı.** EVAL-010: test h=1 RMSE 0,517367 → 0,517414; tüm ufuk/dönemde değişim < 0,0003 kW (çıta farkı 0,012). Sonuç değişmez → pop-up gerekmedi |
| M2 | M | WARNING | bolum8:25, bolum8:126; ozet:18, ozet:33; bolum10:19 | **KNOWN:** DM uzun dönem varyansı h − 1 gecikmeli (h = 1'de 0 gecikme); 15 dk'lık kayıp farkı daha uzun otokorelasyon taşır. Günlük sağlamlık yalnız birincil h = 1'de koşuldu; DM 6,85 → 4,14 düşüyor (şişme kanıtı). Özet ve Sonuç'taki "mutlak kayıpta anlamlı daha iyi" iddiası sağlamlık kontrolü olmadan duruyordu. **Eğitimsiz analiz (EVAL-009, `scratch/H1_dm_daily_all.py`):** 12 testin 12'si günlük toplamada aynı kategoride; en zayıf mutlak kayıp h = 1 (DM −2,73; p_Holm = 0,024). | Bölüm 8'e bir cümle + log + kart. | **Uygulandı** (H2) |
| M3 | M + B | **CRITICAL** (WARNING'den terfi) | ozet:18, ozet:33, bolum10:17 | **KNOWN:** Sadakat sınamasında ilk beş her iki sıralamada da `lag_1`'i içerir; `lag_1` içermeyen 8 rastgele grubun ortalama artışı 0,011 (bolum9:81). Sınama pratikte `lag_1`'in önemini sınar. Bölüm 9 bunu açıkça yazıyor; Özet ve AS-2 yanıtı ise "sınamayı geçmiştir" deyip bu kaydı düşüyor (özette aşırı iddia). | Özet, Summary ve AS-2'ye "sinyalin büyük kısmı tek öznitelikten (`lag_1`) gelir" kaydı. Sayı değişmez. | **Uygulandı** (H2; metin) |
| M4 | M | WARNING | ozet:18, ozet:33, bolum10:17 | **KNOWN:** "VSN ve SHAP aynı tabloyu çizer: … günlük döngü, güneş ve sıcaklık izler." Sıcaklık yalnız SHAP'te üst sıralarda (6., 8., 10.); VSN'de `temp_lag_24h` 32. (bolum9:64), Spearman 0,665. | "Sıcaklık SHAP'te öne çıkar" biçiminde ayrıştır. | **Uygulandı** (H2) |
| M5 | M | WARNING | bolum10:19, bolum10:24–34, bolum10:42 | **KNOWN:** AS-3 "hangi mekanizmalarla" diye sorar; mekanizmaların katkısı ablasyonla ayrıştırılmadı (CNN kolu, dikkat, VSN çıkarılmış sürüm yok). VSN payı seçimi gösterir, etkiyi değil (bolum9:29). Sınırlılıklarda ablasyon yok. | Sınırlılık + gelecek çalışma maddesi: ablasyon. AS-3 yanıtında "kullanıldığını gösterir; katkısı ayrıştırılmamıştır". | **Uygulandı** (H2) |
| M6 | M | WARNING | bolum7:124 | **UNKNOWN:** "bu, hibrit modele küçük bir dezavantajdır" — büyüklük ölçülmedi. | "büyüklüğü ölçülmemiş bir dezavantaj". | **Uygulandı** (H2) |
| M7 | M | NOTE | bolum8:124–126 | **KNOWN:** DM anlamlılığı büyük n'de küçük farkları yakalar; pratik büyüklük yazılmamış. h = 1'de RMSE farkı 0,012 kW, MAE farkı 0,0053 kW (ikisi de ≈ %2). | Pratik anlamlılık cümlesi (mevcut kart sayılarıyla). | **Uygulandı** (H2) |
| M8 | M | NOTE | bolum8:74 | **INFERRED:** Doğrulamadan teste sıra dönmesi yalnız aşırı uyum ve seçim iyimserliğine bağlanıyor; doğrulama dönemi eğitimde olmayan sonbahardır (dağılım farkı da aday açıklama). | "ve iki dönem arasındaki dağılım farkıyla" ekle. | **Uygulandı** (H2) |
| Y1 | Y | NOTE | bolum7:133–151 | **KNOWN:** Yazılım sürümleri tezde yok. `checkpoints/reproducibility.md:56–57`: eğitim Python 3.13.16, torch 2.14.1+cu130, scikit-learn 1.6.1; çıkarım ve XAI Python 3.13.10, torch 2.11.0, scikit-learn 1.8.0, shap 0.48.0. Eğitim ve çıkarım sürümleri farklı (EVAL-001 doğrulama metrikleri eğitim günlüğüyle eşleştiği için etkisi gözlenmedi). | Tablo 7.2'ye sürüm satırları. | **Uygulandı** (H2) |
| Y2 | Y | NOTE | bolum8:15 | **KNOWN:** "Protokol eğitimden önce yazıldı" iddiasının tarihi yok. ADR-013: 15 Kas 2026; DL-001: 22 Kas 2026 (`experiment_log.md:39`). | Tarihleri metne ekle. | **Uygulandı** (H2) |
| Y3 | Y | NOTE | bolum7:49 ↔ bolum8:18; bolum10:15 ↔ bolum8:68 | **KNOWN:** Test penceresi 184.336 (B7) ile ortak küme 184.335 (B8) farkı açıklanmamış: SN_lag96'nın 1 eksik tahmini (`experiment_log.md:44`). Kalıcılık 0,6102 (tam test, Bölüm 10) ile 0,6105 (ortak küme h = 1, Bölüm 8) aynı tezde. | İki açıklayıcı ek. | **Uygulandı** (H2) |
| Y4 | Y | NOTE | bolum8:102 | **KNOWN:** DM tablosunda "Ort. fark" birimi yok (kare kayıpta kW², mutlakta kW). | Başlığa birim. | **Uygulandı** (H2) |
| Y5 | Y | NOTE | bolum10:19 ↔ bolum1:26 | **KNOWN:** AS-3, Sonuç'ta Giriş'tekinden farklı soruluyor ("…ve aşabilmekte midir?"); araştırma sorusu sonradan değiştirilmiş izlenimi. | Başlığı Giriş metnine eşitle; "aşılamadı" yanıtı gövdede kalır. | **Uygulandı** (H2) |
| Y6 | Y | NOTE | ozet:23 | **KNOWN:** FSMVÜ biçim belgesi kendi içinde çelişkili: içindekiler örneği "SUMMARY", sayfa örneği "ABSTRACT"; B1 "ABSTRACT" kullandı. 6 Ara oturum 6'da SUMMARY kararı verildi. | Değişiklik yok; jüri sorarsa gerekçe: içindekiler örneği. | Kabul, değişiklik yok |
| B1 | B | **CRITICAL** | bolum7:189 (ayrıca tezin tamamı) | **KNOWN:** "Bağımsız bir kod denetimi" = Codex (OpenAI) yapay zekâ denetimi (`reports/reviews/R6a_triage.md:1`). "Bağımsız" nitelemesi denetçinin bir yapay zekâ aracı olduğunu gizliyor. Tezde yapay zekâ kullanım beyanı yok. | (a) "Bağımsız" → "ayrı bir" (aşırı iddia kaldırılır; H2'de uygulandı). (b) Yapay zekâ kullanım beyanı eklenip eklenmeyeceği ve yeri kullanıcı kararı → pop-up. | (a) Uygulandı · (b) **Kullanıcı kararı (6 Ara): beyan yok.** Bölüm 7'deki cümle denetçiyi nitelemiyor; değişiklik yok |
| B2 | B + M | **CRITICAL** (WARNING'den terfi) | bolum8:171, bolum10:19 | **KNOWN:** "Asıl katkı … içsel açıklanabilirlik ve olasılıksal çıktıdadır"; "başlangıç modellerinin sunmadığı … kuantil tahminleri". LightGBM kuantil amaç fonksiyonuyla aralık ve TreeSHAP ile kesin yerel açıklama üretebilir; bu çalışmada karşılaştırılmadı. Üstünlük iddiası karşılaştırmasız. | "bu çalışmadaki başlangıç modellerinin üretmediği" + gelecek çalışma: LightGBM kuantil + TreeSHAP kıyası. Sayı değişmez. | **Uygulandı** (H2; metin) |
| B3 | B | NOTE | bolum9:64 | **KNOWN:** 45 öznitelikli Spearman için p = 6,1e-7 veriliyor; öznitelikler bağımsız değil, p çıkarımsal güç izlenimi verir. Metin "betimseldir" diyor. | Değişiklik yok (metin zaten betimsel). | Kabul, değişiklik yok |
| B4 | B | NOTE | bolum9:45 | **KNOWN:** "zirvenin k = 95–96'da görülmesi beklenirdi"; pencere k = 0…95, k = 96 pencere dışında. | "pencerenin en uç adımında (k = 95; tam 24 saat öncesi pencerenin dışında kalır)". | **Uygulandı** (H2) |

Persona alt sınırı: M 8, Y 6, B 4 bulgu (her persona ≥ 1). Terfiler: M1 (M+Y), M3 (M+B), B2 (B+M).

## Doğrulanan güçlü yanlar (savunmada kullanılabilir)

- 447/447 sayı kartlarla birebir; çıta cümlesi (h = 1, ortak küme, birincil DM) protokolle tutarlı.
- Epoch 4 / 5 seçimi ve doğrulama–çıta kıyaslanamazlığı açıkça yazılmış (bolum7:180, 184).
- Rakip seçiminin teste bakılarak yapıldığı ve yönü dürüstçe beyan edilmiş (bolum8:27).
- Kuantil kuyruk asimetrisi kapsama ile gizlenmemiş (bolum8:138).
- EVAL-009: DM sonuçları günlük toplamada da değişmiyor (12/12).

## H2 sonucu

- **Uygulanan:** 16 bulgu, 4 commit (78384d9 iddia kalibrasyonu · c30c208 yeniden üretilebilirlik notları · M1 + EVAL-009/010 commit'i). Değişiklik yok: Y6, B3 (gerekçeli).
- **Kullanıcı kararı:** B1(b) yapay zekâ kullanım beyanı yok (6 Ara).
- **Eğitimsiz analizler:** EVAL-009 (DM günlük, 12/12 kategori aynı), EVAL-010 (`season_fall` etkisi < 0,0003 kW). Hiçbir raporlanan sonuç değişmedi.
- **Doğrulama:** her commit'te derleme, uyarı 0, facts 452/452, check_chapter B7–B10 + ÖZET temiz; PDF 163 s.
- **Karar (H2 sonrası): CLEAN** (Accept) — açık CRITICAL/WARNING yok; kalan iki NOTE bilinçli olarak kabul edildi.
- **H3 adayı (teknik sprint, isteğe bağlı):** LightGBM kuantil + TreeSHAP kıyası (B2) ve ablasyon (M5) gelecek çalışmaya yazıldı; teslim için zorunlu değil.
