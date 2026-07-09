#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path

from botkit_common import error_result, load_json, load_json_list, ok_result, write_json, write_result


ROOT = Path(__file__).resolve().parents[1]


def render(template: str, values: dict[str, str]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace("{{" + key + "}}", value)
    return rendered


def resolve_token(token_env: str) -> str | None:
    return os.environ.get(token_env)


def create_bot(request_path: Path, ductor_home: Path, token_env: str, dry_run: bool) -> dict:
    request = load_json(request_path)
    agents_path = ductor_home / "agents.json"
    if not agents_path.is_file():
        return error_result("PREFLIGHT_FAILED", "agents.json does not exist", "fix_environment", True)

    agents = load_json_list(agents_path)
    agent = request["agent"]
    name = agent["name"]
    if any(entry.get("name") == name for entry in agents if isinstance(entry, dict)):
        return error_result("AGENT_ALREADY_EXISTS", f"Agent '{name}' already exists", "choose_new_name", True)

    token = resolve_token(token_env)
    if not token:
        return error_result("TELEGRAM_TOKEN_INVALID", "Token environment variable is not set", "ask_user_for_token", True)

    workspace = ductor_home / "agents" / name / "workspace"
    target_files = [
        workspace / "AGENTS.md",
        workspace / "memory_system" / "MAINMEMORY.md",
        workspace / "JOIN_NOTIFICATION.md",
    ]
    if any(path.exists() for path in target_files):
        return error_result("AGENT_ALREADY_EXISTS", f"Workspace files for '{name}' already exist", "choose_new_name", True)

    created_files = [str(path) for path in target_files]
    if dry_run:
        return ok_result(agent_name=name, dry_run=True, created_files=created_files, token_stored=False)

    software_requirements = request.get("software", {}).get("requirements", [])
    software_text = "\n".join(f"- {item}" for item in software_requirements) or "- None recorded."
    memory_seed = request.get("memory_seed", [])
    memory_text = "\n".join(f"- {item}" for item in memory_seed) or "(Empty -- will be populated as the agent learns.)"
    values = {
        "display_name": agent["display_name"],
        "purpose": agent["purpose"],
        "software_requirements": software_text,
        "memory_seed": memory_text,
    }

    template_dir = ROOT / "templates" / "basic-bot"
    files = {
        workspace / "AGENTS.md": render((template_dir / "AGENTS.md").read_text(encoding="utf-8"), values),
        workspace / "memory_system" / "MAINMEMORY.md": render((template_dir / "MAINMEMORY.md").read_text(encoding="utf-8"), values),
        workspace / "JOIN_NOTIFICATION.md": render((template_dir / "JOIN_NOTIFICATION.md").read_text(encoding="utf-8"), values),
    }
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    entry = {
        "name": name,
        "telegram_token": token,
        "allowed_user_ids": request["access"]["allowed_user_ids"],
    }
    runtime = request.get("runtime", {})
    if "provider" in runtime:
        entry["provider"] = "openai" if runtime["provider"] == "codex" else runtime["provider"]
    if "model" in runtime:
        entry["model"] = runtime["model"]
    if "reasoning_effort" in runtime:
        entry["reasoning_effort"] = runtime["reasoning_effort"]

    agents.append(entry)
    write_json(agents_path, agents)
    return ok_result(agent_name=name, dry_run=False, created_files=created_files, token_stored=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a Ductor bot from a validated request")
    parser.add_argument("--request", required=True)
    parser.add_argument("--ductor-home", required=True)
    parser.add_argument("--token-env", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    result = create_bot(Path(args.request), Path(args.ductor_home), args.token_env, args.dry_run)
    write_result(result)
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
