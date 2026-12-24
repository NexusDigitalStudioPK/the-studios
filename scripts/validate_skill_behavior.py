#!/usr/bin/env python3
"""Cross-check documented skill behavior against Sculta implementation contracts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "skill-evals" / "behavior-cases.json"


def read(relative: str) -> str:
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError("contract file paths must be non-empty strings")
    path = (ROOT / relative).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"contract file path escapes the repository: {relative}") from exc
    if not path.is_file():
        raise FileNotFoundError(f"required contract file is missing: {relative}")
    return path.read_text(encoding="utf-8")


def main() -> int:
    data = json.loads(CONTRACTS.read_text(encoding="utf-8"))
    if data.get("schema") != "sculta.skill-behavior-contracts/1":
        raise SystemExit("unsupported behavior-contract schema")
    cases = data.get("cases")
    if not isinstance(cases, list):
        raise SystemExit("behavior-contract cases must be an array")
    failures = []
    # Validate every contract entry before reading any referenced file.
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            failures.append(f"case[{index}] must be an object")
            continue
        case_id = case.get("id", "<unnamed>")
        for key, forbidden in (
            ("source", "forbidden_source"),
            ("skill", "forbidden_skill"),
            ("test", "forbidden_test"),
        ):
            if key in case:
                text = read(case[key])
                needles = case.get(forbidden, [])
                if not isinstance(needles, list) or any(
                    not isinstance(item, str) for item in needles
                ):
                    failures.append(f"{case_id}: {forbidden} must be an array of strings")
                    continue
                for needle in needles:
                    if needle in text:
                        failures.append(f"{case_id}: forbidden text in {case[key]}: {needle}")
        for key, required in (
            ("source", "required_source"),
            ("skill", "required_skill"),
            ("test", "required_test"),
        ):
            if key in case:
                text = read(case[key])
                needles = case.get(required, [])
                if not isinstance(needles, list) or any(
                    not isinstance(item, str) for item in needles
                ):
                    failures.append(f"{case_id}: {required} must be an array of strings")
                    continue
                for needle in needles:
                    if needle not in text:
                        failures.append(
                            f"{case_id}: missing required text in {case[key]}: {needle}"
                        )
        for key in ("source", "skill", "test"):
            if key in case and f"ordered_{key}" in case:
                text = read(case[key])
                needles = case[f"ordered_{key}"]
                if not isinstance(needles, list) or any(
                    not isinstance(item, str) for item in needles
                ):
                    failures.append(f"{case_id}: ordered_{key} must be an array of strings")
                    continue
                positions = [text.find(needle) for needle in needles]
                if any(position < 0 for position in positions) or positions != sorted(positions):
                    failures.append(
                        f"{case_id}: required execution order not present in {case[key]}: {case[f'ordered_{key}']}"
                    )
    print(
        json.dumps(
            {"ok": not failures, "cases": len(data.get("cases", [])), "failures": failures},
            indent=2,
        )
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
