# ductor-botkit

`ductor-botkit` creates basic Ductor Telegram bots from validated JSON.

## Safety Model

- Agents generate JSON intent.
- Python scripts perform all side effects.
- Skills are installed only from `catalog/skills.json`.
- Telegram tokens are never printed.
- Docker containers and images are not modified in v1.

## Existing Token Flow

```bash
python scripts/validate_request.py --schema schemas/bot_request.schema.json --request examples/chatbot-with-existing-token.json
python scripts/preflight.py --request examples/chatbot-with-existing-token.json --ductor-home ~/.ductor --catalog catalog/skills.json
python scripts/telegram_get_me.py --token-env TOKEN_HELPER_BOT_TOKEN
python scripts/create_bot.py --request examples/chatbot-with-existing-token.json --ductor-home ~/.ductor --token-env TOKEN_HELPER_BOT_TOKEN --dry-run
```

Remove `--dry-run` only after reviewing the result JSON.

## Managed Bot Flow

Use `telegram_managed_bot_flow.py` when the manager bot has Telegram Bot Management Mode enabled. The flow requires user confirmation in Telegram.

## Software Requirements

`software.requirements` are recorded as notes. v1 does not install OS packages or modify Docker.
