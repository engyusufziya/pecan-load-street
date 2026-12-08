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

## 2026-11-22 — Tek seferlik kod repoda script olarak yazılır

**Desen:** Val provası ve tanı kodu oturumun geçici klasöründe yazılıp terminalden koşuldu; kullanıcı kodu VS Code'da göremedi. Kullanıcı: "doğrudan terminal üzerinde çalışmak bana mantıklı gelmiyor."
**Kural:** Tek seferlik kontrol kodu repoda `scratch/` altında (.gitignore'da) `.py` olarak yazılır. VS Code tanıları okunur, aynı `.venv` ile koşulur, çıktı yanına `.log` olarak yazılır. pytest ve git dışındaki Python kodu terminalde tek satır (`python -c`) olarak koşulmaz.

## 2026-11-22 — torch ve LightGBM aynı süreçte hesap yapmaz (macOS libomp)

**Desen:** torch, LightGBM (Homebrew) ve sklearn ayrı libomp kopyaları yüklüyor (`threadpoolctl` ile görüldü). Aynı süreçte ikinci yüklenen kütüphanenin paralel hesabı segfault veriyor: torch önce gelirse LightGBM, LightGBM önce gelirse torch çöküyor. Import sırası tek başına çözmüyor.
**Kural:** Bir süreçte ya torch ya LightGBM hesabı koşar. LightGBM betiklerinde `import lightgbm`, torch'u yükleyen modüllerden önce gelir (`evaluate_baselines.py`). Birim testlerinde LightGBM hesabı yerine sahte booster kullanılır (`tests/test_multihorizon.py::FakeBooster`); gerçek `.pkl`'ler ayrı süreçte val provasıyla sınanır.

## 2026-12-05 — Veri kaynağı hakkında hükümden önce data/raw/'a bak

**Desen:** Gün öncesi (h=96) tahmin taslağında "Pecan'da hava tahmini yok" denildi. `data/raw/open-meteo-30.26N97.69W157m.csv` dosyasına bakılmamıştı: 2018 saatlik gerçekleşen `temperature_2m` (Open-Meteo arşivi, GMT, 8.760 saat). Gerçekleşen sıcaklık var; tahmin edilmiş sıcaklık yok. İkisinin ayrımı K2 seçeneklerini (oracle üst sınır · gürültülü sentetik tahmin · yalnız gecikmeli) belirliyor.
**Kural:** Bir veri kaynağının var olup olmadığı ya da ne içerdiği hakkında karar veya seçenek önermeden önce `data/raw/` listelenir ve ilgili dosyanın başlığı ile zaman aralığı okunur.

- **(6 Ara) LaTeX kaçışları:** `\f`, `\t`, `\n`, `\b` ile başlayan komutlar (`\fussy`, `\textbf`, `\newline`) Python/printf string'inde kontrol karakterine dönüşür ve PDF'e artık metin basar ("ussy"). LaTeX yazarken raw string ya da Write aracı kullan; derlemeden sonra `pdftotext` çıktısında artık kelime ara ve `grep -rl $'\x0c' thesis/bolumler` ile form-feed kontrol et.

- **(6 Ara) Shell `grep` fonksiyonu:** Oturumdaki `grep` bir shell fonksiyonu; LaTeX `.log` gibi Latin-1 baytlı dosyalarda sessizce 0 sonuç verdi, 2 overfull "yok" sanıldı. **Kural:** log/ikili içerikli dosyada `LC_ALL=C command grep -a` kullan; "0 bulgu" sonucunu bilinen bir eşleşmeyle (ör. `Output written`) çapraz kontrol et.

- **8 Ara — ui dalı veri tuzağı:** `ui` dalında `data/parquet/15min_eda.parquet` ve `weather_austin_2018.parquet` git tarafından izleniyor, `main`de izlenmiyor. `ui` → `main` geçişinde (`git switch main`) git bu dosyaları çalışma dizininden SİLER. Main için ayrı worktree kullan (`git worktree add ../pecan-main main`) ya da geçişten önce dosyaları yedekle.
