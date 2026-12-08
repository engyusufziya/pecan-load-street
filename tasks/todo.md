# Görev Listesi

> Aktif gündem: **Faz 2–5 sıkıştırılmış takvim** (kaynak: ADR-012). Teslim: **5 Aralık 2026**.
> Faz 1 tarihçesi: git geçmişi + `06_gunluk/2026-07-05_faz1_kapanis.md`
> Kural: 1 mikro görev = 1 commit. Plan kayarsa tarih değil kapsam daralır: hiperparametre araması → ek ufuklar → pytorch-forecasting paritesi.

## 11 Kas (tamamlandı)

- [x] Notebook 01'deki keşif çıktısı geri alındı
- [x] Diebold-Mariano testi commit'lendi (`metrics.py::diebold_mariano` + 5 test; 41/41)
- [x] ADR-012 yazıldı; ADR-010'a durum notu; aktif faz üç dosyada Faz 2

## 12–13 Kas — Kararlar

- [x] **Hedef kararı (11 Kas, danışman + kullanıcı):** hedef = `grid` (gerçek net yük)
- [x] **ADR-011:** hedef + B_tight sızıntı düzeltmesi + erratum listesi yazıldı (kod/öznitelik değişikliği ayrı onayla)
- [x] Notebook 03 §9.3–9.5 hesaplarının `features.py`'ye taşınması onaylandı (11 Kas); hedef kolonunun adı `net_load` kalır (= `grid`)
- [x] MPS cihaz seçimi (`trainer.py::get_device`, cuda → mps → cpu; bu makinede mps)
- [x] Bitirme 2 metni: LaTeX mi Word mü, hangi şablon → LaTeX (2026-11-22, kullanıcı kararı); şablon seçimi açık

## 14–16 Kas — Tek yeniden koşu

- [x] Öznitelik fonksiyonları `features.py`'de (`add_leakage_safe_features` tek çağrı; gerçek veride 0,8 sn)
- [x] `tests/test_leakage_guards.py` genişletmesi (15 yeni test; 64/64)
- [x] Notebook hücrelerini fonksiyonlara bağla (kuru koşu hatasız; çıktılar yeniden koşuya kadar eski):
  - nb 02 hücre 16: `net_load = grid` (`compute_net_load`)
  - nb 03 hücre 11, 25, 27, 29: elle hesaplar yerine `add_leakage_safe_features(df, weather_df)`; `is_extreme_hot` kalır; hücre 29 grafiği gecikmesiz `solar_normalized` kullanıyor, uyarlanır
  - nb 03 hücre 32, 34: `grid_1m_std`, `appliance_share` içeren kolon listeleri
  - nb 04: A_wide artık `grid` içermiyor; SN_lag96 satırı eklenir
- [x] Notebook 02 → 03 → 04 tek yeniden koşu → BASE-012…023 + REPRO-002 (`experiment_log.md`), SN_lag96 satırı dahil (12 Kas)
- [x] Literatür: Diebold–Mariano (1995) + Harvey–Leybourne–Newbold (1997) → `references.bib` + `literature_notes.md` (3–5 satır)
- [x] **ADR-013:** karşılaştırma protokolü (H=4, hizalama, metrikler, zaman damgası ortalamalı DM, segmentler, yorumlanabilirlik ölçütü) — yazıldı, 15 Kas

## 17–23 Kas — CNN-TFT

- [x] Hane bazlı pencereleme (`create_windows` hane sınırını gözetmiyor) — `groups` parametresi + 2 sızıntı testi, 66/66
- [x] `tests/test_model_shapes.py` + bileşen testleri (GRN, VSN, attention) — 27 geçti + 5 xfail (strict), suite 93/93 + 5 xfail (21 Kas)
- [x] **Bulgu:** TFT VSN dilimleme hatası — Seçenek A: öznitelik başına `Linear(1, d_model)` gömme, CNN VSN'e tek değişken (n_vars = n_features + 1), `_vsn_weights` saklanıyor; ADR-004 notu; xfail'ler kalktı, suite 100/100 (21 Kas)
- [x] **ADR-014:** eğitim ortamı Colab GPU + eğitim öncesi kullanıcı görüşü (21 Kas)
- [x] `set_seed` tekilleştirildi: `utils.py` silindi, betikler `trainer.set_seed` kullanıyor (100/100, 21 Kas)
- [x] Colab kurulumu (21 Kas; tarayıcı Colab, L4 — A100 alınamadı; Colab'da veri 868.128 × 74, 113/113): ~~Dataport lisans kontrolü~~ (kullanıcı onayladı: Drive'a yükleme serbest, 21 Kas) → `15min_eda.parquet` Drive'a → VS Code Colab bağlantısı + `src/` kurulumu
  - [x] `pyproject.toml` (editable, `--no-deps`) + `notebooks/00_colab_setup.ipynb` (GPU → Drive → klon → kurulum → veri bağlantısı → pytest) (21 Kas)
  - [x] Kullanıcı notebook'u Colab'da koştu. Not: `pip install -e` sonrası oturum yeniden başlatılmalı; tarayıcıda `drive.mount` hücresi yok → notebook'a eklenecek
- [x] **Bulgu (21 Kas):** eğitim döngüsü yoktu → `sequences.py` (ADR-013 hizalaması: X `t0−94…t0+1`, ham hedef X'te yok; hane + zaman boşluğu kontrolü; bellekte pencere üretmeden indeksleme; train'e fit doldurucu/scaler) + `trainer.train_epoch/evaluate` + `scripts/train_hybrid.py` (overfit, checkpoint/devam, sn/batch). Gerçek veri: 45 öznitelik; pencere train 552.961 / val 107.533 / test 184.336. Suite 113/113. Betik uçtan uca koşulmadı (eğitim = kullanıcı kararı)
- [x] Smoke run — Kademe 0 (tek batch ezberleme) + Kademe 1 (100 batch → checkpoint → `--resume` ile 200); ortam ve GPU kullanıcı kararı; SMOKE-001 kaydı → ✅ 2026-11-22 T4: SMOKE-000/001 geçti; resume hatası düzeltildi (1f55501)
- [x] `train_hybrid.py`: val kaybına göre best.pt + erken durdurma (`--patience 3`), durum last.pt'de, resume uyumlu; 119/119 + CPU uçtan uca (a68f895, 22 Kas)
- [x] CNN-TFT eğitimi (DL-001+); seçim yalnız validation üzerinde. DL-001 bitti, DL-002 yok (ADR-013 notu, 22 Kas akşam)
  - **DL-001 önerisi (22 Kas) — kullanıcı kararı: Colab T4 (ADR-014); c91b18d push edildi, Colab pull bekliyor:**
    - Amaç: tam veriyle ilk gerçek eğitim; val'de en iyi epoch (best.pt) → AS-3 için çıtaya (0.5051) ilk kıyas adayı. Test bakılmaz.
    - Config: B_tight, lookback 96, ufuk 4, q {0.1, 0.5, 0.9}, batch 256, Adam lr 1e-3, `--epochs 20 --patience 3`, tam val, seed 42, `--ckpt-every 50`, `num_workers 2`, out-dir Drive `runs/DL-001`
    - Süre (T4, ölçülen 0.206 sn/batch × 2.160 batch + val): ≈ 8 dk/epoch → en az 4 epoch ≈ 35 dk, tavan 20 epoch ≈ 2 sa 45 dk
    - CU: T4 2,30 CU/sa (ölçülen) → 1,4–6,3 CU. L4 / A100 hızı ölçülmedi; oranlar koşu öncesi Colab arayüzünden okunur
    - Kopma riski: last.pt Drive'da; `--resume` erken durdurma durumunu da sürdürür
- [x] `otomode` skill'i (`.claude/skills/otomode/`: SKILL.md + guard.py hook'ları, 47 test). Global ayar: Pecan auto mode satırları, `autoContinueAtUsageLimit`, statusline. ADR-012 notu (22 Kas)
- [ ] ⏸ (teslimden sonraya ertelendi) otomode yeni oturum testi: `otomode-test` dalında `otomode 15m`, 2 sahte görev (biri bilerek başarısız), teslimden önce
- [x] Çok ufuklu baseline'lar (h=1–4, ortak (hane, t0) kümesi: persistence, SN_lag96, LightGBM direct — ADR-013). **Val ve testte**, `dl_metrics.csv` ile aynı sütunlar (ADR-012 notu 22 Kas akşam)
  - [x] Val: `scripts/evaluate_baselines.py` + `multihorizon.py` + 19 test (61b20d9, 151/151). BASE-024 (h=1 = BASE-018 birebir) + EVAL-002: ortak küme 107.531; havuz RMSE LGB 1,029 / CNN-TFT 1,031; CNN-TFT h1–h2'de, LGB h3–h4'te önde (22 Kas). Tablo `horizon_benchmark.csv` (kardeş tablo, kullanıcı kararı)
  - [x] Test: EVAL-004 (22 Kas), `evaluate_hybrid` sonrasında; LightGBM yeniden eğitilmedi, `lgb_direct_h*.pkl` yüklendi. Ortak küme 184.335 / 184.336 (SN eksik 1)
- [x] Val'de CNN-TFT ile LightGBM direct kıyası → **DL-002 yok** (kullanıcı kararı, ADR-013 notu 22 Kas akşam); DL-001 `best.pt` donduruldu (SHA256 kayıtta); çıta ölçütü = h=1 + ortak test kümesi + DM h=1 (22 Kas)
- [x] Test bir kez (EVAL-003 + EVAL-004, 22 Kas, yerel CPU, kullanıcı kararı): ① SHA256 ikisi de OK ② CNN-TFT 184.336 pencere, 337 sn ③ h=1 kontrolü geçti (tam test n 184.509, RMSE 0,505132 = BASE-018, maks fark 0) ④ başlık çıtası + ortak küme tablosu `experiment_log.md`'de. Betimsel: LightGBM direct RMSE'de dört ufukta da önde (h=1 ortak küme 0,5051 / CNN-TFT 0,5174) → "çıta aşıldı" iddiası kurulamaz; kategori (ayırt edilemez / anlamlı daha kötü) DM h=1 ile belirlenir
- [x] XAI öncesi: `explainability.py::vsn_variable_importance` hatası — `[B, 96, 46]` ağırlıkta `.mean(dim=0)` → `[96, 46]`, `[:45]` zaman adımlarını kesiyordu; CNN değişkeni (son sütun) atılıyordu. Düzeltme (22 Kas): batch + zaman ortalaması, son sütun `cnn_local`, isim sayısı uyuşmazsa hata; `tests/test_explainability.py` 3 test (eski kodda üçü de düşüyor), 174/174. `shap` yerelde yok → 24–28 Kas "shap kurulumu" maddesi
- **Eksik denetimi (22 Kas, ADR-013'e karşı; kodda karşılığı yok):**
  - [x] DL-001 `experiment_log.md` kaydı: erken durdu (epoch 8), en iyi epoch 5, val RMSE 1.0307 (havuz), ≈ 3.37 CU (22 Kas)
  - [x] `scripts/evaluate_hybrid.py` + `metrics.py::horizon_report/wape/interval_*`: best.pt → ADR-013 §4 metrikleri → `reports/tables/dl_metrics.csv` (upsert), `preds_<split>.parquet` (DM/segment girdisi), `eval_<split>.json`. Test guard'ı: `--confirm-test` + ikinci kez red. 132/132 (22 Kas)
  - [x] EVAL-001: yerel CPU, tam val 194 sn. Ham q50 RMSE 1.030651 ve kesişme 0.00119, eğitim val'iyle birebir eşleşti. Beceri h1–h4 0.281 / 0.234 / 0.198 / 0.208 (hepsi pozitif → DL-002 tetiklenmedi); %80 kapsama 0.795 (22 Kas)
    - **🔔 Hatırlatma 1 (kullanıcı isteği, 22 Kas):** DL-001'in 1,03 kW'ı çıtayla (0,5051) doğrudan kıyaslanamaz. Çıta test döneminde ve yalnız h=1'de ölçüldü; DL-001'in değeri val döneminde (Eyl–15 Eki, yüksek klima yükü) ve h=1–4 havuzlanmış. Asıl ölçüt EVAL-001'deki ufuk başına persistence'a göre beceridir. **Beceri negatifse:** DL-002 önerisi (ör. weight decay) ADR'ye işlenir ve kullanıcıya sunulur
    - **🔔 Hatırlatma 2 (kullanıcı isteği, 22 Kas):** val RMSE'de en iyi epoch 4'tür (1,010). Önceden sabitlenen ölçüt val kaybı olduğu için epoch 5 seçildi; kural sonradan değiştirilmez (ADR-013 §8). Tezin yöntem/sonuç bölümünde açıkça yazılır (`experiment_log.md` DL-001 notu). Tez dili ADR-013 notunda (22 Kas akşam): yöntem gerekçesi, sonuçta tek satır, 0 tabanlı epoch dipnotu; epoch 4 checkpoint'i yok
  - [ ] ⏸ **Teslimden sonraya ertelendi (ADR-012 notu 22 Kas akşam; otomode testi de).** Graphify pilotu: ① AST haritası (`src/ scripts/ tests/`, `graphify-out/` → `.gitignore`) ② 3 soru × 2 temiz oturum (Graphify / grep+Read), token transcript usage'tan: (a) `evaluate_hybrid` → `CNNTFTHybrid` çağrı yolu (b) sızıntı guard'larını koruyan testler (c) `prepare_panel`'e bağlı kodlar ③ ölçüt: ikisinde de doğru + ≥ %30 daha az token → CLAUDE.md'ye tek satır + `graphify --update`; değilse sil
  - [x] (EVAL-002'de uygulandı: SN zaman damgasıyla aranıyor, 2 çapa düştü) Çok ufuklu baseline notu: SN_lag96 h=1 için `target[a−96]` gerekir; bu değer CNN penceresinin bir adım dışında kalır. Ortak küme (CNN çapaları ∩ LightGBM satırları) `preds_*.parquet`'teki (dataid, t0_utc) ile kurulur
  - [x] `notebooks/00_colab_setup.ipynb` `git restore` (executeCode hücreleri 15–18; 0–14 HEAD ile aynıydı; 22 Kas)
  - [x] Kuantil kesişme → karar: çıkarım sonrası sıralama (`metrics.py::sort_quantiles` + 2 test, 121/121); kesişme ham tahminden raporlanır; ADR-013 notu (22 Kas)
  - [x] DM bağlantısı: CNN-TFT vs LightGBM, ufuk başına, zaman damgası + günlük ortalama, Holm (ADR-013 §5) → `metrics.py::grouped_dm/holm_adjust` + `scripts/dm_tests.py` + 16 test, 171/171 (1c9c4c7). **EVAL-005 (test):** kare kayıpta CNN-TFT h1–h4 anlamlı daha kötü; günlük h=1 aynı → h=1 kategorisi "anlamlı daha kötü", çıta aşılmadı. Mutlak kayıpta h1–h2 anlamlı daha iyi, h3–h4 ayırt edilemez; persistence'tan her ufukta anlamlı daha iyi
  - [x] DM ikincil: boosting üçlüsü ikili kıyasları (LightGBM / XGBoost / CatBoost, h=1, Holm; ADR-013 §5) → EVAL-007 (23 Kas gecesi): LGB ≈ CatBoost (ayırt edilemez), XGB ikisinden anlamlı daha kötü; günlük sağlamlık aynı. Holm künyesi doğrulandı, `references.bib`'e yazım sabah onayına kaldı
  - [x] Segment analizi kodu (saat dilimi, ay, solarlı/solarsız; ADR-013 §6) → EVAL-006 (test, 22 Kas gecesi): `segments.py` + `scripts/segments.py` + 4 test. CNN-TFT'nin açığı 06–18 ve solarlı hanelerde; gece ve solarsızda başa baş; LGB'yi h=1'de 4/25 hanede geçiyor
  - [x] Sadakat sınaması kodu (top-5 vs rastgele 5'li permütasyon; ADR-013 §7a) → XAI-002 (VSN, test, 23 Kas gecesi): **geçti**, Δ havuz 0.697 / rastgele ort. 0.125; lag_1 baskın (iki rastgele çekim lag_1 içeriyor). SHAP sıralaması aynı koda `--source shap` ile girer
  - [ ] Aşırı uyum sinyali (DL-001: train kaybı hızla düşüyor, val yatay; dropout 0.1, weight decay yok). Hiperparametre araması kapsam dışı → DL-001 sonrası raporlanır, gerekirse tek bir DL-002 önerilir. **EVAL-001 (22 Kas):** beceri her ufukta pozitif, DL-002 için ölçüt tetiklenmedi. DL-002'ye karar yalnız val'e göre verilir, test görüldükten sonra verilmez (§8). Sinyal tezde sınırlılık olarak yazılır
- [ ] Paralel, günde ~30 dk: PDF metnini yeni kaynağa aktarma

## 24–28 Kas — Açıklanabilirlik ve karşılaştırma

- [x] shap kurulumu (onayla) — shap 0.48.0, kullanıcı onayı 22 Kas; `requirements_local.txt`
- [x] XAI-004 SHAP (test 2.000 pencere, arka plan train 200): lag_1 baskın; §7b Spearman ρ 0,666 (h1 0,745); top-5'te VSN ile 4/5 ortak. XAI-005: SHAP top-5 sadakati **geçti** (Δ 0,693 / rastgele 0,125)
- [x] ADR-005 adım 4: lokal SHAP figürleri → XAI-006 (23 Kas gecesi): öğle solarlı + akşam, tipik pencere; tek pencerede tamlık açığı ≈ 0,12 kW (nitel okunur)
- [x] `explainability.py::vsn_variable_importance` yeni VSN şekline uyarla: ağırlıklar [batch, seq, n_vars] (`mean(dim=0)` yetmez), son sütun CNN → `feature_names + ["cnn_local"]` (22 Kas, XAI öncesi maddesiyle aynı düzeltme)
- [ ] Dört açıklama katmanı, ADR-005 sırasıyla (XAI-001+)
  - [x] XAI-001 VSN önemi: val 107.533 pencere, yerel CPU, 197 sn (kullanıcı kararı). `scripts/explain_vsn.py` → `vsn_importance.csv` + figür; 175/175. Top-5 öznitelik: lag_1, grid_1m_range_lag_1, solar_normalized_lag_1, hour_cos, hour_sin; `cnn_local` 0,053 (3/46) (22 Kas)
  - [x] XAI-003 attention profili (val, 23 Kas gecesi): son sorgu; zirve pencerenin en eski ucunda (k 91–94, kenar etkisi olabilir), yakın geçmiş payı 0,18; saat × k'da gece 02–05'e bakan çapraz bant (betimsel)
- [ ] Literatür: Lundberg–Lee (2017) + yorumlanabilirlik ölçütünü destekleyen doğrulanmış 1 kaynak
- [ ] Karşılaştırma tablosu, DM testleri, segment analizi (saat dilimi, ay, solarlı/solarsız) — DM birincil + ikinciller ✅ (EVAL-005, 22 Kas); kalan: boosting üçlüsü DM'i, segmentler, tez tablosu

## 29 Kas–4 Ara — Yazım

- [ ] Yeni bölümler (yöntem, sonuçlar, tartışma)
- [ ] Erratum: Eş. 4.1, B_tight değişikliği, §6.2 korelasyon/önem karışıklığı, hava gecikmeleri
- [ ] D1–D3 diyagramları (veri hattı, CNN-TFT blok diyagramı, split zaman çizelgesi)
- [ ] 1 gün tampon

## 5 Ara — Teslim

## 5 Ara — Bağımsız teknik denetim (Codex, yalnız-okuma)

Kurallar `AGENTS.md`; promptlar `reports/reviews/prompts/`. Model gpt-6.2-astra xhigh, `codex exec -s read-only`.
Bulgular doğrulanıp ✅/⚠️/❌ sınıflanır (`reports/reviews/R<n>_triage.md`); düzeltme kullanıcı onayıyla.
Sayı değiştiren gerçek hata → düzelt, değerlendirmeyi yeniden koş (yeniden eğitim yok), erratum. Her alan bitince commit + push.

- [ ] R1 Sızıntı + split + ölçekleme  ‖  R2 DM / HLN / Holm (paralel)
- [ ] R3 XAI + segment  ‖  R4 Kayıt ↔ kod ↔ tablo (paralel)
- [ ] Tez taslakları hazır olunca: R5 metin ↔ tablo sayı/iddia tutarlılığı

## 5–12 Ara — Bitirme 2 raporu (`thesis/`, LaTeX)

Kararlar (kullanıcı, 5 Ara): B1 kaynağı (`~/Claude/Projects/Bitirme Tezi`) → `thesis/`; bilimsel yapı + kılavuz adları (1.1 Tezin Amacı, 1.2 Literatür Özeti, son bölüm Sonuç ve Öneriler); kapak "(BİTİRME 2 RAPORU)", Aralık 2026; önsöz iki dönemi kapsar; yeni bölümler önce. Atıflar `Bitirme_Kaynakca/` PDF'lerinden doğrulanır. Derleme: `latexmk -pdf -cd -outdir=build thesis/main.tex`. Her bölüm = 1 commit + push. ≈ 20 sa.

- [x] 0 İskelet: B1 kaynağı → `thesis/`, şekiller `../reports/figures/`, `.gitignore` (5 Ara)
- [~] B7 TASLAK a1c3623 (sabah review) CNN-TFT mimarisi + eğitim (YENİ, 2,5 sa): ADR-004/013/014, SMOKE-000/001, DL-001; TikZ şema; 🔔 epoch 4/5 notu
- [~] B8 TASLAK 0029a6b (sabah review) Değerlendirme (YENİ, 3 sa): EVAL-001…008, DM/Holm, segment, hane, kuyruk; çıta h=1 0,5051 / 0,5174; 🔔 val 1,03 kıyaslanamaz; ana rakip h=1 testten sonra seçildi
- [~] B9 TASLAK 142dd22 (sabah review) Açıklanabilirlik (YENİ, 3 sa): XAI-001…006, sadakat (tek permütasyon), yerel SHAP işaretli hata, AS-2
- [~] B10 TASLAK 2891ee9 (sabah review) Sonuç ve Öneriler (YENİ, 1,5 sa): AS yanıtları, sınırlılıklar (R7-R2/R3/R4/R6, R4-R9, R3-R2), gelecek çalışma + h=96 artifact K2 düzeltmesi; eski B7 Gantt çıkar
- [~] B1 düzeltmeleri TASLAK: B4 c28314e · B6 eec5099 · B5 affd82c · B1 4d68de9 · ⛔ B3 atlandı (eski hedef EDA sayıları, yeniden hesap gerekir) — (5 sa): B4 Eş. 4.1 + erratum + boşluk doldurma cümlesi + B_tight tablosu · B6 BASE-012…024, 0,361 notu, §6.2 · B3 negatif oran · B5 ADR-009/013 · B1–B2 1.1/1.2 + DM/HLN
- [x] Sabah review (6 Ara): B8 533104c · ek düzeltmesi 05ce56a · B7 06ecbf1 · B9 9b1e251 (PDF'te "ussy" artığı) · B4/B6 f34fe65 · push ✅
- [x] Künyeler: Adam (Kingma & Ba 2015), Erion vd. 2021 + Sundararajan vd. 2017 (GradientExplainer), Chernozhukov vd. 2010 → doğrula, bib + \cite, TODO'ları kapat (~20 dk)
- [x] B3 (6 Ara): 6ea2c6d bolum4 3 TODO · bolum3 yeni hedef sayıları (segment tablosu, dağılım, mevsimsellik, CDD, lag korelasyonları) + heatmap_hour_month.png yeniden (yerel saat, 300 dpi) · kaynak target_stats/target_eda.csv, kart B3.md
- [x] Figürler ≥300 dpi (6 Ara): `scripts/replot_figures.py`, 20/20 PNG 300 dpi; içerik piksel karşılaştırmasıyla doğrulandı (FIG-001)
- [x] Kapanış (6 Ara): `.bib` tek kaynak + Shyam 3 yazar f20c89b · kapak (BİTİRME 2, logo) + önsöz + 49 kısaltma 58f8948 · ÖZET + SUMMARY f34663d · EK A tam kod + EK B 217 test 711cb60 · PDF 164 s. · ⚠️ repo public'e kullanıcı geçecek (EK B bağlantısı)
- [x] PDF okuma turu (6 Ara): başlıklar kılavuza (İÇİNDEKİLER/KAYNAKLAR TOC'ta, bölüm adları büyük harf) 6bb3f62 · 12 ek uyumu 40b34cb · 2 overfull → 0 c7c5074 · Şekil 9.2 atfı + tırnak 21f3896 · EK A 4 iskelet çıktı (28 dosya) 80655f6 · TASLAK/TODO yorumları + bolum7_gelecek.tex silindi 969f613 · PDF 163 s., uyarı 0, facts 447/447

## 7–12 Ara — Hakem turu → teknik sprint → FastAPI + UI → sunum (ADR-015)

> **Ön onaylar (kullanıcı, 6 Ara):** NOTE+WARNING düzeltmeleri oto, CRITICAL toplu pop-up · eğitimsiz analiz oto, yeni eğitim onaylı · backend paket + /health /predict /explain + API testleri + README onaylı · subagent yok, paralel araç · UI onay kapısı geçerli

- [x] H1 Hakem turu (6 Ara oturum 8): 18 bulgu (M 8, Y 6, B 4; 4 CRITICAL, 3'ü terfi), karar BLOCK → `reports/reviews/H1_hakem_turu.md`. Eğitimsiz analizler: EVAL-009 (DM günlük, 12/12 aynı), EVAL-010 (`season_fall` duyarlılığı)
- [x] H2 metin düzeltmeleri: iddia kalibrasyonu (78384d9), yeniden üretilebilirlik notları (c30c208), M1 mevsim + EVAL-009/010 (aşağıdaki commit). B1(b) yapay zekâ beyanı: kullanıcı kararı, beyan yok (6 Ara)
- [x] H3 gerekmedi: H1 eğitim gerektiren teknik eksik bulmadı (CLEAN; 18 bulgu metinle + eğitimsiz EVAL-009/010 ile kapandı). Sprint adayları (M5 ablasyon, B2 LightGBM kuantil + TreeSHAP) gelecek çalışmaya yazıldı ve bildiriye ertelendi → ADR-016 Aşama 1/2
- [x] H4 self-eval tur puanı: 3/5 (Medium / Adequate) → `reports/reviews/self_eval_scores.jsonl` (6 Ara)
- [x] Yetenek taraması (8 Ara): kalan 5 iş → 1–3 yetenek → `reports/reviews/yetenek_eslemesi.md`
- [x] Kaynakça kontrolü (8 Ara): 6 kayıt Crossref/OpenAlex/PMLR ile doğrulandı. Holm1979 DOI 10.2307/4615733 kayıtsız (doi.org 404) → DOI ve doğrulanamayan JSTOR URL çıkarıldı; Erion2021 no. 7 eklendi; diğer 4 kayıt doğru. PDF 163 s., facts 452/452
- [x] FastAPI backend (8 Ara): `src/pecan_forecasting/api.py` — /health, POST /predict, POST /explain (hane + t0; VSN + dikkat canlı, SHAP npz'den). Açılışta SHA256 + scaler doğrulaması; gerçek model preds_test.parquet ile 1e-4 eşleşti; açılış 6 sn, /predict 8 ms, /explain 14 ms. tests/test_api.py 5+1; tüm set 222 geçti, 1 atlandı. README "Tahmin API'si"
- [ ] **UI (ADR-017: Next.js + Tailwind, TR/EN, canlı tahmin + açıklama + landing; Codex yazar, Claude denetler).** UI1 Codex planı → `logs/codex_UI1_prompt.md`. ⚠️ ONAY KAPISI: UI'a geçmeden kullanıcı özellikle uyarılır; önce birlikte planlama (ekranlar, akış, görsel dil, kapsam), kullanıcı onayı olmadan UI kodu/paket/iskelet YOK (kullanıcı, 6 Ara)
- [ ] Sunum (en son; biçim o zaman seçilir) + grill-me jüri provası

## Teslim sonrası (6 Ara+)

- [ ] **Konferans bildirisi (ADR-016)** — yalnız tez teslimi + savunmadan sonra. Aşama 1: 5 tohum, ablasyon, gecikmeli hava varyantı, 1 DL baseline (özgün TFT/N-HiTS), İngilizce 6–8 s. Aşama 2: kayan değerlendirme + LightGBM kuantil/TreeSHAP. Her eğitim ADR-014 onayına tabi

- [ ] **6–11 Ara — FastAPI + UI** (sunumda çalışan sistem; ADR-012 notu 22 Kas akşam). Başlama koşulu: tez 5 Ara'da bitmiş. Gecikmede yedek: `best.pt` demo betiği. Paket kurulumu onayla
- [ ] Graphify pilotu ve otomode testi (ertelendi; ayrıntı 17–23 Kas bloğunda)

- [ ] HTML dokümantasyon hub'ı: Proje Özeti (PRD yerine), TRD, Data Dictionary & Lineage, Evaluation & Benchmark, ADR. md/csv SSoT, HTML yalnız sunum (ADR-012 notu, 22 Kas)

## Review

- **11 Kas gecesi (ADR-011 uygulaması, kod katmanı):** `features.py`'ye 7 fonksiyon, `data.py`'de yeni B_tight + `FORBIDDEN_FEATURES`, 15 yeni sızıntı testi, `get_device`. 64/64 test. Sekiz kasıtlı hata denemesinin sekizi de testlerce yakalandı. Gerçek veride (salt okunur): yeni hava gecikmeleri tam 16/96 adım, eski değerlerden ortalama 2,76 °C farklı; `solar_owner` ve `has_*` hiçbir hanede değişmedi, `solar_capacity_proxy` 19 hanede en çok 0,11 kW değişti. **Dikkat:** `15min_eda.parquet` yeniden koşuya kadar yeni B_tight ile uyumsuz; notebook 04 o zamana kadar çalışmaz.
- **12 Kas (tek yeniden koşu):** nb 02 → 03 → 04 hatasız (8 dk 51 sn), parquet 876k × 74. Yeni çıta LightGBM RMSE 0.5051 (BASE-018); CatBoost 0.5053, XGBoost 0.5083, persistence 0.6102, SN_lag96 1.2796. Persistence'a göre kazanç %47'den %17'ye indi (sızıntı giderildi). `reproduce_baseline.py`'deki sabit `best_iter=1472` CSV'den okunacak şekilde düzeltildi; REPRO-002 5/5 PASS. 64/64 test. ADR-013'e devredilenler: naive satırlarda n_test hizalaması, boosting üçlüsünün DM ile sıralanması, Ridge `alpha` ızgara sınırında.
