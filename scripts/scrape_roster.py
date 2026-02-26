#!/usr/bin/env python3
import re
import csv
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE = "https://hurstathletics.com"
ROSTER = urljoin(BASE, "/sports/mens-ice-hockey/roster")
CSV_PATH = "bio.csv"

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; roster-scraper/1.0)"}

fieldnames = ["first_name","last_name","position","jersey_number","weight","height","class_year","hometown","high_school"]


def get_existing_keys(path):
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return {(row.get('first_name','').strip(), row.get('last_name','').strip()) for row in reader}
    except FileNotFoundError:
        return set()


def find_player_links(html):
    soup = BeautifulSoup(html, "lxml")
    links = set()
    for a in soup.find_all('a', href=True):
        href = a['href']
        if re.search(r"/sports/mens-ice-hockey/roster/.+?/\d+", href):
            links.add(urljoin(BASE, href))
    return sorted(links)


def parse_player(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")

    # Name
    name_spans = soup.select('.sidearm-roster-player-name span')
    first_name = name_spans[0].get_text(strip=True) if len(name_spans) >= 1 else ''
    last_name = name_spans[1].get_text(strip=True) if len(name_spans) >= 2 else ''

    # Jersey
    jersey = soup.select_one('.sidearm-roster-player-jersey-number')
    jersey_number = jersey.get_text(strip=True) if jersey else ''
    jersey_number = jersey_number.replace('#','').strip()

    # Fields
    data = {"first_name": first_name, "last_name": last_name, "position": "", "jersey_number": jersey_number,
            "weight": "", "height": "", "class_year": "", "hometown": "", "high_school": ""}

    for dl in soup.select('dl'):
        dt = dl.find('dt')
        dd = dl.find('dd')
        if not dt or not dd:
            continue
        key = dt.get_text(strip=True).rstrip(':')
        val = dd.get_text(strip=True)
        if key == 'Position':
            data['position'] = val
        elif key == 'Height':
            data['height'] = val
        elif key == 'Weight':
            data['weight'] = val
        elif key == 'Class':
            data['class_year'] = val
        elif key == 'Hometown':
            data['hometown'] = val
        elif key == 'High School':
            data['high_school'] = val

    return data


def main():
    print("Fetching roster page...", ROSTER)
    r = requests.get(ROSTER, headers=HEADERS, timeout=15)
    r.raise_for_status()
    links = find_player_links(r.text)
    print(f"Found {len(links)} player links")

    existing = get_existing_keys(CSV_PATH)
    to_write = []
    for url in links:
        try:
            p = parse_player(url)
            key = (p['first_name'], p['last_name'])
            if key in existing:
                print(f"Skipping existing: {p['first_name']} {p['last_name']}")
                continue
            to_write.append(p)
            print(f"Parsed: {p['first_name']} {p['last_name']}")
        except Exception as e:
            print(f"Error fetching {url}: {e}")

    if not to_write:
        print("No new players to append.")
        return

    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        for row in to_write:
            writer.writerow({k: row.get(k, '') for k in fieldnames})

    print(f"Appended {len(to_write)} rows to {CSV_PATH}")


if __name__ == '__main__':
    main()
