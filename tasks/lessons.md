# Dersler (Lessons Learned)

> CLAUDE.md Self-Improvement Loop gereği: her kullanıcı düzeltmesinden sonra buraya desen yazılır.
> Amaç: aynı hatayı iki kez yapmamak. Oturum başında ilgili dersler gözden geçirilir.

## 2026-07-04 — Faz kapanışı atlanırsa dokümantasyon borcu bileşik faizle büyür

**Desen:** Mayıs 2026'da baseline tamamlandı ama plan checkbox'ları, deney logu ve `ana_not_defteri` güncellenmedi. Temmuz'a gelindiğinde dokümanlar gerçeğin ~3 hafta gerisindeydi; durumu anlamak tam kapsamlı bir denetim gerektirdi (2 rapor, ~1 oturum maliyet).
**Kural:** Her faz/oturum kapanışında 5 maddelik kontrol listesi zorunlu: ① plan işaretlendi ② deney logu güncel ③ `ana_not_defteri` durum satırı ④ commit atıldı ⑤ skill rotasyonu değerlendirildi.

## 2026-07-04 — Kapsam kararları anında ADR'ye yazılır

**Desen:** Qdrant fiilen ertelendi, LazyPredict'ten vazgeçildi, baseline Colab yerine lokalde koşuldu — üçü de kayda geçmedi. Sonuç: ADR-007 "limbo"da kaldı, eski plan dosyası yanlış yol göstermeye devam etti (T2/R3 bulguları).
**Kural:** Erteleme ve iptal dahil her kapsam değişikliği, kararın alındığı oturumda ADR'ye durum notuyla işlenir. DL ertelemesi bu kuralın ilk uygulaması (ADR-010).
