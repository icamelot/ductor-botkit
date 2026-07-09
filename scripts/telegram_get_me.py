#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import urllib.request
from typing import Callable

try:
    from botkit_common import error_result, ok_result, write_result
except ModuleNotFoundError:
    from scripts.botkit_common import error_result, ok_result, write_result


def validate_token(token: str, opener: Callable[[str], object] = urllib.request.urlopen) -> dict:
    url = f"https://api.telegram.org/bot{token}/getMe"
    try:
        with opener(url) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception:
        return error_result("TELEGRAM_TOKEN_INVALID", "Telegram getMe request failed", "ask_user_for_token", True)
    if not payload.get("ok"):
        return error_result("TELEGRAM_TOKEN_INVALID", "Telegram token is invalid", "ask_user_for_token", True)
    result = payload["result"]
    return ok_result(
        telegram={
            "bot_id": result["id"],
            "username": result.get("username"),
            "can_manage_bots": bool(result.get("can_manage_bots", False)),
            "token_stored": False,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a Telegram bot token with getMe")
    parser.add_argument("--token-env", required=True)
    args = parser.parse_args()
    token = os.environ.get(args.token_env)
    if not token:
        result = error_result("TELEGRAM_TOKEN_INVALID", "Token environment variable is not set", "ask_user_for_token", True)
    else:
        result = validate_token(token)
    write_result(result)
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
