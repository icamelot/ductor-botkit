import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def request_payload() -> dict:
    return {
        "agent": {"name": "research_helper", "display_name": "Research Helper", "purpose": "Research."},
        "telegram": {"mode": "existing_token", "token_env": "RESEARCH_HELPER_BOT_TOKEN"},
        "runtime": {"provider": "codex", "model": "gpt-5.5", "reasoning_effort": "high"},
        "access": {"allowed_user_ids": [7739164762]},
        "memory_seed": ["Prefer concise structured summaries."],
        "software": {"requirements": ["graphviz"], "install_policy": "document_only"},
    }


def run_create(tmp_path: Path, request: dict, dry_run: bool = False) -> dict:
    ductor_home = tmp_path / ".ductor"
    ductor_home.mkdir()
    write_json(ductor_home / "agents.json", [])
    request_path = tmp_path / "request.json"
    write_json(request_path, request)
    env = os.environ.copy()
    env["RESEARCH_HELPER_BOT_TOKEN"] = "123456:SECRET"
    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "create_bot.py"),
        "--request",
        str(request_path),
        "--ductor-home",
        str(ductor_home),
        "--token-env",
        "RESEARCH_HELPER_BOT_TOKEN",
    ]
    if dry_run:
        cmd.append("--dry-run")
    completed = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, env=env)
    assert "SECRET" not in completed.stdout
    assert "SECRET" not in completed.stderr
    return json.loads(completed.stdout)


def test_create_bot_dry_run_writes_nothing(tmp_path):
    result = run_create(tmp_path, request_payload(), dry_run=True)
    assert result["ok"] is True
    assert result["dry_run"] is True
    assert not (tmp_path / ".ductor" / "agents" / "research_helper").exists()


def test_create_bot_writes_registry_and_workspace(tmp_path):
    result = run_create(tmp_path, request_payload())
    assert result["ok"] is True
    agents = json.loads((tmp_path / ".ductor" / "agents.json").read_text())
    assert agents[0]["name"] == "research_helper"
    assert agents[0]["telegram_token"] == "123456:SECRET"
    workspace = tmp_path / ".ductor" / "agents" / "research_helper" / "workspace"
    assert (workspace / "AGENTS.md").is_file()
    assert (workspace / "memory_system" / "MAINMEMORY.md").is_file()
    assert (workspace / "JOIN_NOTIFICATION.md").is_file()
    assert "graphviz" in (workspace / "AGENTS.md").read_text()


def test_create_bot_refuses_existing_agent(tmp_path):
    ductor_home = tmp_path / ".ductor"
    ductor_home.mkdir()
    write_json(ductor_home / "agents.json", [{"name": "research_helper"}])
    request_path = tmp_path / "request.json"
    write_json(request_path, request_payload())
    env = os.environ.copy()
    env["RESEARCH_HELPER_BOT_TOKEN"] = "123456:SECRET"
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "create_bot.py"),
            "--request",
            str(request_path),
            "--ductor-home",
            str(ductor_home),
            "--token-env",
            "RESEARCH_HELPER_BOT_TOKEN",
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        env=env,
    )
    result = json.loads(completed.stdout)
    assert result["ok"] is False
    assert result["error_code"] == "AGENT_ALREADY_EXISTS"
