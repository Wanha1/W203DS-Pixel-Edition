#!/usr/bin/env python3
"""Check exact historical RC2.5 image sizes and SHA-256; no device writes."""
import argparse
import hashlib
import json
from pathlib import Path

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", required=True, type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent.parent / "release" / "rc2.5-manifest.json")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    failures = 0
    for entry in manifest["images"]:
        name = entry["file"]
        if Path(name).name != name or name in (".", ".."):
            raise ValueError("Manifest image name must be a basename")
        path = args.dir / name
        if not path.is_file():
            print(f"FAIL {name}: missing")
            failures += 1
            continue
        size = path.stat().st_size
        if size != entry["bytes"]:
            print(f"FAIL {name}: length {size} != {entry['bytes']}")
            failures += 1
            continue
        digest = sha256(path)
        ok = digest == entry["sha256"].lower()
        print(f"{'OK' if ok else 'FAIL'} {name}: {size} bytes SHA256 {digest}")
        failures += not ok
    print("Historical byte identity only; not a compatibility or flash permission check.")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
