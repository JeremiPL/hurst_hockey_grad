#!/usr/bin/env python3
import csv
import re

IN = 'stats.csv'
OUT = 'stats.csv'

pat = re.compile(r'^[^,]+,\s*[^,]+$')

rows = []
with open(IN, newline='', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    for r in reader:
        if len(r) < 2:
            continue
        player = r[1].strip().strip('"')
        if not pat.match(player):
            continue
        # reject cases where the part after the comma ends with the last name again
        parts = player.split(',', 1)
        if len(parts) == 2:
            last = parts[0].strip()
            post = parts[1].strip()
            if post.endswith(last) or last in post.split():
                continue
        rows.append(r)

seen = set()
clean = []
for r in rows:
    player = r[1].strip().strip('"')
    if player in seen:
        continue
    seen.add(player)
    clean.append(r)

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(clean)

print(f'Wrote {len(clean)} player rows to {OUT}')
