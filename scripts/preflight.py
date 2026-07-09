#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from botkit_common import error_result, load_json, load_json_list, ok_result, write_result


def preflight(request_path: Path, ductor_home: Path, catalog_path: Path) -> dict:
    request = load_json(request_path)
    catalog = load_json(catalog_path)
    agents_path = ductor_home / "agents.json"
    if not ductor_home.is_dir():
        return error_result("PREFLIGHT_FAILED", "Ductor home does not exist", "fix_environment", True)
    if not agents_path.is_file():
        return error_result("PREFLIGHT_FAILED", "agents.json does not exist", "fix_environment", True)

    agents = load_json_list(agents_path)
    agent_name = request["agent"]["name"]
    if any(agent.get("name") == agent_name for agent in agents if isinstance(agent, dict)):
        return error_result(
            "PREFLIGHT_FAILED",
            f"Agent '{agent_name}' already exists",
            "choose_new_name",
            True,
        )

    workspace = ductor_home / "agents" / agent_name / "workspace"
    if workspace.exists():
        return error_result(
            "PREFLIGHT_FAILED",
            f"Workspace for '{agent_name}' already exists",
            "choose_new_name",
            True,
        )

    known_skills = {
        entry["id"]
        for entry in catalog.get("skills", [])
        if isinstance(entry, dict) and "id" in entry
    }
    requested_skills = request.get("skills", {}).get("install", [])
    unknown = sorted(set(requested_skills) - known_skills)
    if unknown:
        return error_result(
            "PREFLIGHT_FAILED",
            "Request references skills outside catalog",
            "fix_json",
            True,
            unknown_skills=unknown,
        )

    manual_steps = [
        f"Base Docker image should include {name} if this bot needs it."
        for name in request.get("software", {}).get("requirements", [])
    ]
    return ok_result(
        checks={
            "ductor_home_exists": True,
            "agents_json_exists": True,
            "agent_name_available": True,
            "workspace_available": True,
            "catalog_valid": True,
        },
        manual_steps=manual_steps,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ductor-botkit environment preflight checks")
    parser.add_argument("--request", required=True)
    parser.add_argument("--ductor-home", required=True)
    parser.add_argument("--catalog", required=True)
    args = parser.parse_args()
    result = preflight(Path(args.request), Path(args.ductor_home), Path(args.catalog))
    write_result(result)
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
