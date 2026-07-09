import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def base_request(name: str = "research_helper") -> dict:
    return {
        "agent": {"name": name, "display_name": "Research Helper", "purpose": "Research."},
        "telegram": {"mode": "existing_token", "token_env": "RESEARCH_HELPER_BOT_TOKEN"},
        "access": {"allowed_user_ids": [7739164762]},
        "skills": {"install": []},
        "software": {"requirements": ["graphviz"], "install_policy": "document_only"},
    }


def run_preflight(tmp_path: Path, request: dict, agents: list | None = None) -> dict:
    ductor_home = tmp_path / ".ductor"
    ductor_home.mkdir()
    write_json(ductor_home / "agents.json", agents if agents is not None else [])
    request_path = tmp_path / "request.json"
    write_json(request_path, request)
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "preflight.py"),
            "--request",
            str(request_path),
            "--ductor-home",
            str(ductor_home),
            "--catalog",
            str(ROOT / "catalog" / "skills.json"),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert completed.stderr == ""
    return json.loads(completed.stdout)


def test_preflight_passes_for_clean_environment(tmp_path):
    result = run_preflight(tmp_path, base_request())
    assert result["ok"] is True
    assert result["checks"]["agent_name_available"] is True
    assert result["manual_steps"] == ["Base Docker image should include graphviz if this bot needs it."]


def test_preflight_fails_for_existing_agent(tmp_path):
    result = run_preflight(
        tmp_path,
        base_request("research_helper"),
        agents=[{"name": "research_helper"}],
    )
    assert result["ok"] is False
    assert result["error_code"] == "PREFLIGHT_FAILED"
    assert result["action"] == "choose_new_name"


def test_preflight_fails_for_missing_agents_json(tmp_path):
    ductor_home = tmp_path / ".ductor"
    ductor_home.mkdir()
    request_path = tmp_path / "request.json"
    write_json(request_path, base_request())
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "preflight.py"),
            "--request",
            str(request_path),
            "--ductor-home",
            str(ductor_home),
            "--catalog",
            str(ROOT / "catalog" / "skills.json"),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    result = json.loads(completed.stdout)
    assert result["ok"] is False
    assert result["error_code"] == "PREFLIGHT_FAILED"


def test_preflight_fails_for_unknown_skill(tmp_path):
    request = base_request()
    request["skills"] = {"install": ["unknown-skill"]}
    result = run_preflight(tmp_path, request)
    assert result["ok"] is False
    assert result["error_code"] == "PREFLIGHT_FAILED"
    assert result["action"] == "fix_json"
    assert result["unknown_skills"] == ["unknown-skill"]
