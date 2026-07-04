# Veri sözlüğü (`15min_eda.parquet`)

Bu dosya, EDA çıktısı `data/parquet/15min_eda.parquet` içindeki kolonların **aynı tanımını** `reports/tables/veri_sozlugu.csv` ile senkron tutar. CSV güncellenirse bu sayfayı yeniden üretmek için repoda CSV’den Markdown üretim scripti kullanılabilir.

**İlgili notlar:** [[03_eda_dokumantasyon]] · [[ana_not_defteri]] · [[is_akisi_plani]]

---
## Sütun şeması (CSV başlıkları)

| Alan | Açıklama |
|------|----------|
| `kolon` | Parquet’teki sütun adı |
| `kategori` | Gruplama (Meta, Enerji, …) |
| `alt_kategori` | Alt sınıf |
| `veri_tipi` | Pandas / Arrow dtype |
| `birim` | Ölçü birimi veya anlam |
| `eksiklik_pct` | Tüm satırlarda eksik yüzdesi (EDA anındaki örnek) |
| `ml_kullanimi` | Modelde tipik rol |
| `aciklama` | Tanım ve kullanım notu |

### `ml_kullanimi` değerleri

| Değer | Anlam |
|-------|--------|
| `TARGET` | Tahmin hedefi |
| `feature` | Model girdisi (sayısal / kategorik) |
| `static_cat` | Hane bazlı sabit kategorik (ör. TFT) |
| `index` | Zaman indeksi / birincil sıralama |
| `filter` | Eğitim/validasyon öncesi satır süzme |
| `bayrak` | Yalnızca `has_*` veya ikili gösterge olarak kullanım |
| `bayrak+agg` | Bayrak + günlük kWh / ham seri birlikte |
| `—` | Dokümantasyon / görselleştirme; varsayılan ML setinde yok |

---
## Kolonlar (kategoriye göre)
**Toplam:** 72 kolon.

### Meta
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `ts_utc` | Zaman | datetime64[us UTC] | UTC | 0.0 | index | Her 15 dakikalık ölçümün UTC zaman damgası. Tüm JOIN ve sıralama işlemlerinde kullanılır. Yerel saate (CST/CDT) dönüştürülmek istenirse 'local_15min' sütunu kullanılabilir. |
| `dataid` | Kimlik | int64 | — | 0.0 | static_cat | Her hanenin benzersiz kimlik numarası. Pecan Street Dataport tarafından atanmıştır. TFT modelinde statik kategorik değişken olarak kullanılır. |
| `local_15min` | Zaman | str | CST/CDT | 0.38 | — | Yerel saat dilimindeki zaman damgası (UTC-6 veya UTC-5). Görselleştirme ve raporlama için kullanılır; model eğitiminde 'ts_utc' tercih edilir. |
| `dataid_enc` | Kimlik | int8 | — | 0.0 | feature | dataid'nin LabelEncoder ile 0–24 arasına kodlanmış sürümü. sklearn ve TFT modellerinde sayısal giriş için gereklidir. |
| `data_quality_flag` | Kalite | int64 | — | 0.0 | filter | Veri kalite göstergesi: 0=temiz orijinal veri, 1=kısa gap lineer interpolasyon, 2=uzun gap forward-fill. Model pencerelerinde flag=2 satırları atlanabilir. |
| `n_minutes_observed` | Kalite | float32 | dakika | 0.97 | feature | 15 dakikalık bucket içinde kaç dakikalık 1-dakika verisi mevcut olduğunu gösterir (0–15). Düşük değerler o bucket'ın güvenilirliğini azaltır. |

### Enerji
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `grid` | Ham ölçüm | float32 | kW | 0.97 | feature | Evin şebekeden çektiği anlık güç (kW). Net enerji tüketiminin temel bileşeni. Negatif değer teorik olarak mümkün değil; varsa sensör hatası. |
| `solar` | Ham ölçüm | float32 | kW | 24.71 | feature | Güneş panelinin ürettiği anlık güç (kW). Yalnızca solar_owner=1 olan 19 hanede anlamlı değer alır; diğer 6 hanede NaN veya sıfır. |
| `net_load` | Hedef değişken | float32 | kW | 0.84 | TARGET | Modelin tahmin etmeye çalıştığı değer. Formül: net_load = grid - solar. Pozitif = şebekeden net çekim; negatif = şebekeye solar enjeksiyonu. |

### Elektrik
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `leg1v` | Gerilim | float32 | Volt | 1.05 | — | 1. faz hat gerilimi (V). Elektrik altyapı kalitesi için indikatör; 120 V nominal. Genellikle model feature'ı olarak kullanılmaz. |
| `leg2v` | Gerilim | float32 | Volt | 1.05 | — | 2. faz hat gerilimi (V). Aynı panel üzerindeki ikinci fazın gerilimi. Gerilim dengesizliği izleme için kullanılabilir. |

### 1dk Volatilite
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `grid_1m_mean` | Ortalama | float32 | kW | 0.97 | feature | 15 dakikalık bucket içindeki 1-dakika grid değerlerinin ortalaması. Teorik olarak 'grid' ile neredeyse aynı; cross-check için tutulmuştur. |
| `grid_1m_std` | Standart sapma | float32 | kW | 0.97 | feature | 15 dakikalık bucket içindeki 1-dakika grid değerlerinin standart sapması. Yüksek std = o dönemde büyük cihaz açılıp kapandı. Önemli ML sinyali. |
| `grid_1m_min` | Minimum | float32 | kW | 0.97 | feature | 15 dakikalık bucket içindeki en düşük anlık çekim değeri. |
| `grid_1m_max` | Maksimum | float32 | kW | 0.97 | feature | 15 dakikalık bucket içindeki en yüksek anlık çekim değeri. |
| `grid_1m_range` | Aralık | float32 | kW | 0.97 | feature | grid_1m_max - grid_1m_min. Yük değişim genişliği. Büyük cihazların (klima kompresörü gibi) açılıp kapandığının göstergesi. |

### Cihaz
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `air1` | Klima-Isıtma | float32 | kW | 4.97 | bayrak+agg | Merkezi klima veya ısı pompası (HVAC unit 1) anlık güç tüketimi. Austin'de en büyük tek tüketici. 24/25 hanede aktif. |
| `furnace1` | Isıtma | float32 | kW | 5.12 | bayrak+agg | Merkezi ısıtma fırını (gas furnace elektrik yardımcıları) veya ısı pompası ısıtma modu. 24/25 hanede aktif. Kış aylarında kritik. |
| `dishwasher1` | Mutfak | float32 | kW | 1.63 | bayrak+agg | Bulaşık makinesi anlık güç tüketimi. 25/25 hanede aktif. En düşük eksikliğe sahip cihaz. |
| `clotheswasher1` | Çamaşır | float32 | kW | 5.64 | bayrak+agg | Çamaşır makinesi anlık güç tüketimi. 24/25 hanede aktif. |
| `refrigerator1` | Mutfak | float32 | kW | 9.14 | bayrak+agg | Buzdolabı anlık güç tüketimi. 23/25 hanede aktif. Kompresör döngüsünden kaynaklanan küçük ama sürekli tüketim görülür. |
| `microwave1` | Mutfak | float32 | kW | 13.12 | bayrak+agg | Mikrodalga fırın anlık güç tüketimi. 22/25 hanede aktif. Kısa süreli yüksek çekim (0.8–1.2 kW) ile karakteristik. |
| `disposal1` | Mutfak | float32 | kW | 40.86 | bayrak | Mutfak lavabo öğütücüsü (garbage disposal). 15/25 hanede aktif. Yüksek eksiklik nedeniyle yalnızca has_ bayrak olarak tutuldu. |
| `drye1` | Çamaşır | float32 | kW | 28.42 | bayrak | Elektrikli çamaşır kurutucusu. 18/25 hanede aktif. Yüksek güç tüketimi (4–5 kW) karakteristiktir. |
| `kitchenapp1` | Mutfak | float32 | kW | 21.28 | bayrak | Mutfak cihazları grubu 1 (tost makinesi, kahve makinesi gibi küçük aletler). 20/25 hanede aktif. |
| `kitchenapp2` | Mutfak | float32 | kW | 36.78 | bayrak | Mutfak cihazları grubu 2. 16/25 hanede aktif. Yüksek eksiklik nedeniyle yalnızca has_ bayrak olarak tutuldu. |
| `oven1` | Mutfak | str | kW | 36.6 | bayrak | Fırın (elektrikli). 16/25 hanede aktif. Yüksek güç (2–4 kW) ve aralıklı kullanım. dtype str → float'a dönüştürülmeli. |

### Hava
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `temperature_2m` | Sıcaklık | float32 | °C | 0.0 | feature | Austin TX'teki saatlik ortalama hava sıcaklığı (2 metre yükseklikteki ölçüm). Open-Meteo yerel CSV'sinden alındı. %100 dolu. |
| `CDD` | Derece-gün | float32 | °C | 0.0 | feature | Cooling Degree Day (Soğutma Derece Günü). Formül: max(0, temperature_2m - 18.3). Klima talebinin doğrudan göstergesi. |
| `HDD` | Derece-gün | float32 | °C | 0.0 | feature | Heating Degree Day (Isıtma Derece Günü). Formül: max(0, 18.3 - temperature_2m). Isıtma talebinin göstergesi. |

### Segment
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `solar_owner` | Hane tipi | int8 | 0/1 | 0.0 | feature | Hanenin güneş paneli sahipliği bayrağı. 1 = yıllık ortalama solar >= 0.05 kW. 19 hane=1; 6 hane=0. TFT'de statik kategorik değişken. |

### Zamansal
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `hour` | Saat | int32 | 0–23 | 0.0 | — | UTC saati (0–23). Döngüsel kodlama için kaynak; doğrudan modelde genellikle hour_sin/cos tercih edilir. |
| `dayofweek` | Gün | int32 | 0–6 | 0.0 | — | Haftanın günü (0=Pazartesi, 6=Pazar). Kaynak kolon; dow_sin/cos tercih edilir. |
| `month` | Ay | int32 | 1–12 | 0.0 | — | Yılın ayı (1–12). Kaynak kolon; month_sin/cos tercih edilir. |
| `weekofyear` | Hafta | int64 | 1–52 | 0.0 | — | Yılın haftası (ISO takvimi). Mevsimsel örüntü takibi için kullanılabilir. |
| `is_weekend` | Bayrak | int8 | 0/1 | 0.0 | feature | Cumartesi veya Pazar ise 1; hafta içi ise 0. Hafta içi–hafta sonu tüketim farkı önemlidir. |
| `is_holiday` | Bayrak | int8 | 0/1 | 0.0 | feature | Texas eyaleti resmi tatil günü ise 1; değilse 0. Python 'holidays' paketi, 2018 TX takvimi kullanıldı. |
| `season` | Mevsim | category | kategori | 0.0 | feature | Texas mevsim kategorisi: winter (Ara-Oca-Şub), spring (Mar-Nis-May), summer (Haz-Tem-Ağu), fall (Eyl-Eki-Kas). |
| `hour_sin` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Saatin döngüsel sin kodlaması: sin(2π × hour / 24). Saat 0 ile Saat 23'ün yakın olduğunu modele öğretir. |
| `hour_cos` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Saatin döngüsel cos kodlaması: cos(2π × hour / 24). hour_sin ile birlikte saat bilgisini 2B uzayda temsil eder. |
| `dow_sin` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Haftanın gününün döngüsel sin kodlaması: sin(2π × dayofweek / 7). |
| `dow_cos` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Haftanın gününün döngüsel cos kodlaması: cos(2π × dayofweek / 7). |
| `month_sin` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Ayın döngüsel sin kodlaması: sin(2π × month / 12). Ocak ile Aralık'ın yakın olduğunu öğretir. |
| `month_cos` | Döngüsel | float32 | −1 ile +1 | 0.0 | feature | Ayın döngüsel cos kodlaması: cos(2π × month / 12). |

### Gecikme
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `lag_1` | Lag | float32 | kW | 0.84 | feature | net_load'ın 1 adım (15 dakika) önceki değeri. Hane bazlı hesaplandı. En kısa dönemdeki otokorelasyonu yakalar. |
| `lag_4` | Lag | float32 | kW | 0.85 | feature | net_load'ın 4 adım (1 saat) önceki değeri. Hane bazlı hesaplandı. |
| `lag_96` | Lag | float32 | kW | 1.11 | feature | net_load'ın 96 adım (24 saat = 1 gün) önceki değeri. Hane bazlı hesaplandı. net_load ile 0.71 korelasyon; en güçlü tek lag. Doluluk %98.9. |
| `lag_192` | Lag | float32 | kW | 1.38 | feature | net_load'ın 192 adım (48 saat = 2 gün) önceki değeri. Hane bazlı hesaplandı. |
| `lag_672` | Lag | float32 | kW | 2.75 | feature | net_load'ın 672 adım (7 gün) önceki değeri. Haftalık mevsimselliği (hafta içi vs hafta sonu) yakalar. Hane bazlı hesaplandı. |

### Rolling
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `roll_mean_4` | Ortalama | float32 | kW | 0.84 | feature | net_load'ın son 1 saatlik (4 bucket) hareketli ortalaması. Kısa dönem seviye tahmini. shift(1) ile data leakage önlendi. |
| `roll_std_4` | Standart sapma | float32 | kW | 0.84 | feature | net_load'ın son 1 saatlik (4 bucket) standart sapması. Kısa dönem değişkenliğin anlık göstergesi. |
| `roll_mean_96` | Ortalama | float32 | kW | 0.94 | feature | net_load'ın son 24 saatlik (96 bucket) hareketli ortalaması. Günün genel enerji seviyesini temsil eder. |
| `roll_std_96` | Standart sapma | float32 | kW | 0.94 | feature | net_load'ın son 24 saatlik (96 bucket) standart sapması. Günlük değişkenliği ölçer. |
| `roll_mean_672` | Ortalama | float32 | kW | 1.64 | feature | net_load'ın son 7 günlük (672 bucket) hareketli ortalaması. Haftalık baz seviyeyi temsil eder. |
| `roll_std_672` | Standart sapma | float32 | kW | 1.64 | feature | net_load'ın son 7 günlük (672 bucket) standart sapması. Uzun dönem değişkenlik. |

### Hava Türevi
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `temp_lag_4h` | Gecikme | float32 | °C | 0.0 | feature | 4 saat önceki hava sıcaklığı (16 bucket geriden). Sıcaklığın enerji talebine etkisinin anlık değil gecikmeli olduğunu yakalar. |
| `temp_lag_24h` | Gecikme | float32 | °C | 0.01 | feature | 24 saat önceki hava sıcaklığı. Dün aynı saatteki sıcaklık bilgisi. Uzun süreli termal inertiyi temsil eder. |
| `CDD_roll_24h` | Kümülatif | float32 | °C | 0.01 | feature | Son 24 saatin kümülatif Soğutma Derece Günü toplamı. Gün içinde biriken soğutma yükü. Ani pik değil birikim etkisini ölçer. |
| `HDD_roll_24h` | Kümülatif | float32 | °C | 0.01 | feature | Son 24 saatin kümülatif Isıtma Derece Günü toplamı. Kış aylarında ısıtma talebinin birikimli etkisi. |
| `is_extreme_hot` | Bayrak | int8 | 0/1 | 0.0 | feature | Anlık sıcaklık > 32°C ise 1; değilse 0. Austin yaz pikinin binary göstergesi. Veri setinin %9.1'inde aktif (~33 gün toplam). |

### Cihaz Türevi
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `has_air1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede klima/ısı pompası (air1) var mı? Hane bazlı sabit değer. 24/25 hanede 1. Tüm satırlarda aynı hane için aynı değer. |
| `has_furnace1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede merkezi ısıtma (furnace1) var mı? 24/25 hanede 1. Hane bazlı sabit bayrak. |
| `has_dishwasher1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede bulaşık makinesi var mı? 25/25 hanede 1. Tüm hanelerde aktif. |
| `has_clotheswasher1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede çamaşır makinesi var mı? 24/25 hanede 1. Hane bazlı sabit bayrak. |
| `has_refrigerator1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede buzdolabı var mı? 23/25 hanede 1. Hane bazlı sabit bayrak. |
| `has_microwave1` | Bayrak | int8 | 0/1 | 0.0 | feature | O hanede mikrodalga var mı? 22/25 hanede 1. Hane bazlı sabit bayrak. |
| `air1_daily_kwh` | Günlük kWh | float32 | kWh | 4.61 | feature | Klimanın o güne ait toplam enerji tüketimi. Formül: air1.sum() × 0.25 (15 dk → saat dönüşümü). Günlük klima yükünü temsil eder. |
| `furnace1_daily_kwh` | Günlük kWh | float32 | kWh | 4.61 | feature | Isıtma sisteminin o güne ait toplam enerji tüketimi. Kış aylarında güçlü yük tahmini sinyali. |
| `refrigerator1_daily_kwh` | Günlük kWh | float32 | kWh | 8.67 | feature | Buzdolabının o güne ait toplam enerji tüketimi. Nispeten sabit; mevsimsel hafif artış gözlemlenir. |
| `appliance_share` | Oran | float32 | 0–1 | 0.98 | feature | Ölçülen büyük 6 cihazın toplam grid çekişine oranı. Medyan 0.174 (%17.4). Hanedeki 'bilinen' yükün tüm yüke oranını gösterir. |

### Solar
| Kolon | Alt kategori | Tip | Birim | Eksik % | ML | Açıklama |
|-------|----------------|-----|-------|---------|-----|----------|
| `solar_capacity_proxy` | Kapasite tahmini | float32 | kW | 0.0 | feature | O hanenin güneş paneli kurulu gücünün tahmini (solar kolonunun %99 persentili). solar_owner=0 hanelerde 0. Haneler arası solar karşılaştırması için normalize baz. |
| `solar_normalized` | Normalize üretim | float32 | 0–1 | 0.71 | feature | Anlık solar üretiminin kapasite proxy'ye bölünmüş normalize değeri. 0 = üretim yok; 1 = tam kapasite. solar_owner=0 hanelerde 0. |

---
## Kaynak
- Ham tablo: `reports/tables/veri_sozlugu.csv` (72 satır)
- Üretim: `notebooks/03_initial_eda.ipynb` (EDA + feature pipeline)
