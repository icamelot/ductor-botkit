#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from botkit_common import error_result, load_json, ok_result, write_json, write_result
except ModuleNotFoundError:
    from scripts.botkit_common import error_result, load_json, ok_result, write_json, write_result


def start_managed_flow(request: dict, manager_info: dict) -> dict:
    if not manager_info.get("can_manage_bots"):
        return error_result(
            "MANAGED_BOT_NOT_AVAILABLE",
            "Manager bot cannot manage bots",
            "enable_management_or_use_token",
            True,
        )
    telegram = request["telegram"]
    manager_username = manager_info["username"]
    suggested_username = telegram["suggested_username"]
    return {
        "ok": False,
        "status": "waiting_for_user",
        "retryable": True,
        "create_url": f"https://t.me/newbot/{manager_username}/{suggested_username}",
        "message": "Waiting for user to confirm Telegram managed bot creation.",
    }


def complete_managed_flow(created_bot: dict, token: str) -> dict:
    return ok_result(
        telegram={
            "mode": "managed_bot",
            "bot_id": created_bot["id"],
            "username": created_bot.get("username"),
            "token_stored": bool(token),
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage Telegram managed bot provisioning state")
    parser.add_argument("--request")
    parser.add_argument("--manager-info")
    parser.add_argument("--created-bot")
    parser.add_argument("--token-env")
    parser.add_argument("--state-out")
    args = parser.parse_args()
    if args.created_bot and args.token_env:
        import os

        token = os.environ.get(args.token_env)
        if not token:
            result = error_result("TELEGRAM_TOKEN_INVALID", "Token environment variable is not set", "ask_user_for_token", True)
        else:
            result = complete_managed_flow(load_json(Path(args.created_bot)), token)
    else:
        result = start_managed_flow(load_json(Path(args.request)), load_json(Path(args.manager_info)))
    if args.state_out:
        write_json(Path(args.state_out), result)
    write_result(result)
    raise SystemExit(0 if result.get("ok") else 1)


if __name__ == "__main__":
    main()
