import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_existing_token_dry_run_flow(tmp_path):
    ductor_home = tmp_path / ".ductor"
    ductor_home.mkdir()
    (ductor_home / "agents.json").write_text("[]\n", encoding="utf-8")
    request = ROOT / "examples" / "chatbot-with-existing-token.json"

    validate = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "validate_request.py"),
            "--schema",
            str(ROOT / "schemas" / "bot_request.schema.json"),
            "--request",
            str(request),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert json.loads(validate.stdout)["ok"] is True

    preflight = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "preflight.py"),
            "--request",
            str(request),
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
    assert json.loads(preflight.stdout)["ok"] is True

    env = os.environ.copy()
    env["TOKEN_HELPER_BOT_TOKEN"] = "123:SECRET"
    create = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "create_bot.py"),
            "--request",
            str(request),
            "--ductor-home",
            str(ductor_home),
            "--token-env",
            "TOKEN_HELPER_BOT_TOKEN",
            "--dry-run",
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        env=env,
    )
    result = json.loads(create.stdout)
    assert result["ok"] is True
    assert result["dry_run"] is True
    assert "SECRET" not in create.stdout
