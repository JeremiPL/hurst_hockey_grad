#!/usr/bin/env python3
"""
Load `Bio` instances from the `bio.csv` file.

Provides:
- `load_bio_instances(path: str = "bio.csv") -> list[Bio]`

This is a lightweight helper used to prepare objects for inserting
into a database or further processing.
"""
from typing import List
import csv

from models import Bio


def _to_int(value: str):
    if value is None:
        return None
    s = str(value).strip()
    if s == "":
        return None
    try:
        return int(s)
    except ValueError:
        return None


def load_bio_instances(path: str = "bio.csv") -> List[Bio]:
    """Read `path` (CSV) and return a list of `Bio` instances.

    Expects the CSV to have headers matching the `Bio` model:
    first_name,last_name,position,jersey_number,weight,height,class_year,hometown,high_school
    """
    instances: List[Bio] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            first = (row.get("first_name") or "").strip()
            last = (row.get("last_name") or "").strip()
            # skip empty rows
            if not first and not last:
                continue

            bio = Bio(
                first_name=first or None,
                last_name=last or None,
                position=(row.get("position") or None) if (row.get("position") or "").strip() else None,
                jersey_number=_to_int(row.get("jersey_number")),
                weight=_to_int(row.get("weight")),
                height=(row.get("height") or None) if (row.get("height") or "").strip() else None,
                class_year=(row.get("class_year") or None) if (row.get("class_year") or "").strip() else None,
                hometown=(row.get("hometown") or None) if (row.get("hometown") or "").strip() else None,
                high_school=(row.get("high_school") or None) if (row.get("high_school") or "").strip() else None,
            )
            instances.append(bio)
    return instances


if __name__ == "__main__":
    items = load_bio_instances()
    print(f"Loaded {len(items)} Bio instances from bio.csv")
    for i, b in enumerate(items[:10], 1):
        print(i, b)
