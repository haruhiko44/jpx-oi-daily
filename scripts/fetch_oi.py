#!/usr/bin/env python3
"""JPX 日経225オプション 建玉残高 (YYYYMMDDopen_interest.xlsx) を取得して data/ に保存する。"""
import os
import re
import sys
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin

PAGE_URL = "https://www.jpx.co.jp/markets/derivatives/trading-volume/"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)
NAME_RE = re.compile(r"(\d{8})open_interest\.xlsx$")
MIN_SIZE = 10 * 1024
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for k, v in attrs:
                if k == "href" and v:
                    self.links.append(v)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def find_links():
    html = get(PAGE_URL).decode("utf-8", errors="replace")
    p = LinkParser()
    p.feed(html)
    found = {}
    for href in p.links:
        url = urljoin(PAGE_URL, href.strip())
        m = NAME_RE.search(url.split("?")[0])
        if m:
            found[m.group(1)] = url
    return found


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    links = find_links()
    print(f"found {len(links)} link(s): {sorted(links)}")
    saved = []
    for date in sorted(links):
        path = os.path.join(DATA_DIR, f"{date}_open_interest.xlsx")
        if os.path.exists(path):
            continue
        try:
            body = get(links[date])
        except Exception as e:
            print(f"download failed {date}: {e}", file=sys.stderr)
            continue
        if not body.startswith(b"PK") or len(body) < MIN_SIZE:
            print(f"invalid file {date}: size={len(body)} head={body[:4]!r}", file=sys.stderr)
            continue
        with open(path, "wb") as f:
            f.write(body)
        print(f"saved {path} ({len(body)} bytes)")
        saved.append(date)

    if not saved:
        print("no new files")
        return 0

    existing = [m.group(1) for n in os.listdir(DATA_DIR)
                if (m := re.match(r"(\d{8})_open_interest\.xlsx$", n))]
    latest = max(existing)
    with open(os.path.join(DATA_DIR, "latest.txt"), "w") as f:
        f.write(f"{latest[:4]}-{latest[4:6]}-{latest[6:]}\n")
    print(f"latest = {latest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
