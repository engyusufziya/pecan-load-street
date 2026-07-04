# 2026-05-11 - Bugünkü İşler

## Özet

Bugün proje için Cursor kuralları, proje skill'leri, yerel Python ortamı, veri keşif notebook'ları, CNN-TFT modelleme altyapısı ve Obsidian tabanlı proje hafızası düzenlendi.

## Yapılanlar

- Cursor için iki proje skill'i oluşturuldu:
  - `data-analyst`
  - `deep-learning`
- `.cursorrules` dosyası genel proje promptu olarak genişletildi.
- `notebooks/01_schema_check.ipynb` dosyası veri keşfi için düzenlendi.
- `data/raw/15minute_data_austin.csv` dosyasının kolon yapısı, eksik değerleri, temel zaman bilgileri ve kolon grupları için analiz hücreleri eklendi.
- Notebook varsayılan veri okuma ayarı ilk keşif için `N_ROWS = 50` yapıldı.
- Tüm CSV'yi belleğe almadan sadece `dataid` kolonu okunarak hane kapsamı analiz edildi.
- `notebooks/01_schema_check.ipynb` çalıştırıldı; hücre çıktıları notebook içine kaydedildi ve Jupyter hücre formatı normalize edildi.
- Proje kökünde `.venv` oluşturuldu.
- `.venv` içine `requirements_local.txt` paketleri kuruldu.
- `requirements_local.txt` ve `requirements_colab.txt` içine eksik analiz/modelleme bağımlılıkları eklendi.
- İş akışı planı kapsamlı değerlendirildi ve [[is_akisi_plani]] dosyasına kaydedildi.
- Mimari kararlar [[architecture_decisions]] dosyasına ADR-001 ile ADR-005 arasında işlendi.
- `notebooks/02_csv_to_parquet.ipynb` oluşturuldu; DuckDB ile CSV → Parquet dönüşümü, 1s veriyi 15 dakikaya resample etme, eksiklik haritası ve `net_load` hesabı planlandı.
- `src/pecan_forecasting/features.py` dosyası gözden geçirildi; Pandas 3.0 uyumluluğu, güvenli opsiyonel importlar, lag/rolling özellikleri, hava durumu entegrasyonu, scaler persist ve window üretimi iyileştirildi.
- `src/pecan_forecasting/metrics.py` içine MAPE, SMAPE, pinball loss, persistence ve seasonal naive baseline fonksiyonları eklendi.
- `src/pecan_forecasting/models/` altında CNN, TFT ve CNN-TFT hibrit model iskeletleri oluşturuldu.
- `src/pecan_forecasting/explainability.py` içine VSN importance, attention heatmap ve SHAP yardımcıları eklendi.
- `src/pecan_forecasting/trainer.py` içine seed, checkpoint kaydetme/yükleme ve en iyi checkpoint bulma yardımcıları eklendi.
- Obsidian entegrasyonu için nested `second_brain` yapısı düzenlendi; tüm `.md` notları vault klasörü olan `second_brain/second_brain/` altına alındı.
- [[ana_not_defteri]], [[00_project_index]], [[architecture_decisions]], [[thesis_outline]], [[experiment_notes]] ve [[literature_notes]] dosyalarında Obsidian `[[wiki-link]]` bağlantıları düzenlendi.

## Veri Bulguları

- `data/raw/15minute_data_austin.csv` ön kontrolde 873,286 satır ve 79 ham kolon içeriyor.
- Tüm veri setinde 25 farklı `dataid` bulundu.
- Temel kolonlar:
  - `dataid`: hane kimliği
  - `local_15min`: 15 dakikalık zaman damgası
  - `grid`: yük tahmini için ana hedef aday değişken
  - `solar`, `solar2`: güneş üretimi adayları
  - `leg1v`, `leg2v`: voltaj ölçümleri

## Ortam Notları

- `.venv/bin/python` Python 3.13.10 ile oluşturuldu.
- Doğrulanan paketler:
  - `pandas 3.0.2`
  - `numpy 2.4.4`
  - `torch 2.11.0`
  - `scikit-learn 1.8.0`

## Kararlar

- İlk keşif için notebook tüm CSV yerine ilk 50 satırı okuyacak.
- Tüm veri üzerinde hafif analiz gerektiğinde sadece gerekli kolonlar okunacak veya chunk kullanılacak.
- `grid` ana hedef aday değişken olarak izlenecek.
- `solar`, `solar2`, cihaz kolonları ve voltaj kolonları ayrı özellik grupları olarak değerlendirilecek.
- 1 saniyelik veri geldiğinde DuckDB ile diskten işlenip 15 dakikalık frekansa aggregate edilecek.
- Birincil modelleme hedefi `net_load = grid - solar - solar2` yaklaşımıyla değerlendirilecek.
- Modelleme hattında önce baseline modeller, sonra CNN-TFT hibrit mimari ve XAI çıktıları ilerletilecek.
- Proje hafızasının tek Obsidian vault yolu `second_brain/second_brain/` olarak kullanılacak.

## Açık Riskler

- Cihaz kolonlarındaki yüksek eksikliklerin ölçüm eksikliği mi yoksa hanede cihaz/alt ölçüm bulunmaması mı olduğu ayrıştırılmalı.
- `local_15min` timezone içeriyor; modelleme öncesi UTC/yerel saat yaklaşımı netleştirilmeli.
- 1s ham veri henüz `data/raw/` altında değil; büyük veri dönüşüm pipeline'ı gerçek dosya geldikten sonra doğrulanmalı.
- CNN-TFT model iskeletleri henüz gerçek eğitim koşusu ve metriklerle doğrulanmadı.
- Hava durumu entegrasyonu Open-Meteo API'ye bağlı; cache ve yeniden üretilebilirlik stratejisi deneylerden önce netleştirilmeli.
