# 2026-07-05 — Oturum Özeti: Faz 1 Kapanışı

> İlk günlük kayıt dosyası — bugün itibarıyla "Günlük Kayıt (Journaling)" sistemi yürürlüğe girdi (bkz. `.claude/CLAUDE.md` § Günlük Kayıt Kuralı).

## Özet

**Faz 1 — Konsolidasyon tamamen kapandı.** Tüm bloklar (A-E) bitti, 36 test yeşil, baseline yeniden üretilebilirliği kanıtlandı. Bugün ayrıca iki stratejik karar alındı: (1) tez/literatür süreçleri çekirdek AI fazlarının sonuna park edildi, (2) günlük oturum kaydı sistemine geçildi.

## Faz 1 — Blok Durumu (final)

| Blok | Kapsam | Durum |
|---|---|---|
| A — Git Hijyeni | Identity düzeltme, bekleyen değişikliklerin commit'lenmesi, mikro-commit kuralı | ✅ Tamamlandı |
| B — SSoT Senkronizasyonu | CLAUDE.md yol haritası+aktif faz, arşiv bandı, ADR-009 (split protokolü), ADR-010 (DL erteleme), ADR durum konvansiyonu, indeks+hafıza güncellemesi | ✅ Tamamlandı |
| C — Görev Yönetimi | `tasks/todo.md` + `tasks/lessons.md` kuruldu | ✅ Tamamlandı |
| D — Deney Kaydı SSoT | `experiment_log.md` şablonu, 11 baseline koşusunun (BASE-001…011) geriye dönük loglanması, `reproducibility.md` rol netleştirmesi | ✅ Tamamlandı |
| T — Test İskeleti | pytest kurulumu + sızıntı guard + metrik doğruluk + feature engineering testleri | ✅ Tamamlandı — **36/36 test yeşil** |
| E — Baseline Repro Doğrulaması | Checkpoint'lerden metrik yeniden üretimi + deney logu kaydı + faz kapanışı | ✅ Tamamlandı — **REPRO-001: 5/5 PASS** |

## Tamamlanan 36 Test (detay)

| Dosya | Test sayısı | Kapsam |
|---|---|---|
| `tests/test_leakage_guards.py` | 12 | ADR-009 kronolojik split sınırları, B_tight sızıntı sözleşmesi (grid/solar hariç), A_wide = B_tight + sızıntı referansı, hedef asla feature değil, scaler yalnız train'e fit, hane bazlı lag (haneler arası taşma yok) |
| `tests/test_metrics.py` | 12 | MAE/RMSE/sMAPE el hesabıyla doğrulama, R² sınır durumları, pinball loss (medyan=MAE/2, quantile asimetrisi), persistence/seasonal-naive kayma doğruluğu |
| `tests/test_feature_engineering.py` | 12 | Döngüsel (sin/cos) özellik aralığı + bilinen açı değerleri, takvim bileşen aralıkları, is_weekend/is_holiday bayrakları, `create_windows` şekil/hizalama/kenar durumları |

Süre: <1 saniye (tamamı sentetik fixture, gerçek parquet'e dokunmuyor).

## REPRO-001 — Baseline Yeniden Üretilebilirlik Doğrulaması

`scripts/reproduce_baseline.py` ile kayıtlı checkpoint'ler (`xgb_B.ubj`, `lgb_B.pkl`, `catboost_B.cbm`) + 2 naive baseline, `notebooks/04_baseline_model.ipynb` ile birebir aynı veri hazırlığıyla yeniden koşuldu:

- **5/5 PASS** (Persistence, SeasonalNaive, XGBoost, LightGBM, CatBoost)
- Tolerans: RMSE/MAE/R² ≤ 1e-3, sMAPE ≤ 0.05 — hepsi içinde
- Satır sayıları birebir: train=554,424 / test=184,509
- Süre: 8.4 saniye

Sonuç deney loguna `REPRO-001` satırı olarak işlendi.

## Karşılaşılan Hatalar / Notlar

- `checkpoints/reproducibility.md` `.gitignore`'daki `checkpoints/*` kuralı yüzünden hiç versiyon kontrolünde değilmiş — istisna eklenip commit'lendi.
- `.venv/bin/pip` bozuktu (proje dizini `Projeler/` altına taşınınca shebang eski yolu gösteriyordu) — `python -m pip` ile aşıldı; venv'in kendisi yeniden kurulmadı (gerekirse ayrı görev).
- `model_benchmark.csv`'de `Ridge_A`/`LightGBM_A` satırları mükerrer kayıtlıydı (notebook'un tekrar koşulmasından) — ilk kayıtlar tutularak temizlendi.

## Bugün Alınan Kararlar

1. **Tez/literatür erteleme:** Akademik tez yazımı ve literatür taraması (Faz 5), çekirdek AI/modelleme fazları (2-4) tamamlanmadan başlatılmayacak. `.claude/CLAUDE.md` yol haritasına not düşüldü.
2. **Günlük kayıt sistemi:** Her oturum sonunda `06_gunluk/YYYY-MM-DD_oturum_ozeti.md` formatında zorunlu kayıt kuralı `.claude/CLAUDE.md`'ye eklendi (Task Management madde 7 + yeni "Günlük Kayıt Kuralı" bölümü).

## Sonraki Oturuma Handoff

- **Faz 1'de açık görev kalmadı.** Bilinçli açık bırakılan tek şey: Ridge/ElasticNet/RandomForest'in repro doğrulaması (checkpoint yok, yeniden eğitim gerektirir).
- **Sıradaki faz:** Faz 2 (CNN-TFT Doğrulama ve Mimari) hazırlığı — DL Fazı Ön Koşulları `tasks/todo.md`'de listeli, ancak ADR-010 gereği kullanıcı açık onayı bekliyor.
- Küçük bekleyen iş: teknik dokümantasyonun (`pecan_load_forecasting_technical_documentation.md`) §9 durum tablosunu Faz 1 sonucuyla güncelleme.

---

## Ek Oturum Kaydı (2026-07-05, öğleden sonra) — Faz 1 Sonu Denetimi + Sistem Güncellemesi

**Özet:** Faz 1, 36 yeşil test ve REPRO-001 5/5 PASS ile başarıyla kapandı (yukarıdaki kayıt). Ancak aynı gün yürütülen Faz 1 sonu denetimi ([[faz1_sonu_degerlendirme_2026-07-05]]) **P0 düzeyinde bir bulgu (B1)** tespit etti: hedef değişken formülü `net_load = grid − solar`, verideki işaret konvansiyonuyla (solar pozitif üretim, grid zaten net ölçüm) birlikte fiziksel olarak **tüketim − 2×solar** üretiyor ve ADR-002'nin "gross load" gerekçesiyle çelişiyor. **Karar: Faz 2 kodlamasına geçmeden önce hedef değişken ADR-011 ile düzeltilecek** ve notebook 02→03→04 zinciri yeniden koşulacak; DL modeli kusurlu hedefe eğitilmeyecek.

**Bugün yapılan geliştirmeler:**
- [[baseline_adequacy_assessment]] yazıldı: baseline model seti aile bazında yeterli; SARIMA/SVR/kNN/Prophet için literatür atıflı hariç tutma gerekçeleri; şampiyon belirsizliği (CatBoost 0.3608 vs XGBoost 0.3611) tespit edildi → Diebold-Mariano testi kararı.
- `metrics.py::diebold_mariano` (HLN düzeltmeli) + 5 doğruluk testi yazıldı — **working tree'de commit'siz bekliyor**, ADR-011 sonrası yeniden koşuda kullanılacak (bilinçli olarak korunuyor).
- [[faz1_sonu_degerlendirme_2026-07-05]] raporu: 6 soruluk kapsamlı değerlendirme (mimari, plan, diyagramlar, önceki bulgu takibi, retrospektif kararlar, tez+portföy).
- Sistem güncellemesi: CLAUDE.md'ye günlük kayıt + **literatür mikro-doz kuralı** eklendi; `tasks/todo.md` Faz 2 Ön Koşulları (2×P0 + 2×P1) ile sıfırlandı; `.obsidian/` gitignore'a alınıp git takibinden çıkarıldı.

**Handoff (güncel):** Sıradaki oturumun ilk işi ADR-011 (hedef tanımı — aşağıdaki mikro-doz notundaki anlatı gerilimi kararla çözülecek), ardından 02→03→04 yeniden koşusu + DM entegrasyonu.

## Günün Literatür Mikro-Dozu

**Kaynak:** Y. Z. Demirel, *"Konut Yükü Tahmini için Yorumlanabilir Hibrit Derin Öğrenme: Pecan Street Verilerini Kullanan CNN-TFT ve SHAP Tabanlı Bir Yaklaşım"*, Bitirme 1 Raporu, FSMVÜ, Haziran 2026 (`2121241028_YusufZiyaDemirel.pdf`, 53 s.) — projenin kendi ara raporu, bugünkü denetim bulgularıyla çapraz okundu.

Raporun literatür sentezi (Bölüm 2, 38 kaynak), tezin özgünlük iddiasını iki eksenin kesişimine kuruyor: Stefenon ve ark.'nın CNN-TFT+SHAP mimarisi [6] yalnızca hidroelektrik akış serisinde doğrulanmış; Pecan Street üzerinde çalışan hiçbir yöntem (BPNN [32], aktivite-örüntü [5], federe öğrenme [33], TCNN-TLS [34], Mamba-ECIS [26]) bu birleşimi denememiş. Yani **özgünlük iddiasının taşıyıcı kolonu, uygulama alanının kendisi: prosumer dinamikli, işaretli konut net yükü.** Bu, bugün tespit edilen B1 bulgusunu teknik bir detay olmaktan çıkarıp tez-kritik hale getiriyor: rapor Eş. (4.1)'de hedefi `net_load = grid − solar` diye tanımlıyor ve %24 negatif oranını "işaretli doğanın kanıtı" olarak sunuyor; oysa `grid` zaten net ölçüm olduğundan bu formül solar'ı iki kez düşüyor. ADR-011'deki seçim bu yüzden anlatıyı belirliyor: `grid + solar` (gross load) tez başlığındaki "Load Forecasting" ile hizalanır ama Bölüm 3-4'ün negatif-kuyruk anlatısını ve Şekil 4.2'yi geçersizleştirir; `grid` (gerçek net yük) ise prosumer/işaretli anlatıyı korur ve fiziği düzeltir. Her iki durumda da Bitirme 2'ye şeffaf bir erratum paragrafı gerekiyor — raporun kendi metodolojik şeffaflık standardı (Senaryo A'yı sızıntı kanıtı olarak raporlama cesareti, §6.1) bunun nasıl yapılacağının şablonu.

Metodolojik açıdan raporun en değerli iki vaadi, bizim açık görevlerimizle birebir örtüşüyor. Birincisi, §6.1 üç gradyan artırma modelinin "ondalık üçüncü basamakta kalan farklarla **istatistiksel olarak ayırt edilemez bir üst grup** oluşturduğunu" söylüyor — ama bu iddia şu an nitel; working tree'de bekleyen Diebold-Mariano testleri tam olarak bu cümleyi savunulabilir istatistiğe çevirecek (jüri "fark anlamlı mı?" sorusunun cevabı hazır olacak). İkincisi, §7.1'in değerlendirme vaadi — "aynı kronolojik sızıntı-bilinçli protokol, aynı hedef, aynı metrikler + kalıcılık beceri puanı" — fiilen R7 karşılaştırma protokolü ADR'sinin sözleşme taslağı. Ancak rapor §1.2'de ilk fazın "tek-adımlı ufukla" sınırlı olduğunu kabul ederken, önerilen mimarinin çıktısı [H×Q] çok-ufuklu kuantil (Şekil 7.1); bu ufuk uyumsuzluğu ADR'de çözülmezse §7.1'in "doğrudan karşılaştırılabilirlik" vaadi boşa düşer. Somut seçenekler: TFT'nin h=1 q50 kesitini ana tabloya koymak ve/veya baseline'ları recursive çok-adıma genişletmek.

XAI tarafında raporun dört katmanlı açıklama stratejisi (VSN içsel önem → dikkat ısı haritaları → küresel SHAP → yerel SHAP grafikleri; §7.1) ADR-005 sıralamasının literatür gerekçesini tamamlıyor: Arabzadeh & Frank'in sistematik derlemesi [27], içsel önem ölçütlerinden tutarlı atıf yöntemlerine (SHAP [8]) kayışı belgeliyor ve raporun kendi §6.2 gözlemi — ağaç-tabanlı önemin, aralarında 0.90 korelasyon bulunan `lag_1`/`roll_mean_4` gibi öznitelikler arasında krediyi keyfî paylaştırması — bu kayışın yerel ampirik kanıtı. Faz 4 için kritik çıkarım: aynı korelasyon-atıf sorunu SHAP'ta da (bağımsızlık varsayımı üzerinden) yumuşamış biçimde sürer; lag/rolling ailesi için gruplanmış SHAP veya korelasyon-bilinçli yorum planlanmalı, aksi hâlde Bölüm 6.2'nin eleştirisi kendi yöntemimize geri döner. Ayrıca CNN modülünün gerekçesi (§7.1: alt-periyot volatilite örüntülerine duyarlılık) doğrudan `grid_1m_std`/`grid_1m_range` özniteliklerine bağlanıyor — D2 mimari diyagramı çizilirken bu bağ görselleştirilmeli.
