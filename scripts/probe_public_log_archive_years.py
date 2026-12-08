#!/usr/bin/env python3
# scripts/probe_public_log_archive_years.py
#
# Maintainer tool: build or extend public_log_archive_years.json.
#
# Copyright (c) 2025 Mark Bailey, KD4D
# License: MPL 2.0

"""Probe public log archives and write CONTEST_LOGS_REPORTS/data/public_log_archive_years.json."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from contest_tools.utils.public_log_archive_years import (  # noqa: E402
    SCHEMA_VERSION,
    build_probe_specs,
    incremental_extend_maintainer,
    scan_years_full,
)

DEFAULT_OUTPUT = os.path.join(
    _REPO_ROOT, "CONTEST_LOGS_REPORTS", "data", "public_log_archive_years.json"
)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: str):
    if not os.path.isfile(path):
        return {"schema_version": SCHEMA_VERSION, "generated_utc": None, "entries": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, doc) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe public log archive years.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--ceiling", type=int, default=None)
    parser.add_argument("--delay", type=float, default=0.15)
    parser.add_argument("--keys", nargs="*")
    args = parser.parse_args()

    ceiling = args.ceiling or datetime.now(timezone.utc).year
    doc = load_json(args.output)
    doc["schema_version"] = SCHEMA_VERSION
    entries = doc.setdefault("entries", {})

    specs = build_probe_specs()
    if args.keys:
        want = set(args.keys)
        specs = [s for s in specs if s[0] in want]

    print(f"Probing {len(specs)} archive key(s); ceiling={ceiling}; full={args.full}")

    for key, scan_floor, factory in specs:
        probe_fn = factory()
        prev = entries.get(key, {})
        existing_years = [int(y) for y in prev.get("years", [])]

        if args.full or not existing_years:
            print(f"  [{key}] full scan {scan_floor}..{ceiling} ...", flush=True)
            years = scan_years_full(probe_fn, scan_floor, ceiling, args.delay)
            probe_mode = "full"
        else:
            print(
                f"  [{key}] incremental (have {len(existing_years)} years, "
                f"max={max(existing_years)}) ...",
                flush=True,
            )
            years = incremental_extend_maintainer(
                existing_years, probe_fn, scan_floor, ceiling, args.delay
            )
            probe_mode = "incremental"

        entries[key] = {
            "years": years,
            "scan_floor": scan_floor,
            "last_probe_utc": _utc_now_iso(),
            "last_probe_mode": probe_mode,
        }
        print(
            f"       -> {len(years)} years "
            f"({years[0] if years else 'none'} .. {years[-1] if years else 'none'})"
        )

    doc["generated_utc"] = _utc_now_iso()
    save_json(args.output, doc)
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())