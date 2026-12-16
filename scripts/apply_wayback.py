"""Add Wayback Machine "archived copy" links to data.json.

Usage:
    python3 scripts/apply_wayback.py path/to/wayback_snapshots.csv [data.json]

The CSV needs the columns url, snapshot, state (state "archived" is the only
one used; empty captures and failures are skipped). Original links are never
changed. For each link that has a snapshot, a sibling field is set:

    press / authored / profiles:  link   -> archive
    speaking:                     video  -> video_archive
                                  proof  -> proof_archive
                                  slides -> slides_archive

Safe to re-run after every archiving round: fields are recomputed from the
CSV each time, so new snapshots are added and stale ones dropped. Pass the
CSVs from several rounds and later files win for the same URL.
"""
import csv
import json
import re
import sys

LINK_FIELDS = {
    "press": ["link"],
    "authored": ["link"],
    "profiles": ["link"],
    "speaking": ["video", "proof", "slides"],
}


def archive_field(field):
    return "archive" if field == "link" else f"{field}_archive"


def norm(url):
    url = (url or "").strip().split("#")[0]
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/").lower()


def load_snapshots(paths):
    table = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                key = norm(row.get("url"))
                snap = (row.get("snapshot") or "").strip()
                if not key:
                    continue
                if row.get("state", "").strip() == "archived" and snap.startswith("http"):
                    table[key] = snap
                else:
                    table.pop(key, None)
    return table


def apply(record, fields, table):
    """Return a copy of record with archive fields placed right after their link."""
    out = {}
    added = 0
    targets = {archive_field(f) for f in fields}
    for key, value in record.items():
        if key in targets:
            continue
        out[key] = value
        if key in fields and isinstance(value, str):
            snap = table.get(norm(value))
            if snap:
                out[archive_field(key)] = snap
                added += 1
    return out, added


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    data_path = "data.json"
    if args[-1].endswith(".json"):
        data_path = args.pop()
    table = load_snapshots(args)

    with open(data_path, encoding="utf-8") as f:
        data = json.load(f)

    for section, fields in LINK_FIELDS.items():
        records = data.get(section) or []
        total = 0
        for i, rec in enumerate(records):
            records[i], n = apply(rec, fields, table)
            total += n
        with_link = sum(1 for r in records for fl in fields
                        if isinstance(r.get(fl), str) and r[fl].startswith("http"))
        print(f"{section}: {total} archived copies for {with_link} links")

    with open(data_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
