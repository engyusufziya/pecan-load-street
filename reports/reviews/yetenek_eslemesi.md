# Yetenek Eşlemesi — Kalan İşler (8 Ara 2026)

**Kaynak:** `claude_araclari/claude-skills/` (gitignore'da). Yollar bu köke göredir. Yetenek içeriği buraya alıntılanmaz; yalnız ad, yol ve kullanım gerekçesi yazılır.

**Yöntem:** Ayna dizinleri (`.codex`, `.gemini`, `.claude`, `.hermes`, `.vibe`) hariç 354 `SKILL.md` dosyasının `description` alanı dizinlendi. Dizin iş anahtar sözcükleriyle tarandı: atıf/DOI, FastAPI/REST/test/güvenlik, UI/tasarım, slayt, akademik yazım. Aday yeteneklerde yalnız ilgili bölüm ve `scripts/` listesi okundu. Pazarlama, finans, C-level ve uyumluluk kümeleri kapsam dışı bırakıldı.

## Eşleme

| İş | Yetenek | Yol | Gerekçe |
|---|---|---|---|
| **Kaynakça kontrolü** | `litreview` | `research/litreview/skills/litreview` | Yalnız OpenAlex arama yolu kullanılır. 6 kaydın yazar, yıl, dergi ve DOI bilgisi oturumda dönen kayıtla karşılaştırılır. Word çıktısı üretilmez. |
| | `zero-hallucination-coder` | `engineering/zero-hallucination-coder/skills/zero-hallucination-coder` | Her alan KNOWN/UNKNOWN olarak etiketlenir. Aramada doğrulanmayan DOI .bib'e yazılmaz. |
| **FastAPI backend** | `senior-ml-engineer` | `engineering-team/skills/senior-ml-engineer` | Küçük model servisinde FastAPI + Uvicorn seçimini ve model ile ön işleme paketinin birlikte yüklenmesini çerçeveler. |
| | `api-test-suite-builder` | `engineering/skills/api-test-suite-builder` | FastAPI için Pytest + httpx test şablonu sağlar. `/health`, `/predict` ve `/explain` için hata durumu testleri bu şablonla yazılır. |
| | `senior-security` | `engineering-team/skills/senior-security` | Push öncesi `secret_scanner` ile gizli anahtar taranır ve girdi doğrulama kontrolü yapılır. Yedek: tasarım tutarlılığı için `engineering/skills/api-design-reviewer`. |
| **UI** ⚠️ onay kapısı | `ui-design-system` | `product-team/skills/ui-design-system` | Planlama oturumunda renk, tipografi ve bileşen kararlarını token olarak sabitler. |
| | `senior-frontend` | `engineering-team/skills/senior-frontend` | Yalnız React/Next.js seçilirse kullanılır. Streamlit gibi Python tabanlı bir seçimde gerekmez. Teknoloji kararı UI planlamasında verilir. |
| | `a11y-audit` | `engineering-team/a11y-audit/skills/a11y-audit` | Sunumda gösterilecek ekranın kontrast ve okunabilirlik denetimini yapar (WCAG AA). |
| **Sunum** | `md-slides` | `markdown-html/skills/md-slides` | Markdown'dan konuşmacı notlu HTML sunum ve PDF üretir. Biçim o gün seçilecek; alternatif Artifact Slides tipidir. |
| | `grill-me` | `engineering/grill-me/skills/grill-me` | Jüri provası (önceden seçildi). |
| | `adversarial-reviewer` | `engineering-team/skills/adversarial-reviewer` | H1'deki üç hakem bakışıyla olası jüri sorularının listesini çıkarır. Bu liste grill-me provasının girdisi olur. |
| **Konferans bildirisi** (ADR-016, savunma sonrası) | `research-summarizer` | `product-team/research-summarizer/skills/research-summarizer` | IEEE atıf biçimi ve IMRAD yapı kontrolü sağlar. `extract_citations.py` yinelenen ve hatalı DOI'leri yakalar. |
| | `litreview` | `research/litreview/skills/litreview` | Aşama 2'de genişletilmiş literatür için arama planı ve denetim günlüğü sağlar. |
| | `adversarial-reviewer` + `statistical-analyst` | `engineering-team/skills/adversarial-reviewer`, `engineering/statistical-analyst/skills/statistical-analyst` | Gönderim öncesi hakem simülasyonu yapılır. 5 tohumlu sonuçlarda etki büyüklüğü ve çoklu karşılaştırma denetlenir. |

## Boşluklar (kütüphanede karşılığı yok)

- **LaTeX/BibTeX doğrulama:** Özel bir yetenek yok. Kaynakça kontrolü `litreview` (OpenAlex) ile elle karşılaştırılarak yapılır.
- **İngilizce akademik üslup ve hakem yanıt mektubu:** Özel bir yetenek yok. Bildiri aşamasında `adversarial-reviewer` bulgu tablosu, yanıt mektubunun iskeleti olarak kullanılabilir.
