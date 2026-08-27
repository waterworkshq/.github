#!/usr/bin/env python3
"""Refresh the 'Latest' essays list in profile/README.md from pressure.quest RSS.

Edits the file in place between the essays-start / essays-end markers.
Prints whether the file changed; the workflow commits only on change.
"""
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

FEED_URL = "https://pressure.quest/rss.xml"
README = Path(__file__).resolve().parents[1] / "profile" / "README.md"
START = "<!-- essays-start -->"
END = "<!-- essays-end -->"
COUNT = 3


def fetch_items():
    req = urllib.request.Request(
        FEED_URL,
        headers={"User-Agent": "waterworkshq-org-profile-updater/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for item in root.findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if title and link:
            items.append(f"- [{title}]({link})")
    return items[:COUNT]


def main():
    items = fetch_items()
    if not items:
        print("no items in feed; leaving README untouched")
        return
    text = README.read_text(encoding="utf-8")
    pre, rest = text.split(START, 1)
    _, post = rest.split(END, 1)
    updated = f"{pre}{START}\n" + "\n".join(items) + f"\n{END}{post}"
    if updated == text:
        print("essays unchanged")
        return
    README.write_text(updated, encoding="utf-8")
    print("essays updated")


if __name__ == "__main__":
    main()
