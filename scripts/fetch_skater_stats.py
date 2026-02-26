#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import csv

URL = "https://hurstathletics.com/sports/mens-ice-hockey/stats/2025-26"
CSV = "stats.csv"
EXCLUDE = {"Shots","Goals","Penalties"}


def text(n):
    return ' '.join(n.get_text(strip=True).split())


def find_skater_table(soup):
    # find caption containing 'Individual Overall Skaters'
    for caption in soup.find_all('caption'):
        cap = caption.get_text(strip=True)
        if 'Individual Overall Skaters' in cap or ('Individual Overall' in cap and 'Skaters' in (caption.find_parent('table').find_previous_sibling(text=True) or '')):
            return caption.find_parent('table')
    # fallback: find <h4> or <h3> with 'Skaters' and next table
    for h in soup.find_all(['h3','h4','h2']):
        if 'Skaters' in h.get_text():
            t = h.find_next('table')
            if t:
                return t
    return None


def row_cells(tr):
    cells = []
    for td in tr.find_all(['th','td']):
        label = td.get('data-label') or ''
        # Some cells are group headers with colspan; skip if their text is in EXCLUDE
        if (td.get('colspan') and int(td.get('colspan'))>1):
            txt = text(td)
            if txt in EXCLUDE:
                continue
            else:
                continue
        if label in EXCLUDE:
            continue
        # skip bio/link column which appears as data-label="BIO"
        if label.upper() == 'BIO':
            continue
        # For the Player column prefer the anchor text to avoid duplicate span text
        if len(cells) == 1:
            a = td.find('a')
            if a:
                txt = text(a)
            else:
                # fallback to span or full text
                sp = td.find('span')
                txt = text(sp) if sp else text(td)
        else:
            txt = text(td)
        cells.append(txt)
    return cells


def main():
    r = requests.get(URL, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'lxml')

    table = find_skater_table(soup)
    if not table:
        print('Skater table not found')
        return

    # derive expected header count from current stats.csv header
    try:
        with open(CSV, newline='', encoding='utf-8') as f:
            header = next(csv.reader(f))
    except Exception as e:
        print('Failed to read', CSV, e)
        return
    expected = len(header)

    rows = []
    for tr in table.find_all('tr'):
        # skip header rows
        if tr.find_parent('thead'):
            continue
        cells = row_cells(tr)
        if not cells:
            continue
        if len(cells) != expected:
            # try to handle rows where first cell is rank or similar
            # sometimes player name is in a single cell with link; ensure first cell is #
            # If mismatch, skip
            print('Skipping row with unexpected cell count:', len(cells), 'expected', expected, 'cells:', cells[:5])
            continue
        rows.append(cells)

    if not rows:
        print('No rows parsed')
        return

    # Append rows to CSV, skipping duplicates by player name
    existing = set()
    try:
        with open(CSV, newline='', encoding='utf-8') as f:
            for r0 in csv.DictReader(f):
                existing.add(r0.get('Player','').strip())
    except FileNotFoundError:
        pass

    to_append = [r for r in rows if r[1] not in existing]

    if not to_append:
        print('No new rows to append')
        return

    with open(CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for r in to_append:
            writer.writerow(r)

    print(f'Appended {len(to_append)} rows to {CSV}')

if __name__ == '__main__':
    main()
