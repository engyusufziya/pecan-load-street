# Dersler (Lessons Learned)

> CLAUDE.md Self-Improvement Loop gereği: her kullanıcı düzeltmesinden sonra buraya desen yazılır.
> Amaç: aynı hatayı iki kez yapmamak. Oturum başında ilgili dersler gözden geçirilir.

## 2026-07-04 — Faz kapanışı atlanırsa dokümantasyon borcu bileşik faizle büyür

**Desen:** Mayıs 2026'da baseline tamamlandı ama plan checkbox'ları, deney logu ve `ana_not_defteri` güncellenmedi. Temmuz'a gelindiğinde dokümanlar gerçeğin ~3 hafta gerisindeydi; durumu anlamak tam kapsamlı bir denetim gerektirdi (2 rapor, ~1 oturum maliyet).
**Kural:** Her faz/oturum kapanışında 5 maddelik kontrol listesi zorunlu: ① plan işaretlendi ② deney logu güncel ③ `ana_not_defteri` durum satırı ④ commit atıldı ⑤ skill rotasyonu değerlendirildi.

## 2026-07-04 — Kapsam kararları anında ADR'ye yazılır

**Desen:** Qdrant fiilen ertelendi, LazyPredict'ten vazgeçildi, baseline Colab yerine lokalde koşuldu — üçü de kayda geçmedi. Sonuç: ADR-007 "limbo"da kaldı, eski plan dosyası yanlış yol göstermeye devam etti (T2/R3 bulguları).
**Kural:** Erteleme ve iptal dahil her kapsam değişikliği, kararın alındığı oturumda ADR'ye durum notuyla işlenir. DL ertelemesi bu kuralın ilk uygulaması (ADR-010).

## 2026-11-22 — Colab hücresi = kullanıcının bir tıklaması

**Desen:** `mcp__ide__executeCode` her çağrıda VS Code'da "Execute" onayı ister (eklentide sabit; ayarla kapanmaz). DL-001 başlatılırken 3 tıklama harcandı: `git pull` token istedi (repo private) ve hücre bu hatada durmadı; ardından pytest kontrolü "119 passed" satırını aradı, ama bu projenin pytest ayarı özet satırı yazmaz.
**Kural:** Colab'a giden her iş tek hücrede ve her adım çıkış kodu ile kontrol edilerek yapılır (metin aramasıyla değil). Kod Colab'a token'sız aktarılır: yerelde `git bundle create "<Drive'ım>/pecan/repo.bundle" main`, Colab'da `git pull --ff-only /content/drive/MyDrive/pecan/repo.bundle main`. İzleme yerel Drive kopyasından (`~/Library/CloudStorage/GoogleDrive-…/Drive'ım/pecan/runs/`) yapılır; çekirdek çağrılmaz.

## 2026-11-22 — Ayar yazıldı diye etkin sanma; etkin config'i oku

**Desen:** Pecan'a özel `autoMode.environment` satırları `.claude/settings.local.json`'a yazılmıştı. `claude auto-mode config` çıktısında yoklardı; auto mode bu bloğu yalnız global ayardan okuyor. `permissions.ask` kuralları ise local dosyadan okunuyor: `git push` onay istedi, transcript'te `permissionDecision.source = user_temporary`.
**Kural:** Bir ayar eklendikten sonra etkinliği ölçülür. auto mode için `claude auto-mode config`, izin kuralı için bir dry-run ve transcript'teki `permissionDecision` alanı kullanılır. Kesin yasaklar düz metne değil `permissions` kurallarına ya da hook'a yazılır.

## 2026-11-22 — Eksikleri kullanıcıdan önce gör

**Desen:** DL-001 durumu raporlanırken yalnız eğitim metrikleri verildi. ADR-013'ün istediği değerlendirme metriklerinin (ufuk başına RMSE, WAPE, beceri, pinball, kapsama), DM bağlantısının, segment analizinin ve sadakat sınamasının kodda karşılığı yoktu. Bu eksiği kullanıcı fark etti. Kullanıcı: "Projedeki eksiklikleri de senin farketmen gerekirdi."
**Kural:** Her durum raporunda ve görev kapanışında aktif fazın sözleşmesi (ADR-013, ADR-005, AS-1–3) koda karşı denetlenir. "Tezin bu adımdan sonra ihtiyaç duyduğu ama kodda karşılığı olmayan" maddeler grep ile doğrulanıp `todo.md`'ye yazılır ve rapora eklenir. İlerleme raporu tek başına yeterli değildir.
