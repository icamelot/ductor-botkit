#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import jsonschema

from botkit_common import error_result, load_json, ok_result, write_result


def format_path(parts: object) -> str:
    path = "$"
    for part in parts:
        path += f"[{part}]" if isinstance(part, int) else f".{part}"
    return path


def validate(schema_path: Path, request_path: Path) -> dict:
    schema = load_json(schema_path)
    request = load_json(request_path)
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(request), key=lambda err: list(err.path))
    if errors:
        return error_result(
            "INVALID_REQUEST",
            "Invalid request JSON",
            action="fix_json",
            retryable=True,
            fields=[
                {"path": format_path(err.path), "message": err.message}
                for err in errors
            ],
        )
    return ok_result(message="Request is valid", request=str(request_path))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a request JSON file against a schema")
    parser.add_argument("--schema", required=True)
    parser.add_argument("--request", required=True)
    args = parser.parse_args()
    result = validate(Path(args.schema), Path(args.request))
    write_result(result)
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
