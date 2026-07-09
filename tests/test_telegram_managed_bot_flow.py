import json

from scripts.telegram_managed_bot_flow import complete_managed_flow, start_managed_flow


def test_start_managed_flow_requires_manager_capability():
    request = {"telegram": {"mode": "managed_bot", "suggested_username": "helper_bot", "suggested_name": "Helper"}}
    result = start_managed_flow(request, {"can_manage_bots": False})
    assert result["ok"] is False
    assert result["error_code"] == "MANAGED_BOT_NOT_AVAILABLE"


def test_start_managed_flow_returns_waiting_state():
    request = {"telegram": {"mode": "managed_bot", "suggested_username": "helper_bot", "suggested_name": "Helper"}}
    result = start_managed_flow(request, {"can_manage_bots": True, "username": "manager_bot"})
    assert result["ok"] is False
    assert result["status"] == "waiting_for_user"
    assert "t.me/newbot/manager_bot/helper_bot" in result["create_url"]


def test_complete_managed_flow_redacts_token():
    result = complete_managed_flow({"id": 123, "username": "helper_bot"}, "123:SECRET")
    assert result["ok"] is True
    assert result["telegram"]["bot_id"] == 123
    assert result["telegram"]["token_stored"] is True
    assert "SECRET" not in json.dumps(result)
