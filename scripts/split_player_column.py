#!/usr/bin/env python3
import csv

IN = 'stats.csv'
OUT = 'stats.csv'

with open(IN, newline='', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    try:
        pidx = header.index('Player')
    except ValueError:
        print('No Player column found')
        raise SystemExit(1)

    new_header = header[:pidx] + ['last_name','first_name'] + header[pidx+1:]
    rows = []
    for r in reader:
        # ensure row length matches header length
        # pad if necessary
        if len(r) < len(header):
            r += [''] * (len(header) - len(r))
        player = r[pidx].strip().strip('"')
        if ',' in player:
            last, first = [s.strip() for s in player.split(',',1)]
        else:
            # no comma: try splitting on space (last word is last_name)
            parts = player.split()
            if len(parts) >= 2:
                first = parts[0]
                last = ' '.join(parts[1:])
            else:
                first = player
                last = ''
        new_row = r[:pidx] + [last, first] + r[pidx+1:]
        rows.append(new_row)

with open(OUT, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(new_header)
    writer.writerows(rows)

print(f'Wrote {len(rows)} rows with split name columns to {OUT}')
