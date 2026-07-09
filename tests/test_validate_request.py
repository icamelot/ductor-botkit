from pathlib import Path

import jsonschema

from scripts.botkit_common import error_result, load_json, redact_token


ROOT = Path(__file__).resolve().parents[1]


def test_valid_basic_request_passes_schema():
    schema = load_json(ROOT / "schemas" / "bot_request.schema.json")
    request = load_json(ROOT / "examples" / "basic-chatbot.json")
    jsonschema.validate(request, schema)


def test_invalid_agent_name_fails_schema():
    schema = load_json(ROOT / "schemas" / "bot_request.schema.json")
    request = {
        "agent": {
            "name": "Bad Name",
            "display_name": "Bad Name",
            "purpose": "Invalid name test."
        },
        "telegram": {
            "mode": "existing_token",
            "token_env": "BAD_NAME_BOT_TOKEN"
        },
        "access": {
            "allowed_user_ids": [7739164762]
        }
    }
    try:
        jsonschema.validate(request, schema)
    except jsonschema.ValidationError as exc:
        assert "does not match" in str(exc)
    else:
        raise AssertionError("invalid agent name passed schema validation")


def test_unknown_software_install_policy_fails_schema():
    schema = load_json(ROOT / "schemas" / "bot_request.schema.json")
    request = {
        "agent": {
            "name": "media_helper",
            "display_name": "Media Helper",
            "purpose": "Media helper."
        },
        "telegram": {
            "mode": "existing_token",
            "token_env": "MEDIA_HELPER_BOT_TOKEN"
        },
        "access": {
            "allowed_user_ids": [7739164762]
        },
        "software": {
            "requirements": ["ffmpeg"],
            "install_policy": "apt_install"
        }
    }
    try:
        jsonschema.validate(request, schema)
    except jsonschema.ValidationError as exc:
        assert "document_only" in str(exc)
    else:
        raise AssertionError("unsupported install policy passed schema validation")


def test_error_result_shape():
    result = error_result(
        "INVALID_REQUEST",
        "Invalid bot_request.json",
        action="fix_json",
        retryable=True,
        fields=[{"path": "$.agent.name", "message": "bad"}],
    )
    assert result["ok"] is False
    assert result["error_code"] == "INVALID_REQUEST"
    assert result["action"] == "fix_json"
    assert result["retryable"] is True
    assert result["fields"][0]["path"] == "$.agent.name"


def test_redact_token_removes_secret_value():
    assert redact_token("123:ABCDEF") == "<redacted>"
