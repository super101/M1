#!/usr/bin/env python3
"""Download external artifacts from a manifest.

The manifest intentionally stores URLs outside the code path. This lets the
repo remove committed checkpoints/datasets later while keeping reproduction
steps explicit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "artifacts_manifest.example.json"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    for item in manifest.get("artifacts", []):
        target = ROOT / item["path"]
        uri = item.get("uri")
        checksum = item.get("sha256")
        if not uri:
            print(f"SKIP {item['path']}: no uri configured")
            continue
        print(f"FETCH {uri} -> {target}")
        if args.dry_run:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(uri, target)
        if checksum:
            actual = sha256(target)
            if actual != checksum:
                raise SystemExit(
                    f"checksum mismatch for {target}: expected {checksum}, got {actual}"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
