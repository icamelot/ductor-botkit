#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from botkit_common import load_json, ok_result, write_result


def main() -> None:
    parser = argparse.ArgumentParser(description="List available ductor-botkit catalog skills")
    parser.add_argument("--catalog", default="catalog/skills.json")
    args = parser.parse_args()
    catalog = load_json(Path(args.catalog))
    write_result(ok_result(skills=catalog.get("skills", [])))


if __name__ == "__main__":
    main()
