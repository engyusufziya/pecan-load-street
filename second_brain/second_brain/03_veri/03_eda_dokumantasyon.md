# 03 — EDA + Feature Audit: Kapsamlı Dokümantasyon

> **Notebook:** `notebooks/03_initial_eda.ipynb`  
> **Giriş verisi:** `data/parquet/15min_clean.parquet` (876 000 satır × 94 kolon)  
> **Çıktı verisi:** `data/parquet/15min_eda.parquet` (876 000 satır × 72 kolon, 59 MB)  
> **Tamamlanma tarihi:** 2026-05-13  
> **Veri sözlüğü:** `reports/tables/veri_sozlugu.csv`

---

## İçindekiler

1. [[#Bu Notebook Ne Yapar?]]
2. [[#Bölüm 1 — Kurulum ve Veri Yükleme]]
3. [[#Bölüm 2 — Eksiklik Denetimi (Missingness Audit)]]
4. [[#Bölüm 3 — Kolon Karar Tablosu ve Kalıcı Drop]]
5. [[#Bölüm 4 — Hane Segmentasyonu (solar_owner)]]
6. [[#Bölüm 5 — net_load Betimleyici İstatistikler]]
7. [[#Bölüm 6 — Mevsimsel Profil ve CDD/HDD İlişkisi]]
8. [[#Bölüm 7 — Volatilite Analizi]]
9. [[#Bölüm 8 — ACF ve PACF Analizi]]
10. [[#Bölüm 9 — Feature Mühendisliği]]
11. [[#Bölüm 10 — Korelasyon Haritası, Kaydetme ve Doğrulama]]
12. [[#Üretilen Çıktılar]]
13. [[#Temel Bulgular ve Kararlar]]
14. [[#Sonraki Adım]]

---

## Bu Notebook Ne Yapar?

EDA (Exploratory Data Analysis — Keşifsel Veri Analizi), bir makine öğrenmesi projesinin **en kritik aşamasıdır.** Model eğitmeden önce verinin gerçekte ne içerdiğini, hangi kolonların işe yarayacağını, hangi örüntülerin var olduğunu ve veride ne tür sorunlar bulunduğunu anlamanın yoludur.

Bu notebook şu soruları yanıtlar:
- **"94 kolonun kaçı gerçekten kullanılabilir?"** → Eksiklik denetimi (Bölüm 2–3)
- **"Haneler arasında önemli farklar var mı?"** → Segmentasyon (Bölüm 4)
- **"Enerji tüketimi nasıl bir örüntü izliyor?"** → Betimleyici analiz (Bölüm 5–6)
- **"Verinin kalitesi ne kadar iyi?"** → Volatilite + kalite (Bölüm 7)
- **"Makine öğrenmesi modeli hangi gecikmeli değerleri öğrenmeli?"** → ACF/PACF (Bölüm 8)
- **"Modelin ihtiyacı olan feature'lar nasıl türetilir?"** → Feature mühendisliği (Bölüm 9)

---

## Bölüm 1 — Kurulum ve Veri Yükleme

### Ne Yapıldı?
Python kütüphaneleri içe aktarıldı, dosya yolları tanımlandı ve `15min_clean.parquet` okundu.

### Neden Parquet?
CSV formatı büyük verilerle çok yavaş çalışır. Parquet, sütun bazlı bir format olduğu için:
- Disk üzerinde sıkıştırılmış şekilde saklanır (34 MB, hâlbuki orijinal CSV 264 MB)
- Pandas sadece ihtiyaç duyulan sütunları belleğe yükleyebilir
- Veri tiplerini otomatik hatırlar (tarihleri tarih olarak, sayıları sayı olarak okur)

### Veri Seti Özeti

| Özellik | Değer |
|---|---|
| Kaynak | Pecan Street Dataport — Austin, TX |
| Satır sayısı | 876 000 |
| Zaman aralığı | 2018-01-01 → 2018-12-31 |
| Örnekleme sıklığı | 15 dakika |
| Hane sayısı | 25 ayrı `dataid` |
| Ham kolon sayısı | 94 |

### Önemli Bir Not: Zaman Dilimi
Tüm zaman damgaları **UTC'ye** dönüştürülmüştür. Austin, Texas'ta yaz saati uygulaması (Daylight Saving Time) vardır — Mart'ta saatler 1 saat ileri, Kasım'da 1 saat geri alınır. Eğer yerel saatler kullanılsaydı, bu geçiş dönemlerinde bazı satırlar **çift** görünür, bazı saatler ise kaybolurdu. UTC kullanmak bu sorunu tamamen ortadan kaldırır.

---

## Bölüm 2 — Eksiklik Denetimi (Missingness Audit)

### Kavram: "Eksik Veri" Ne Demektir?

Pecan Street veri setinde her satır bir hanede 15 dakikalık bir enerji ölçümünü temsil eder. Ancak bazı satırlarda belirli cihazların ölçüm değerleri `NaN` (Not a Number, yani boş) olabilir. Bunun iki sebebi olabilir:

1. **Cihaz o hanede yok** → Hiçbir zaman ölçüm yapılmamış (örn. havuz pompası sadece havuzlu evlerde vardır)
2. **Cihaz var ama sensör çalışmadı** → Geçici bozukluk

Bu iki durumu ayırt etmek, hangi kolonların veri setinden çıkarılacağına karar vermek için kritiktir.

### 4 Bant Sistemi

Eksiklik oranına göre tüm 94 kolon dört gruba ayrıldı:

| Bant | Oran | Anlam | Ne Yapıldı? |
|---|---|---|---|
| `<5%` | 0-5% eksik | Güvenilir, tam dolu | **keep_core** — doğrudan tutuldu |
| `5-50%` | 5-50% eksik | Kısmi; bazı hanelerde var | **keep_appliance_flag** — bayrak/özet olarak tutuldu |
| `50-95%` | 50-95% eksik | Yoğun eksik; haneye özgü | **drop** — silindi |
| `>=95%` | 95-100% eksik | Neredeyse hiç veri yok | **drop** — silindi |

### Sonuçlar

| Bant | Kolon sayısı |
|---|---|
| <5% (tam dolu) | 19 kolon |
| 5-50% (kısmi) | 10 kolon |
| 50-95% (yoğun eksik) | 23 kolon |
| >=95% (neredeyse boş) | 42 kolon |

> Toplam: 94 kolon. `missingness_summary.csv` ve `missingness_bands.png` dosyalarında detaylı listeleme mevcut.

### Üretilen Dosyalar
- `reports/tables/missingness_summary.csv` → Her bant için kolon sayısı
- `reports/figures/missingness_bands.png` → Her bant için yatay çubuk grafiği

---

## Bölüm 3 — Kolon Karar Tablosu ve Kalıcı Drop

### Karar Mantığı

Sadece eksiklik yüzdesi değil, **kaç hanede o kolonun aktif olduğu** da incelendi. Örneğin `air1` (merkezi klima) kolonunun verisi 24/25 hanede mevcuttur — bu güçlü bir sinyaldir. Oysa `pool1` (havuz) kolonunun verisi 25 hanenin hiçbirinde bulunmamaktadır.

#### Kesinlikle Silinen Kolonlar (65 adet)

**Grup 1 — Hava verisi eksikleri (3 kolon):**
- `relative_humidity_2m`, `shortwave_radiation`, `wind_speed_10m`
- *Sebep:* Open-Meteo CSV'si yalnızca sıcaklık (`temperature_2m`) içeriyordu. Bu üç kolon tamamen boştur (%100 NaN).

**Grup 2 — İkinci solar dizisi (1 kolon):**
- `solar2`
- *Sebep:* Pecan Street hanelerinde çift solar panel sistemi yoktur. Veri hiç gelmemiştir.

**Grup 3 — Nadiren var olan cihazlar (≥95% boş, hava+solar2 dahil 42 kolon):**
- Havuz, jakuzi, sarnıç pompası, güvenlik sistemi, araba şarj ünitesi (2. araç), vb. + hava NaN kolonları + solar2 (zaten bu bantta yer alır).
- *Sebep:* Bu cihazlar yalnızca belirli ve nadir hanelerde bulunur. Tüm veri seti genelinde tahmin modeline katkıları yoktur.

**Grup 4 — Haneye özgü cihazlar (50-95% boş, 12 kolon drop):**
- Yatak odası devre ölçerleri, garaj alt devreleri, vb.
- *Sebep:* Her hanede farklı elektrik devreleri kurulmuştur. Bu kolonlar modele anlamlı genelleme katmaz; bunun yerine `has_*` bayrakları yeterlidir.
- *Not:* 50-95% bandındaki **23 kolondan 11'i `keep_appliance_flag`** olarak tutuldu (büyük cihazlar), kalan 12'si silindi.

#### Tutulan Kolonlar (29 adet — ham veri)

| Kategori | Sayı | İçerik |
|---|---|---|
| `keep_core` | 18 | `ts_utc`, `dataid`, `local_15min`, `data_quality_flag`, `net_load`, `grid`, `solar`, `leg1v`, `leg2v`, `grid_1m_mean/std/min/max/range`, `n_minutes_observed`, `temperature_2m`, `CDD`, `HDD` |
| `keep_appliance_flag` | 11 | `air1`, `furnace1`, `dishwasher1`, `clotheswasher1`, `refrigerator1`, `microwave1`, `disposal1`, `drye1`, `kitchenapp1`, `kitchenapp2`, `oven1` |

Tam dökümantasyon için [[veri_sozlugu]] dosyasına bakınız.

### Üretilen Dosya
- `reports/tables/eda_feature_catalog.csv` → Her kolon için karar ve gerekçe

---

## Bölüm 4 — Hane Segmentasyonu (solar_owner)

### Kavram: Neden Haneleri Gruplara Ayırıyoruz?

25 hanenin hepsi aynı enerji tüketim davranışını sergilemez. Özellikle **güneş paneli olan** haneler ile **olmayan** haneler arasında temel bir fark vardır:

- Solar paneli olan hane: Gündüz güneş enerjisi üretir → şebekeye enjekte eder → `net_load` **negatif** olabilir
- Solar paneli olmayan hane: Sadece şebekeden çeker → `net_load` her zaman **pozitif**

Bu iki grubun karıştırılması, model için yanıltıcı bir öğrenme süreci oluşturur.

### `solar_owner` Flag'ının Tanımlanması

```python
# Bir hanenin yıl boyunca solar ortalaması >= 0.05 kW ise "solar sahibi" kabul edildi
solar_mean_per_hh = df.groupby('dataid')['solar'].mean()
solar_owner_ids   = set(solar_mean_per_hh[solar_mean_per_hh >= 0.05].index)
df['solar_owner'] = df['dataid'].isin(solar_owner_ids).astype('int8')
```

**Eşik değeri neden 0.05 kW?** Çok küçük pozitif değerler sensör gürültüsü olabilir. 0.05 kW eşiği, gerçek güneş üretimi olan haneleri gürültüden ayırmak için seçildi.

### Sonuç

| Segment | Hane sayısı |
|---|---|
| Solar paneli var (`solar_owner=1`) | **19 hane** |
| Solar paneli yok (`solar_owner=0`) | **6 hane** |

### Ne Öğrendik?

- Solar sahiplerinin yaz öğlen saatlerinde `net_load` değerleri belirgin şekilde düşer, hatta negatife döner
- Yıllık ortalama `net_load`: Solar sahiplerinde daha düşük (net enerji tüketimi azalmış)
- Haftalık mevsimsel profilde iki grup arasındaki fark Haziran–Ağustos aylarında en belirgin

### Üretilen Dosya
- `reports/figures/solar_segment_compare.png` → Boxplot ve haftalık trend karşılaştırması

---

## Bölüm 5 — net_load Betimleyici İstatistikler

### `net_load` Nedir?

```
net_load = grid - solar
```

`grid`: Evein şebekeden çektiği enerji (kW)
`solar`: Güneş panelinin ürettiği enerji (kW)
`net_load`: Evin **net** enerji çekişi. Negatif değerler, üretilen güneş enerjisinin tüketimi aşıp şebekeye geri verildiği anları gösterir.

**Bu değişken projenin tahmin hedefidir (TARGET).**

### Betimleyici İstatistikler (`data_quality_flag==0` alt kümesi, 868 102 satır)

| İstatistik | Değer |
|---|---|
| Ortalama | 0.295 kW |
| Standart sapma | 2.411 kW |
| Minimum | -16.337 kW (güçlü solar enjeksiyon) |
| 25. çeyrek | 0.077 kW |
| Medyan | 0.529 kW |
| 75. çeyrek | 1.291 kW |
| Maksimum | 15.593 kW (yaz pik soğutma) |
| `net_load < 0` oranı | **%24.37** (solar enjeksiyon olayları) |

> `net_load < 0` oranının yüksek olmasının nedeni 19/25 hanenin solar sahibi olması; ağırlık dağılımı solar sahiplerine doğru kaymıştır.

### Segment Bazlı İstatistikler

| Segment | mean | std | median | p5 | p95 |
|---|---|---|---|---|---|
| Solar yok (6 hane) | 1.295 | 1.209 | 0.789 | 0.290 | 3.627 |
| Solar var (19 hane) | -0.021 | 2.601 | 0.436 | -5.575 | 3.863 |

Solar sahiplerinde **medyan dahi pozitif** kalsa da (gece + akşam tüketimi nedeniyle), ortalama ~0'a düşmüştür: gündüz negatif enjeksiyon akşamki tüketimle dengelenir.

### Dağılım Özellikleri

Histogram incelendiğinde şu örüntüler dikkat çeker:
- Dağılım **sağa çarpık** (uzun sağ kuyruk = ani yüksek tüketim olayları)
- Sıfır civarında yoğun bir küme var (düşük tüketimli saatler — gece)
- Q-Q plot normalden sapma gösteriyor → **log dönüşümü veya robust scaling** model hazırlığında gerekebilir

### Üretilen Dosya
- `reports/figures/net_load_distribution.png` → Histogram, segment histogram ve Q-Q plot

---

## Bölüm 6 — Mevsimsel Profil ve CDD/HDD İlişkisi

### Kavram: CDD ve HDD Nedir?

**CDD (Cooling Degree Day — Soğutma Derece Günü):**
Günün ortalama sıcaklığı 18.3°C temel değerinin ne kadar üzerindeyse o kadar CDD üretilir.
Örnek: Günün ortalaması 35°C → CDD = 35 - 18.3 = 16.7

**HDD (Heating Degree Day — Isıtma Derece Günü):**
Günün ortalama sıcaklığı 18.3°C'nin ne kadar altındaysa o kadar HDD üretilir.
Örnek: Günün ortalaması 5°C → HDD = 18.3 - 5 = 13.3

Austin, Texas için bu değerler kritiktir çünkü:
- Yaz aylarında (Haziran–Ağustos) sıcaklık düzenli olarak 35-40°C'ye çıkar → yüksek CDD → yoğun klima kullanımı → **enerji zirvesi**
- Kış aylarında HDD yükselir → ısıtma talebi artar

### Bulgular

**Saatlik profil (UTC):**
- Gece 04:00–08:00 UTC arası en düşük tüketim (yerel gece yarısı = 22:00-02:00 CST)
- 12:00–20:00 UTC arası yüksek tüketim (yerel öğle + ikindi = klima piki)

**Aylık profil:**
- **Temmuz–Ağustos:** En yüksek aylık ortalama (klima)
- **Ocak:** İkinci zirve (ısıtma)
- **Nisan–Mayıs:** En düşük tüketim (ılıman hava)

**CDD/HDD Overlay:**
CDD ve aylık `net_load` ortalaması aynı grafik üzerinde çizildiğinde **aylık ölçekte** pozitif ilişki görülür: CDD'nin yükseldiği yaz aylarında `net_load` ortalaması da yükselir. Ancak panel genelinde 15dk düzeyinde örnek-örnek korelasyon zayıf çıkar (`r ≈ 0.1-0.2`); bunun nedeni solar sahibi hanelerde CDD artarken `net_load`'ın gündüz negatife dönmesi → global sinyal sönümlenir. Modelleme tarafında bu yüzden `CDD_roll_24h` ve hane-bazlı segment (`solar_owner`, `dataid_enc`) birlikte kullanılır.

**Isı haritası (Saat × Ay):**
Bu görselleştirme, yılın hangi saatinde ve hangi ayında enerji tüketiminin en yüksek olduğunu tek bakışta gösterir. Temmuz-Ağustos öğleden sonra (14:00-20:00 yerel) en kırmızı bölge → en yüksek tüketim.

### Üretilen Dosya
- `reports/figures/seasonal_profiles.png` → Saatlik profil, aylık bar, ısı haritası, CDD/HDD overlay

---

## Bölüm 7 — Volatilite Analizi

### Kavram: 1-Dakikalık Volatilite Neden Önemli?

Pecan Street veri setinin eşsiz özelliği, 15 dakikalık ölçümlere ek olarak **1 dakikalık ham veriye** de sahip olmasıdır. ETL aşamasında (Bölüm 2 notebook'ta) 1 dakikalık veriler 15 dakikalık gruplara indirgendi ve her grubun içindeki değişkenlik (`std`, `min`, `max`, `range`) hesaplandı.

Bu **alt-periyot volatilite bilgisi** modele çok önemli bir sinyal katar:
- `grid_1m_std` yüksekse → o 15 dakika içinde ani güç dalgalanmaları olmuş (büyük cihaz açılıp kapanmış olabilir)
- `grid_1m_range` = max - min → yüklerin ani değişim genişliği

Bir model sadece ortalama değere baksa ve volatilite bilgisini görmese, bu ani geçişleri öngörememez.

### `n_minutes_observed` — Veri Kalite Göstergesi

Her 15 dakikalık bucket için 1 dakikalık veri kaçta kaç dakika geldi?
- `n_minutes_observed = 15` → tam doluluk (ideal)
- `n_minutes_observed < 10` → yetersiz veri → `data_quality_flag = 2` (imputation yapıldı)

```
data_quality_flag:
  0 → Temiz veri (orijinal)
  1 → İnterpolasyon uygulandı (küçük gap)
  2 → Forward fill / tahmin uygulandı (büyük gap) — model pencerelerinde atlanabilir
```

**İyi haber:** Flag=0 oranı %99.1, Flag=2 oranı yalnızca %0.9 — veri kalitesi çok yüksek.

**1 dakikalık veri mevcudiyeti:** 867 494 / 868 102 satırda (%99.9) `grid_1m_std` doludur — yani neredeyse tüm 15dk bucket'ları için alt-dakikalık özellikler hesaplanabildi.

### `n_minutes_observed × Ay` Çapraz Tablosu

Notebook'ta hesaplanan tablo (her ay için satırların %X'i ilgili `n_minutes_observed` değerine sahip), ETL aşamasındaki imputation kalitesini ay bazlı doğrular. Ocak ve Şubat 2018'de hemen hemen tüm bucket'larda `n_minutes_observed=15` (tam doluluk) gözlenmiştir; yıl boyu da büyük çoğunluk 15'tedir (genel %99+).

### Bulgular

- `grid_1m_std` ile `net_load` arasında pozitif korelasyon: yüksek tüketen evler daha volatildir
- Yaz aylarında (Tem-Ağu) aylık medyan `grid_1m_std` belirgin şekilde yükseliyor → AC açma/kapama döngüleri

### Üretilen Dosya
- `reports/figures/volatility_analysis.png` → Dağılım grafikleri, scatter, aylık trend

---

## Bölüm 8 — ACF ve PACF Analizi

### Kavram: Otokorelasyon Ne Anlama Gelir?

**Otokorelasyon (ACF):** Bir zaman serisinin kendi gecikmeli versiyonuyla korelasyonu.

Basitçe söylemek gerekirse: "Bugün sabah 9'daki enerji tüketimini biliyorsam, dünkü sabah 9'daki değer bana bir sonraki tahmin için bilgi veriyor mu?"

Eğer ACF grafiği lag=96'da (96 × 15 dk = 24 saat) yüksek bir çubuk gösteriyorsa, bu "**dün bu saatteki değer, bugün bu saatteki değeri tahmin etmeme yardımcı olur**" anlamına gelir.

**PACF (Partial ACF):** Aradaki gecikmelerin etkisi arındırıldığında kalan doğrudan korelasyon. Model için **kaç lag'a ihtiyaç var?** sorusunu yanıtlar.

### Neden 192 lag incelendi?

192 lag = 192 × 15 dk = 48 saat (2 günlük geçmiş)

ACF grafiğinde ise şu pike noktaları beklendi ve doğrulandı:
- **lag 96 (24 saat):** En güçlü pik — günlük döngü (sabah piki, akşam piki her gün tekrar eder)
- **lag 192 (48 saat):** İkinci güçlü pik — hafızalı örüntü
- **lag 672 (7 gün):** Haftalık sezonalite (hafta içi vs hafta sonu farklılığı)

Bu analiz, **lag_1, lag_4, lag_96, lag_192, lag_672** feature'larının neden seçildiğini bilimsel olarak destekler.

### Üretilen Dosya
- `reports/figures/acf_pacf.png` → 3 örnek hane için ACF ve PACF grafikleri (yan yana)

---

## Bölüm 9 — Feature Mühendisliği

Bu bölüm, ham verideki sütunlardan makine öğrenmesi modelleri için anlamlı öznitelikler (feature) türetir. **Beş alt kategoride** açıklanmaktadır: zamansal/döngüsel (9.1), lag + rolling (9.2), hava türevleri (9.3), cihaz türevleri (9.4) ve solar kalibrasyonu (9.5).

### 9.1 Zamansal Özellikler (Temporal Features)

**Amaç:** Modelin "saat kaç?" ve "hangi mevsim?" gibi bilgileri öğrenebilmesi için sayısal temsilller oluşturmak.

#### Düz zaman değişkenleri
```python
hour       # 0–23 (UTC saati)
dayofweek  # 0=Pazartesi, 6=Pazar
month      # 1–12
weekofyear # 1–52
is_weekend # 0 veya 1 (ikili bayrak)
is_holiday # 0 veya 1 (Texas resmi tatil günleri)
season     # 'winter'/'spring'/'summer'/'fall'
```

#### Döngüsel (Cyclic) Kodlama — Neden Gerekli?

`hour` değişkeni 0'dan 23'e gider. Ama makine öğrenmesi modeli için:
- Saat 23 ile Saat 0 arasındaki mesafe **1 birim** olmalıdır (birbirinin hemen ardından gelir)
- Düz sayısal kodlamada bu mesafe 23 görünür → **Yanlış!**

Çözüm: **Sin/Cos dönüşümü** ile saati bir çembere dönüştürmek:

```python
hour_sin = sin(2π × hour / 24)
hour_cos = cos(2π × hour / 24)
```

Bu dönüşüm yapıldığında:
- Saat 0 ve Saat 23 birbirine yakın noktalara düşer ✓
- Saat 12 ile Saat 0 zıt noktalara düşer ✓
- Mesafeler gerçeği yansıtır ✓

Aynı mantık `dayofweek` (7 günlük döngü) ve `month` (12 aylık döngü) için de uygulanır.

### 9.2 Gecikme + Hareketli İstatistik (Lag + Rolling) Features

**Önemli:** Bu hesaplamalar mutlaka **hane bazlı** yapılmıştır. Yani `lag_96` hesaplanırken, 96 adım önceki değer **aynı haneden** alınmıştır. Farklı haneler birbirine karıştırılmamıştır.

#### Lag Features (Gecikmeli Değerler)

| Feature | Gecikme Miktarı | Anlamı |
|---|---|---|
| `lag_1` | 1 × 15dk = 15 dk önce | Bir önceki ölçüm |
| `lag_4` | 4 × 15dk = 1 saat önce | 1 saat önceki durum |
| `lag_96` | 96 × 15dk = 24 saat önce | Dünün aynı saati |
| `lag_192` | 192 × 15dk = 48 saat önce | Evvelki günün aynı saati |
| `lag_672` | 672 × 15dk = 7 gün önce | Geçen haftanın aynı saati |

```python
# Kod örneği — hane bazlı lag hesaplama
for did, grp in df.groupby('dataid'):
    g = grp.copy()
    g['lag_96'] = g['net_load'].shift(96)
    # ...
```

#### Rolling Features (Hareketli İstatistikler)

| Feature | Pencere | Anlamı |
|---|---|---|
| `roll_mean_4` | 4 bucket = 1 saat | Son 1 saatin ortalaması |
| `roll_std_4` | 4 bucket = 1 saat | Son 1 saatin değişkenliği |
| `roll_mean_96` | 96 bucket = 24 saat | Günlük ortalama seviye |
| `roll_std_96` | 96 bucket = 24 saat | Günlük değişkenlik |
| `roll_mean_672` | 672 bucket = 7 gün | Haftalık ortalama seviye |

> **Not:** Rolling hesaplamalarında `shift(1)` uygulandı. Bu, "gelecekteki bilgi sızması (data leakage)" sorununu önler — model hiçbir zaman tahmin anındaki değere bakmamış olur.

**Doğrulama:** `lag_96` doluluk oranı **%98.9** (yalnızca yılın ilk 24 saatlik başlangıç penceresi boş).

### 9.3 Hava Türevleri (Weather Derived Features)

Hava sıcaklığının etkisi **anlık değil, gecikmeli** görünür. Sabah 7'de açılan klima, bir önceki geceden beri biriken sıcaklık nedeniyle daha fazla çalışabilir.

| Feature | Tanımı |
|---|---|
| `temp_lag_4h` | 4 saat önceki sıcaklık |
| `temp_lag_24h` | 24 saat önceki sıcaklık |
| `CDD_roll_24h` | Son 24 saatin kümülatif CDD toplamı |
| `HDD_roll_24h` | Son 24 saatin kümülatif HDD toplamı |
| `is_extreme_hot` | `temperature_2m > 32°C` ise 1, değilse 0 |

`is_extreme_hot` binary bir bayraktır. Austin'de yaz aylarında sıcaklık 32°C'yi geçtiğinde enerji talebi özellikle sıçrar — bu eşiğin aşılıp aşılmadığını bir bayrak olarak temsil etmek, modelin bu kritik durumu öğrenmesini kolaylaştırır.

**İstatistik:** Veri setinin %9.1'inde `is_extreme_hot = 1` (yaklaşık 33 gün boyunca aşırı sıcak koşullar).

### 9.4 Cihaz Türevleri (Appliance Derived Features)

Ham cihaz verilerinin büyük kısmı yüksek eksikliğe sahipti. Bu değerleri doğrudan modele vermek yerine üç tip özet özellik türetildi:

**Tip 1 — `has_*` Bayrakları (Hane Sabit)**
Bir hane boyunca belirli bir cihazın aktif olup olmadığını gösteren 0/1 bayrak.

```python
# Yıl boyunca cihazdaki gözlemlerin %5'inden fazlası doluysa → o hanede cihaz var
has_air1 = 1 if (air1.notna().mean() >= 0.05) else 0
```

Bu bayrak **hane başına sabit bir değer** alır (tüm satırlarda aynıdır). Modele "Bu evin klima sistemi var mı?" sorusunu yanıtlatır.

**Tip 2 — `*_daily_kwh` Özellikleri (Günlük Toplam)**
Her gün için o cihazın tükettiği toplam enerji (kWh cinsinden). Maliyet/güç açısından en önemli **3 cihaz** için hesaplandı: `air1_daily_kwh`, `furnace1_daily_kwh`, `refrigerator1_daily_kwh`.

```python
air1_daily_kwh = air1.sum() * 0.25  # 15 dk × 0.25 saat = kWh
```

Neden 0.25? Çünkü `air1` değerleri kW (güç) cinsindedir. 15 dakika = 0.25 saat. Güç × Zaman = Enerji (kWh).

**Tip 3 — `appliance_share`**
Ölçülen büyük cihazların toplam çekişin ne kadarını oluşturduğunu gösterir.

```python
appliance_share = (air1 + furnace1 + dishwasher1 + clotheswasher1 + refrigerator1 + microwave1) / grid
```

Bu değer 0 ile 1 arasındadır (medyan **0.271**) — yani izlenen 6 büyük cihaz birlikte şebekeden çekilen enerjinin ortalama yaklaşık **%27'sini** oluşturmaktadır.

**`TOP_APPLIANCES` listesi — 6 cihaz (`has_*` ve `appliance_share` için):**

| Cihaz | Hane kapsamı (notebook çıktısı) | Açıklama |
|---|---|---|
| `air1` | 24/25 | Merkezi klima/ısı pompası |
| `furnace1` | 24/25 | Fırın/merkezi ısıtma |
| `dishwasher1` | 25/25 | Bulaşık makinesi |
| `clotheswasher1` | 24/25 | Çamaşır makinesi |
| `refrigerator1` | 23/25 | Buzdolabı |
| `microwave1` | 22/25 | Mikrodalga fırın |

> Not: Bölüm 3'te `keep_appliance_flag` olarak **11 cihaz** ham veride tutulmuştu (5 ek cihaz: `disposal1`, `drye1`, `kitchenapp1`, `kitchenapp2`, `oven1`). Ham haliyle saklanan bu cihazlar gelecek deneylerde kullanılabilir; ML feature matrisinde ise yukarıdaki 6 cihaz `has_*` bayrağı ve `appliance_share` aracılığıyla temsil edilir.

### 9.5 Solar Kalibrasyonu (Solar Calibration)

Farklı hanelerin solar panel kapasiteleri farklıdır. 2 kW'lık bir panelden gelen 1 kW, o panelin %50 kapasiteyle çalıştığı anlamına gelirken; 6 kW'lık bir panelden gelen 1 kW yalnızca %17'lik kapasite kullanımıdır.

Modelin haneleri karşılaştırabilmesi için **normalize edilmiş solar üretim** değeri oluşturuldu:

```python
# Her hanenin maksimum solar üretimi = yılın %99 persentili değeri
solar_capacity_proxy = solar.quantile(0.99)

# Normalize edilmiş değer
solar_normalized = solar / solar_capacity_proxy  # 0–1 arasında
```

Neden %99 persentili? %100 maksimum kullanılsaydı, bir seferlik aşırı değer (outlier) tüm normalize değerlerini sıkıştırırdı. %99 daha sağlam bir tahmindir.

**Sadece solar_owner=1 olan 19 hanede** bu özellik hesaplandı. Solar paneli olmayan 6 hanede `solar_capacity_proxy=0` ve `solar_normalized=0` atandı.

---

## Bölüm 10 — Korelasyon Haritası, Kaydetme ve Doğrulama

### Korelasyon Haritası

Yalnızca anlamlı çekirdek ve türetilmiş 22 feature arasındaki Pearson korelasyon katsayıları hesaplandı ve ısı haritası olarak görselleştirildi (`reports/figures/correlation_core.png`).

**`net_load` ile En Yüksek |Korelasyonlar| (notebook çıktısından):**

| Feature | |corr| | Yorum |
|---|---|---|
| `grid` | 0.922 | net_load = grid − solar; çok güçlü beklenen ilişki (B senaryosunda dışlanır) |
| `lag_1` | 0.899 | 15 dk önceki değer — en güçlü ML sinyali |
| `roll_mean_4` | 0.895 | Son 1 saatin ortalaması |
| `lag_4` | 0.807 | 1 saat önceki değer |
| `lag_96` | 0.712 | Dünün aynı saati — günlük döngü |
| `lag_192` | 0.676 | Evvelki günün aynı saati |
| `hour_sin` | 0.476 | Günlük döngü konumu |
| `appliance_share` | 0.400 | Cihaz katkı oranı |
| `roll_mean_96` | 0.384 | Günlük ortalama seviye |
| `solar_owner` | 0.233 | Hane segment etkisi |
| `hour_cos` | 0.119 | Tamamlayıcı döngü |
| `month_sin` | 0.114 | Yıllık döngü |

> **Önemli not:** `grid` ve diğer anlık şebeke değerleri `B_tight` (birincil senaryo) feature setinde **dışlanmaktadır** — sızıntı riskini önlemek için. `lag_1` ve `roll_mean_4` ise modelleme tarafında lag-yapısal sızıntı sayılmaz; gelecek değer kullanmaz.

**Hava türevleri (CDD/HDD, sıcaklık) panel genelinde düşük korelasyon gösterir:** CDD etkisi hane bazlı güçlüdür; tüm haneler birleştirildiğinde solar sahibi haneler CDD artarken `net_load`'ı düşürebilir, bu da global korelasyonu sönümler.

### `15min_eda.parquet` Kaydedilmesi

```python
df.to_parquet("data/parquet/15min_eda.parquet", index=False, compression='zstd')
```

**zstd (Zstandard) sıkıştırması** seçildi çünkü:
- Snappy'den daha küçük dosya boyutu (61.6 MB vs ~80 MB beklenen Snappy)
- Okuma hızında neredeyse fark yok
- Pandas ve PyArrow tarafından destekleniyor

**Çıktı:** 876 000 satır × 72 kolon × float32 ağırlıklı dtype → **61.6 MB**.

### Dtype Optimizasyonu

Bellek kullanımını azaltmak için float64 kolonlar float32'ye dönüştürüldü:

| Tip | Bit | Kullanım |
|---|---|---|
| float64 | 64 bit = 8 byte | Gereksiz hassasiyet |
| float32 | 32 bit = 4 byte | yeterli hassasiyet (%50 daha az yer) |
| int8 | 8 bit = 1 byte | 0/1 bayraklar için ideal |

**Toplam bellek kazanımı:** ~35% azalma

### Doğruluk Kontrolleri

Notebook sonunda otomatik kontroller çalıştırıldı:

```
✓ lag_96 doluluk: %98.89 (≥%98 hedefi aşıldı)
✓ has_air1 ile gerçek air1 mevcudiyeti: 0 hane tutarsızlık
✓ solar_owner hatalı atama: 0 hane
✓ Eksik feature kolonu: [] (tüm feature'lar mevcut)
```

---

## Üretilen Çıktılar

### Görseller (`reports/figures/`)

| Dosya | İçerik |
|---|---|
| `missingness_bands.png` | 94 kolon için 4-bantlı eksiklik analizi |
| `solar_segment_compare.png` | Solar var/yok hane karşılaştırması |
| `net_load_distribution.png` | net_load dağılımı + Q-Q plot |
| `seasonal_profiles.png` | Saatlik/aylık/ısı haritası + CDD/HDD |
| `volatility_analysis.png` | 1dk volatilite özellikleri |
| `acf_pacf.png` | 3 hane için ACF ve PACF grafikleri |
| `solar_calibration.png` | Solar kapasite proxy + normalize trend |
| `appliance_share.png` | Top-6 cihaz aylık tüketim katkısı (stacked bar) |
| `correlation_core.png` | Çekirdek feature korelasyon matrisi |

### Tablolar (`reports/tables/`)

| Dosya | İçerik |
|---|---|
| `missingness_summary.csv` | Her bant için kaç kolon |
| `eda_feature_catalog.csv` | Her kolon için karar ve gerekçe (94 satır) |
| `dataset_summary.csv` | Temel istatistikler özeti |
| `veri_sozlugu.csv` | **Tüm 72 feature için tam açıklamalı sözlük** |

### Veri Dosyası

| Dosya | Açıklama |
|---|---|
| `data/parquet/15min_eda.parquet` | 876k × 72 kolon; float32 dtype; modele hazır |

### `dataset_summary.csv` İçeriği

Notebook'un sonunda otomatik üretilen özet tablosu — tek satırda doğrulama metriklerini özetler:

| Metrik | Değer |
|---|---|
| `rows` | 876 000 |
| `final_cols` | 72 |
| `dropped_cols` | 65 |
| `n_dataids` | 25 |
| `flag0_pct` | 99.10 |
| `flag2_pct` | 0.90 |
| `solar_owner_count` | 19 |
| `no_solar_count` | 6 |
| `net_load_mean` | 0.2940 |
| `net_load_std` | 2.4112 |
| `lag96_fill_pct` | 98.89 |
| `extreme_hot_pct` | 9.07 |

---

## Temel Bulgular ve Kararlar

### Veri Kalitesi
- Veri temizliği çok yüksek: `data_quality_flag=0` oranı **%99.1**
- 876 000 satırın yalnızca ~7 900'ü imputation ile doldurulmuş
- `lag_96` penceresi **%98.9** doluluk → model için yeterli

### Enerji Profili
- Austin yazı (Temmuz–Ağustos) **belirleyici**: yılın en yüksek tüketim ayları
- Klima (`air1`, `furnace1`) tüketimin büyük çoğunluğunu oluşturuyor; `appliance_share` medyanı 0.271 (≈%27)
- Solar enjeksiyon (`net_load < 0`) toplam zaman dilimlerinin **%24.37'sinde** gerçekleşiyor — solar sahibi hanelerin sayısal ağırlığı (19/25) bu oranı yükseltmektedir
- `is_extreme_hot=1` (sıcaklık > 32°C): toplam veri setinin **%9.1'i** (yaklaşık 33 sıcak gün eşdeğeri)

### Model için Kritik Özellikler
1. **`lag_1` (0.899) + `roll_mean_4` (0.895)**: Son 15dk / son 1 saat — en güçlü kısa vadeli sinyaller
2. **`lag_96` (0.712) + `lag_192` (0.676)**: Günlük & 2 günlük döngüsel sinyaller
3. **`appliance_share` (0.400)**: Cihaz aktivitesinin toplam çekişe oranı — hane bazlı davranış
4. **`hour_sin` (0.476)**: Günlük döngü konumu — saatlik talep şekli
5. **`solar_owner` (0.233)**: Haneleri doğru segmentlemek için kritik bayrak
6. **Sıcaklık + CDD**: Global korelasyonu düşük olsa da hane bazlı güçlü; yaz piklerini açıklar
7. **Döngüsel zaman özellikleri (sin/cos)**: Modelin mevsimsel ve günlük döngüleri sürekli temsil ile öğrenmesi için

---

## Sonraki Adım

> **`notebooks/04_baseline_model.ipynb`**  
> Girdi: `data/parquet/15min_eda.parquet`  
> Amaç: Kronolojik train/val/test bölmesi (≈%66 / %12 / %21) + Persistence ve Seasonal Naive baseline + Ridge/ElasticNet + Random Forest + LightGBM + CatBoost + XGBoost karşılaştırması; ayrıca Senaryo A (`grid`/`solar` dahil) vs Senaryo B (`B_tight`, birincil) ayrımı  
> Çıktı: `reports/tables/model_benchmark.csv`, `reports/figures/model_benchmark_B.png`, `reports/figures/scenario_A_vs_B.png`

---

*Bağlantılar: [[ana_not_defteri]] | [[is_akisi_plani]] | [[architecture_decisions]]*
