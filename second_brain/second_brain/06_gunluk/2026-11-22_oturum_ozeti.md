# 2026-11-22 Oturum Özeti

- Smoke run Colab T4'te koşuldu (A100/L4 yoğunluktan alınamadı; 2.30 CU/sa; VS Code eklentisinde `drive.mount` çalıştı). SMOKE-000: tek batch kaybı 0.263 → 0.027. SMOKE-001: tam epoch ≈ 16–17 dk, val RMSE 1.12 kW (200 batch), kesişme 0. Kayıt a5b0784.
- Bulgu: `--resume` GPU'da çöktü (RNG durumu `map_location` ile GPU'ya taşınıyordu) → düzeltildi (1f55501), Colab'da doğrulandı. Setup notebook'a mount hücresi + restart notu eklendi.
- Bulgu: 0.45 sn/batch, 1.3M parametre için yavaş; darboğaz büyük ihtimalle veri yükleme (2 vCPU, `num_workers=2`). DL-001'den önce GPU kullanımı ölçülecek.
- Karar bekleyenler: tez şablonu (LaTeX/Word); otomode (global mi, proje mi; ADR-012 notu). Otomode eğitim, GPU, push, tez metni ve ADR kararı yapmaz.
- Sonraki ilk iş: GPU kullanımı ölçümü (2 dk) → DL-001 önerisi (amaç, config, GPU seçenekleri, süre, CU) → kullanıcı onayı.
