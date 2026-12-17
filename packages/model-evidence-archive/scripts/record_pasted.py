#!/usr/bin/env python3
"""Store an answer pasted from a session as a non-historical record.

Usage: python scripts/record_pasted.py <answer.txt> [--model NAME]
       [--probe-id ID] [--out-dir records/pasted]

The record is written with method "pasted" and is_historical false.
There is no flag that can make it historical, and the default output
directory is records/pasted (gitignored), never records/public.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.collector.collector import make_pasted_record, persist_pasted  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="UTF-8 text file containing the pasted answer")
    parser.add_argument("--model", default="unknown")
    parser.add_argument("--probe-id", default=None)
    parser.add_argument("--out-dir", default="records/pasted")
    args = parser.parse_args()

    text = Path(args.file).read_text(encoding="utf-8")
    try:
        record = make_pasted_record(text, model=args.model, probe_id=args.probe_id)
        written = persist_pasted([record], ROOT / args.out_dir)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(64)
    print(json.dumps({"records_written": written, "is_historical": False}, indent=2))


if __name__ == "__main__":
    main()
