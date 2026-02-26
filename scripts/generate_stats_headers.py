#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import csv

URL = "https://hurstathletics.com/sports/mens-ice-hockey/stats/2025-26"
OUT = "stats.csv"
EXCLUDE_GROUPS = {"Shots", "Goals", "Penalties"}


def clean_text(n):
    return ' '.join(n.get_text(strip=True).split())


def extract_headers_from_table(table):
    thead = table.find('thead')
    if not thead:
        return []
    rows = thead.find_all('tr')
    if not rows:
        return []
    last = rows[-1]
    headers = []
    for th in last.find_all(['th','td']):
        colspan = th.get('colspan')
        text = clean_text(th)
        if not text:
            continue
        # skip group headers (colspan>1) and explicit excluded groups
        if colspan and int(colspan) > 1:
            if text in EXCLUDE_GROUPS:
                continue
            else:
                continue
        if text in EXCLUDE_GROUPS:
            continue
        headers.append(text)
    return headers


def main():
    r = requests.get(URL, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, 'lxml')

    found_headers = []

    # Look for captions containing 'Skaters' and/or 'Overall' to target desired tables
    for caption in soup.find_all('caption'):
        ctext = caption.get_text(strip=True)
        if 'Skaters' in ctext or 'Overall' in ctext:
            # find the nearest table (caption is usually inside table)
            table = caption.find_parent('table')
            if table:
                headers = extract_headers_from_table(table)
                if headers:
                    # append if new header set
                    found_headers.extend([h for h in headers if h not in found_headers])

    # Fallback: if none found via captions, search for tables with 'Skaters' subheading nearby
    if not found_headers:
        for h in soup.find_all(['h3','h4','h2']):
            if 'Skaters' in h.get_text():
                table = h.find_next('table')
                if table:
                    headers = extract_headers_from_table(table)
                    found_headers.extend([h for h in headers if h not in found_headers])

    if not found_headers:
        print('No headers found.')
        return

    # Write header row to CSV
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(found_headers)

    print(f'Wrote {len(found_headers)} headers to {OUT}')


if __name__ == '__main__':
    main()
