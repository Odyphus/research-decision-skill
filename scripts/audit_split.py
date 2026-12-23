#!/usr/bin/env python3
"""Inspect group overlap and time order in one local CSV split manifest."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from typing import TextIO

PARTITIONS = {"train": "train", "validation": "validation", "val": "validation",
              "valid": "validation", "dev": "validation", "test": "test"}
TIME = re.compile(r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)?)?")
MAX_EXAMPLES = 10


def audit(stream: TextIO, *, split: str = "split", group: str | None = None,
          time: str | None = None) -> dict:
    """Compare exact identities and optional global chronological order per split pair."""
    columns = [name for name in (split, group, time) if name is not None]
    if len(columns) < 2 or len(set(columns)) != len(columns) or not all(columns):
        raise ValueError("Provide --group and/or --time and use distinct column names.")
    reader = csv.reader(stream, strict=True)
    header = [item.strip() for item in next(reader, [])]
    if not header or not all(header) or len(set(header)) != len(header):
        raise ValueError("Provide a header with unique, non-empty column names.")
    if not set(columns) <= set(header):
        raise ValueError("One or more selected columns are missing. Check the CSV header.")
    indices = {name: header.index(name) for name in columns}
    rows = {"train": [], "validation": [], "test": []}
    aware = None
    while True:
        line = reader.line_num + 1
        row = next(reader, None)
        if row is None:
            break
        if len(row) != len(header) or any(not row[i].strip() for i in indices.values()):
            raise ValueError(f"Line {line}: missing value or wrong field count.")
        partition = PARTITIONS.get(row[indices[split]].strip().lower())
        if partition is None:
            raise ValueError(f"Line {line}: use train, validation or test.")
        identity = row[indices[group]].strip() if group else None
        instant = None
        if time:
            stamp = row[indices[time]].strip()
            try:
                if not TIME.fullmatch(stamp):
                    raise ValueError()
                instant = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            except ValueError:
                raise ValueError(f"Line {line}: expected an ISO date or timestamp.") from None
            has_zone = instant.tzinfo is not None
            if aware is not None and aware != has_zone:
                raise ValueError(f"Line {line}: do not mix timestamps with and without offsets.")
            aware = has_zone
        rows[partition].append((line, identity, instant))
    if not rows["train"] or not rows["test"]:
        raise ValueError("Provide at least one train row and one test row per manifest.")

    pairs = []
    for earlier, later in (("train", "validation"), ("train", "test"), ("validation", "test")):
        left, right = rows[earlier], rows[later]
        if not left or not right:
            continue
        result = {"earlier": earlier, "later": later, "later_rows": len(right)}
        if group:
            first = {}
            shared = set()
            examples = []
            count = 0
            for line, identity, _ in left:
                first.setdefault(identity, line)
            for line, identity, _ in right:
                if identity in first:
                    count += 1
                    shared.add(identity)
                    if len(examples) < MAX_EXAMPLES:
                        examples.append([first[identity], line])
            result["group"] = {"shared_groups": len(shared), "later_rows_with_overlap": count,
                               "example_line_pairs": examples}
        if time:
            last_line, _, cutoff = max(left, key=lambda row: row[2])
            flagged = [line for line, _, instant in right if instant <= cutoff]
            result["time"] = {"last_earlier_line": last_line, "later_rows_not_strictly_after": len(flagged),
                              "example_lines": flagged[:MAX_EXAMPLES]}
        pairs.append(result)
    return {"status": "inspected", "rows": {k: len(v) for k, v in rows.items()},
            "pairs": pairs, "basis": "exact_trimmed_case_sensitive_groups_and_or_strict_global_time",
            "scope": "One manifest. Check against the intended use. No causal or accuracy inference."}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="one local UTF-8 CSV; one split per file")
    parser.add_argument("--split", default="split", help="partition column (default: split)")
    parser.add_argument("--group", help="exact entity or batch ID column, for new-group evaluation")
    parser.add_argument("--time", help="ISO date/time column, for strictly later evaluation")
    args = parser.parse_args(argv)
    try:
        with args.manifest.open("r", encoding="utf-8-sig", newline="") as stream:
            report = audit(stream, split=args.split, group=args.group, time=args.time)
    except (UnicodeError, csv.Error, OSError):
        report = {"status": "blocked", "message": "Check the file, UTF-8 encoding and CSV quoting."}
    except ValueError as error:
        report = {"status": "blocked", "message": str(error)}
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "inspected" else 2


if __name__ == "__main__":
    sys.exit(main())
