# Denetim R7 — Değerlendirme metrikleri

**Birincil sonuç değişmiyor.** Ortak test kümesinde h=1 için 184.335 tahmin üzerinde CNN-TFT’nin RMSE’si **0,517363 kW**, LightGBM direct’in RMSE’si **0,505122 kW**. Fark CNN-TFT aleyhine **0,012241 kW**. Aynı satırlarda MAE sıralaması tersine dönüyor. Raporlanan sonuçları değiştiren bir metrik formülü, ölçek veya ufuk hizalama hatası bulmadım. En somut tablo hatası, Ekim segmentinin yerel tarih etiketi. [Ortak test sonuçları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:32)

Denetimde belirtilen kodu, ADR’leri, deney kayıtlarını ve beş CSV’yi kullandım. Formülleri sentetik girdilerle, tablo tutarlılığını yayımlanmış özetlerden sınadım. Gerçek veri, parquet ve checkpoint açmadım. Aşağıdaki bağımsız yeniden hesap betiğini çalıştırmadım.

### R1 — “Eki 16–31” etiketi segmentteki yerel tarihleri eksik gösteriyor

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `reports/tables/segments_test.csv:102`, `scripts/segments.py:5`, `experiments/experiment_log.md:131`.  
**Açıklama:** Ekim h=1 satırında `n=38.850`. Austin’de 16–31 Ekim’in 16 tam gününe, 25 hane ve 15 dakikalık çözünürlükte en fazla `16 × 96 × 25 = 38.400` tahmin sığar. UTC test başlangıcı olan 16 Ekim 00.00, Austin’de **15 Ekim 19.00**’a karşılık gelir.  
**Etki:** En az 450 hane-tahmin satırı etikette belirtilen yerel tarih aralığının dışındadır. Aylık segmentleri `n` ile birleştirince genel test metrikleri geri geliyor. Hata, Ekim RMSE’sine atfedilen tarih aralığında.  
**Öneri:** Satırı **“Ekim — test dönemine düşen yerel saatler”** diye adlandırın. Böylece kısmi ilk gün de doğru tarif edilir.  
**Güven:** yüksek

### R2 — Havuzlanmış %79,91 kapsama, tek tek kuantillerin ve segmentlerin kalibrasyonunu göstermiyor

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `reports/tables/dl_metrics.csv:2–11`, `src/pecan_forecasting/metrics.py:169–175`, `scripts/segments.py:9–11`, `experiments/experiment_log.md:76,98`.

| CNN-TFT, `anchor_set=cnn_tft` | h=1 | h=2 | h=3 | h=4 | Havuz |
|---|---:|---:|---:|---:|---:|
| Val kapsama (%) | 78,43 | 78,49 | 81,43 | 79,49 | 79,46 |
| Test kapsama (%) | 78,37 | 80,21 | 81,58 | 79,49 | 79,91 |
| Val ortalama genişlik (kW) | 1,576 | 1,861 | 2,094 | 2,126 | 1,914 |
| Test ortalama genişlik (kW) | 0,724 | 0,911 | 1,083 | 1,078 | 0,949 |

**Açıklama:** Test havuzu nominal %80’in yalnız 0,09 yüzde puan altında, ancak h=1 **1,63 puan altında**, h=3 **1,58 puan üstünde**. Valden teste havuz kapsaması 0,45 puan yükselirken ortalama genişlik yaklaşık yarıya iniyor. `coverage_80`, alt ve üst sınır ihlallerini tek sayıda birleştiriyor. Segment ve hane tablolarında aralık kapsaması bulunmuyor.  
**Etki:** “Her iki dönemde toplam kapsama nominale yakın” ifadesi destekleniyor. q10 ve q90’ın ayrı ayrı kalibre olduğu veya gündüz, gece ve solarlı hanelerde benzer kapsama sağlandığı sonucu bu tablolardan çıkarılamaz.  
**Öneri:** Tezde kapsama ile genişliği birlikte verin. İki kuyruk için `P(y < q10)` ve `P(y > q90)` oranlarını ayrı gösterin. Her birinin nominal karşılığı %10’dur. Aşağıdaki betik bu iki oranı da üretir.  
**Güven:** yüksek

### R3 — CNN-TFT’nin kısa ufuklardaki MAE üstünlüğü, RMSE çıtasından ayrı yorumlanmalı

**Önem:** Orta  
**Tür:** sınırlılık  
**Kanıt:** `reports/tables/horizon_benchmark.csv:32–41`, `experiments/experiment_log.md:103–106`, ADR-013 §4–5 ve `architecture_decisions.md:404,423`, `reports/reviews/R2_triage.md:4`.

| Ortak test | CNN-TFT RMSE | LightGBM RMSE | CNN-TFT MAE | LightGBM MAE |
|---|---:|---:|---:|---:|
| h=1 | 0,517363 | 0,505122 | **0,256502** | 0,261792 |
| h=2 | 0,673578 | 0,656519 | **0,333472** | 0,349584 |
| h=3 | 0,779413 | 0,721572 | 0,398390 | **0,392842** |
| h=4 | 0,831561 | 0,763059 | 0,430557 | **0,424358** |

**Açıklama:** Koşullu medyan beklenen mutlak hatayı, koşullu ortalama beklenen kare hatayı en küçükler. CNN-TFT’nin nokta çıktısı sıralanmış q50 olduğundan h=1–2’de MAE’yi kazanıp büyük hatalara daha fazla ağırlık veren RMSE’yi kaybetmesi bu ayrımla uyumlu. Özet metrikler, farkın ne kadarının tahmin hedefinden kaynaklandığını belirlemiyor. EVAL-005’te mutlak kayıp avantajı h=1–2’de anlamlı, h=3–4’te modeller bu ölçütle ayırt edilemiyor.  
**Etki:** Karşılaştırma aynı satırlar ve aynı kW kaybı üzerinde adil. Çıktıların farklı istatistiksel hedefleri, sonucu tüm tahmin amaçlarına genelleme imkânını sınırlıyor.  
**Öneri:** **Tezde birincil metrik RMSE (kW) kalmalı.** Çıta, kare kayıplı birincil hipotez ve h=1 karar kuralı testten önce sabitlendi. MAE’yi aynı tabloda ikincil metrik olarak verin ve h=1–2 için ölçülen avantajı açıkça yazın.  
**Güven:** yüksek

### R4 — `mape_eps` sütununun örneklemi tablodaki `n` değerinden farklı

**Önem:** Orta  
**Tür:** belgeleme  
**Kanıt:** `src/pecan_forecasting/metrics.py:35–49,127–138,192–205`, `reports/tables/dl_metrics.csv:7`, `reports/tables/horizon_benchmark.csv:37`, ADR-011 §A ve ADR-013 §4.  
**Açıklama:** `mape_eps`, yalnız `|y| > 0,1 kW` satırlarında yüzde hata hesaplıyor. Tablodaki `n` ise bütün satırları sayıyor. Düz MAPE’de sıfıra yakın hedef çok küçük kW hatasını büyütebilir. sMAPE’de gerçek ve tahmin karşıt işaretliyse, küçük sayısal koruma dışında, hata büyüklüğünden bağımsız olarak sonuç yaklaşık %200’dür.  
**Etki:** Örneğin CNN-TFT ortak test h=1 satırındaki `mape_eps=34,30`, 184.335 tahminin tamamında ortalama %34,30 hata anlamına gelmez. ADR-013, test hedeflerinin %17,3’ünün negatif ve yaklaşık %2,5’inin sıfıra 0,1 kW’tan yakın olduğunu kaydediyor.  
**Öneri:** ADR-013 uyarınca MAPE/sMAPE’yi ana sonuç tablosundan çıkarın. Arşiv CSV’sinde tutuluyorsa `mape_eps` için eşik, yüzde birimi ve geçerli satır sayısı belirtilmeli. **WAPE bu hedefte anlamlıdır:** `Σ|hata| / Σ|y|` paydasında ithalat ve ihracat birbirini götürmez. Ortak h=1’de `0,258349`, toplam mutlak hatanın toplam mutlak net yüke oranının **%25,83** olduğunu söyler. Bu, hane başına ortalama yüzde hata değildir.  
**Güven:** yüksek

### R5 — EVAL-002’de “metrikleri aynı” ifadesi yalnız yuvarlanmış ana sonuçlar için geçerli

**Önem:** Düşük  
**Tür:** belgeleme  
**Kanıt:** `experiments/experiment_log.md:42,44,83,92–94,101`, `reports/tables/dl_metrics.csv:6`, `reports/tables/horizon_benchmark.csv:21`, `scripts/evaluate_baselines.py:198–231`.

| Küme | Val, ufuk başına `n` | Val, havuz `n` | Test, ufuk başına `n` | Test, havuz `n` |
|---|---:|---:|---:|---:|
| `dl_metrics.csv` · `cnn_tft` | 107.533 | 430.132 | 184.336 | 737.344 |
| `horizon_benchmark.csv` · `common` | 107.531 | 430.124 | 184.335 | 737.340 |

**Açıklama:** Ortak kümede seasonal naive kaynağı eksik olan valde iki, testte bir çapa dört ufkun tamamından çıkarılıyor. Val havuzunda CNN-TFT RMSE’si sırasıyla **1,030648033** ve **1,030649451 kW**, `mape_eps` ise **60,5154** ve **60,5843**. Ayrıca ortak dosya hedef ve persistence değerlerini kaynak seriden alıyor. EVAL-004 bunların CNN-TFT dosyasındaki ters ölçeklenmiş değerlerden en çok `6,0 × 10⁻⁷ kW` ayrıldığını kaydediyor.  
**Etki:** Ana sıralama değişmiyor. İki CSV’nin aynı anahtarlar üzerinde birebir eşitliğini bekleyen bir doğrulama yanlış alarm üretir.  
**Öneri:** EVAL-002 cümlesini “İki çapanın çıkarılması, bildirilen hassasiyette ana sonuçları değiştirmedi” olarak yazın. Kayıtlı tahminleri karşılaştırırken `split`, `anchor_set`, `horizon` ve `n` birlikte eşleşmeli.  
**Güven:** yüksek

### R6 — Hane RMSE tablosunda her hanenin katkısını gösteren `n` eksik

**Önem:** Düşük  
**Tür:** belgeleme  
**Kanıt:** `reports/tables/household_rmse_test.csv:1`, `scripts/segments.py:68–71`, `src/pecan_forecasting/metrics.py:124–136`, ADR-013 §3.  
**Açıklama:** CNN-TFT’nin 25 hane için yayımlanan h=1 RMSE’lerinin aritmetik ortalaması **0,485996 kW**. Ortak test RMSE’si **0,517363 kW**. Genel değeri hane özetlerinden elde etmek için `sqrt(Σ nᵢ RMSEᵢ² / Σ nᵢ)` gerekir. Hane CSV’si bu ağırlıkları vermiyor.  
**Etki:** “CNN-TFT h=1’de 4/25, havuzda 1/25 hanede daha düşük RMSE elde etti” sonucu doğrulanabiliyor. Genel RMSE’nin yalnız bu CSV’den yeniden üretilmesi mümkün değil.  
**Öneri:** Hane tablosunda gözlem sayısını gösterin. Tezde genel RMSE’yi “tüm hane-tahmin satırları üzerinden”, hane sonuçlarını “her hanenin kendi satırları üzerinden” diye tanımlayın.  
**Güven:** yüksek

### R7 — Kusursuz persistence referansında `skill` hesabı raporu durduruyor

**Önem:** Düşük  
**Tür:** hata  
**Kanıt:** `src/pecan_forecasting/metrics.py:98–101,127–136`. Sentetik kontrolde `y=[1,1]`, model tahmini `[0,0]`, persistence `[1,1]` için `point_horizon_report` bir `ZeroDivisionError` üretti.  
**Açıklama:** Persistence RMSE’si sıfırsa göreli beceri tanımsızdır. Kod doğrudan bölme yaptığı için aynı satırdaki geçerli RMSE ve MAE’yi de döndüremiyor. Benzer biçimde bütün hedefler sıfırken WAPE, tahmine göre `NaN` veya `inf` veriyor.  
**Etki:** Yayımlanan DL-001 ve ortak benchmark satırlarının referans RMSE’leri pozitif, WAPE’leri sonlu. Bu hata raporlanan sayıları değiştirmiyor.  
**Öneri:** Sıfır paydada ilgili orana eksik değer verip tanımlı metrikleri raporlamaya devam edin.  
**Güven:** yüksek

## Tablolardaki iki LightGBM çıtası

`model_benchmark.csv` içindeki **0,505132 kW**, BASE-018 `LightGBM_B` modelinin **184.509 tam test satırındaki h=1** sonucudur. `horizon_benchmark.csv` içindeki **0,505122 kW**, aynı h=1 tahmin yolunun dört ufuk ve bütün modeller için geçerli **184.335 ortak çapa** üzerindeki sonucudur. Her ikisinin hedefi ADR-011’de düzeltilen **işaretli `net_load = grid`**. EVAL-004, tam testte iki modelin tahminleri arasındaki en büyük farkı sıfır ve yeniden üretilen RMSE’yi 0,505132 olarak kaydediyor. [Tek adımlı benchmark](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/model_benchmark.csv:8) · [Tam küme ve ortak küme kontrolü](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:88)

**0,668784 kW** ise LightGBM direct’in h=1–4 **havuz** RMSE’sidir. h=2–4’te hedef zamanı ilerler ve her ufkun kendi direct modeli kullanılır. Çıta kararı için geçerli ikili, ortak h=1 satırlarındaki **0,505122 ve 0,517363 kW** değerleridir. EVAL-007’deki LightGBM, XGBoost ve CatBoost sayıları ise 184.509 satırlık tam test karşılaştırmasına aittir. [Ufuk tablosu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/horizon_benchmark.csv:32) · [EVAL-007 kaydı](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/experiments/experiment_log.md:53)

## Bağımsız yeniden hesap betiği

Betik bir veya daha fazla **dosya yolunu** argüman alır. `preds_val.parquet` ve `preds_test.parquet` için `cnn_tft`, `preds_val_common.parquet` ve `preds_test_common.parquet` için `common` satırlarını üretir. Dört dosya birlikte verilirse stdout’a tek başlıkla **50 sonuç satırı** yazar. Proje modüllerini içe aktarmaz. Parquet okuması, yerel pandas kurulumundaki parquet motorunu kullanır.

Ham dosyanın alanları `dataid, t0_utc, h, target_utc, y, y_persist, q10_raw, q50_raw, q90_raw`. Ortak dosyada ilk beş alan aynı kalır ve bunları `persistence, sn_lag96, lgb_direct, cnn_q10, cnn_q50, cnn_q90` izler. Ortak dosyadaki CNN kuantilleri **zaten sıralıdır**. Bu nedenle ortak dosyadan tek başına ham kesişme oranı geri kazanılamaz. Betik o hücreyi boş bırakır. Ortak kümenin ham kesişmesini ayrıca doğrulamak için ham dosya, ortak dosyanın `(dataid, t0_utc, h)` anahtarlarına indirgenmelidir. [Ham dosya üreticisi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:145) · [Ortak dosya üreticisi](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_baselines.py:237)

```python
import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd


LEVELS = (0.1, 0.5, 0.9)
RAW_Q = ["q10_raw", "q50_raw", "q90_raw"]
COMMON_Q = ["cnn_q10", "cnn_q50", "cnn_q90"]
BASELINES = {
    "Persistence": "persistence",
    "SeasonalNaive_lag96": "sn_lag96",
    "LightGBM_direct": "lgb_direct",
}
COLUMNS = [
    "model", "split", "anchor_set", "horizon", "n",
    "rmse", "mae", "wape", "rmse_persistence", "skill",
    "pinball_q10", "pinball_q50", "pinball_q90",
    "coverage_80", "width_80", "crossing_rate_raw",
    "below_q10", "above_q90",
]


def rms(errors):
    return np.sqrt(np.mean(np.square(errors)))


def read_predictions(path):
    match = re.fullmatch(r"preds_(val|test)(_common)?\.parquet", path.name)
    if match is None:
        raise ValueError(f"Beklenmeyen tahmin dosyası adı: {path.name}")

    split = match.group(1)
    common = match.group(2) is not None
    anchor_set = "common" if common else "cnn_tft"
    ref = "persistence" if common else "y_persist"
    qcols = COMMON_Q if common else RAW_Q
    numeric = ["y", *qcols, *(BASELINES.values() if common else [ref])]
    key = ["dataid", "t0_utc", "h"]
    df = pd.read_parquet(path, columns=[*key, "target_utc", *numeric])

    if df.empty or df[key + ["target_utc"]].isna().any().any():
        raise ValueError(f"{path}: boş tablo veya eksik anahtar")
    for col in ("t0_utc", "target_utc"):
        df[col] = pd.to_datetime(df[col], utc=True, errors="raise")
    if df.duplicated(key).any() or not df["h"].isin([1, 2, 3, 4]).all():
        raise ValueError(f"{path}: tekrarlı anahtar veya geçersiz ufuk")

    anchors = df.groupby(["dataid", "t0_utc"], sort=False)
    if not anchors.size().eq(4).all():
        raise ValueError(f"{path}: en az bir çapada dört ufuk tamamlanmıyor")
    expected_time = df["t0_utc"] + pd.to_timedelta(15 * df["h"], unit="min")
    if not df["target_utc"].eq(expected_time).all():
        raise ValueError(f"{path}: hedef zamanı t0 + 15 dakika × h ile uyuşmuyor")
    if not np.isfinite(df[numeric].to_numpy(dtype=np.float64)).all():
        raise ValueError(f"{path}: hedef veya tahminde sonlu olmayan değer")
    if not anchors[ref].nunique().eq(1).all():
        raise ValueError(f"{path}: persistence aynı çapanın ufuklarında değişiyor")

    q = df[qcols].to_numpy(dtype=np.float64)
    crossed = (q[:, :-1] > q[:, 1:]).any(axis=1)
    if common:
        if crossed.any():
            raise ValueError(f"{path}: ortak dosyada sıralanmamış CNN kuantili")
    else:
        df["crossed_raw"] = crossed
        q = np.sort(q, axis=1)

    df[["q10", "q50", "q90"]] = q
    return df, split, anchor_set, ref


def summarize(group, horizon, split, anchor_set, ref):
    y = group["y"].to_numpy(dtype=np.float64)
    reference_rmse = rms(y - group[ref].to_numpy(dtype=np.float64))
    abs_y_sum = np.abs(y).sum()
    models = dict(BASELINES) if anchor_set == "common" else {}
    models["CNN-TFT"] = "q50"

    for model, col in models.items():
        errors = y - group[col].to_numpy(dtype=np.float64)
        model_rmse = rms(errors)
        abs_errors = np.abs(errors)
        row = {
            "model": model,
            "split": split,
            "anchor_set": anchor_set,
            "horizon": horizon,
            "n": len(y),
            "rmse": model_rmse,
            "mae": abs_errors.mean(),
            "wape": abs_errors.sum() / abs_y_sum if abs_y_sum > 0 else np.nan,
            "rmse_persistence": reference_rmse,
            "skill": 1 - model_rmse / reference_rmse if reference_rmse > 0 else np.nan,
        }
        if model == "CNN-TFT":
            for level, qcol in zip(LEVELS, ("q10", "q50", "q90")):
                residual = y - group[qcol].to_numpy(dtype=np.float64)
                loss = np.maximum(level * residual, (level - 1) * residual)
                row[f"pinball_{qcol}"] = loss.mean()
            lo = group["q10"].to_numpy(dtype=np.float64)
            hi = group["q90"].to_numpy(dtype=np.float64)
            row["coverage_80"] = ((lo <= y) & (y <= hi)).mean()
            row["width_80"] = (hi - lo).mean()
            row["below_q10"] = (y < lo).mean()
            row["above_q90"] = (y > hi).mean()
            if "crossed_raw" in group:
                row["crossing_rate_raw"] = group["crossed_raw"].mean()
        yield row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    rows = []
    seen = set()

    for path in args.paths:
        df, split, anchor_set, ref = read_predictions(path)
        if (split, anchor_set) in seen:
            parser.error(f"Aynı split ve çapa kümesi iki kez verildi: {path}")
        seen.add((split, anchor_set))
        for h, group in df.groupby("h", sort=True):
            rows.extend(summarize(group, str(h), split, anchor_set, ref))
        rows.extend(summarize(df, "pooled", split, anchor_set, ref))

    pd.DataFrame(rows, columns=COLUMNS).to_csv(
        sys.stdout, index=False, na_rep="", float_format="%.15g"
    )


if __name__ == "__main__":
    main()
```

## Kontrol edilip doğru bulunanlar

- **Formüller ve birimler.** RMSE `√ortalama(e²)`, MAE `ortalama(|e|)`, pinball `ortalama(max(qe,(q−1)e))`, burada `e=y−ŷ`. Kapsama iki sınırı da içeriyor, genişlik `ortalama(q90−q10)`. CNN hedefi, üç tahmini ve persistence aynı `z × scale + mean` dönüşümüyle kW’a dönüyor. RMSE, MAE, pinball ve genişlik kW cinsinden. WAPE, skill, kapsama ve kesişme oranları boyutsuz. [Formüller](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:25) · [Ters dönüşüm](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:123)
- **Zaman, referans ve havuzlama.** Çapa dizininde `a−1` son gözlem `t0`, `a+h−1` hedef `t0+15h dakika`. Persistence dört ufukta da aynı hanenin `y(t0)` değerini tekrarlıyor. Skill payı ve paydası aynı satırlardan geliyor. `pooled` satırı tüm çapa × ufuk hatalarından hesaplanıyor. İki CSV’nin toplam 50 satırında skill bağıntısı, mevcut CNN satırlarında `2 × pinball_q50 = MAE` ve havuz RMSE bağıntısı en fazla `2,3 × 10⁻¹⁶` sayısal farkla tuttu. [Zaman anahtarları](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/scripts/evaluate_hybrid.py:145) · [Beceri ve havuzlama](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:124)
- **Ham ve sıralı kuantiller.** Kod, ADR-013 ve deney kaydı ayrımı açıkça belirtiyor. `crossing_rate_raw`, ham üçlüde en az bir komşu çiftin sırası bozulan çapa × ufuk satırlarının oranı. Eşitlik kesişme sayılmıyor. Diğer CNN metrikleri sıralanmış kuantillerden geliyor. Ham havuz kesişmesi valde **%0,11903**, testte **%0,00665**. Sentetik kesişme örneğinde ham oran, sıralı kapsama ve sıralı genişlik beklenen sonuçları verdi. [Kuantil raporu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/src/pecan_forecasting/metrics.py:161) · [İlgili test](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/tests/test_metrics.py:79)
- **Segment ve hane sayıları.** Saat, ay ve solar gruplarını her model ve ufuk için ayrı ayrı `n` ile yeniden birleştirdim. Satır toplamları ortak benchmark ile tam eşleşti. Altı ondalığa yuvarlanmış segmentlerden geri kazanılan genel RMSE ve MAE’de en büyük fark **0,00000045 kW**’ın altında kaldı. Hane tablosundaki 125 karşılaştırma bayrağı da yayımlanan iki RMSE sütunuyla uyumlu. [Segment tablosu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/segments_test.csv:1) · [Hane tablosu](/Users/yusufziyademirel/Desktop/Dosyalar/Projelerim/pecan-load-forecasting/reports/tables/household_rmse_test.csv:1)