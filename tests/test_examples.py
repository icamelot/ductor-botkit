import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_validate(example: str) -> dict:
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "validate_request.py"),
            "--schema",
            str(ROOT / "schemas" / "bot_request.schema.json"),
            "--request",
            str(ROOT / "examples" / example),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert completed.stderr == ""
    return json.loads(completed.stdout)


def test_all_golden_examples_validate():
    for name in [
        "basic-chatbot.json",
        "chatbot-with-existing-token.json",
        "chatbot-with-managed-bot.json",
        "chatbot-with-skills.json",
        "chatbot-with-software-notes.json",
    ]:
        result = run_validate(name)
        assert result["ok"] is True, name
