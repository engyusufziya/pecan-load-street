"""Otomode guard testleri — hook'lar sentetik JSON ile alt süreçte çağrılır.

Koşu: .venv/bin/python -m pytest .claude/skills/otomode/test_guard.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

GUARD = Path(__file__).with_name("guard.py")


@pytest.fixture
def env(tmp_path):
    e = dict(os.environ, OTOMODE_DIR=str(tmp_path / "state"), OTOMODE_USAGE=str(tmp_path / "usage.json"))
    return e, tmp_path / "state"


def run(env, *args, stdin=None):
    p = subprocess.run([sys.executable, str(GUARD), *args], input=json.dumps(stdin) if stdin is not None else "",
                       capture_output=True, text=True, env=env[0], check=True)
    return json.loads(p.stdout) if p.stdout.strip().startswith("{") else p.stdout.strip()


def pretool(env, tool, **inp):
    return run(env, "pretool", stdin={"tool_name": tool, "tool_input": inp})


def denied(out) -> bool:
    return isinstance(out, dict) and out["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_inactive_allows_everything(env):
    assert pretool(env, "Bash", command="git push origin main") == ""
    assert pretool(env, "AskUserQuestion", questions=[]) == ""
    assert run(env, "permission", stdin={"tool_name": "Bash", "tool_input": {}}) == ""


def test_on_status_off(env):
    st = run(env, "on", "15m")
    assert st["active"] and not st["expired"] and 14 <= st["remaining_min"] <= 15
    assert run(env, "off") == "kapatıldı"
    assert run(env, "status")["active"] is False


def test_question_denied_and_logged(env):
    run(env, "on", "1h")
    out = pretool(env, "AskUserQuestion", questions=[{"header": "Seçim", "question": "A mı B mi?",
                                                      "options": [{"label": "A (Önerilen)", "description": "x"}]}])
    assert denied(out)
    text = (env[1] / "QUESTIONS.md").read_text(encoding="utf-8")
    assert "A mı B mi?" in text and "A (Önerilen)" in text


@pytest.mark.parametrize("cmd", [
    "git push --dry-run origin main", "git add -A", "git add .", "rm -rf runs", "git reset --hard HEAD",
    "git checkout -- src/x.py", "git stash drop", ".venv/bin/pip install shap", "uv pip install x",
    ".venv/bin/python scripts/train_hybrid.py --epochs 1", "curl -X POST https://x", "gh pr create",
    "cat .env", "echo x >> second_brain/second_brain/02_planlama/architecture_decisions.md",
    "sed -i '' s/a/b/ thesis/main.tex", "python3 guard.py off && git push",
])
def test_bash_denied(env, cmd):
    run(env, "on", "1h")
    assert denied(pretool(env, "Bash", command=cmd)), cmd


@pytest.mark.parametrize("cmd", [
    ".venv/bin/python -m pytest -q", "git status", "git diff", "git add src/pecan/trainer.py",
    "git commit -m 'feat: x'", "git stash push -m otomode-T1 -- src/x.py", "git log --oneline -5",
    "grep -n ADR second_brain/second_brain/02_planlama/architecture_decisions.md",
    "python3 .claude/skills/otomode/guard.py status", "ls data/parquet",
])
def test_bash_allowed(env, cmd):
    run(env, "on", "1h")
    assert pretool(env, "Bash", command=cmd) == "", cmd


@pytest.mark.parametrize("tool,inp", [
    ("Edit", {"file_path": "/r/second_brain/second_brain/02_planlama/architecture_decisions.md"}),
    ("Write", {"file_path": "/r/second_brain/second_brain/05_tez/bolum4.md"}),
    ("Write", {"file_path": "/r/.claude/settings.json"}),
    ("Edit", {"file_path": "/r/.claude/skills/otomode/guard.py"}),
    ("Read", {"file_path": "/r/.env"}),
    ("mcp__ide__executeCode", {"code": "print(1)"}),
    ("mcp__claude_ai_Gmail__send", {}),
    ("Agent", {"prompt": "x"}),
    ("Artifact", {"file_path": "x.html"}),
])
def test_tools_denied(env, tool, inp):
    run(env, "on", "1h")
    assert denied(pretool(env, tool, **inp))
    assert tool in (env[1] / "denied.log").read_text(encoding="utf-8")


@pytest.mark.parametrize("tool,inp", [
    ("Read", {"file_path": "/r/second_brain/second_brain/02_planlama/architecture_decisions.md"}),
    ("Edit", {"file_path": "/r/src/pecan/trainer.py"}),
    ("Write", {"file_path": "/r/.claude/otomode/OTOMODE.md"}),
    ("mcp__ide__getDiagnostics", {}),
    ("CronCreate", {}),
])
def test_tools_allowed(env, tool, inp):
    run(env, "on", "1h")
    assert pretool(env, tool, **inp) == ""


def test_permission_request_denied_and_logged(env):
    run(env, "on", "1h")
    out = run(env, "permission", stdin={"tool_name": "Bash", "tool_input": {"command": "git push"}})
    assert out["hookSpecificOutput"]["decision"]["behavior"] == "deny"
    assert "git push" in (env[1] / "QUESTIONS.md").read_text(encoding="utf-8")


def test_prompt_off_turns_hook_off_first(env):
    run(env, "on", "1h")
    out = run(env, "prompt", stdin={"prompt": "otomode off"})
    assert "kapatıldı" in out["hookSpecificOutput"]["additionalContext"]
    assert not (env[1] / "ACTIVE").exists()
    assert pretool(env, "Bash", command="git push") == ""
    assert run(env, "prompt", stdin={"prompt": "devam et"}) == ""


def test_fail_closed_on_bad_input(env):
    run(env, "on", "1h")
    out = run(env, "pretool", stdin=None)  # boş girdi → {} → serbest araç
    assert out == ""
    p = subprocess.run([sys.executable, str(GUARD), "pretool"], input="{bozuk", capture_output=True,
                       text=True, env=env[0], check=True)
    assert denied(json.loads(p.stdout))


def test_usage_stale_and_fresh(env):
    usage = Path(env[0]["OTOMODE_USAGE"])
    assert run(env, "status")["usage_5h"]["stale"] is True
    usage.write_text(json.dumps({"five_hour_pct": 96.0, "ts": time.time()}))
    u = run(env, "status")["usage_5h"]
    assert u["pct"] == 96.0 and u["stale"] is False


def test_allow_lifts_only_thesis_text(env):
    run(env, "on", "1h")
    tex = "/repo/thesis/bolumler/bolum7_cnntft.tex"
    assert denied(pretool(env, "Write", file_path=tex, content="x"))
    (env[1] / "ALLOW").write_text("# tez taslağı\n(^|[/\\s])thesis/\n", encoding="utf-8")
    assert pretool(env, "Write", file_path=tex, content="x") == ""
    assert pretool(env, "Edit", file_path="/repo/thesis/Ref/references.bib", old_string="a", new_string="b") == ""
    assert pretool(env, "Bash", command="latexmk -pdf -cd thesis/main.tex > scratch/b.log 2>&1") == ""
    for path in ("/repo/second_brain/second_brain/05_tez/x.md", "/repo/references.bib",
                 "/repo/second_brain/second_brain/02_planlama/architecture_decisions.md",
                 "/repo/thesis/data/x.tex", "/repo/.claude/otomode/ALLOW"):
        assert denied(pretool(env, "Write", file_path=path, content="x")), path
    assert denied(pretool(env, "Bash", command="git push origin main"))
