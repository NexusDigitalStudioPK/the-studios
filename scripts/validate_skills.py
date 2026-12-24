#!/usr/bin/env python3
"""Deterministic structural checks for the Sculta Agent Skills library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
EVALS = ROOT / "skill-evals" / "routing-cases.json"
MAX_LINES = 500
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, "missing YAML frontmatter at byte zero"
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, "frontmatter closing delimiter not found"
    block = text[4:end]
    fields = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            return None, f"invalid frontmatter line: {line}"
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true", help="emit machine-readable results")
    args = parser.parse_args()

    errors, warnings, checked = [], [], []
    if not SKILLS.is_dir():
        errors.append("skills/ directory is missing")
    else:
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            fields, err = parse_frontmatter(text)
            if err:
                errors.append(f"{path.relative_to(ROOT)}: {err}")
                continue
            expected = path.parent.name
            name = fields.get("name", "")
            description = fields.get("description", "")
            if not NAME_RE.fullmatch(expected):
                errors.append(f"{path}: directory name must be lowercase kebab-case")
            if name != expected:
                errors.append(
                    f"{path}: frontmatter name {name!r} must match directory {expected!r}"
                )
            if not description:
                errors.append(f"{path}: description is required")
            if len(description) > 1024:
                errors.append(f"{path}: description exceeds 1024 characters")
            if len(lines) > MAX_LINES:
                warnings.append(f"{path}: {len(lines)} lines exceeds recommended {MAX_LINES}")
            for target in re.findall(r"\]\(([^)]+)\)", text):
                if target.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                resolved = (path.parent / target.split("#", 1)[0]).resolve()
                if not resolved.exists():
                    errors.append(f"{path}: broken local link {target!r}")
            for target in re.findall(
                r"`((?:docs|studios|integrations|skills|scripts|contribute)/[^ `]+)`", text
            ):
                if not (ROOT / target.rstrip(".,;:")).exists():
                    warnings.append(f"{path}: referenced repo path not found: {target}")
            checked.append(
                {"skill": expected, "lines": len(lines), "description_chars": len(description)}
            )

    if EVALS.exists():
        try:
            data = json.loads(EVALS.read_text(encoding="utf-8"))
            if data.get("schema") != "sculta.skill-routing-evals/1":
                errors.append("routing eval schema identifier is incorrect")
            cases = data.get("cases", [])
            ids = [case.get("id") for case in cases]
            if len(ids) != len(set(ids)):
                errors.append("routing eval case IDs must be unique")
            known_skills = {x["skill"] for x in checked}
            coverage = {skill: {"positive": 0, "negative": 0} for skill in known_skills}
            for case in cases:
                for key in ("id", "prompt", "expected_skill", "should_trigger", "competing_skill"):
                    if key not in case:
                        errors.append(f"routing eval case missing {key}: {case}")
                target = case.get("expected_skill")
                competitor = case.get("competing_skill")
                if target not in known_skills:
                    errors.append(f"routing eval references unknown skill: {target}")
                elif isinstance(case.get("should_trigger"), bool):
                    coverage[target]["positive" if case["should_trigger"] else "negative"] += 1
                else:
                    errors.append(f"routing eval should_trigger must be boolean: {case.get('id')}")
                if competitor not in known_skills:
                    errors.append(f"routing eval references unknown competing skill: {competitor}")
                if not isinstance(case.get("prompt"), str) or not case["prompt"].strip():
                    errors.append(f"routing eval prompt must be non-empty: {case.get('id')}")
            for skill, counts in coverage.items():
                if counts["positive"] < 2 or counts["negative"] < 2:
                    errors.append(
                        f"{skill}: needs at least 2 positive and 2 negative routing cases; found {counts}"
                    )
            if not cases:
                errors.append("routing eval suite must contain at least one case")
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"cannot parse routing eval suite: {exc}")
    else:
        errors.append("skill-evals/routing-cases.json is missing")

    result = {
        "ok": not errors,
        "skills_checked": len(checked),
        "routing_cases": len(data.get("cases", [])) if EVALS.exists() and "data" in locals() else 0,
        "checked": checked,
        "warnings": warnings,
        "errors": errors,
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Sculta skill validation: {'PASS' if result['ok'] else 'FAIL'}")
        print(
            f"Skills checked: {result['skills_checked']}; routing fixtures: {result['routing_cases']}"
        )
        for item in warnings:
            print(f"WARNING: {item}")
        for item in errors:
            print(f"ERROR: {item}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
