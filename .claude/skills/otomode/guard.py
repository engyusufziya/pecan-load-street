#!/usr/bin/env python3
"""Otomode guard — Claude Code hook'ları ve açma/kapama komutları.

ACTIVE bayrağı yoksa her şeye izin verir; normal oturuma etkisi yoktur.
Bayrak varken kullanıcı başında değildir: sorular ve izin istemleri reddedilip
QUESTIONS.md'ye yazılır, yasak işler (push, silme, eğitim, paket, mesaj,
tez metni, ADR) engellenir. Bayrak varken betik hata verirse ret döner.

Kullanım:
    guard.py pretool | permission | prompt   (hook; girdi stdin JSON)
    guard.py on 6h | 15m                     (bayrağı aç)
    guard.py off                             (bayrağı kapat)
    guard.py status                          (durum + kullanım yüzdesi)
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

STATE = Path(os.environ.get("OTOMODE_DIR") or Path(__file__).resolve().parents[2] / "otomode")
ACTIVE = STATE / "ACTIVE"
QUESTIONS = STATE / "QUESTIONS.md"
DENIED_LOG = STATE / "denied.log"
USAGE = Path(os.environ.get("OTOMODE_USAGE") or Path.home() / ".claude" / "usage.json")
USAGE_STALE_SEC = 600

DENY_TOOLS = {
    "mcp__ide__executeCode": "Colab hücresi (Execute onayı kimse yokken takılır)",
    "Agent": "subagent (otomode ana oturumda yürür)",
    "Task": "subagent (otomode ana oturumda yürür)",
    "SendMessage": "mesaj",
    "RemoteTrigger": "uzak tetikleme",
    "Artifact": "yayın",
    "ArtifactComments": "yayın",
    "ArtifactData": "yayın",
    "DesignSync": "yayın",
    "EnterPlanMode": "plan modu (onay bekler)",
    "ExitPlanMode": "plan modu (onay bekler)",
}
ALLOWED_MCP = {"mcp__ide__getDiagnostics"}

BASH_DENY = [
    (r"\bgit\s+push\b", "git push"),
    (r"\bgit\s+add\s+(-A\b|--all\b|\.(\s|$))", "git add -A / ."),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\b", "git clean"),
    (r"\bgit\s+checkout\b.*\s--(\s|$)", "git checkout --"),
    (r"\bgit\s+restore\b", "git restore"),
    (r"\bgit\s+rm\b", "git rm"),
    (r"\bgit\s+branch\s+.*-[dD]\b", "dal silme"),
    (r"\bgit\s+stash\s+(drop|clear|pop)\b", "stash silme"),
    (r"\bgit\s+bundle\b", "Colab'a kod aktarımı"),
    (r"(^|[\s;&|(])(rm|rmdir|trash|shred|unlink)\s", "silme"),
    (r"\bfind\b.*\s-delete\b", "silme"),
    (r"\b(pip3?|uv|conda|mamba|brew|npm|pnpm|yarn)\s+(install|add)\b", "paket kurulumu"),
    (r"train_hybrid\.py", "eğitim"),
    (r"(^|[\s;&|(])(gh|ssh|scp|sftp|rsync|curl|wget)\s", "ağ / mesaj / deploy"),
    (r"(^|[\s;&|(])sudo\s", "sudo"),
    (r"(?<!\w)\.env\b", ".env"),
]
ALLOW = STATE / "ALLOW"  # satır başına regex; yalnız "tez metni" yasağını kaldırır (kullanıcı yazar)
PROTECTED_PATHS = [
    (r"\.claude/otomode/ALLOW", "otomode izin listesi"),
    (r"architecture_decisions\.md", "ADR kararı"),
    (r"05_tez/", "tez metni"),
    (r"\.tex\b", "tez metni"),
    (r"references\.bib", "tez metni"),
    (r"(?<!\w)\.env\b", ".env"),
    (r"\.claude/settings[^/]*\.json", "Claude ayarı"),
    (r"\.claude/skills/otomode/", "otomode'un kendisi"),
    (r"(^|[/\s])data/", "veri"),
]
BASH_WRITE = r"(>|\btee\b|\bsed\s+-i|\bperl\s+-i|\bmv\b|\bcp\b|\bln\b|\btruncate\b)"
SELF_CMD = r"^\s*\S*python3?\s+\S*guard\.py\s+(off|status)\s*$"


def now() -> dt.datetime:
    return dt.datetime.now().astimezone()


def stamp() -> str:
    return now().strftime("%Y-%m-%d %H:%M")


def append(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(text)


def emit(obj: dict) -> None:
    print(json.dumps(obj, ensure_ascii=False))


def deny_pretool(reason: str) -> None:
    emit({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }})


def skip_msg(what: str) -> str:
    return (f"Otomode açık: {what} yasak. Bu adımı yapma; gerekiyorsa OTOMODE.md'ye not düş "
            "ve görevi başka yoldan bitir ya da sıradaki göreve geç.")


def allowed_patterns() -> list[str]:
    if not ALLOW.exists():
        return []
    lines = ALLOW.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def path_violation(path: str) -> str | None:
    allow = allowed_patterns()
    for pat, why in PROTECTED_PATHS:
        if re.search(pat, path):
            if why == "tez metni" and any(re.search(a, path) for a in allow):
                continue
            return why
    return None


def check_tool(name: str, inp: dict) -> str | None:
    """Yasaksa gerekçe metni, serbestse None."""
    if name in DENY_TOOLS:
        return DENY_TOOLS[name]
    if name.startswith("mcp__") and name not in ALLOWED_MCP:
        return "MCP aracı (mesaj, yayın, dış servis)"
    if name == "Bash":
        cmd = str(inp.get("command", ""))
        if re.search(SELF_CMD, cmd):
            return None
        for pat, why in BASH_DENY:
            if re.search(pat, cmd):
                return why
        if re.search(BASH_WRITE, cmd):
            why = path_violation(cmd)
            if why:
                return f"{why} (Bash ile yazma)"
        return None
    if name in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        path = str(inp.get("file_path") or inp.get("notebook_path") or "")
        return path_violation(path)
    if name == "Read":
        path = str(inp.get("file_path", ""))
        if re.search(r"(?<!\w)\.env\b", path):
            return ".env"
    return None


def log_question(inp: dict) -> None:
    lines = [f"\n## {stamp()} — Soru (AskUserQuestion)\n"]
    for q in inp.get("questions", []):
        lines.append(f"- **{q.get('header', '')}**: {q.get('question', '')}\n")
        for opt in q.get("options", []):
            lines.append(f"  - {opt.get('label', '')} — {opt.get('description', '')}\n")
    append(QUESTIONS, "".join(lines))


def hook_pretool(data: dict) -> None:
    name = data.get("tool_name", "")
    inp = data.get("tool_input") or {}
    if name == "AskUserQuestion":
        log_question(inp)
        deny_pretool(
            "Otomode açık: kullanıcı yok, soru QUESTIONS.md'ye kaydedildi. Karar geri alınabilir ve "
            "görev kapsamındaysa önerilen seçenekle devam et, OTOMODE.md'ye 'varsayım' notu düş; "
            "değilse görevi 'karar bekliyor' diye işaretle ve sıradakine geç.")
        return
    why = check_tool(name, inp)
    if why:
        summary = json.dumps(inp, ensure_ascii=False)[:200]
        append(DENIED_LOG, f"{stamp()}\t{name}\t{why}\t{summary}\n")
        deny_pretool(skip_msg(why))


def hook_permission(data: dict) -> None:
    name = data.get("tool_name", "")
    summary = json.dumps(data.get("tool_input") or {}, ensure_ascii=False)[:300]
    append(QUESTIONS, f"\n## {stamp()} — İzin istemi reddedildi\n- `{name}`: `{summary}`\n")
    emit({"hookSpecificOutput": {
        "hookEventName": "PermissionRequest",
        "decision": {"behavior": "deny", "message": skip_msg("onay gerektiren işlem")},
    }})


def turn_off() -> bool:
    if ACTIVE.exists():
        ACTIVE.unlink()
        append(STATE / "history.log", f"{stamp()}\toff\n")
        return True
    return False


def hook_prompt(data: dict) -> None:
    prompt = str(data.get("prompt", "")).strip().lower()
    if not prompt.startswith("otomode off"):
        return
    was_on = turn_off()
    msg = ("Otomode hook'u kapatıldı (" + stamp() + "). SKILL.md kapanış akışını uygula: "
           "CronDelete, kısa rapor, sonra QUESTIONS.md'deki sorular.") if was_on else \
        "Otomode zaten kapalıydı; yalnız rapor ve QUESTIONS.md soruları istenirse sun."
    emit({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}})


def parse_duration(text: str) -> dt.timedelta:
    m = re.fullmatch(r"(\d+)\s*([hm])", text.strip().lower())
    if not m:
        raise SystemExit("süre biçimi: 6h ya da 15m")
    n, unit = int(m.group(1)), m.group(2)
    return dt.timedelta(hours=n) if unit == "h" else dt.timedelta(minutes=n)


def read_usage() -> dict:
    try:
        u = json.loads(USAGE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"pct": None, "stale": True}
    stale = time.time() - float(u.get("ts", 0)) > USAGE_STALE_SEC
    return {"pct": u.get("five_hour_pct"), "resets_at": u.get("resets_at"), "stale": stale}


def cmd_status() -> None:
    out: dict = {"active": ACTIVE.exists(), "usage_5h": read_usage()}
    if out["active"]:
        info = json.loads(ACTIVE.read_text(encoding="utf-8"))
        end = dt.datetime.fromisoformat(info["end"])
        out.update(start=info["start"], end=info["end"],
                   remaining_min=round((end - now()).total_seconds() / 60),
                   expired=now() >= end)
    emit(out)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd in ("pretool", "permission", "prompt"):
        raw = sys.stdin.read()
        if cmd != "prompt" and not ACTIVE.exists():
            return 0
        try:
            data = json.loads(raw or "{}")
            {"pretool": hook_pretool, "permission": hook_permission, "prompt": hook_prompt}[cmd](data)
        except Exception as exc:  # bayrak varken hata = ret (fail-closed)
            if ACTIVE.exists() and cmd == "pretool":
                deny_pretool(f"Otomode guard hatası ({exc!r}); güvenlik için reddedildi.")
            elif ACTIVE.exists() and cmd == "permission":
                emit({"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                                             "decision": {"behavior": "deny", "message": "guard hatası"}}})
        return 0
    if cmd == "on":
        delta = parse_duration(argv[2] if len(argv) > 2 else "")
        start = now()
        STATE.mkdir(parents=True, exist_ok=True)
        ACTIVE.write_text(json.dumps({"start": start.isoformat(timespec="seconds"),
                                      "end": (start + delta).isoformat(timespec="seconds")}),
                          encoding="utf-8")
        append(STATE / "history.log", f"{stamp()}\ton\t{argv[2]}\n")
        cmd_status()
        return 0
    if cmd == "off":
        print("kapatıldı" if turn_off() else "zaten kapalı")
        return 0
    if cmd == "status":
        cmd_status()
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
