#!/usr/bin/env python3
"""Inventory tracked data, checkpoint, log, and notebook artifacts.

This script is intentionally read-only. It helps prepare a migration to
Hugging Face Hub, DVC, Git LFS, or object storage without silently deleting
anything from the repository.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import TypedDict


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXTENSIONS = {
    ".pt",
    ".pth",
    ".ckpt",
    ".safetensors",
    ".parquet",
    ".jsonl",
    ".log",
    ".ipynb",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
}


ArtifactRow = TypedDict(
    "ArtifactRow",
    {
        "path": str,
        "size_bytes": int,
        "size_kb": float,
        "class": str,
    },
)


def git_ls_files() -> list[Path]:
    out = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return [ROOT / line.strip() for line in out.splitlines() if line.strip()]


def classify(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    ext = path.suffix.lower()
    if rel.startswith("checkpoints/") or ext in {".pt", ".pth", ".ckpt", ".safetensors"}:
        return "model-weight"
    if rel.startswith("data/") or ext == ".parquet":
        return "dataset"
    if ext in {".log", ".jsonl"}:
        return "run-log"
    if ext == ".ipynb":
        return "notebook"
    if ext in {".png", ".jpg", ".jpeg", ".pdf"}:
        return "media-or-paper"
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, help="Write full inventory to JSON.")
    parser.add_argument("--min-kb", type=int, default=0)
    args = parser.parse_args()

    rows: list[ArtifactRow] = []
    for path in git_ls_files():
        if not path.exists() or path.suffix.lower() not in DEFAULT_EXTENSIONS:
            continue
        size = path.stat().st_size
        if size < args.min_kb * 1024:
            continue
        rows.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "size_bytes": size,
                "size_kb": round(size / 1024, 2),
                "class": classify(path),
            }
        )
    rows.sort(key=lambda item: item["size_bytes"], reverse=True)

    totals: dict[str, int] = {}
    for row in rows:
        totals[row["class"]] = totals.get(row["class"], 0) + row["size_bytes"]

    print("Tracked artifact inventory")
    print("==========================")
    for klass, total in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        print(f"{klass:16s} {total / 1024 / 1024:8.2f} MB")
    print(f"\nfiles: {len(rows)}")

    for row in rows[:25]:
        print(f"{row['size_kb']:10.1f} KB  {row['class']:16s}  {row['path']}")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        print(f"\nwrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
