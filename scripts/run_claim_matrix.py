#!/usr/bin/env python3
"""Validate and optionally run the machine-readable MT-LNN claim matrix.

The goal is not to re-run every expensive benchmark in CI. The goal is to keep
public claims, caveats, and reproducibility hooks in one auditable table.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MATRIX = ROOT / "benchmarks" / "claims_matrix.json"


def load_matrix(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def validate(matrix: dict) -> list[str]:
    errors: list[str] = []
    allowed = set(matrix.get("policy", {}).get("allowed_statuses", []))
    ids: set[str] = set()
    for idx, claim in enumerate(matrix.get("claims", []), start=1):
        cid = claim.get("id")
        if not cid:
            errors.append(f"claim #{idx} has no id")
            continue
        if cid in ids:
            errors.append(f"duplicate claim id: {cid}")
        ids.add(cid)

        status = claim.get("status")
        if status not in allowed:
            errors.append(f"{cid}: unknown status {status!r}")

        if claim.get("public_claim_allowed") and status != "proven":
            errors.append(f"{cid}: only proven claims may be public_claim_allowed=true")

        if status == "proven" and not claim.get("smoke_commands"):
            errors.append(f"{cid}: proven claims need at least one smoke command")

        for key in ("summary", "evidence_doc", "benchmark_doc"):
            if not claim.get(key):
                errors.append(f"{cid}: missing {key}")
    return errors


def iter_commands(matrix: dict, suite: str) -> list[tuple[str, str]]:
    commands: list[tuple[str, str]] = []
    key = "smoke_commands" if suite == "smoke" else "full_commands"
    for claim in matrix.get("claims", []):
        for command in claim.get(key, []):
            commands.append((claim["id"], command))
    return commands


def run_commands(commands: list[tuple[str, str]]) -> int:
    for claim_id, command in commands:
        print(f"\n[claim:{claim_id}] {command}", flush=True)
        result = subprocess.run(command, cwd=ROOT, shell=True)
        if result.returncode != 0:
            return result.returncode
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path, default=DEFAULT_MATRIX)
    parser.add_argument("--suite", choices=["validate", "smoke", "full"], default="validate")
    parser.add_argument("--list", action="store_true", help="Print claim ids and statuses.")
    args = parser.parse_args()

    matrix = load_matrix(args.matrix)
    errors = validate(matrix)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 2

    if args.list:
        for claim in matrix["claims"]:
            print(f"{claim['id']}: {claim['status']} public={claim['public_claim_allowed']}")

    if args.suite == "validate":
        print(f"Validated {len(matrix['claims'])} claims in {args.matrix}")
        return 0

    commands = iter_commands(matrix, args.suite)
    if not commands:
        print(f"No commands registered for suite={args.suite}")
        return 0
    return run_commands(commands)


if __name__ == "__main__":
    raise SystemExit(main())
