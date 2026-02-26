#!/usr/bin/env python3
import csv

IN = 'stats.csv'
OUT = 'stats.csv'

with open(IN, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    if not fieldnames or 'first_name' not in fieldnames or 'last_name' not in fieldnames:
        print('first_name/last_name not found in header; aborting')
        raise SystemExit(1)

    # build new fieldnames with first_name before last_name
    new_fields = []
    for fn in fieldnames:
        if fn == 'last_name':
            continue
        if fn == 'first_name':
            # add first_name first, then last_name
            new_fields.append('first_name')
            new_fields.append('last_name')
            continue
        new_fields.append(fn)

    rows = []
    for r in reader:
        # swap values
        first = r.get('first_name','')
        last = r.get('last_name','')
        r['first_name'] = first
        r['last_name'] = last
        # nothing else needed; order will be handled by new_fields
        rows.append(r)

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=new_fields)
    writer.writeheader()
    for r in rows:
        writer.writerow(r)

print(f'Wrote {len(rows)} rows with swapped name columns to {OUT}')
