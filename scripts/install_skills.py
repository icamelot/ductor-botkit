#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from botkit_common import error_result, load_json, ok_result, write_result


def install_skills(request_path: Path, catalog_path: Path, workspace: Path) -> dict:
    request = load_json(request_path)
    catalog = load_json(catalog_path)
    entries = {
        entry["id"]: entry
        for entry in catalog.get("skills", [])
        if isinstance(entry, dict) and "id" in entry
    }
    requested = request.get("skills", [])
    unknown = sorted(set(requested) - set(entries))
    if unknown:
        return error_result(
            "SKILL_NOT_IN_CATALOG",
            "Requested skill is not in catalog",
            "fix_json",
            True,
            unknown_skills=unknown,
        )

    installed: list[str] = []
    warnings: list[dict[str, str]] = []
    for skill_id in requested:
        entry = entries[skill_id]
        if entry.get("source") != "local":
            warnings.append({"code": "UNSUPPORTED_SOURCE", "skill": skill_id})
            continue
        source = Path(entry["path"])
        if not (source / "SKILL.md").is_file():
            warnings.append({"code": "SKILL_INSTALL_FAILED", "skill": skill_id})
            continue
        target = workspace / "skills" / skill_id
        if target.exists():
            warnings.append({"code": "SKILL_ALREADY_EXISTS", "skill": skill_id})
            continue
        shutil.copytree(source, target)
        installed.append(skill_id)

    return ok_result(installed_skills=installed, warnings=warnings)


def main() -> None:
    parser = argparse.ArgumentParser(description="Install catalog-approved skills into a Ductor bot workspace")
    parser.add_argument("--request", required=True)
    parser.add_argument("--catalog", required=True)
    parser.add_argument("--workspace", required=True)
    args = parser.parse_args()
    result = install_skills(Path(args.request), Path(args.catalog), Path(args.workspace))
    write_result(result)
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
