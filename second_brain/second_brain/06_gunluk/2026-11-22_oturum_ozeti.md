# 2026-11-22 Oturum Özeti

- Smoke run Colab T4'te koşuldu (A100/L4 yoğunluktan alınamadı; 2.30 CU/sa; VS Code eklentisinde `drive.mount` çalıştı). SMOKE-000: tek batch kaybı 0.263 → 0.027. SMOKE-001: tam epoch ≈ 16–17 dk, val RMSE 1.12 kW (200 batch), kesişme 0. Kayıt a5b0784.
- Bulgu: `--resume` GPU'da çöktü (RNG durumu `map_location` ile GPU'ya taşınıyordu) → düzeltildi (1f55501), Colab'da doğrulandı. Setup notebook'a mount hücresi + restart notu eklendi.
- Bulgu: 0.45 sn/batch, 1.3M parametre için yavaş; darboğaz büyük ihtimalle veri yükleme (2 vCPU, `num_workers=2`). DL-001'den önce GPU kullanımı ölçülecek.
- Karar bekleyenler: tez şablonu (LaTeX/Word); otomode (global mi, proje mi; ADR-012 notu). Otomode eğitim, GPU, push, tez metni ve ADR kararı yapmaz.
- Sonraki ilk iş: GPU kullanımı ölçümü (2 dk) → DL-001 önerisi (amaç, config, GPU seçenekleri, süre, CU) → kullanıcı onayı.

## Oturum 2 — darboğaz ölçümü
- Ölçüm (T4, batch 256): DataLoader 0.005–0.013 sn/batch, model adımı 0.42 sn → veri yükleme şüphesi yanlış. Profil: süre VSN'deki 46 ayrı dilimin geri yayılımında (her biri tam boy sıfır tensörü).
- Düzeltme 070f55c: tek `view` + `unbind`; 0.419 → 0.206 sn/batch (2.04×), çıktı ve gradyan bit düzeyinde aynı, state_dict değişmedi; 113/113 test.
- Eksik bulundu: `train_hybrid.py` best.pt / erken durdurma yazmıyor; DL-001'den önce eklenmeli. Colab kopyası eski (5a457cf), push + pull gerekiyor.
- Sonraki ilk iş: kullanıcı onayıyla push → best.pt + patience ekle (CPU testli) → DL-001 onayı.

## Oturum 3 — best.pt + erken durdurma
- a68f895: `EarlyStopping` (trainer.py), val kaybına göre best.pt, `--patience 3`; durum last.pt'de, eski last.pt'ler de sürer. Yalnız tam epoch sayılır; epoch sonu last.pt artık val'den sonra yazılıyor.
- Doğrulama: 119/119; gerçek veriyle küçültülmüş CPU uçtan uca: best.pt, resume'da sayaç korunuyor, patience'ta duruyor, durmuş koşu resume'da eğitmiyor.
- DL-001 önerisi `tasks/todo.md`'de (≈ 8 dk/epoch T4, 20 epoch tavan, 1,4–6,3 CU). Eğitim başlatılmadı.
- Sonraki ilk iş: kullanıcı DL-001 ortam/GPU kararı → push + Colab pull → DL-001.

## Oturum 4 — otomode
- Doğrulama: `git push` ask kuralı local dosyadan çalışıyor (`user_temporary`). auto mode `autoMode` bloğunu yalnız global ayardan okuyor; Pecan satırları global ayara taşındı, `claude auto-mode config` ile doğrulandı.
- 5c77de2: `.claude/skills/otomode/` (SKILL.md + guard.py hook'ları; 47 test, suite 119/119). Yeni local `ask` kuralları: paket kurulumu, `train_hybrid.py`; `deny`: `.env`. Global ayarlar: `autoContinueAtUsageLimit`, statusline (`~/.claude/usage.json`).
- Kararlar: görevler ana oturumda yürür (subagent yok); ADR-012 notu yazıldı (318cc4c).
- Sonraki ilk iş: DL-001 durumu → experiment_log kaydı; ayrıca yeni oturumda `otomode-test` dalında `otomode 15m` denemesi.

## Oturum 5 — evaluate_hybrid + DL-001 kapanışı
- bf71cc1: `scripts/evaluate_hybrid.py` + `metrics.py::horizon_report/wape/interval_*` (ADR-013 §4; test guard'ı; `preds_<split>.parquet`), 132/132.
- DL-001 bitti: erken durdu (epoch 8), en iyi epoch 5, val RMSE 1,0307 (havuz), ≈ 3,37 CU → d9347af; notebook geri alındı; push d9347af.
- Kararlar: tutarlılık kontrolü ham q50 ile; 2 hatırlatma todo + hafızada (kıyaslanamazlık, epoch 4 vs 5) → a6e20b7.
- Sonraki ilk iş: kullanıcı "başla" → EVAL-001 (yerel CPU, önce `--max-batches 20`, sonra tam val) → experiment_log.

## Oturum 6 — EVAL-001
- DL-001 val değerlendirmesi yerel CPU'da (194 sn, 0 CU). Ham q50 RMSE 1,030651 ve kesişme 0,00119, eğitim val'iyle birebir aynı.
- Persistence'a göre beceri h1–h4: 0,281 / 0,234 / 0,198 / 0,208 → hepsi pozitif, DL-002 tetiklenmedi; %80 kapsama 0,795.
- `dl_metrics.csv` repoya alındı; sklearn 1.6.1→1.8.0 uyarısı eşleşmeyle zararsız doğrulandı.
- Sonraki ilk iş: çok ufuklu baseline'lar (val + test, ortak küme).
- Karar (akşam): MVP sırası, Graphify + otomode testi teslim sonrasına; FastAPI + UI 6–11 Ara (koşul: tez 5 Ara'da bitmiş) → ADR-012 notu.

## Oturum 7 — çok ufuklu baseline'lar (val)
- 61b20d9: `multihorizon.py` + `evaluate_baselines.py` + 19 sızıntı/hizalama testi, 151/151. Kararlar: 4 ufuk yeniden eğitildi, h=1 BASE-018'e karşı doğrulandı (birebir); tablo `horizon_benchmark.csv`.
- BASE-024 + EVAL-002 (yerel CPU, 65 sn): havuz RMSE LGB 1,029 / CNN-TFT 1,031; CNN-TFT h1–h2, LGB h3–h4 önde; MAE her ufukta CNN-TFT.
- Sonraki ilk iş: val'de CNN-TFT–LightGBM kıyası → DL-002 kararı (yalnız val'e göre).

## Oturum 8 — DL-002 kararı
- Karar (kullanıcı): DL-002 yok; DL-001 `best.pt` (epoch 5) donduruldu, SHA256 kayıtta (c347804, ADR-013 notu).
- Çıta ölçütü testten önce sabitlendi: h=1 + ortak test kümesi + DM h=1; hatırlatma 1–2 için tez dili ADR'de.
- Bulgular: `vsn_variable_importance` boyut hatası; `check_h1` test modunda yok; `shap` yerelde yok.
- Sonraki ilk iş: `evaluate_baselines` test modu için LGB h=1 tam test = 0,5051 kontrolü + test → sonra test bir kez.

## Oturum 9 — `check_h1` test modu
- `evaluate_baselines.py::check_h1` testte tam test kümesinde tahmin + n + RMSE'yi BASE-018 (`model_benchmark.csv`) ile sınar, dosya yazılmadan önce. 4 test, 155/155; gerçek `.pkl`'lerle val provası geçti (n 107.800, maks fark 0). Test kümesine bakılmadı.
- Bulgu: torch + LightGBM aynı süreçte segfault (3 libomp); testlerde sahte booster, kural `lessons.md`'de.
- Karar (kullanıcı): tek seferlik kod repoda `scratch/` (.gitignore) altında script olarak yazılır, VS Code'da görünür.
- Sonraki ilk iş: `best.pt` SHA256 doğrula → `evaluate_hybrid --split test --confirm-test` → `evaluate_baselines --split test --confirm-test`.

## Oturum 10 — test bir kez + DM + vsn
- Test bir kez (yerel CPU, kullanıcı kararı): iki SHA256 OK; EVAL-003 CNN-TFT 184.336 pencere 337 sn; EVAL-004 h=1 kontrolü BASE-018'i birebir üretti (n 184.509, 0,505132); ortak küme 184.335 (34ce83f).
- EVAL-005 DM (1c9c4c7 + 861f417): kare kayıpta CNN-TFT h1–h4 anlamlı daha kötü, günlük h=1 aynı → çıta aşılmadı (ADR-013 §8); mutlak kayıpta h1–h2 anlamlı daha iyi. `ana_not_defteri` güncellendi.
- ab1e8bd: `vsn_variable_importance` batch + zaman ortalaması, `cnn_local` payı; 174/174.
- Kararlar (kullanıcı): arıza kuralı (çıktı yazılmadıysa aynı komut bir kez; gerekmedi); DM kapsamı birincil + günlük + iki ikincil, boosting üçlüsü ayrı görev; kullanıcı dinlenirken DM + vsn bu oturumda. Push yok.
- Sonraki ilk iş: push onayı → XAI-001 (VSN önemi, ADR-005 sırası) ya da boosting üçlüsü DM'i; Holm (1979) künyesi doğrulanıp `references.bib`'e.

## Oturum 11 — XAI-001 (VSN önemi)
- Kararlar (kullanıcı): VSN önemi val'in tamamında hesaplanır (107.533 pencere). Sıralama val'de kurulur, §7a sadakat sınaması testte bağımsız kalır. Çıktı: ortalama + p10/p90 + vurgulu figür. Ortam yerel CPU. İki SHA256 OK.
- da311a0: `scripts/explain_vsn.py` ve yenilenen `plot_vsn_importance` (`cnn_local` vurgusu, eşit pay 1/46, p10–p90; palet doğrulandı) + 1 test, 175/175. Koşu 197 sn.
- Sonuç: `lag_1` baskın (0,241). Top-5 öznitelik: lag_1, grid_1m_range_lag_1, solar_normalized_lag_1, hour_cos, hour_sin. `cnn_local` 0,053 (3/46). Genel durum ≈ %48; asıl risk yazım (LaTeX şablonu seçilmedi, PDF aktarımı başlamadı).
- Sonraki ilk iş: push onayı → §7a sadakat sınaması kodu (önce VSN sıralaması, SHAP sıralaması sonra; hangi kümede koşulacağı kullanıcı kararı). LaTeX şablonu sorusu kullanıcıda açık.
