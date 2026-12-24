#!/usr/bin/env python3
"""List, inspect and copy curated Sculta VFX/SFX event briefs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from importlib.resources import files
from pathlib import Path


def _template_root():
    return files("studios").joinpath("templates")


def template_ids():
    return sorted(
        p.name[:-5] for p in _template_root().iterdir() if p.name.endswith(".json") and p.is_file()
    )


def load_template(name: str):
    if not re.fullmatch(r"[a-z0-9-]{2,64}", name):
        raise ValueError("template id must contain lowercase letters, numbers and hyphens")
    path = _template_root().joinpath(f"{name}.json")
    if not path.is_file():
        raise ValueError(f"unknown template {name!r}; choose from: {', '.join(template_ids())}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("vfx"), list)
        or not isinstance(data.get("sfx"), list)
    ):
        raise ValueError(f"template {name!r} has an invalid brief")
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description="Browse and export Sculta game-event VFX/SFX templates")
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    show = sub.add_parser("show")
    show.add_argument("name", choices=template_ids())
    copy = sub.add_parser("copy")
    copy.add_argument("name", choices=template_ids())
    copy.add_argument("--output", required=True)
    a = p.parse_args(argv)
    try:
        if a.action == "list":
            for name in template_ids():
                brief = load_template(name)
                print(
                    f"{name:20} {len(brief['vfx']):2} VFX layers  {len(brief['sfx']):2} SFX layers  {brief['event']['trigger']}"
                )
        elif a.action == "show":
            print(json.dumps(load_template(a.name), indent=2))
        else:
            target = Path(a.output).expanduser().resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(load_template(a.name), indent=2) + "\n", encoding="utf-8")
            print(
                json.dumps({"template": a.name, "brief": str(target), "status": "copied"}, indent=2)
            )
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"template-catalog: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
