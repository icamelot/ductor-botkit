---
name: ductor-bot-builder
description: Use when creating a new Ductor Telegram bot, provisioning a Telegram bot token, installing approved skills, or converting bot requirements into a validated ductor-botkit JSON request
---

# ductor-bot-builder

Create basic Ductor Telegram bots through `ductor-botkit`.

## Core Rule

Generate JSON intent, validate it, run Python scripts, and report script results. Do not perform side effects directly.

## Required Flow

1. Gather only missing required fields.
2. Write `bot_request.json`.
3. Run `scripts/validate_request.py`.
4. Run `scripts/preflight.py`.
5. If Telegram mode is `existing_token`, run `scripts/telegram_get_me.py`.
6. If Telegram mode is `managed_bot`, run `scripts/telegram_managed_bot_flow.py`.
7. Run `scripts/create_bot.py`.
8. Run `scripts/install_skills.py` when skills are requested.
9. Report result JSON and manual steps.

## Hard Safety Rules

- Do not directly edit agents.json.
- Do not directly write target bot workspace files.
- Do not manually install skills.
- Do not directly perform Telegram managed bot operations.
- Do not modify Docker containers, images, or Dockerfiles.
- Never print Telegram token values.
- Do not install OS packages.
- Do not use arbitrary GitHub URLs for skills; use `catalog/skills.json`.

## JSON Intent Shape

Use `schemas/bot_request.schema.json`. The main request describes the target bot, not provisioning state.

Telegram modes:

- `existing_token`: validate an existing token with `telegram_get_me.py`.
- `managed_bot`: create a managed bot through `telegram_managed_bot_flow.py`.

Software requirements use `install_policy: document_only`.

## Error Handling

Follow the script result `action` field:

- `fix_json`: correct the JSON and re-run validation.
- `choose_new_name`: ask the user for a different bot name.
- `ask_user_for_token`: ask for a valid Telegram token.
- `enable_management_or_use_token`: ask the user to enable Bot Management Mode or provide a token.
