# 2026-11-21 Oturum Özeti

- `create_windows` hane sınırını gözetiyor (`groups` parametresi + 2 sızıntı testi; ee836c2). Model shape testleri eklendi (4e385ec); bunlar TFT VSN dilimleme hatasını yakaladı (5 strict xfail).
- ADR-014 yazıldı (5a7d46e): smoke run dahil bütün eğitimler Colab GPU'da koşacak, her koşudan önce kullanıcı görüşü alınacak. Dataport lisansı Drive'a yüklemeye izin veriyor (32c1693).
- VSN düzeltildi (Seçenek A; 83a38f4): her özniteliğin kendi `Linear(1, d_model)` gömmesi var, CNN VSN'e tek değişken olarak giriyor (n_vars = n_features + 1), `_vsn_weights` [B, seq, n_vars] saklanıyor. ADR-004'e not düşüldü, suite 100/100.
- Kararlar: `explainability.py::vsn_variable_importance` yeni ağırlık şekline Faz 4'te uyarlanacak (todo'ya eklendi). Push yapıldı.
- Sonraki ilk iş: Colab kurulumu (parquet → Drive, VS Code Colab bağlantısı, `src/` kurulumu), ardından smoke run önerisi (config + GPU + CU).
