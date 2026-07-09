import json

from scripts.telegram_get_me import validate_token


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")


def test_validate_token_success_redacts_token():
    def opener(url: str):
        assert "SECRET" in url
        return FakeResponse({"ok": True, "result": {"id": 123, "username": "helper_bot", "can_manage_bots": True}})

    result = validate_token("123:SECRET", opener=opener)
    assert result["ok"] is True
    assert result["telegram"]["bot_id"] == 123
    assert "SECRET" not in json.dumps(result)


def test_validate_token_failure_is_retryable():
    def opener(url: str):
        return FakeResponse({"ok": False, "description": "Unauthorized"})

    result = validate_token("123:SECRET", opener=opener)
    assert result["ok"] is False
    assert result["error_code"] == "TELEGRAM_TOKEN_INVALID"
    assert result["retryable"] is True
    assert "SECRET" not in json.dumps(result)
