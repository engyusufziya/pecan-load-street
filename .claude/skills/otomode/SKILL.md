---
name: otomode
description: Kullanıcı başında değilken güvenli mikro görevleri sırayla yapan otonom mod. Tetikleyiciler "otomode 6h" / "otomode 15m" (başlat), "otomode watchdog" (saatlik cron), "otomode off" (kapat + rapor + sorular).
---

# Otomode

Kullanıcı yokken onaylı görev listesini **ana oturumda** (subagent yok) sırayla yapar. Güvenliği `guard.py` hook'ları sağlar. `.claude/otomode/ACTIVE` varken sorular ve izin istemleri reddedilir ve `QUESTIONS.md`'ye yazılır. Ayrıca şu işler engellenir: push, silme, eğitim/GPU, paket kurulumu, mesaj/yayın, Colab (`mcp__ide__executeCode`), tez metni, ADR dosyası, `.env`.

Durum dosyaları `.claude/otomode/` altındadır (gitignore): `ACTIVE`, `OTOMODE.md`, `QUESTIONS.md`, `denied.log`, `failed/`.
Komut: `python3 .claude/skills/otomode/guard.py on <6h|15m> | off | status`

## 1. Başlatma — "otomode <süre>"

1. `tasks/todo.md` ve `git status` okunur. Kullanıcının seçmesi için **güvenli** görev adayları önerilir: test, refactor, doküman düzeni, deney kaydı taslağı. Eğitim, push, tez metni ve ADR kararı aday olamaz. Her aday için bir **bitiş kontrolü** önerilir; bu, çıkış kodu kontrol edilen bir komuttur (ör. `.venv/bin/python -m pytest -q`).
2. **Tek tur** AskUserQuestion ile görevler, bitiş kontrolleri ve izin istisnaları sorulur. Önerilen seçenek ilk sıradadır ve "(Önerilen)" etiketiyle, bir cümlelik gerekçeyle verilir.
3. `.claude/otomode/OTOMODE.md` yazılır:
   ```
   # Otomode — başlangıç <ts>, bitiş <ts>
   | # | Görev | Bitiş kontrolü | Durum | Deneme | Commit / not |
   İzin istisnaları: ...   Cron id: ...
   ```
4. `CronCreate` ile saatlik watchdog kurulur; istem `otomode watchdog`'dur. Dönen id `OTOMODE.md`'ye yazılır.
5. `python3 .claude/skills/otomode/guard.py on <süre>` çalıştırılır. **Bu adımdan sonra soru sorulmaz.**

## 2. Döngü — her görev için

1. `guard.py status` çalıştırılır.
   - `expired` ise kapanışa (§4) gidilir.
   - `usage_5h.pct ≥ 95` ise yeni görev başlamaz; tur biter. Limit sıfırlanınca autoContinue ya da watchdog döngüyü sürdürür.
   - `stale` ise değer bilinmiyor sayılır; `OTOMODE.md`'ye not düşülür ve devam edilir.
2. Görev yapılır. Engellenen bir adım çıkarsa reddin gerekçesine uyulur; aynı işi başka yoldan zorlamak yasaktır.
3. Bitiş kontrolü **ana oturumda** koşulur ve çıkış koduna bakılır.
   - Geçerse: `git add <belirli dosyalar>` → kısa commit (1 görev = 1 commit; attribution satırı eklenir) → `OTOMODE.md`'de ✅ ve commit hash'i.
   - Geçmezse: hata giderilip yeniden denenir. **3. başarısızlıkta** `git diff > .claude/otomode/failed/T<n>.patch`, ardından `git stash push -m otomode-T<n> -- <dosyalar>` yapılır (silme yok, geri alınabilir). `OTOMODE.md`'de ⛔ + kısa neden yazılır ve sıradaki göreve geçilir.
4. `OTOMODE.md` her görevden sonra güncellenir. Bağlam özetlenirse iş bu dosyadan sürer.
5. Görevler bitince kapanışa (§4) gidilir; süre dolmasını bekleme.

## 3. Watchdog — "otomode watchdog" (saatlik cron)

`guard.py status` çalıştırılır.
- `active` yanlışsa hiçbir şey yapılmaz.
- `expired` doğruysa ya da tüm görevler bittiyse §4'e gidilir.
- Aksi halde `OTOMODE.md`'deki ilk açık görevden §2 sürdürülür.

## 4. Kapanış — "otomode off" ya da süre doldu

1. Hook önce kapanır. "otomode off" istemi bunu `UserPromptSubmit` hook'uyla kendisi yapar. Öbür durumlarda `python3 .claude/skills/otomode/guard.py off` çalıştırılır.
2. `CronDelete <id>` ile watchdog silinir.
3. **Kısa rapor**, en çok 10 satır: ✅ tamamlananlar (commit hash'leriyle), ⛔ atlananlar (nedenleriyle), stash/patch listesi, `denied.log` özeti, "varsayım" notları.
4. `QUESTIONS.md`'deki sorular **tek tek**, önerileriyle sorulur.
5. `06_gunluk/YYYY-MM-DD_oturum_ozeti.md`'ye en çok 5 satırlık kayıt yazılır. Push yapılmaz; push kullanıcıya ayrıca sorulur.
